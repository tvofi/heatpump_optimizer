"""The room list (#3616): what a list of room thermometers says now.

An install may name the thermometers of its rooms -- room thermostats
(``climate``) or plain temperature sensors -- beside the one indoor sensor the
model runs on. This module owns that list's reading record, its summary (the
mean, and the spread between the coldest and the warmest room) and the payload
block the room sensors publish. The read itself is ``inputs.read_room``'s.

Phase 2 adds the floor lift: a room short of its own target raises the
solve's comfort floor, through the margin array the solver already takes, by
no more than the house's own band (:func:`resolve`, :func:`floor_limits`).

It also holds how far a room's valve without a thermostat may close in which
weather (:func:`may`, :func:`coldest_ahead`); ``room_law.lowered`` says how many at once.

Module state: three per-coordinator side tables, the last cycle's readings,
whether the list was whole at the fabric baseline, and the lift the last solve was given, ``boost.py``'s ``WeakKeyDictionary``
pattern, so the coordinator gains no attribute. A room reading never enters ``InputHealth``: one dead thermostat
among twenty is this list's to report, as a dropped room, and never an input
problem or a stale input.

Free of Home Assistant imports: the coordinator passes the readings in.
"""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple, NotRequired, TypedDict
from weakref import WeakKeyDictionary

import numpy as np

from .const import finite_float
from .drift import comparable_ts, utc_elapsed_seconds, utc_step_starts
from .payload import Room, RoomLift, Rooms, RoomsView
from .plan_step import covering_index
from .zone_solver import zone_configs

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig

#: The longest list the options page stores: a large house's thermostats, and
#: a bound on one cycle's reads.
ROOMS_MAX = 32


@dataclass(frozen=True)
class RoomReading:
    """One room thermometer, read once.

    ``temperature_c`` is kept on a stale reading, as ``InputReading.value``
    is, and withheld on an implausible one; :func:`usable_c` is what the summary uses.
    ``target_c``, ``calling`` and ``hvac_mode`` are a ``climate``'s, None for
    a sensor; ``calling`` is None where the thermostat reports no action.
    """

    entity_id: str
    temperature_c: float | None
    target_c: float | None = None
    calling: bool | None = None
    hvac_mode: str | None = None
    problem: str | None = None


def usable_c(reading: RoomReading) -> float | None:
    """The temperature the summary may use: None for a room with a problem."""
    return reading.temperature_c if reading.problem is None else None


@dataclass(frozen=True)
class RoomSummary:
    """The readable rooms' mean, degC, and spread, K, with the rooms that set them."""

    mean_c: float
    spread_c: float
    coldest_entity: str
    warmest_entity: str
    valid_count: int


def summarize(readings: Sequence[RoomReading]) -> RoomSummary | None:
    """The summary, or None under the quorum: fewer than half the list
    readable, minimum one -- a mean of two rooms out of twenty is not the
    house's."""
    valid = [(t, r.entity_id) for r in readings if (t := usable_c(r)) is not None]
    if not valid or 2 * len(valid) < len(readings):
        return None
    coldest, warmest = min(valid), max(valid)
    return RoomSummary(
        mean_c=sum(t for t, _ in valid) / len(valid),
        spread_c=warmest[0] - coldest[0],
        coldest_entity=coldest[1],
        warmest_entity=warmest[1],
        valid_count=len(valid),
    )


def house_c(readings: Sequence[RoomReading], two_zone: bool, fallback_c: float) -> float:
    """The house's temperature where no indoor thermometer reads, degC
    (R11-D12-no-indoor-house).

    The summary's mean. Under the quorum, with no list, or on a two-zone
    model, ``fallback_c``: the previous plan's own value for now (as a tank
    without a probe is seeded), else the value held. A two-zone house is its
    upper floor, and the list does not say which floor a room is on
    (:func:`gate`'s ``two_zone``).
    """
    measured = measured_c(readings, two_zone)
    return fallback_c if measured is None else measured


def highest_target_c(readings: Sequence[RoomReading], top_c: float) -> float:
    """The highest target a listed room's own thermostat asks for, degC, at most ``top_c``; ``-inf`` with none."""
    return max((min(r.target_c, top_c) for r in readings
                if usable_c(r) is not None and r.target_c is not None and r.hvac_mode in TARGET_COUNTS_IN), default=-math.inf)


def measured_c(readings: Sequence[RoomReading], two_zone: bool) -> float | None:
    """The summary's mean, degC; None under the quorum, with no list, or on a two-zone model."""
    summary = None if two_zone else summarize(readings)
    return None if summary is None else summary.mean_c


