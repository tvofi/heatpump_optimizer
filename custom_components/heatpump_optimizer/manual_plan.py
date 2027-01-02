"""Manual plan override: pinning *when* the heat pump actually runs.

The optimizer decides both *whether* to run each channel and *how hard*. The
apply_schedule service only ever changed the comfort/demand envelope and let
the optimizer keep re-deciding inside it, which is the opposite of what a user
who has hand-arranged their day wants: they want the chosen slots to stick.

This module is the data model behind that. It parses the slot lists a user (or
the dashboard card) supplies, decides for any horizon step whether that step is
pinned on, pinned off, or left free, and round-trips to a plain dict for
persistence. It is deliberately free of any Home Assistant import so it can be
unit-tested on its own and so the awkward parts — the omitted-vs-empty
distinction and the expiry boundary — are exercised without a running hass.

Three things carry subtle intent and are worth stating once here:

* A channel given as ``None`` means "leave this fully automatic"; a channel
  given as an explicit empty list means "off for the whole override period".
  Those are different instructions and are kept different all the way through.
* The override controls timing only. Whether a pinned-on step runs *hard* is
  still the optimizer's call, and whether a pinned-off step is *released* for
  safety is decided later against the solved trajectory — not here.
* Everything past ``expires_at`` is automatic again, so a plan applied in the
  evening cannot quietly keep forcing the pump the next afternoon.
"""
from __future__ import annotations

from bisect import bisect_left
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from .drift import comparable_ts, stored_instant, utc_elapsed_seconds, utc_instant, utc_shift
from .const import MANUAL_PLAN_WINDOW_HOURS, MODE_BOOST, MODE_COMFORT, MODE_OFF
from .payload import REASON_MANUAL, ManualPlan, ReleasedStep
from .thermal_model import channel_heating_steps

if TYPE_CHECKING:
    from .optimizer import OptimizationResult

# Pin encoding shared with the optimizer's bounds construction. The optimizer
# reads a per-step float array as: NaN -> free to be chosen, 0 -> forced off,
# 1 -> forced on. Floats (rather than an enum) so a whole channel is a single
# numpy-friendly array the solver bounds can be built from directly.
PIN_FREE = float("nan")
PIN_OFF = 0.0
PIN_ON = 1.0

#: The two channels a manual plan can pin, in the order the response reports.
CHANNEL_SPACE = "space"
CHANNEL_DHW = "dhw"

Slot = tuple[datetime, datetime]


def pinned_on(pins: Any) -> Any:
    """Whether a pin forces its step on; a row of pins answers per step. A free pin (NaN) is neither on nor off."""
    return pins >= 0.5


def pinned_off(pins: Any) -> Any:
    """Whether a pin forces its step off; a row of pins answers per step."""
    return pins < 0.5


def release_for(pins: np.ndarray, short: np.ndarray, over: Callable[[np.ndarray], np.ndarray], run_on: int = 0) -> np.ndarray:
    """The forced-off steps to free for a breach: the run-up it needs, latest steps first, not the whole block.

    ``short`` marks the steps a solved plan leaves under their line. Those that are forced off go. Before each stretch
    of them go the fewest forced-off steps with which the pump at full power keeps the line to the stretch's end; where
    no run-up does, every one before it. ``over`` walks that: the freed steps in, K over the line at each step's end
    out. A longer run-up never leaves the line harder to keep, so it is bisected.

    At least one step is freed while there is one in or before a stretch, so no round of releases stands still. A
    stretch with none is not the pins' doing and frees nothing. Where the first of them is at most ``run_on`` steps
    ahead, the off steps before it go too: a pump that runs now runs on into its run-up.
    """
    off: np.ndarray = pinned_off(pins)
    freed = np.zeros(len(pins), dtype=bool)
    edges, steps = np.flatnonzero(np.diff(short, prepend=False, append=False)), np.arange(len(pins))
    for first, end in zip(edges[::2], edges[1::2]):
        inside, before = off & (steps >= first) & (steps < end), np.flatnonzero(off[:first])[::-1]

        def run_up(count: int) -> np.ndarray:
            ran: np.ndarray = inside | np.isin(steps, before[:count])
            return ran

        least = 0 if inside.any() else 1
        if least <= before.size:
            freed |= run_up(bisect_left(
                range(before.size), True, lo=least, key=lambda count: bool(np.all(over(run_up(count))[first:end] >= 0.0))))
    if freed.any() and (begin := int(np.argmax(freed))) <= run_on:
        freed |= off & (steps < begin)
    return np.flatnonzero(freed)


