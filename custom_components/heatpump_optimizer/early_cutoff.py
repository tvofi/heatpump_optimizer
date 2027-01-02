"""Early cut-off inside a plan interval: the room is warm enough, stop now.

The switch is written once per cycle and the plan re-solves once per
interval, so between two cycles nothing reacts to the room. A pump that
delivers more heat than the plan assumed keeps doing so for the rest of the
interval. This module listens to the room thermometer, as the peak guard
listens to the meter. When the room passes the active comfort target plus
:data:`MARGIN_K` on a step the plan gave to space heating, it switches the
pump off once. The next cycle writes the plan's own action again, so the
pump resumes then (decision recorded on #201, comment 6067353918). The step
tick between cycles (``pump_arbiter.supply_tick``) writes only a step whose
command differs from the last, so a cut holds across a step the plan keeps
on, and a step the plan turns on passes :func:`allow_on` like the cycle's.

**The threshold** is the higher of the active comfort target and the room
temperature the plan predicts for the end of the current step, plus the margin. A plan that pre-heats
into a cheap hour means to run the room above the target. Cutting that off
at the target would undo the price decision the plan just made, so the
cut-off only acts on overshoot past what the plan itself expected.

**A guard, measured inert.** In every closed-loop case measured
(``dev/audit/harnesses/early_cutoff_closed_loop.py``) the 30-minute
re-solve already had the pump off before the room passed this threshold, so
the cut-off never fired. The decision's literal rule (target + margin alone)
did act, and cut a correct plan's pre-heat on the null control, so it does
not ship. The measured overshoot goes into the floor store, which the slab
observer corrects; this module stays as the guard for a room that does run
past its plan within one interval.

**The margin is a constant, not an option.** An options-flow field moves the
``tests/golden/config_flow.json`` fixture, which only a claim can move, and
adds a string to both translation files. The decision fixed 0.5 K, and
nothing yet measures what another value would buy.

**Short cycles.** The integration has no minimum on-time or off-time of its
own. The pump's own controller enforces its compressor's limits, but a
power switch that cuts the supply bypasses them. So this module adds both:
it does not cut a pump that has been on for less than :data:`MIN_ON`, or
when the next scheduled cycle is less than :data:`MIN_OFF` away; and an
early refresh inside :data:`MIN_OFF` of a cut keeps the pump off
(:func:`allow_on`). It cuts at most once per cycle.

**What it leaves alone.** It acts only on a step whose duty is space heating
alone. Hot water, a both step, idle, a boost on either channel, a
disinfection hold, a running defrost and a tank below its minimum are all
exempt, because the power switch stops the tank as well as the house. A
non-plan mode (comfort, boost, off), a stale plan and a pump mode reading
cooling (the user's season, which no writer touches) are exempt too, as are
an install with no switch, a two-zone house whose lower floor is below
its target, and a house of zone groups where one an emitter heats, other than
the first, is below its own target. The first group is the one the threshold
is read for, and the thermometer (:func:`_thermometer`). It writes only the power switch, through ``power_switch.switch_supply``,
the switch's one writer. The ECL110 displacement, the arbiter's slots and
the peak guard keep their own writers. The arbiter
writes nothing while the switch reads off, so it cannot switch the pump
back on inside the cycle.

**The learners.** A cut interval did not run the power the plan commanded,
so every learner that replays commanded power would read it wrong.
:meth:`CutoffState.departed` is when the last cut ended, and a sample reaching
back over it is frozen (:data:`FREEZE_CUT`, ``drift.departed``).

**What it takes.** Plain values: the record from :func:`state_for`, the
coordinator's ``arbiter_inputs`` builder (the published read-only view the
arbiter reads), the boost record and the optimizer config. No function here
receives the coordinator itself, except :func:`state_for`, which keys on it.
"""
from __future__ import annotations

import logging
import math
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import dt as dt_util

from . import fault_hold, pump_schedule
from .boost import CHANNEL_DHW, CHANNEL_SPACE, BoostState
from .const import CONF_HEAT_PUMP_DEFROST_ENTITY, ROOM_AIR_RANGE_C, SOLVING_MODES
from .entry_config import EntryConfig
from .inputs import entry_reader, parse_bool, room_temperature_c
from .plan_step import plan_step_index
from .power_switch import switch_supply
from .pump_arbiter import ArbiterInputs, cooling_mode, step_duty, supply_switch
from .runs import MIN_PAUSE, MIN_RUN, switch_age
from .supply_hold import tank_reason
from .write_record import Sent
from .zone_solver import zone_configs

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)