_READINGS: WeakKeyDictionary[Any, tuple[RoomReading, ...]] = WeakKeyDictionary()


def record(owner: Any, readings: Sequence[RoomReading]) -> None:
    """Keep ``owner``'s (a coordinator's) readings of this cycle."""
    _READINGS[owner] = tuple(readings)


def readings_of(owner: Any) -> tuple[RoomReading, ...]:
    """``owner``'s last readings; () before the first cycle or with no list."""
    return _READINGS.get(owner, ())


def whole_c(readings: Sequence[RoomReading], two_zone: bool) -> float | None:
    """The whole list's mean, degC: the learners' evidence where no indoor
    thermometer reads (R11-D12-no-indoor-learners). None with no list, on a
    two-zone model (:func:`house_c`), or while any room is unusable: a mean
    over the rooms that read moves when one drops out, with no heat behind it."""
    temps = [usable_c(r) for r in readings]
    if two_zone or not temps or None in temps:
        return None
    return sum(t for t in temps if t is not None) / len(temps)


#: Per owner, whether the list was whole at the open interval's baseline and
#: at the one after it, which :func:`advance` moves beside the fabric baseline.
_WHOLE: WeakKeyDictionary[Any, tuple[bool, bool]] = WeakKeyDictionary()


def advance(owner: Any, two_zone: bool) -> None:
    """Move ``owner``'s baseline bit with its fabric baseline: the interval
    now closing opened at the previous bit. The first, with no baseline before
    it, opens at this one: nothing replays from no baseline."""
    now = whole_c(readings_of(owner), two_zone) is not None
    _WHOLE[owner] = (_WHOLE.get(owner, (now, now))[1], now)


def whole_since(owner: Any, two_zone: bool) -> bool | None:
    """Whether ``owner``'s list is whole now and was at the closing
    interval's opening; None where it cannot be (no list, two-zone)."""
    readings = readings_of(owner)
    if two_zone or not readings:
        return None
    return whole_c(readings, two_zone) is not None and _WHOLE.get(owner, (True, True))[0]


def published(readings: Sequence[RoomReading], lift: HeldLift | None = None) -> RoomsView:
    """The payload's ``rooms`` block; no key at all with no list, so an
    install that configures none publishes exactly what it did before.
    ``lift`` is the last solve's (:func:`lift_of`), None before the first."""
    if not readings:
        return {}
    summary = summarize(readings)
    block: Rooms = {
        "configured_count": len(readings),
        "valid_count": 0 if summary is None else summary.valid_count,
        "average": None if summary is None else round(summary.mean_c, 2),
        "spread": None if summary is None else round(summary.spread_c, 2),
        "coldest_entity": None if summary is None else summary.coldest_entity,
        "warmest_entity": None if summary is None else summary.warmest_entity,
        "per_room": {r.entity_id: _room(r, t) for r in readings if (t := usable_c(r)) is not None},
        "dropped": {r.entity_id: str(r.problem) for r in readings if usable_c(r) is None},
        "lift": None if lift is None else _lift(lift),
    }
    return {"rooms": block}


def _room(reading: RoomReading, temperature_c: float) -> Room:
    """One readable room as published: a thermostat's target and state beside it."""
    return {
        "temperature": round(temperature_c, 2),
        "target": None if reading.target_c is None else round(reading.target_c, 2),
        "calling": reading.calling,
        "hvac_mode": reading.hvac_mode,
    }


def _lift(held: HeldLift) -> RoomLift:
    """The held lift as published: its size, the room that set it, and the
    gate that zeroed it."""
    return {
        "size": round(held.lift_c, 2),
        "entity": held.entity_id if held.lift_c > 0.0 else None,
        "gate": held.gate,
    }


# -- The floor lift (phase 2) ------------------------------------------------

#: The most a room may raise the floor, K: a second bound under the house's
#: band, for a band wider than a room's reading can be trusted to move.
ROOM_LIFT_CAP_C = 1.0
#: How fast the lift may rise from where the house is now, K per hour. The
#: floor penalty has no grace for a state below it, so a lift that starts
#: above the house drives the first steps to full power; at this rate the
#: design's measured mild day stays off the power bound.
ROOM_LIFT_RAMP_C_PER_H = 0.25
#: The held lift moves only when the rooms ask for this much more or less, K:
#: a thermostat reports in tenths, and a floor that follows each tenth
#: re-plans every solve.
ROOM_LIFT_DEADBAND_C = 0.2
#: The HVAC modes in which a thermostat's target is a heating target. A room
#: switched off, or cooling, has a target the plan must not chase.
TARGET_COUNTS_IN = frozenset({"heat", "auto"})