def released_steps(ordered: np.ndarray | None, left: np.ndarray | None) -> list[int]:
    """The steps a channel's pins ``ordered`` off that are no longer so in what was ``left`` of them."""
    return [] if ordered is None or left is None else np.flatnonzero(pinned_off(ordered) & ~pinned_off(left)).tolist()


class ManualPlanError(ValueError):
    """A manual plan could not be parsed or is internally inconsistent.

    A plain ``ValueError`` subclass on purpose: this module stays Home
    Assistant-free, so the service layer is what turns this into the
    ``ServiceValidationError`` the user actually sees: the
    ``manual_plan_<reason>`` translation key, filled from ``placeholders``,
    which hold only the caller's own values. The message is the English log
    line.
    """

    def __init__(self, message: str, *, reason: str, **placeholders: str) -> None:
        super().__init__(message)
        self.reason = reason
        self.placeholders = placeholders


def _instant(when: datetime) -> float:
    """``when`` as epoch seconds; a naive stamp keeps its wall order (read as UTC)."""
    return utc_instant(when).timestamp()


def _coerce_awareness(value: datetime, reference: datetime) -> datetime:
    """Return ``value`` made comparable with ``reference``.

    Home Assistant hands out timezone-aware local times, but slots may arrive
    as either aware ISO strings or, in tests, naive datetimes. A naive stamp is
    read in the reference's zone (user wall clock); an aware stamp against a
    naive reference drops its offset in UTC.
    """
    res = comparable_ts(value, reference, local_fn=utc_instant, naive_zone=reference.tzinfo)
    if res is None:
        raise ManualPlanError(
            f"datetime {value!r} is out of range",
            reason="invalid_datetime", value=str(value),
        )
    return res


def _parse_dt(value: Any, reference: datetime) -> datetime:
    """Parse one ISO 8601 datetime, raising ManualPlanError on anything else."""
    if not isinstance(value, (datetime, str)):
        raise ManualPlanError(
            f"expected an ISO 8601 datetime, got {value!r}",
            reason="invalid_datetime", value=str(value),
        )
    parsed = comparable_ts(value, reference, local_fn=utc_instant, naive_zone=reference.tzinfo)
    if parsed is None:
        raise ManualPlanError(
            f"could not parse datetime {value!r}",
            reason="invalid_datetime", value=str(value),
        )
    return parsed


def parse_channel(raw: Any, reference: datetime) -> list[Slot] | None:
    """Parse and validate one channel's slots.

    ``None`` is returned unchanged to preserve "leave automatic"; an empty list
    stays an empty list to preserve "off for the whole period". Everything else
    must be a list of ``{"start": ..., "end": ...}`` objects with parseable
    datetimes, each ``end`` strictly after its ``start``, and no two slots
    overlapping. The returned slots are sorted by start time so downstream code
    never has to re-sort.
    """
    if raw is None:
        return None
    if not isinstance(raw, (list, tuple)):
        raise ManualPlanError(
            "slots must be a list of {start, end} objects or omitted entirely",
            reason="slots_not_a_list",
        )

    slots: list[Slot] = []
    for item in raw:
        if not isinstance(item, dict) or "start" not in item or "end" not in item:
            raise ManualPlanError(
                f"each slot must be an object with 'start' and 'end', got {item!r}",
                reason="invalid_slot", slot=repr(item),
            )
        start = _parse_dt(item["start"], reference)
        end = _parse_dt(item["end"], reference)
        if end <= start:
            raise ManualPlanError(
                f"slot end {item['end']!r} is not after its start {item['start']!r}",
                reason="end_not_after_start", start=str(item["start"]), end=str(item["end"]),
            )
        slots.append((start, end))

    slots.sort(key=lambda s: s[0])
    for (prev_start, prev_end), (next_start, _next_end) in zip(slots, slots[1:]):
        if next_start < prev_end:
            raise ManualPlanError(
                "slots overlap: "
                f"{prev_start.isoformat()}–{prev_end.isoformat()} and "
                f"{next_start.isoformat()} onwards",
                reason="slots_overlap", start=prev_start.isoformat(),
                end=prev_end.isoformat(), next_start=next_start.isoformat(),
            )
    return slots


def _slots_to_payload(slots: list[Slot] | None) -> list[dict[str, str]] | None:
    if slots is None:
        return None
    return [{"start": s.isoformat(), "end": e.isoformat()} for s, e in slots]


