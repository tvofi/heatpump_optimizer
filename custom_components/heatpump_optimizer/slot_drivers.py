"""Why the plan heats now, judged by the plan's own objective (R10-WHY-NOW-WIDGET).

``classify_space_steps`` names one ranked reason per step from what the step
looks like. This module asks the plan instead. Each circuit's first run, the
one going on or the next, is taken out and the rest is played again without
solving. What each term of the objective gains or loses is that run's account.
The house's terms are per zone, so the zone a run is for is the row that rises
most. It is read after the solve and never written back, so the plan cannot
move.

No Home Assistant import: both solve paths call ``judge_runs`` once per
result, and ``get_current_action`` reads step ``i``'s entry through
``why_now_at`` at the index it already found.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from dataclasses import replace

from .drift import utc_shift
from .payload import REASON_LATER_FLOOR, REASON_SCHEDULED
from .thermal_model import channel_heating_steps
from .zone_solver import zone_away_drops, zone_configs

if TYPE_CHECKING:
    from .optimizer import OptimizationResult
    from .payload import CurrentAction, WhyNow, WhyNowChannel, WhyNowDriver, WhyNowFloor

#: The two circuits, in the order they are published.
SPACE, HOT_WATER = "space", "hot_water"
#: The term a temperature minimum is priced in, one row per zone.
FLOOR = "floor"
#: The codes the why-now drivers publish.
DRIVER_CODES = ("price_rank", "comfort_floor", "room_lift", "mold_guard", "away", "forecast")
#: The forecast window: the eight hours ``_anticipatory_weights`` looks ahead.
FORECAST_LOOKAHEAD_H = 8.0
#: One outdoor degree's share of a full forecast push: a 10 °C swing between
#: now and the coming window's mean saturates it.
FORECAST_OUTDOOR_SCALE_C = 10.0
#: The narrowest half-band a comfort push is scaled by, °C, so a band
#: squeezed to its 0.5 °C minimum cannot turn a hundredth of a degree into
#: a full push.
MIN_HALF_BAND_C = 0.5
#: How far ahead harsher weather counts as pre-heated for: about as long as a
#: building holds the heat.
WEATHER_PREHEAT_LOOKAHEAD_H = 12.0
#: A step stores heat when the room ends it this much warmer, above solver noise.
PREHEAT_MIN_ROOM_RISE_C = 0.01


def stores_heat(room_temps: np.ndarray, n_steps: int) -> np.ndarray:
    """Steps the room ends warmer than it started."""
    out = np.zeros(n_steps, dtype=bool)
    rise = np.diff(np.asarray(room_temps, dtype=float))[:n_steps]
    out[: len(rise)] = rise > PREHEAT_MIN_ROOM_RISE_C
    return out


def solar_steps(surplus: np.ndarray | None, draw: np.ndarray, n_steps: int) -> np.ndarray:
    """Steps whose surplus covers at least half of their draw."""
    out = np.zeros(n_steps, dtype=bool)
    if surplus is not None:
        sun = np.asarray(surplus, dtype=float)[:n_steps]
        out[: len(sun)] = (sun > 1e-6) & (sun >= 0.5 * np.asarray(draw, dtype=float)[: len(sun)])
    return out


class WeatherOutlook(NamedTuple):
    """The weather a plan's later steps face, absent when the caller has none."""

    outdoor: np.ndarray | None = None
    targets: np.ndarray | None = None
    dt_hours: float = 0.25