@dataclass(frozen=True)
class HeldLift:
    """What one solve was given. The lift, K, before its per-step clip; the
    room that set it; the gate that zeroed it; and the house's margin over
    its comfort floor at that solve, K (negative under it), which the ramp
    starts from. With zone groups ``groups`` holds each group's own, in their
    order, and the lift beside it is the largest of them."""

    lift_c: float = 0.0
    entity_id: str | None = None
    gate: str | None = None
    anchor_c: float = 0.0
    groups: tuple[HeldLift, ...] = ()


class FloorLimits(TypedDict):
    """The ``SolveLimits`` keywords :func:`floor_limits` returns, splatted."""

    min_temp_margins: np.ndarray | None
    room_lifts: np.ndarray | None
    zone_lifts: NotRequired[np.ndarray]


_LIFTS: WeakKeyDictionary[Any, HeldLift] = WeakKeyDictionary()


def lift_of(owner: Any) -> HeldLift | None:
    """The lift ``owner``'s last solve was given; None before the first."""
    return _LIFTS.get(owner)


def hold(owner: Any, held: HeldLift) -> HeldLift:
    """Keep ``held`` as the lift ``owner``'s (a coordinator's) solve is given."""
    _LIFTS[owner] = held
    return held


def gate(
    *, enabled: bool, economy: bool, open_window: bool, away: bool,
    manual_pin: bool, two_zone: bool,
) -> str | None:
    """The first of the coordinator's signals under which no room lifts the
    floor, by name, or None.

    Economy and away chose a lower floor, and a room does not undo the
    choice. With a window open the coldest room is the one with the window.
    A manual pin's release is judged against the floor, which a lift must not
    move. A two-zone model applies one margin to both floors while the
    list does not say which floor a room is on; zone groups name their rooms,
    so a house of groups passes ``two_zone`` False.
    """
    fired = {
        "disabled": not enabled, "economy": economy, "open_window": open_window,
        "away": away, "manual_pin": manual_pin, "two_zone": two_zone,
    }
    return next((name for name, on in fired.items() if on), None)


def largest_shortfall(readings: Sequence[RoomReading]) -> tuple[float, str] | None:
    """The readable room furthest under its own target, K, and its entity;
    None where no room has a target that counts (:data:`TARGET_COUNTS_IN`)."""
    short = [
        (r.target_c - t, r.entity_id) for r in readings
        if (t := usable_c(r)) is not None and r.target_c is not None
        and r.hvac_mode in TARGET_COUNTS_IN
    ]
    return max(short) if short else None


def _comfort_at(config: OptimizationConfig, when: datetime) -> tuple[bool, float, float]:
    """For a step starting at ``when``: whether it falls on a holiday date,
    its comfort target and its comfort floor, degC.

    Read from ``config``'s own two methods at the step's hour of day, the
    calls the solver's bound build makes: the day and night rule is not
    restated here.
    """
    hour = when.hour + when.minute / 60.0
    return (
        when.date() in config.holiday_dates,
        config.get_comfort_temp(hour, when=when),
        config.get_temp_bounds(hour, when=when)[0],
    )


def _margins(base: np.ndarray | None, n_steps: int) -> np.ndarray:
    """``base`` as the solver reads it: clipped at zero, fitted to the horizon."""
    fitted = np.zeros(n_steps)
    if base is not None:
        head = np.clip(np.asarray(base, dtype=float)[:n_steps], 0.0, None)
        fitted[:head.size] = head
    return fitted