#: Kelvin above the threshold's base before the pump is cut (decision 0.5 K).
MARGIN_K = 0.5
#: The shortest run a cut may end, and the shortest stop a cut may cause
#: before the next cycle can restart it: the supply gate's own minimums.
MIN_ON, MIN_OFF = MIN_RUN, MIN_PAUSE


#: The ``_learning_frozen`` reason for an interval the cut-off ended early.
FREEZE_CUT = "early_cutoff"


@dataclass
class CutoffState:
    """Per-coordinator record: the listener, this cycle, the last cut."""

    unsub: Callable[[], None] | None = None
    #: The room thermometer ``unsub`` listens to.
    room: str | None = None
    cycle_end: datetime | None = None
    cut_this_cycle: bool = False
    #: The off write of this cycle's cut did not arrive, so a switch that still reads on is cut again.
    unheard: bool = False
    #: When the last cut ended (UTC), or last kept the pump off: the next cycle's
    #: write resumes it, and :func:`allow_on` may refuse that write.
    cut_end: datetime | None = None
    #: When the last cut was written (UTC); an early refresh inside
    #: :data:`MIN_OFF` of it keeps the pump off (:func:`allow_on`).
    cut_at: datetime | None = None
    wiring: CutoffInputs | None = None
    count: int = 0
    last: dict[str, Any] | None = None
    #: Why the last reading above the threshold did not cut.
    last_held: str | None = None

    def departed(self) -> datetime | None:
        """The last instant a cut kept the pump off: now while one does."""
        return dt_util.utcnow() if self.cut_this_cycle else self.cut_end


@dataclass(frozen=True)
class CutoffInputs:
    """What one room reading is judged against; built by :func:`arm`."""

    inputs: Callable[[], ArbiterInputs]
    boosts: BoostState
    #: The config entry, which keys the fault latch (:mod:`fault_hold`).
    entry: Any
    #: The entry's :meth:`~.entry_tasks.EntryTasks.spawn`.
    spawn: Callable[..., Any]
    #: Whether a frost hold keeps the pump on instead (``frost_hold.take_off``).
    frost_off: Callable[[], bool] = lambda: False


#: Weak-keyed, so a value must not reach its key: ``wiring.inputs`` is the
#: coordinator's bound ``arbiter_inputs``, and until :func:`detach` drops it
#: at unload the entry pins its coordinator for good.
_STATES: WeakKeyDictionary[Any, CutoffState] = WeakKeyDictionary()


def state_for(coord: Any) -> CutoffState:
    """In-memory record for this coordinator, created on first use."""
    return _STATES.setdefault(coord, CutoffState())


async def arm(
    held: CutoffState,
    inputs: Callable[[], ArbiterInputs],
    boosts: BoostState,
    on_unload: Callable[[Callable[[], None]], Any],
    now: datetime | None = None,
    *,
    entry: HeatPumpOptimizerConfigEntry,
    spawn: Callable[..., Any],
    interval_min: float | None = None,
    frost_off: Callable[[], bool] = lambda: False,
) -> None:
    """Start a plan cycle: the cycle's own write resumes the pump.

    Called by every cycle before it actuates. The record of this cycle's cut
    is cleared, and the listener is registered on first use, or dropped when
    the entry is released or no switch or room thermometer is configured.
    """
    now = now or dt_util.now()
    if held.wiring is None:
        # Once per record, listener or not: the wiring below reaches the
        # coordinator and has to be dropped with the entry.
        on_unload(lambda: detach(held))
    held.wiring = CutoffInputs(inputs, boosts, entry, spawn, frost_off)
    inp = inputs()
    cfg = EntryConfig.from_mapping(inp.config)
    # In UTC: local wall-clock arithmetic is an hour off across a DST change.
    held.cycle_end = dt_util.as_utc(now) + timedelta(minutes=cfg.optimization_interval if interval_min is None else interval_min)
    if held.cut_this_cycle:
        held.cut_end, held.cut_this_cycle, held.unheard = dt_util.as_utc(now), False, False
    room = _thermometer(inp, cfg)
    if room != held.room:
        release(held)
    if inp.entry_released or not room or not cfg.heat_pump_switch_entity:
        release(held)
        return
    if held.unsub is None:

        @callback
        def _changed(event: Any) -> None:
            if held.wiring is not None:
                on_room_event(held, held.wiring, event)

        held.unsub, held.room = async_track_state_change_event(inp.hass, [room], _changed), room
        _LOGGER.debug("Early cut-off listening on %s", room)