def harsher_ahead(
    heat_loss_factors: np.ndarray,
    outdoor: np.ndarray | None,
    targets: np.ndarray | None,
    n_steps: int,
    dt_hours: float,
) -> np.ndarray:
    """Steps after which the weather asks more heat than now, by over 10 % of the
    larger of this step's need and the horizon's mean need.

    Each comparison holds the step's own target, so a setpoint change is not weather.
    """
    ahead = np.zeros(n_steps, dtype=bool)
    if outdoor is None or targets is None:
        return ahead
    factor = np.ones(n_steps)
    m = min(n_steps, len(heat_loss_factors))
    factor[:m] = heat_loss_factors[:m]
    out = np.asarray(outdoor, dtype=float)[:n_steps]
    span = int(round(WEATHER_PREHEAT_LOOKAHEAD_H / dt_hours))
    mean = float(np.mean(factor * np.maximum(np.asarray(targets, dtype=float)[:n_steps] - out, 0.0)))
    for i in range(n_steps - 1):
        later = slice(i + 1, i + 1 + span)
        need = factor[later] * np.maximum(targets[i] - out[later], 0.0)
        now = factor[i] * max(targets[i] - out[i], 0.0)
        ahead[i] = need.max() - now > 0.1 * max(now, mean)
    return ahead


class PlanScore(NamedTuple):
    """One plan as the objective scored it, term by term."""

    total: float
    #: ``(term, zone)`` -> cost; the zone is "" for a term the whole plan shares.
    terms: dict[tuple[str, str], float]
    #: Zone -> its temperature at each step's end, and the minimum it owes there.
    held: dict[str, tuple[np.ndarray, np.ndarray]]

    def with_hot_water(self, cost: float, tank: np.ndarray, required: np.ndarray | None) -> PlanScore:
        """The plan with its hot water's shortfall priced beside the objective, as plans are ranked."""
        if required is None:
            return self
        return self._replace(
            terms={**self.terms, (FLOOR, HOT_WATER): cost},
            held={**self.held, HOT_WATER: (np.asarray(tank, dtype=float)[1:], np.asarray(required, dtype=float))})


def scored(objective: Callable[..., float], *plan: Any) -> PlanScore:
    """``plan`` as ``objective`` scores it, term by term."""
    terms: list[PlanScore] = []
    objective(*plan, scored=terms)
    return terms[0]


def zone_scores(
    comfort: Callable[..., tuple[float, float]], temps: Mapping[str, np.ndarray], two_zone: bool,
    floors: np.ndarray, ceilings: np.ndarray, shared: Mapping[str, float], total: float,
) -> PlanScore:
    """The objective's terms with its comfort penalty split into each zone's
    minimum and the rest, all of it priced by ``comfort``, the objective's own.

    A zone's share is the penalty with no ceiling and every other zone resting
    on its minimum, where it owes nothing. Two-dimensional ``floors`` carry
    one row per zone group, so every entry in ``temps`` is scored by its own
    row regardless of its id.
    """
    if floors.ndim == 2:
        zones = list(temps)
        resting = {zone: np.concatenate([f[:1], f]) for zone, f in zip(zones, floors)}
        held = {zone: (temps[zone][1:], f) for zone, f in zip(zones, floors)}
    else:
        zones = [zone for zone in temps if (zone != "house") == two_zone]
        floor_rest = np.concatenate([floors[:1], floors])
        resting = {zone: floor_rest for zone in temps}
        held = {zone: (temps[zone][1:], floors) for zone in zones}
    penalty, pull = comfort(*temps.values(), floors, ceilings)
    below = {
        (FLOOR, zone): comfort(*(t if z == zone else resting[z] for z, t in temps.items()), floors, np.full_like(floors, np.inf))[0]
        for zone in zones
    }
    return PlanScore(
        total, {**{(term, ""): cost for term, cost in shared.items()}, ("comfort", ""): pull,
                **below, ("ceiling", ""): penalty - sum(below.values())},
        held)


def score_groups(
    comfort_batch: Callable[[np.ndarray, np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]],
    groups: Sequence[Any], zone_air: np.ndarray, floors: np.ndarray, ceilings: np.ndarray,
    shared: Mapping[str, float], total: float,
) -> PlanScore:
    """``zone_scores`` for zone groups whose comfort pricing takes ``[1, K, n + 1]``."""
    def _comfort(*rows_and_bounds: np.ndarray) -> tuple[float, float]:
        penalty, pull = comfort_batch(
            np.stack(rows_and_bounds[:-2], axis=0)[None], rows_and_bounds[-2], rows_and_bounds[-1])
        return float(penalty[0]), float(pull[0])

    return zone_scores(
        _comfort, {group.group_id: zone_air[k] for k, group in enumerate(groups)},
        True, floors, ceilings, shared, total)