def resolve(
    readings: Sequence[RoomReading], previous: HeldLift | None, gated: str | None,
    config: OptimizationConfig, house_c: float, start_time: datetime,
    zone_temps: Sequence[float] | None = None,
) -> HeldLift:
    """The lift a scheduled solve starting at ``start_time`` is given.

    Zero under ``gated`` (:func:`gate`'s word), on a holiday date, and where
    the list has no rooms, no quorum, or no target that counts. Else the
    largest room shortfall less the house's own against step 0's comfort
    target of ``config``, clipped to the cap; ``previous``'s lift is kept
    while the two differ by less than the deadband.

    With zone groups each group is resolved so on its own rooms, comfort and
    temperature in ``zone_temps``, and the largest lift is the answer's. A
    group without a quorum lifts nothing and blocks no other; a room in no
    group lifts nothing. Without ``zone_temps`` no group's margin is known.
    """
    if config.zones:
        groups = _resolve_groups(readings, previous, gated, config, start_time, zone_temps)
        return replace(max(groups, key=lambda held: (held.lift_c, held.gate is None)), groups=groups)
    holiday, target_c, floor_c = _comfort_at(config, start_time)
    worst = largest_shortfall(readings)
    if gated is None:
        gated = (
            "holiday" if holiday
            else "no_rooms" if not readings
            else "quorum" if summarize(readings) is None
            else "no_target" if worst is None
            else None if math.isfinite(house_c) else "house_unknown"
        )
    if gated is not None or worst is None:
        return HeldLift(gate=gated)
    raw_c = min(max(worst[0] - (target_c - house_c), 0.0), ROOM_LIFT_CAP_C)
    kept_c = 0.0 if previous is None else previous.lift_c
    lift_c = raw_c if abs(raw_c - kept_c) >= ROOM_LIFT_DEADBAND_C else kept_c
    return HeldLift(lift_c, worst[1], None, house_c - floor_c)


def _resolve_groups(
    readings: Sequence[RoomReading], previous: HeldLift | None, gated: str | None,
    config: OptimizationConfig, start_time: datetime, zone_temps: Sequence[float] | None,
) -> tuple[HeldLift, ...]:
    k = len(config.zones)
    temps = [math.nan] * k if zone_temps is None else zone_temps
    before = previous.groups if previous is not None and previous.groups else [None] * k
    return tuple(
        resolve([r for r in readings if r.entity_id in zone.rooms], held, gated, replace(own, zones=()), temp, start_time)
        for zone, own, held, temp in zip(config.zones, zone_configs(config), before, temps))


def floor_limits(
    held: HeldLift | None, base: np.ndarray | None, config: OptimizationConfig,
    start_time: datetime, n_steps: int,
) -> FloorLimits:
    """A solve's two ``SolveLimits`` floor arguments from one computation:
    ``min_temp_margins``, ``base`` (the confidence margins, or None) plus the
    lift, and ``room_lifts``, the lift alone, read for attribution (#3616).
    Where no step is lifted they are ``base`` itself and None.

    Per step the lift is the smallest of the held lift, the ramp, and what
    the step's band leaves over ``base`` under its comfort target, so the
    lifted floor never passes the target the same solve pulls towards. It
    reaches the target, with no headroom kept under it, and the plan's peak
    may then pass the unlifted plan's. The plan stores heat above a floor held
    at the target, a rise accepted rather than clipped (round-11 ruling,
    2026-11-18; ``tests/features.py`` pins it). The ramp starts at the house's margin over the floor ``base`` already
    raised, never under zero. A step on a holiday date takes no lift, as a
    house that is away takes none.

    A what-if passes the lift its baseline was given (:func:`lift_of`) with
    its own ``config``: a lift resolved afresh would put the rooms' drift
    since the baseline into the difference the what-if reports.

    With zone groups the lifts are ``zone_lifts``, one row per group under that
    group's own comfort, and the two house figures stay as they were.
    """
    unlifted: FloorLimits = {"min_temp_margins": base, "room_lifts": None}
    if held is None or not held.lift_c:
        return unlifted
    margins = _margins(base, n_steps)
    # ``drift.utc_step_starts`` is the one horizon clock: the solver's steps.
    steps = utc_step_starts(start_time, n_steps, timedelta(hours=config.dt_hours))
    if config.zones:
        lifts = np.array([
            _lift_series(own_held, margins, own, steps)
            for own_held, own in zip(held.groups, zone_configs(config))])
        return {**unlifted, "zone_lifts": lifts} if lifts.any() else unlifted
    lift = _lift_series(held, margins, config, steps)
    return {"min_temp_margins": margins + lift, "room_lifts": lift} if lift.any() else unlifted


def _lift_series(
    held: HeldLift, margins: np.ndarray, config: OptimizationConfig, steps: Sequence[datetime],
) -> np.ndarray:
    band = np.array([
        0.0 if holiday else target_c - floor_c
        for holiday, target_c, floor_c in (_comfort_at(config, t) for t in steps)
    ]) - margins
    ramp = max(held.anchor_c - float(margins[0]), 0.0) \
        + ROOM_LIFT_RAMP_C_PER_H * config.dt_hours * np.arange(len(steps))
    lift: np.ndarray = np.clip(np.minimum(np.minimum(band, ramp), held.lift_c), 0.0, None)
    return lift


# -- How far a valve without a thermostat may close -----------------------------