class FixedPins(NamedTuple):
    """Step 0's pins in a mode that skips the solve, as the live floors leave them."""

    space: float | None
    dhw: float | None
    dhw_due: bool  # the tank is under its minimum, whatever its pin says


@dataclass
class ManualOverride:
    """A hand-arranged plan in force until ``expires_at``.

    ``space_slots`` / ``dhw_slots`` follow the omitted-vs-empty rule: ``None``
    leaves the channel automatic, ``[]`` forces it off for the whole period.
    ``released_*`` record which forced-off steps safety had to override, purely
    so the UI can show it; they are never persisted because every solve, and
    every comfort or boost action (:meth:`judge_now`), re-derives them.
    """

    space_slots: list[Slot] | None
    dhw_slots: list[Slot] | None
    expires_at: datetime
    created_at: datetime | None = None
    #: Per-channel step indices whose "off" pin was released for safety, with
    #: the reason. Transient: set after each solve and by ``judge_now``.
    released_space: list[ReleasedStep] = field(default_factory=list)
    released_dhw: list[ReleasedStep] = field(default_factory=list)
    #: Steps pinned on that the plan could not run: a mode, a quiet window, a
    #: power cap, the other channel or a full tank left them no power.
    #: Transient like ``released_*``.
    not_run_space: list[int] = field(default_factory=list)
    not_run_dhw: list[int] = field(default_factory=list)
    #: The expiry that was asked for, where the window shortened it.
    requested_expires_at: datetime | None = None

    def slots_for(self, channel: str) -> list[Slot] | None:
        return self.space_slots if channel == CHANNEL_SPACE else self.dhw_slots

    def expiry_reply(self) -> dict[str, str]:
        """The expiry in force, and the one asked for where the window shortened it."""
        reply = {"expires_at": self.expires_at.isoformat()}
        if self.requested_expires_at is not None:
            reply["requested_expires_at"] = self.requested_expires_at.isoformat()
        return reply

    def is_expired(self, now: datetime) -> bool:
        """Whether the override no longer applies as of ``now``."""
        return _instant(_coerce_awareness(now, self.expires_at)) >= _instant(self.expires_at)

    def channel_pins(
        self,
        channel: str,
        step_starts: list[datetime],
        step_length: timedelta | None = None,
    ) -> list[float] | None:
        """Per-step pin values for one channel, or ``None`` when automatic.

        A step is pinned on when any of the channel's slots OVERLAPS the
        step's interval, pinned off when none does, and left free once its
        start is at or beyond the expiry. Overlap, not start-containment:
        the solve anchor is snapped to the quarter grid, so a service call's
        "from now" slot starts mid-step. Judging only the step's start
        instant turned that command into a force-OFF of the very step it
        landed in, the opposite of what was asked, for up to a full step.
        Card-built slots are grid-aligned, where overlap and containment
        agree exactly.
        """
        slots = self.slots_for(channel)
        if slots is None:
            return None
        if step_length is None:
            step_length = (
                timedelta(seconds=utc_elapsed_seconds(step_starts[1], step_starts[0]))
                if len(step_starts) > 1
                else timedelta(minutes=15)
            )
        # Compared as instants: two stamps sharing a zone compare as wall
        # clock, which orders a step's end label (02:00 CET after the autumn
        # fold) before a start inside the step (02:50 CEST).
        expires = _instant(self.expires_at)
        spans = [(_instant(start), _instant(end)) for start, end in slots]
        pins: list[float] = []
        for ts in step_starts:
            ref = _coerce_awareness(ts, self.expires_at)
            if _instant(ref) >= expires:
                pins.append(PIN_FREE)
                continue
            step_end = _instant(utc_shift(ref, step_length))
            ref_at = _instant(ref)
            in_slot = any(start < step_end and end > ref_at for start, end in spans)
            pins.append(PIN_ON if in_slot else PIN_OFF)
        return pins

    def pinned_step_count(self, channel: str, step_starts: list[datetime]) -> int:
        """How many horizon steps this channel forces on."""
        pins = self.channel_pins(channel, step_starts)
        if pins is None:
            return 0
        return sum(1 for p in pins if p == PIN_ON)

    def record_solve(self, result: OptimizationResult) -> None:
        """What ``result``, solved with this override's pins, made of them."""
        self.released_space, self.released_dhw = (
            [ReleasedStep(step=i, reason="safety") for i in steps]
            for steps in (result.manual_released_space, result.manual_released_dhw)
        )
        space, dhw = result.power_schedule, result.dhw_power_schedule or [0.0] * len(result.timestamps)
        self.not_run_space, self.not_run_dhw = (
            [i for i, (pin, heats) in enumerate(zip(self.channel_pins(channel, result.timestamps) or (), channel_heating_steps(power, other)))
             if pin == PIN_ON and not heats]
            for channel, power, other in ((CHANNEL_SPACE, space, dhw), (CHANNEL_DHW, dhw, space))
        )

    def judge_now(
        self,
        solve_now: datetime,
        dt_hours: float,
        rails: Sequence[tuple[float, float]],
        dhw_below_min: bool | None,
    ) -> FixedPins:
        """Step 0's pins in comfort or boost, recording what safety released.

        A house with no zone reading is taken as cold. ``dhw_below_min`` is
        ``None`` for a house with no hot water.
        """
        step = timedelta(hours=dt_hours)
        space, dhw = (
            None if pins is None else pins[0]
            for pins in (self.channel_pins(c, [solve_now], step) for c in (CHANNEL_SPACE, CHANNEL_DHW))
        )
        cold_room = space == PIN_OFF and (not rails or any(t < floor for t, floor in rails))
        cold_tank = dhw == PIN_OFF and bool(dhw_below_min)
        self.released_space, self.released_dhw = (
            [ReleasedStep(step=0, reason="safety")] if cold else [] for cold in (cold_room, cold_tank)
        )
        self.not_run_space, self.not_run_dhw = [], []
        return FixedPins(
            space=None if cold_room else space,
            dhw=None if cold_tank or dhw_below_min is None else dhw,
            dhw_due=bool(dhw_below_min),
        )

    def state_at(self, solve_now: datetime, mode: str) -> ManualPlan | None:
        """The state the plan sensors expose, or ``None`` once expired or with the optimizer off."""
        if mode == MODE_OFF or self.is_expired(solve_now):
            return None
        return {
            "active": True,
            "expires_at": self.expires_at.isoformat(),
            "space_slots": self.normalized_slots(CHANNEL_SPACE),
            "dhw_slots": self.normalized_slots(CHANNEL_DHW),
            "released_space": list(self.released_space),
            "released_dhw": list(self.released_dhw),
            "not_run_space": list(self.not_run_space),
            "not_run_dhw": list(self.not_run_dhw),
        }

    def normalized_slots(self, channel: str) -> list[dict[str, str]] | None:
        return _slots_to_payload(self.slots_for(channel))

    def to_dict(self) -> dict[str, Any]:
        """Serialise for persistence. Released steps are intentionally left out."""
        return {
            "space_slots": _slots_to_payload(self.space_slots),
            "dhw_slots": _slots_to_payload(self.dhw_slots),
            "expires_at": self.expires_at.isoformat(),
            "created_at": (
                self.created_at.isoformat() if self.created_at is not None else None
            ),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ManualOverride":
        """Rebuild from :meth:`to_dict`, raising ManualPlanError on bad data.

        The expiry parses without a reference clock; the slots are then parsed
        against that expiry so their awareness matches, which is all that a
        later ``is_expired`` / ``channel_pins`` comparison needs.
        """
        raw_expiry = data.get("expires_at")
        if not isinstance(raw_expiry, str):
            raise ManualPlanError(
                "stored override has no expiry", reason="invalid_datetime", value=str(raw_expiry)
            )
        expires_at = stored_instant(raw_expiry, naive_zone=None)
        if expires_at is None:
            raise ManualPlanError(
                f"bad stored expiry {raw_expiry!r}", reason="invalid_datetime", value=raw_expiry
            )

        space_slots = parse_channel(data.get("space_slots"), expires_at)
        dhw_slots = parse_channel(data.get("dhw_slots"), expires_at)
        raw_created = data.get("created_at")
        created_at = stored_instant(raw_created, naive_zone=None) if isinstance(raw_created, str) else None
        return cls(
            space_slots=space_slots,
            dhw_slots=dhw_slots,
            expires_at=expires_at,
            created_at=created_at,
        )


def build_override(
    *,
    dhw_slots: Any,
    space_slots: Any,
    expires_at: datetime,
    now: datetime,
) -> ManualOverride:
    """Validate raw service input into a :class:`ManualOverride`.

    Raises :class:`ManualPlanError` for any bad slot, an expiry in the past, or
    an expiry that will not outlast the moment it is applied — so a rejected
    call never reaches the point of replacing whatever override is in force.
    """
    # Coerce once, towards `now`, and keep the coerced value. Coercing each
    # operand towards the other gives them *opposite* awareness when only one
    # side is naive, and comparing those raises TypeError -- which is not a
    # ManualPlanError, so it escapes the service handler as an opaque crash.
    # A tz-less `expires_at` is exactly what the service UI's free-text field
    # produces, so this is the ordinary case, not a corner one.
    expires_ref = comparable_ts(expires_at, now, local_fn=utc_instant, naive_zone=now.tzinfo)
    if expires_ref is None:
        raise ManualPlanError(
            f"expires_at {expires_at.isoformat()} is out of range",
            reason="invalid_expires_at", expires_at=expires_at.isoformat(),
        )
    if _instant(expires_ref) <= _instant(now):
        raise ManualPlanError(
            f"expires_at {expires_at.isoformat()} is not in the future",
            reason="expiry_not_future", expires_at=expires_at.isoformat(),
        )
    # D1-s2-54 (round 9): the expiry is clamped to the manual-plan window
    # here, at the one constructor every apply goes through, so no override
    # can be built beyond it and the store's lead bound matches it. The
    # card's editor always offered "up to 20 hours"; the service accepted
    # any datetime, and a far one owned every step of every plan unenforced.
    # The override keeps the asked-for expiry, so the caller can be told.
    cap = utc_shift(now, timedelta(hours=MANUAL_PLAN_WINDOW_HOURS))
    requested = expires_ref if _instant(expires_ref) > _instant(cap) else None
    if requested is not None:
        expires_ref = cap
    space = parse_channel(space_slots, now)
    dhw = parse_channel(dhw_slots, now)
    # A slot may start at the expiry -- the card's "beyond the window"
    # arrangement is accepted and pins nothing. But a slot starting
    # beyond the window itself is refused: the store's lead bound rewrites
    # a stored instant beyond now plus the window. A wholly-beyond slot
    # would come back with its start clamped onto its end, discarding the
    # whole stored plan at the next restart for the sake of dead weight.
    for _channel, _slots in (("space", space), ("dhw", dhw)):
        if _slots and _instant(_slots[-1][0]) > _instant(cap):
            raise ManualPlanError(
                f"{_channel} slot at {_slots[-1][0].isoformat()} starts "
                f"beyond the manual-plan window "
                f"({MANUAL_PLAN_WINDOW_HOURS} hours from now)",
                reason="slot_beyond_window", start=_slots[-1][0].isoformat(),
                hours=str(MANUAL_PLAN_WINDOW_HOURS),
            )
    return ManualOverride(
        space_slots=space,
        dhw_slots=dhw,
        # The coerced expiry, so it can be compared with the slots -- which were
        # parsed against `now` -- without raising on every coordinator refresh.
        expires_at=expires_ref,
        created_at=now,
        requested_expires_at=requested,
    )


def apply_fixed_pin(
    row: dict[str, Any], pins: FixedPins, displace_min: float, dhw_kw: float
) -> dict[str, Any]:
    """A comfort or boost row under step 0's pins.

    Space held off leaves the pump running only for a tank under its minimum
    or a hot-water slot pinned on: the hot-water step the solve would publish,
    charging at ``dhw_kw``.
    """
    out = dict(row)
    if pins.space == PIN_OFF:
        hot_water = pins.dhw_due or pins.dhw == PIN_ON
        out.update(
            power_normalized=0.0, heat_pump_on=hot_water,
            displace_value=displace_min, space_reason=REASON_MANUAL,
        )
        if hot_water:
            out.update(mode="hot_water", dhw_power=dhw_kw, dhw_heating_active=True)
        else:
            out.update(mode="off", dhw_reason=REASON_MANUAL)
    elif pins.space == PIN_ON:
        out["space_reason"] = REASON_MANUAL
    if pins.dhw == PIN_OFF:
        out["dhw_reason"] = REASON_MANUAL
    return out


def space_held(mode: str, action: Mapping[str, Any] | None) -> bool:
    """Whether a comfort or boost action holds space heating off for a manual pin."""
    a = action or {}
    return mode in (MODE_COMFORT, MODE_BOOST) and a.get("space_reason") == REASON_MANUAL and not a.get("power_normalized")


def fixed_duty(mode: str, action: Mapping[str, Any] | None) -> str | None:
    """The duty a comfort or boost action serves; ``None`` is the baseline (#4452).

    Boost plans no hot water, so unpinned it is ``both``: the heating flow, not
    the baseline's hold.
    """
    a = action or {}
    if space_held(mode, a):
        return "dhw" if a.get("heat_pump_on") else "idle"
    if a.get("dhw_reason") == REASON_MANUAL:
        return "space"
    return "both" if mode == MODE_BOOST else None