def _thermometer(inp: ArbiterInputs, cfg: EntryConfig) -> str | None:
    """The first zone group's own room thermometer; the indoor one where it has none, or without groups."""
    groups = getattr(inp.params, "zone_groups", ())
    return (groups[0].sensor_entity if groups else None) or cfg.indoor_temp_entity


def allow_on(held: CutoffState, on: bool, now: datetime | None = None) -> bool:
    """``on``, unless a cut within :data:`MIN_OFF` must keep the pump off.

    The scheduled cycle never lands inside that window, because a cut is
    refused with less than :data:`MIN_OFF` to the cycle end. An early
    refresh (a mode change, a manual plan, a button) can, and would
    otherwise write the plan's ``on`` a minute after the cut. A step the
    cut-off would not touch -- a boost, hot water, a non-plan mode -- is
    let through.
    """
    if not on or held.cut_at is None or held.wiring is None:
        return on
    now = dt_util.as_utc(now or dt_util.now())
    held.cut_at = min(held.cut_at, now)  # the clock was set back: the off time starts again, never outlasting MIN_OFF
    if now - held.cut_at >= MIN_OFF or _exempt(held.wiring.inputs(), held.wiring.boosts, now) is not None:
        return True
    held.cut_end = now
    return False


def detach(held: CutoffState) -> None:
    """Unload: drop the listener and the wiring that reaches the coordinator."""
    release(held)
    held.wiring = None


def release(held: CutoffState) -> None:
    """Drop the room listener; idempotent."""
    unsub, held.unsub = held.unsub, None
    if unsub is not None:
        unsub()


def _exempt(inp: ArbiterInputs, boosts: BoostState, now: datetime) -> str | None:
    """Why this step is not one the cut-off may touch, or ``None``."""
    if cooling_mode(inp):  # the switch is the user's in cooling (``supply_write``)
        return "cooling"
    if inp.mode not in SOLVING_MODES:
        return "mode"
    if inp.plan_stale or not inp.action or not inp.action.get("heat_pump_on"):
        return "plan_off"
    if inp.plan is None or step_duty(inp.plan, now) != "space":
        return "duty"
    if boosts.active(CHANNEL_SPACE, now) or boosts.active(CHANNEL_DHW, now):
        return "boost"
    if inp.disinfecting:
        return "disinfecting"
    return _plant_exempt(inp)


def _plant_exempt(inp: ArbiterInputs) -> str | None:
    """The plant states that outrank a warm room: defrost, a cold tank."""
    # Under the reader's age and flag rules: a stale or future-stamped flag, or a
    # status word on a plain sensor, is no defrost (D1-s2-78).
    reader = entry_reader(inp.hass, EntryConfig.from_mapping(inp.config), now=dt_util.utcnow)
    defrost = reader.read_bool(CONF_HEAT_PUMP_DEFROST_ENTITY)
    if defrost.ok and defrost.flag:
        return "defrost"
    return tank_reason(inp)


def _targets(inp: ArbiterInputs, now: datetime) -> list[float]:
    """Each zone group's comfort target now, degC, the first group's first; without groups the house's one."""
    local = dt_util.as_local(now)
    return [float(own.get_comfort_temp(local.hour + local.minute / 60.0, when=local))
            for own in zone_configs(inp.opt_config) or (inp.opt_config,)]


def threshold(inp: ArbiterInputs, now: datetime) -> float:
    """The room temperature above which the pump is cut, in degC.

    The comfort target is the configuration ``inp`` carries, read at this
    reading: never one held since the arm, which a target or comfort-weight
    change has since replaced (ADR-003).
    """
    return max(_targets(inp, now)[0], *_planned_room(inp.plan, now, bool(inp.opt_config.zones))) + MARGIN_K


def _planned_room(plan: Any, now: datetime, groups: bool = False) -> list[float]:
    """The room temperature, with ``groups`` the first group's, the plan predicts at the end of the step covering ``now``.

    The end, never the start: the trajectory's first point is the room the
    solve measured, so a room already warm at the solve would raise its own
    threshold and the cut-off could never act on it.
    """
    i = plan_step_index(plan, now)
    trajectory = plan.sensor_trajectory(False) if groups and plan is not None else list(getattr(plan, "room_temp_trajectory", None) or [])
    return [float(trajectory[i + 1])] if i is not None and i < len(trajectory) - 1 else []