#: Outdoors, degC: a valve not proven to open by itself is lowered fully only from here on. The owner's two numbers; every
#: word, form and figure about them reads them here.
LOWER_FROM_C = {"switch": 5.0, "position": 2.0}
#: Hours ahead the weather has to stay so warm. A shorter forecast counts as cold.
AHEAD_HOURS = 168
#: Outdoors, degC: below it at most half of the rooms are lowered at once, proven valves too.
VERY_COLD_C = -5.0
#: The longest a forecast row stands for the hours after it: a hole beyond it is no forecast.
_ROW_HOURS = 6.0


class Lowest(NamedTuple):
    """How far a valve is lowered: percent open, and the share of its heat the plan reckons with there. 100 and 1.0: never lowered."""

    opening_pct: float
    share: float


OPEN = Lowest(100.0, 1.0)
#: By kind of valve: in mild weather or once proven, and in the cold.
_LOWEST = {"switch": (Lowest(0.0, 0.0), OPEN), "position": (Lowest(25.0, 0.7), Lowest(75.0, 0.9))}


def may(kind: str, proven: bool, coldest_c: float | None) -> Lowest:
    """How far a valve of ``kind`` may be lowered now. ``coldest_c`` is :func:`coldest_ahead`'s, None as cold.

    Nobody opens a lowered valve once Home Assistant has stopped, and what its room then falls to follows the outdoor temperature."""
    mild, cold = _LOWEST[kind]
    return mild if proven or (coldest_c is not None and coldest_c >= LOWER_FROM_C[kind]) else cold


def very_cold(coldest_c: float | None) -> bool:
    """Whether only half of the rooms may be lowered at once; nothing known counts as it."""
    return coldest_c is None or coldest_c < VERY_COLD_C


class Outlook(NamedTuple):
    """The weather the limits are judged by: the outdoor reading now, and the forecast's rows as Home Assistant gives them, in degC."""

    reading_c: float | None
    rows: Sequence[Mapping[str, Any]]
    stale: bool  #: the last fetch failed; what is left may be made up from one reading


def _covers(rows: Sequence[tuple[float, float]]) -> bool:
    """Whether the forecast ``rows``, ``(hours from now, degC)``, hold for now and for :data:`AHEAD_HOURS` from the first, without a hole."""
    if len(rows) < 2 or any(math.isnan(value) for _, value in rows):
        return False
    steps = [after[0] - before[0] for before, after in zip(rows, rows[1:])]
    return rows[0][0] <= 1.0 and max(steps) <= _ROW_HOURS and round(rows[-1][0] + steps[-1] - rows[0][0], 6) >= AHEAD_HOURS


def _rows_ahead(outlook: Outlook, now: datetime) -> list[tuple[float, float]]:
    """The forecast from the row that stands for ``now``, ``(hours from now, degC)``; empty unless it ``_covers`` the time ahead."""
    stamped = [(comparable_ts(row.get("datetime"), now), finite_float(row.get("temperature"), math.nan)) for row in outlook.rows]
    rows = sorted((utc_elapsed_seconds(at, now) / 3600.0, value) for at, value in stamped if at is not None)
    hours = [at for at, _ in rows]
    first = 0 if hours and hours[0] > 0.0 else covering_index(hours, 0.0, 1.0)
    if first is None:
        return []
    rows = [row for row in rows[first:] if row[0] < rows[first][0] + AHEAD_HOURS]
    return rows if _covers(rows) and not outlook.stale else []


def coldest_by_step(outlook: Outlook, starts: Sequence[datetime]) -> list[float | None]:
    """The coldest it will be outdoors over the :data:`AHEAD_HOURS` after each of ``starts``, degC, the later ones as far as the forecast reaches.

    The first is now: the lower of the reading and the forecast. None, for every step, where either is missing, stale or short: as if cold."""
    ahead = _rows_ahead(outlook, starts[0])
    if not ahead or outlook.reading_c is None or not math.isfinite(outlook.reading_c):
        return [None] * len(starts)
    offsets = [utc_elapsed_seconds(at, starts[0]) / 3600.0 for at in starts]
    left = [[value for (_, value), until in zip(ahead, [at for at, _ in ahead[1:]] + [math.inf]) if until > offset] for offset in offsets]
    return [min(outlook.reading_c, *left[0]), *(min(values) for values in left[1:])]


def coldest_ahead(outlook: Outlook, now: datetime) -> float | None:
    """:func:`coldest_by_step` for now alone."""
    return coldest_by_step(outlook, [now])[0]