def nzone_scores(
    comfort: Callable[..., tuple[Any, Any]], zone_air: np.ndarray, ids: Sequence[str],
    floors: np.ndarray, ceilings: np.ndarray, shared: Mapping[str, float], total: float,
) -> PlanScore:
    """``zone_scores`` for zone groups: each row of ``zone_air`` ``[1, K, n+1]`` isolated on its floor."""
    penalty, pull = (float(x[0]) for x in comfort(zone_air, floors, ceilings))
    resting = np.concatenate([floors[:, :1], floors], axis=1)
    no_ceil = np.full_like(ceilings, np.inf)
    below: dict[tuple[str, str], float] = {}
    for k, zid in enumerate(ids):
        alone = resting.copy()
        alone[k] = zone_air[0, k]
        below[(FLOOR, zid)] = float(comfort(alone[None], floors, no_ceil)[0][0])
    return PlanScore(
        total, {**{(term, ""): cost for term, cost in shared.items()}, ("comfort", ""): pull,
                **below, ("ceiling", ""): penalty - sum(below.values())},
        {zid: (zone_air[0, k, 1:], floors[k]) for k, zid in enumerate(ids)})


class RunWhy(NamedTuple):
    """What the plan loses without one run, and the steps the run takes."""

    steps: range
    #: ``(term, zone)`` -> the objective's rise without the run, largest rise first.
    rises: dict[tuple[str, str], float]
    #: The minimum the run is for, where that is what rises most.
    floor: WhyNowFloor | None


def away_floor_drops(
    config: Any, step_hours: np.ndarray, times: list[datetime],
    away_floor_drop_c: float | None,
) -> np.ndarray | None:
    """Per step, the floor the away setback and the holiday profile took off.

    The setback arrives as one figure (``SolveLimits.away_floor_drop_c``),
    owed by every step before ``away_until`` where the plan reaches a return.
    The holiday calendar reaches the solve through ``get_temp_bounds``. It
    keys the day/night split on the holiday profile's hours and lowers the
    floor to a holiday target below it. Its drop is that floor against the
    one the same instant has on a working day. None when neither applies.
    With zone groups each has a row of its own, against its own floor.
    """
    if config.zones:
        rows = [away_floor_drops(replace(own, zones=()), step_hours, times, drop)
                for own, drop in zip(zone_configs(config), zone_away_drops(config, away_floor_drop_c))]
        return None if rows[0] is None else np.array(rows)
    hol = config.holiday_dates
    on_holiday = [bool(hol) and t.date() in hol for t in times]
    if away_floor_drop_c is None and not any(on_holiday):
        return None
    regular = replace(config, holiday_dates=frozenset())
    return np.array([
        (max(0.0, float(away_floor_drop_c or 0.0))
         if config.away_until is None or config.in_force_at(t) is not config else 0.0) + (
            max(0.0, regular.in_force_at(t).get_temp_bounds(hour, when=t)[0]
                - config.in_force_at(t).get_temp_bounds(hour, when=t)[0])
            if held else 0.0
        )
        for hour, t, held in zip(step_hours, times, on_holiday)
    ])


def _first_run(heats: list[bool]) -> range | None:
    """The steps of the first run in ``heats``; None where the circuit never heats."""
    if True not in heats:
        return None
    start = heats.index(True)
    return range(start, heats.index(False, start) if False in heats[start:] else len(heats))


def _missed_floor(zone: str, kept: PlanScore, without: PlanScore, times: Sequence[datetime], dt_hours: float) -> WhyNowFloor:
    """Where the run's absence leaves ``zone`` furthest further under its minimum."""
    (with_c, floor), (without_c, _) = kept.held[zone], without.held[zone]
    short = floor - without_c - np.maximum(floor - with_c, 0.0)
    k = int(np.argmax(short))
    return {"zone": zone, "limit_c": round(float(floor[k]), 1), "with_c": round(float(with_c[k]), 1),
            "without_c": round(float(without_c[k]), 1), "at": utc_shift(times[k], timedelta(hours=dt_hours)).isoformat()}