def _cycle_guard(inp: ArbiterInputs, held: CutoffState, now: datetime) -> str | None:
    """The short-cycle guards: once per cycle unless unheard, a minimum run, a minimum stop."""
    if held.cut_this_cycle and not held.unheard:
        return "already_cut"
    switch = supply_switch(inp)
    # A cut stops heat: a switch that is on, or a climate in its heat mode. Its
    # other modes may be cooling, which is the user's (``_exempt``).
    if parse_bool(getattr(switch, "state", None)) is not True:
        return "switch_not_on"
    # A missing stamp, or one ahead of the clock, is an unknown run (#775).
    run = switch_age(switch, now)
    if run is None or run < MIN_ON:
        return "min_on"
    if held.cut_this_cycle and held.cut_at is not None and run < dt_util.as_utc(now) - held.cut_at:
        return "already_cut"  # it changed since the cut, so the off arrived late and what it reads now is somebody's
    if held.cycle_end is None or held.cycle_end - dt_util.as_utc(now) < MIN_OFF:
        return "min_off"
    return None


def _other_zone_cold(inp: ArbiterInputs, limit: float, now: datetime) -> bool:
    """The cut must not starve another heated zone below its own target: a lower floor, or a zone group."""
    if inp.opt_config.zones:  # the first group's place stays, so that one without an emitter hides no other
        targets = [-math.inf, *_targets(inp, now)[1:]]
        return any(air < target for air, target in pump_schedule.floor_rails(inp.params, inp.state, targets))
    if not getattr(inp.params, "two_zone_enabled", False):
        return False
    return float(inp.state.lower_floor_temperature) < limit - MARGIN_K


def _reading(event: Any, hass: Any = None, entity_id: str = "") -> float | None:
    """The event's room temperature in degC, a thermostat's or a sensor's, or ``None`` if implausible."""
    room = room_temperature_c(hass, entity_id, getattr(event, "data", {}).get("new_state"))
    low, high = ROOM_AIR_RANGE_C
    return room if room is not None and low <= room <= high else None


def on_room_event(held: CutoffState, wiring: CutoffInputs, event: Any) -> None:
    """One room reading: cut the pump once when it is past the threshold."""
    inp = wiring.inputs()
    if (room := _reading(event, inp.hass, held.room or "")) is None:
        return
    now = dt_util.now()
    if inp.entry_released:
        release(held)
        return
    if _exempt(inp, wiring.boosts, now) is not None:
        return
    if fault_hold.consult(wiring.entry, inp, now):  # a faulted pump is not switched off
        held.last_held = "fault"
        return
    limit = threshold(inp, now)
    if room <= limit:
        return
    reason = _cycle_guard(inp, held, now)
    if reason is None and _other_zone_cold(inp, limit, now):
        reason = "zone_cold"
    if reason is None and wiring.frost_off():
        reason = "frost_hold"  # held on below the frost threshold, not cut
    if reason is not None:
        held.last_held = reason
        return
    held.cut_this_cycle = True
    held.cut_at = dt_util.as_utc(now)
    held.count += not held.unheard
    held.unheard = False
    switch = str(EntryConfig.from_mapping(inp.config).heat_pump_switch_entity)
    held.last = {"at": now.isoformat(), "room_c": room, "threshold_c": limit, "switch": switch}
    _LOGGER.info(
        "Early cut-off: room %.2f degC is above %.2f degC (plan or target + %.1f K); "
        "switching %s off until the next plan cycle",
        room, limit, MARGIN_K, switch,
    )
    wiring.spawn(_cut(held, inp, switch), stop=True)


async def _cut(held: CutoffState, inp: ArbiterInputs, switch: str) -> None:
    """Switch the pump off. The cut stays booked where the call raised, as the off may have arrived."""
    held.unheard = await switch_supply(inp.hass, inp.entry, inp.config, switch, False, "early_cutoff") is Sent.OWED


def diagnostics_view(held: CutoffState) -> dict[str, Any]:
    """The diagnostics view: the constants, this cycle, the last cut."""
    return {
        "listening": held.unsub is not None,
        "margin_k": MARGIN_K,
        "min_on_minutes": MIN_ON.total_seconds() / 60.0,
        "min_off_minutes": MIN_OFF.total_seconds() / 60.0,
        "cut_this_cycle": held.cut_this_cycle,
        "cut_end": None if held.cut_end is None else held.cut_end.isoformat(),
        "count": held.count,
        "last": dict(held.last) if held.last else None,
        "last_held": held.last_held,
    }