def judge_runs(
    score: Callable[[np.ndarray, Any], PlanScore], kept: PlanScore,
    space: np.ndarray, dhw: np.ndarray | None, times: Sequence[datetime], dt_hours: float,
) -> dict[str, RunWhy]:
    """Circuit -> what its first run is worth to the plan ``kept`` scores; one ``score`` per circuit that heats."""
    out: dict[str, RunWhy] = {}
    for circuit, power, other in ((SPACE, space, dhw), (HOT_WATER, dhw, space)):
        run = None if power is None else _first_run(channel_heating_steps(power, other))
        if power is None or run is None:
            continue
        rest = np.array(power, dtype=float)
        rest[run.start:run.stop] = 0.0
        without = score(rest, dhw) if circuit == SPACE else score(space, rest)
        rises = sorted(((key, without.terms[key] - cost) for key, cost in kept.terms.items()), key=lambda kv: -kv[1])
        (term, zone), most = rises[0]
        out[circuit] = RunWhy(
            run, dict(rises),
            _missed_floor(zone, kept, without, times, dt_hours) if term == FLOOR and most > 0 else None)
    return out


def mark_later_floor(reasons: list[str], why: RunWhy | None) -> list[str]:
    """Names a later minimum as the reason of a judged run's steps that no specific reason took."""
    if why is None or why.floor is None:
        return reasons
    return [
        REASON_LATER_FLOOR if reason == REASON_SCHEDULED and i in why.steps else reason
        for i, reason in enumerate(reasons)
    ]


def _direction(cost: float) -> str:
    """Which way a row's own cost points; its share of the other rows' sizes does not decide."""
    if cost == 0:
        return "neutral"
    return "run" if cost > 0 else "idle"


def _drivers(rises: Mapping[tuple[str, str], float]) -> list[WhyNowDriver]:
    """One row per term: its rise as a signed percent of all of them, largest first."""
    moved = sum(abs(rise) for rise in rises.values()) or 1.0
    rows: list[WhyNowDriver] = [
        {"code": term, "zone": zone, "direction": _direction(cost), "weight": round(100.0 * rise / moved, 1) + 0.0, "cost": cost}
        for (term, zone), rise in rises.items()
        for cost in (round(rise, 2) + 0.0,)
    ]
    return sorted(rows, key=lambda row: -abs(row["weight"]))


def step_reasons(result: OptimizationResult, i: int) -> CurrentAction:
    """Step ``i``'s reason codes, then its why-now account when the plan has one:
    every per-step explanation the current action carries."""
    out: CurrentAction = {
        "space_reason": result.space_reasons[i] if i < len(result.space_reasons) else None,
        "dhw_reason": result.dhw_reasons[i] if i < len(result.dhw_reasons) else None,
    }
    if (why_now := why_now_at(result, i)) is not None:
        out["why_now"] = why_now
    return out


def why_now_at(result: OptimizationResult, i: int) -> WhyNow | None:
    """Each circuit's reason at step ``i``, with the run's account where ``i``
    is in the run judged; None where ``i`` is past the plan or the step's
    price is unknown."""
    if i >= len(result.prices) or not np.isfinite(result.prices[i]):
        return None
    if result.price_known and (i >= len(result.price_known) or not result.price_known[i]):
        return None
    channels: list[WhyNowChannel] = []
    for circuit, reasons in ((SPACE, result.space_reasons), (HOT_WATER, result.dhw_reasons)):
        if i >= len(reasons):
            continue
        channel: WhyNowChannel = {"channel": circuit, "reason": reasons[i]}
        why = result.run_why.get(circuit)
        if why is not None and i in why.steps:
            channel["drivers"] = _drivers(why.rises)
            if why.floor is not None:
                channel["floor"] = why.floor
        channels.append(channel)
    return {"t": result.timestamps[i].isoformat(), "channels": channels} if channels else None
