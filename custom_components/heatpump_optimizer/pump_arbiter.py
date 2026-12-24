"""The pump-duty arbiter: which duty the pump serves, step by step.

The plan decides per 15-minute step whether the pump heats the house, the
tank, both or neither. Without this module that decision never reaches the
pump: it runs its own two thermostats and serves whichever demand it sees. So
a planned hot-water-only step in a warm house turns into space heating.

**What it writes.** One logic over three optional entity slots the options
flow already has: the pump's operating-mode select
(``heat_pump_mode_entity``), its hot-water set-point (``dhw_setpoint_entity``)
and its space set-point (``space_setpoint_entity``). Per step:

=============  ==================  ================  ===============
plan step      mode                hot water set     space set
=============  ==================  ================  ===============
hot water only DHW only, if offered configured       suitable, or
                                                     the space gate
space only     Heating, if offered  configured, or   suitable
                                    the DHW gate
both           DHW only, then       configured       suitable
               Heating (split)
idle           unchanged            configured       suitable
baseline       Heating + DHW        configured       suitable
=============  ==================  ================  ===============

*Configured* is the hot-water set-point from the config flow
(``dhw_setpoint``), never a literal. *Suitable* is the plan's own number.
For an indoor set-point it is the step's planned room temperature. For a
flow set-point it follows the planned level, from the return temperature
(or :data:`FLOW_HOLD_C`) up to :data:`FLOW_HEAT_C` at full power, on a step
that heats the house; the gate on one that does not; and on the baseline
:data:`FLOW_HOLD_C` or the weather curve where that is higher
(:func:`_flow_target`). A return set-point (a controller that takes the
number as its return-water target) is written the same way, the hold and
the curve moved to return terms (:func:`_as_target`). A space-only step is heating
only (tvofi, 2026-09-24): the cheapest hours for the house need not be the
ones that keep the tank ready for its next hot-water window, so the pump's
own tank thermostat must not spend them. A disinfection cycle the
integration holds on (``DisinfectionSwitch.memo``) turns a space-only step
into Heating + DHW, so the planned anti-legionella run can make hot water,
and so does a charge the pump runs itself where no hot water is planned.
*Idle* writes no mode outside a space block: see :func:`_idle_row`. A both step is split by
:func:`_share` into the legs of ``duty_legs.plan_legs``: by default DHW
only for the step's hot-water share of its 15 minutes, then Heating, each
through its own row above; a share under ``duty_legs.SPLIT_MIN_MINUTES`` goes
to the other duty (tvofi, 2026-09-27); a learned stop reorders or merges the
legs by ``duty_legs.leg_rule``, the rule the planner prices, and so do the
minimum mode legs, which ``duty_switch.served_leg`` also holds at execution.
A block drops its duty out of :func:`_planned_duty` and again out of
whatever :func:`_share` and the hot-water lease return, so a blocked
duty is served as idle, gated off by :func:`_idle_row`, and a lease expiry
cannot hand it back. The
arbitration never writes the power switch; :func:`switch_supply` below is
that switch's one writer, shared by the cycle's plan write, the step tick
(:func:`supply_tick`) and the early cut-off (``early_cutoff.py``), so the
domain routing has one owner. The first two reach it through
:func:`write_supply`, which writes the step's mode ahead of a switch-on
(#3420), so the pump never starts in the last duty. A frost hold
(``frost_hold``) is served as space at the pump's own floor (:func:`desired`).

**Two transports, one logic.** The Tuya fork offers DHW-only and Heating,
so the mode is the gate there. The GCHV/Rotenso Modbus package's mode
register offers only Off / Cool + DHW / Heat + DHW -- no single heating
duty in either direction -- so where the select lists no such option the
gate is the other duty's set-point, lowered to the entity's own minimum
(never below :data:`FLOW_GATE_C` / :data:`DHW_GATE_C`). Which one applies
is read off the select's ``options``, not configured.

**While active, it holds what it wrote** (tvofi, 2026-09-25). Every value
it writes is recorded. A reading that differs from the record after
:data:`ECHO_GRACE_S` -- a person, an automation or the pump's own reset --
is written again at once: while "Optimizer active" is on the optimizer is
the pump's one writer, and turning it off is how a person takes the pump
back, and nothing is written from then on but the restore below. A value the pump
still does not hold after that rewrite raises a warning repair and is sent
again every :data:`RETRY_MINUTES`; the first reading that holds it clears
the repair. Readings inside the grace prove nothing either way: the fork
shows a sent value for a few seconds whether or not the device took it.
While the configured power switch reads off, nothing is compared or
written.

**The silent switch** is a fourth held slot on that same record, and only
when the capacity-limited entity is a ``switch`` and at least one silent
row is configured (#1911). Inside a silent window it is held on; outside
one, off; a boost releases it for the boost and it is held again after.
An install with no silent rows never has it written. An Off window adds
no write of its own: those steps are the idle row, and the power switch
is not one of them. Off and unload hand it back with the row (below). The
reading that write causes keeps the learners off the interval, and it is
not a further cap on the plan: the window's ceiling is the solve's.

**Its own writes are not evidence.** A mode the arbiter wrote must not reach
the next solve as "the pump cannot heat" (:func:`own`), or a DHW-only step
would block space heat for the whole horizon and nothing would ever write
Heating + DHW back. Under control that holds for any of its three modes,
not only the last one written: a pump that has not yet shown the next
write, one it is about to rewrite, or the first solve after a restart all
read the pump before the record agrees (v6.6.12).

**Rails.** Hot-water-only as a pass serves it, a both step's hot-water leg
too, is leased (:func:`_leased`): at most :data:`LEASE_MINUTES`, and
:data:`COLD_LEASE_MINUTES` below :data:`COLD_RAIL_C` outdoors, while the
house is below the plan's room temperature for the step. A house at or
above it needs no space heat, so the lease does not hand the pump's own
space thermostat a warm house (tvofi, v6.6.12). A stale or missing plan,
comfort, an experiment and the end of the lease all get the baseline row
above. A boost adds its duty to the plan step's (Boost Space Heating alone is
space only, DHW boost alone hot water only), and the global boost mode is
both (:func:`_planned_duty`).

**Off and unload hand everything back** (D16 owner ruling, tvofi,
2026-11-15: each written entity is returned to its baseline once; ADR-004;
the space set-point since tvofi, 2026-11-07, "Arbiter too"). The space
set-point arms :data:`CONSUMER` before its first write, capturing the
reading, persisted, as the person's baseline (:func:`_arm_space`); one a
person sets while the optimizer is off is captured at the next arm, one set
between writes is adopted within the entity's range (:func:`_edited`). The
power switch arms :data:`SUPPLY` before an off write and is restored to on,
on a stale plan too; the mode, the hot-water set-point and the silent switch
arm :data:`ROW` before a write and are restored by :func:`_release_row`, the
baseline row with the cycle flags cleared. The switch registers first: the
row is not written while it reads off. An unload defers the row by
:mod:`off_restore`'s unload grace (:func:`_retakes`).

It acts at step boundaries: a one-minute tick (only while the option is not
off) re-derives the step, since the solve runs every 30 minutes and a plan
step is 15. The power switch has its own one-minute tick, armed by the
cycle's first switch write whatever the option says (:func:`supply_tick`).

**Observe keeps a ledger**, in observe and in control: per 15-minute step,
the planned duty against what the pump did, read from the measured
electrical draw (running or not), the tank temperature and the hot-water
evidence :func:`duty_ledger.dhw_evidence` ranks, closed into one verdict
per step by :mod:`duty_ledger`. The last :func:`~.arbiter_record.log_steps`
steps and their counts are in the diagnostics, kept on the record across a
restart; the last closed step is the duty step sensor's state
(:data:`DUTY_STEP_SIGNAL`). Whether control is worth turning on is decided by
``delivered`` over the other verdicts: how often the pump already does what the plan wanted.

**A latched fault suspends control** (:mod:`fault_hold`): while the pump's
fault alarm holds, a pass writes nothing, an unload leaves the baseline row
owed, and the ledger scores the step ``device-fault``.
"""
from __future__ import annotations

import copy
import logging
import math
from collections import Counter
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple, cast

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

from homeassistant.core import callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.util import dt as dt_util

from . import arbiter_record, boost, dhw_start, draw_range, duty_ledger, duty_legs, duty_switch, fault_hold, flow_anchor, flow_limit, issues, manual_plan, off_restore, pump_mode, pump_signals, quiet_windows
from .const import (
    CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
    CONF_HEAT_PUMP_DEFROST_ENTITY,
    CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
    CONF_HEAT_PUMP_FAULT_ENTITY,
    CONF_POWER_ENTITY,
    CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY,
    CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY,
    DEFAULT_FLOW_HEAT_C,
    DOMAIN,
    FLOW_HEAT_C_MAX,
    MODE_AUTO,
    MODE_BOOST,
    MODE_COMFORT,
    MODE_ECONOMY,
    MODE_OFF,
    PUMP_DUTY_MODES,
    SPACE_SETPOINT_WATER_UNITS,
)
from .arbiter_record import (
    NIGHT_KEYS as _NIGHT_KEYS,
    OWN_MODES as _OWN_MODES,
    SLOTS as _SLOTS,
    STATES as _STATES,
    ArbiterState as ArbiterState,
    FeedbackRun,
    state_for as state_for,
    store_of,
)

from .entry_config import EntryConfig
from .entry_tasks import EntryTasks
from .freq_control import defrost_interval
from .modbus_prefill import night_mode_write_ids, package_prefix
from .const import finite_float
from .inputs import (
    InputReader, SetpointGrid, delivers_to, on_entity_grid, parse_bool, read_dhw_running, read_setpoint, reads_back, reads_on, setpoint_grid,
    setpoint_range_c, write_setpoint_c,
)
from .log_latch import log_held
from .payload import REASON_LEGIONELLA, CurrentAction
from .runs import supply_settled, switch_age
from .plan_step import PLAN_STEP_MINUTES, plan_step_index, plan_step_start, planned_value as _planned_room
from .drift import utc_elapsed_seconds, utc_shift
from .sysid import KIND_PROBE, KIND_SWEEP
from .thermal_model import (
    configured_flow_heat_c,
    dhw_start_below_c,
    dhw_step_target_c,
    start_flow_min_lift_k,
    flow_setpoint_driven,
    flow_setpoint_for_level,
    modulation_floor_flow_c,
    plan_step_runs,
    planned_draw_runs,
)

_LOGGER = logging.getLogger(__name__)

DUTY_OFF, DUTY_CONTROL = PUMP_DUTY_MODES[0], PUMP_DUTY_MODES[2]

#: Past the fork's 8 s sent-value window and its 1 s local debounce, with
#: room for a cloud round trip: a differing reading after this is the device.
ECHO_GRACE_S = 20.0
LEASE_MINUTES = 90.0
COLD_LEASE_MINUTES = 30.0
COLD_RAIL_C = -10.0
#: The floor of a flow set-point gate when the entity declares no minimum;
#: the GCHV water set-points accept 25 degC and up.
FLOW_GATE_C = 25.0
#: The floor of the hot-water gate on a transport with no heating-only mode.
DHW_GATE_C = 30.0
#: A flow set-point on a step the plan heats (tvofi, 2026-09-26): the design
#: flow of a heat-pump radiator system, so the pump's own water thermostat
#: never cuts a planned heating step short. The supply itself settles where
#: the emitters take the pump's output, below this in all but the coldest
#: weather.
FLOW_HEAT_C = 55.0
#: The fallback's flow set-point: the W35 point the nameplate COP is rated at.
FLOW_HOLD_C = 35.0
#: How far a return-water target sits below the supply temperature the
#: arbiter derives it from, K: the rated supply-over-return spread of
#: :data:`FLOW_HOLD_C`'s W35 point (EN 14511, 30/35 °C). Applied only to the
#: supply-side values a ``return`` set-point is written from -- the hold and
#: the weather curve (:func:`_as_target`). An assumption carried from the
#: rating point, not measured on a return-target controller; deliberately
#: not ``thermal_model.FLOW_MIN_LIFT_K``, which is the floor's default lift
#: and may change on its own.
RETURN_SUPPLY_OFFSET_K = 5.0
SETPOINT_TOLERANCE = 0.3
ISSUE_IGNORED = "pump_write_ignored"
#: How long an ignored write waits before it is sent again.
RETRY_MINUTES = 5.0


_TICK = timedelta(minutes=1)
#: Sent with the entry id when a ledger row closes (:mod:`duty_ledger`).
DUTY_STEP_SIGNAL = "heatpump_optimizer_duty_step_{}"

#: The power-feedback loop on a water set-point (R10-WATER-SETPOINT-FEEDBACK,
#: outside report #3380): a controller that integrates on target minus inlet
#: ramps for as long as the target sits above the water, so the open-loop
#: inlet-plus-lift target never settles at the planned level. The window the
#: measured draw is averaged over before it is compared with the plan; the
#: meter updates every few seconds and the arbiter passes at least once a
#: minute (:data:`_TICK`).
FEEDBACK_WINDOW = timedelta(minutes=3)
#: How long a run writes today's target before the loop moves it: the
#: controller's start programme (about 3 minutes at a fixed speed, measured
#: on the reporting install) is not a response to the target.
FEEDBACK_START_HOLD = timedelta(minutes=5)
#: How far the target moves per minute outside the deadband, K. Time-based,
#: not per pass: passes come from the cycle, the tick and the listener.
FEEDBACK_RATE_K_PER_MIN = 0.2
#: The deadband on the draw error: this share of the planned level, or of
#: the band's floor where the plan asks less, so a sub-minimum level gets no
#: narrower band than the modulation floor's. Inside it the target is held,
#: not re-anchored to the rising inlet.
FEEDBACK_DEADBAND_SHARE = 0.1
#: How far below the inlet the loop may wind the target down, K. A controller
#: stops a running compressor when its inlet reaches target plus its heating
#: hysteresis, a setting whose minimum is 0.5 K on the reporting firmware
#: (3.92.3; #3372 comment 6756915104, which also says not to assume 2 K, and
#: that input 10107 carries the start threshold in effect); less one 0.1 K
#: entity step and a 0.1 K inlet rise between passes, 0.3 K cannot stop it at
#: any permitted hysteresis, because a loop write is sent even when it moves
#: less than :data:`SETPOINT_TOLERANCE` (:func:`_note_sent`).
FEEDBACK_DOWN_K = 0.3
#: After a stop the loop caused, how much closer to the inlet than the gap
#: that stopped the compressor the target is held for the rest of this
#: arbiter state's life, K: two 0.1 K entity steps.
FEEDBACK_STOP_MARGIN_K = 0.2
#: Past the gate by any amount the entity's step rounding does not absorb,
#: so the loop's lowest write is the gate plus one entity step (I2).
FEEDBACK_GATE_CLEAR_K = 0.01
#: Where a pass's space write came from (:func:`pass_origin`, the one place
#: it is decided). This is the origin column of ``draw_range``'s map rows.
#: The values are: the plan's level mapped open-loop; the feedback loop's start-hold (today's target)
#: and its moved target; a boost's ceiling. Then the gate of a step that does
#: not heat, and the baseline's hold. Last the experiment's fit, ceiling
#: probe or power-response sweep.
ORIGIN_PLAN = "plan"
ORIGIN_FEEDBACK_START = "feedback_start"
ORIGIN_FEEDBACK = "feedback"
ORIGIN_BOOST = "boost"
ORIGIN_GATE = "gate"
ORIGIN_HOLD = "hold"
ORIGIN_FIT = "fit"
ORIGIN_PROBE = "probe"
ORIGIN_SWEEP = draw_range.ORIGIN_SWEEP
_EXPERIMENT_ORIGINS = {KIND_PROBE: ORIGIN_PROBE, KIND_SWEEP: ORIGIN_SWEEP}


@dataclass(frozen=True)
class PumpCommand:
    """What the pump should be told for one step; ``None`` writes nothing."""

    mode: str | None
    dhw_setpoint: float | None
    space_setpoint: float | None
    #: On or off for the silent switch; ``None`` writes nothing there.
    silent: bool | None = None


@dataclass(frozen=True)
class ArbiterInputs:
    """One pass's read-only inputs from the coordinator (#1739).

    The coordinator builds a snapshot per arbitration pass through its
    published ``arbiter_inputs``; the arbiter names no private member.
    ``plan`` rides along ungated beside ``plan_stale`` because the share
    split and the baseline read it without the staleness gate, exactly as
    the privates did.
    """

    hass: Any
    config: Mapping[str, Any]
    mode: str
    plan: Any
    plan_stale: bool
    entry_released: bool
    state: Any
    thermal: Any
    params: Any
    action: CurrentAction
    measured_power_kw: float | None
    disinfecting: bool
    #: The pump's defrost flag as read (``PumpSignals.defrosting``); what it
    #: means is ``freq_control.defrost_interval``'s, and ``None`` is no flag
    #: or no evidence.
    defrosting: bool | None = None
    #: The live optimization config, read at each decision: a target or
    #: comfort-weight change publishes a new one (ADR-003), so one held across
    #: passes would judge on the old values. ``None`` only in a harness.
    opt_config: Any = None
    #: The config entry, the key every off restore is armed on (:mod:`off_restore`).
    entry: Any = None
    #: The running-draw window each pass record is handed to
    #: (``draw_range.note_pass``); ``None`` keeps none.
    draw: Any = None
    #: The outdoor reading the frost hold judges, °C (``frost_hold.outdoor_reading``); ``None`` is none.
    outdoor_c: float | None = None
    #: ``state.room_temperature`` is measured, not ``coordinator.house_level``'s stand-in.
    house_measured: bool = True
    #: The rule the plan's legs are served by, set by the pass (:func:`_arbitrate`).
    leg_rule: duty_legs.LegRule = duty_legs.DEFAULT_RULE

    @property
    def entry_id(self) -> str | None:
        """The entry whose notices a pass raises (``issues.create_issue``)."""
        return getattr(self.entry, "entry_id", None)

    def room_c(self) -> float | None:
        """The room the rails judge, °C; ``None`` is unknown, as a stand-in is (R11-D12-no-indoor-house)."""
        return getattr(self.state, "room_temperature", None) if self.house_measured else None


_NIGHT_SLOTS = tuple(_NIGHT_KEYS)


def _entities(config: Any) -> dict[str, Any]:
    """Slot -> the configured entity id.

    The silent slot is the capacity-limited entity only while that entity
    is a switch the arbiter can hold. A binary sensor stays a reading.
    """
    cfg = EntryConfig.from_mapping(config)
    silent = cfg.heat_pump_capacity_limited_entity
    return {
        "mode": cfg.heat_pump_mode_entity,
        "dhw_setpoint": cfg.dhw_setpoint_entity,
        "space_setpoint": cfg.space_setpoint_entity,
        "silent": silent if quiet_windows.silent_control_usable(silent) else None,
    }


def _slot_entity(config: Any, slot: str) -> Any:
    """The entity id for ``slot``, including the GCHV night-mode numbers."""
    if slot in _NIGHT_KEYS:
        prefix = package_prefix(EntryConfig.from_mapping(config).heat_pump_capacity_limited_entity)
        return None if not prefix else night_mode_write_ids(prefix).get(_NIGHT_KEYS[slot])
    return _entities(config).get(slot)


def _flow_unit(config: Any) -> bool:
    """The space set-point is a water temperature: a flow or a return target."""
    return EntryConfig.from_mapping(config).space_setpoint_unit in SPACE_SETPOINT_WATER_UNITS


def _return_unit(config: Any) -> bool:
    """The space set-point is the pump's return-water target."""
    return EntryConfig.from_mapping(config).space_setpoint_unit == "return"


def _as_target(config: Any, supply_c: float) -> float:
    """A supply temperature as the space entity's own water target, °C.

    Unchanged for a flow target. A return target (``space_setpoint_unit``
    ``return``) sits :data:`RETURN_SUPPLY_OFFSET_K` below it: the rated hold
    :data:`FLOW_HOLD_C` is the W35 point at 30/35 °C, and the weather curve
    is a supply curve, so written unchanged as a return target each would
    run the system water that spread hotter than meant. The gate
    :data:`FLOW_GATE_C` is a supply number too (a 25 °C supply target is
    below any heated water); as a return target, 25 °C sits above a cooled
    floor return (the install this was written for reads 23-24 °C after a
    blocked night), and a controller that modulates on target minus return
    would then heat on a step meant to be off, so it is moved as well
    (:func:`_gate_c`). Values already in the entity's own terms -- the
    measured inlet plus the lift, the configured ceiling -- are not moved.
    """
    return supply_c - RETURN_SUPPLY_OFFSET_K if _return_unit(config) else supply_c


def _heat_ceiling_c(config: Any) -> float:
    """The configured heating ceiling, °C, or :data:`FLOW_HEAT_C`.

    A stored ceiling at or below :data:`FLOW_GATE_C` would write the gate,
    the value that means off, on every heating step, so it reads as the
    default instead. The options flow offers nothing that low; this is the
    runtime half for a hand-edited entry.
    """
    ceiling = configured_flow_heat_c(config, FLOW_HEAT_C)
    return ceiling if ceiling > FLOW_GATE_C else FLOW_HEAT_C


def duty_mode(config: Any) -> str:
    return EntryConfig.from_mapping(config).pump_duty_mode


def step_duty(result: Any, now: datetime) -> str | None:
    """``dhw``, ``space``, ``both`` or ``idle`` for the plan step covering now.

    Each circuit's draw is read by the plan's own running rule
    (``planned_draw_runs``), with the plan's own floor as its
    ``modulation_floor`` argument, so the duty the arbiter serves is the duty
    the plan booked. No caller supplies a threshold: one that did split the two
    circuits on two numbers (R9 D12-s2-01, #1644 P2).
    """
    i = plan_step_index(result, now)
    if i is None:
        return None
    space = list(result.power_schedule or [])
    dhw = list(getattr(result, "dhw_power_schedule", None) or [])
    floor = getattr(result, "duty_floor_kw", None)
    s_on = i < len(space) and planned_draw_runs(space[i], modulation_floor=floor)
    d_on = i < len(dhw) and planned_draw_runs(dhw[i], modulation_floor=floor)
    return {(True, True): "both", (True, False): "space", (False, True): "dhw"}.get(
        (s_on, d_on), "idle"
    )


def own(coord: Any, signals: Any) -> Any:
    """``signals`` with a heating mode marked as the arbiter's, not a block.

    Under control, whichever of its three modes the pump reads is the
    arbiter's step decision: its own last write, one it wrote before the
    pump showed the next, or one from before a restart; anything else is
    rewritten within a tick. With the optimizer off the reading blocks
    again, since the pump is the person's then.

    A capacity-limited reading the arbiter caused by holding the silent
    switch is left on ``signals``. The learners skip that interval, which
    is what the flag is for, and the reading is not a plan block: the
    window's ceiling is already the solve's, and this flag adds none.
    """
    if not _controls(coord.arbiter_inputs()) or signals.mode.key not in _OWN_MODES:
        return signals
    return replace(signals, mode_owned=True)


def _controls(inp: ArbiterInputs) -> bool:
    """The arbiter holds the pump: duty control, the optimizer in a plan mode."""
    return inp.mode != MODE_OFF and duty_mode(inp.config) == DUTY_CONTROL


def _slot_state(inp: ArbiterInputs, slot: str) -> Any:
    entity = _entities(inp.config)[slot]
    return inp.hass.states.get(entity) if entity else None


def _bounded(
    inp: ArbiterInputs,
    slot: str,
    value: float | None,
    floor: float = -1e9,
    *,
    rounding: str = "nearest",
    lo: float | None = None,
    hi: float | None = None,
) -> float | None:
    """``value`` (degC) inside the slot entity's own range, on its step
    (``inputs.SetpointGrid.bounded``); ``None`` for no value or no entity state."""
    grid = _grid(inp, slot)
    if value is None or grid is None:
        return None
    return grid.bounded(value, floor, rounding=rounding, lo=lo, hi=hi)


def _grid(inp: ArbiterInputs, slot: str) -> SetpointGrid | None:
    """The grid a write to the slot's entity lands on, ``None`` with none."""
    return setpoint_grid(inp.hass, _entities(inp.config)[slot])


def _space_limit_c(inp: ArbiterInputs) -> float | None:
    """The space water set-point's high limit (:func:`flow_limit.high_limit`), degC, or ``None``,
    always for an indoor unit; a source set aside is logged. Heating writes, a boost and the loop
    take it as their ``hi``, under which the entity's own maximum still binds; the gate, the
    draw-range ceiling (a capped write commands no top draw) and an adopted edit do not read it."""
    entity = _entities(inp.config)["space_setpoint"]
    if _grid(inp, "space_setpoint") is None or not _flow_unit(inp.config):
        return None
    out = flow_limit.high_limit(
        _setpoint_limits_c(inp)[1],
        flow_limit.option_c(EntryConfig.from_mapping(inp.config).space_setpoint_high_limit_c),
        _heating_floor_c(inp)[1],
    )
    log_held(inp.hass, f"space_limit_dropped:{entity}", bool(out.dropped), "Pump duty: the %s high "
             "limit leaves no heating value on %s; not used", " and ".join(out.dropped), entity)
    return out.limit_c


def _space_target(
    inp: ArbiterInputs, result: Any, now: datetime, duty: str | None, *, boosted: bool,
    sweep_floor_c: float | None = None, settle: flow_anchor.Served | None = None,
) -> float | None:
    """The plan's own space set-point for ``duty``; see :func:`_flow_target`.

    ``boosted`` (:func:`_boost_live`): a water set-point maps the boost to a
    level, an indoor one writes the action's set-point (D16-s1-03).
    """
    entity = _entities(inp.config)["space_setpoint"]
    if _flow_unit(inp.config):
        log_held(inp.hass, f"space_target_flow_declared:{entity}", False)
        return _flow_target(inp, duty, now, boosted=boosted, sweep_floor_c=sweep_floor_c, settle=settle)
    room = _planned_room(result, now)
    low = setpoint_range_c(inp.hass, entity)[0]
    # An "indoor" entity that cannot hold the room target is a flow set-point
    # declared as indoor: clamping 21 degC up to its minimum is the 25 degC
    # this module must never write to a flow entity. Latched on ``hass``, which
    # outlives the pass, and cleared by a holdable minimum or a flow unit, so a
    # misdeclaration that recurs warns again.
    misdeclared = room is not None and low is not None and low > room + SETPOINT_TOLERANCE
    if log_held(
        inp.hass, f"space_target_flow_declared:{entity}", misdeclared,
        "Pump duty: %s is declared an indoor set-point but its minimum is "
        "%.1f degC; set its unit to Flow temperature. Not writing it.",
        entity, low,
    ):
        return None
    lifted = finite_float((inp.action or {}).get("setpoint")) if boosted else None
    return _bounded(inp, "space_setpoint", room if lifted is None else lifted)


def _step_kw(inp: ArbiterInputs, now: datetime) -> float | None:
    """The heating leg's level for the step covering ``now`` (``duty_legs.leg_level``), or ``None``."""
    i, space = plan_step_index(inp.plan, now), list(getattr(inp.plan, "power_schedule", None) or [])
    if i is None or i >= len(space):
        return None
    dhw = getattr(inp.plan, "dhw_power_schedule", None) or []
    return duty_legs.leg_level(space, dhw, i, getattr(inp.plan, "duty_floor_kw", None), inp.leg_rule)


def _level_kw(inp: ArbiterInputs, now: datetime, boosted: bool) -> float | None:
    """The space level a heating step's flow set-point maps (:func:`_flow_target`), kW.

    The experiment's commanded power where the action is the experiment's
    (:func:`_experiment_kw`). Under a live space boost or the global boost
    mode with a ceiling to write (``boosted``, :func:`_boost_ceiling_c`), the
    band's top: a boost replaces the plan's power for the space channel with
    the maximum (``boost.overlay``), so the plan's own partial level for the
    step is not the one served (R10-HOTFIX-BOOST-FLOW-CEILING). Else the
    plan step's.
    """
    if (kw := _experiment_kw(inp)) is not None:
        return kw
    if boosted:
        return finite_float(_band_kw(inp)[1])
    return _step_kw(inp, now)


def _experiment_kw(inp: ArbiterInputs) -> float | None:
    """The system-identification experiment's commanded space power, or
    ``None`` when the action is not the experiment's.

    The experiment overrides the action, not the plan (``coordinator.
    _run_system_identification``), so its step -- the fit's sized level or
    the ceiling probe's configured maximum -- is read here, before the plan's
    ``power_schedule`` is consulted, or the plan's level would win.
    """
    action = inp.action or {}
    if action.get("mode") != "system_identification":
        return None
    return finite_float(action.get("power")) or 0.0


def _band_kw(inp: ArbiterInputs) -> tuple[Any, Any]:
    """``(p_min, p_max)`` the step's power maps on.

    A plan's step maps on the band the plan was solved on, its stamped
    ``solve_band`` (R10-COP-GATE part D): a plan booked on a learned top
    below the nameplate commands the ceiling at that top. An experiment's
    step maps on the hub's band, which sysid sized it on; so does a plan with
    no stamp. The hub's band from the model when the params snapshot lacks it.
    """
    band = getattr(inp.plan, "solve_band", None) or {}
    if band and _experiment_kw(inp) is None:
        return band["planned_min_kw"], band["planned_max_kw"]
    params = inp.params
    thermal_params = getattr(inp.thermal, "params", None)
    p_min = getattr(params, "min_electrical_power", None)
    p_max = getattr(params, "max_electrical_power", None)
    return (
        (
            p_min if p_min is not None
            else getattr(thermal_params, "min_electrical_power", None)
        ),
        (
            p_max if p_max is not None
            else getattr(thermal_params, "max_electrical_power", None)
        ),
    )


#: The controller's lower and upper limit on the space water set-point, as
#: the two optional sensors the feedback loop's bounds read.
SETPOINT_LIMIT_KEYS = (
    CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY,
    CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY,
)


def _reader(hass: Any, config: Mapping[str, Any]) -> InputReader:
    """The arbiter's live entity reads, under the install's staleness rules."""
    cfg = EntryConfig.from_mapping(config)
    return InputReader(
        hass, dict(config or {}),
        enabled=cfg.staleness_watchdog_enabled,
        scale=cfg.staleness_max_age_scale,
    )


def live_power_kw(hass: Any, config: Mapping[str, Any]) -> float | None:
    """The pump's measured draw now, kW, or ``None`` when unread.

    Read at each pass, not taken from the cycle's sample: the ledger folds
    one reading per one-minute tick, and a sample frozen at the cycle made a
    step's verdict depend on where the cycle fell against the step grid
    (#2492).
    """
    reading = _reader(hass, config).read_power_kw(CONF_POWER_ENTITY)
    return reading.value if reading.ok else None


def _flow_inlet_c(inp: ArbiterInputs, keys: tuple[str, ...] = flow_anchor.FLOW_INLET_KEYS) -> float | None:
    """The first fresh reading of ``keys`` (without
    :data:`.flow_anchor.RETURN_SKIPPED_RUNG` for a return target), °C, or ``None``.

    Read through :class:`~.inputs.InputReader`, so a stale, implausible or
    unconfigured slot is absent rather than guessed, and a slot left unset
    falls to the next rung.
    """
    reader = _reader(inp.hass, inp.config)
    skip = flow_anchor.RETURN_SKIPPED_RUNG if _return_unit(inp.config) else None
    readings = (reader.read(key) for key in keys if key != skip)
    return next(
        (reading.value for reading in readings if reading.ok), None
    )


def _gate_floor_c(config: Any) -> float:
    """The gate in the entity's own terms, °C: :data:`FLOW_GATE_C`, or that
    less the rated spread for a return target (:func:`_as_target`)."""
    return _as_target(config, FLOW_GATE_C)


def _gate_c(inp: ArbiterInputs) -> float | None:
    """The water set-point a step that does not heat writes, °C.

    The entity's minimum, never below the gate in its own terms
    (:func:`_gate_floor_c`): 25 °C for a flow target, 20 °C for a return
    target. The floor the lift is taken from on a heating step, and the
    floor every heating write is bounded by, are the same number.
    """
    gate = _gate_floor_c(inp.config)
    return _bounded(inp, "space_setpoint", gate, gate, rounding="down")


@dataclass(frozen=True)
class FlowCommand:
    """The space flow set-point the arbiter holds, beside its two ends, °C.

    ``ceiling_c`` is the set-point that commands the pump's maximum draw,
    the meaning ``draw_range`` reads it with: the configured ceiling (see
    :func:`_full_draw_c` for a return target).
    """

    written_c: float
    gate_c: float
    ceiling_c: float


def flow_command(coord: Any) -> FlowCommand | None:
    """The coordinator's held flow set-point as a :class:`FlowCommand`, or ``None``.

    Plumbing only: the inputs and the arbiter's state are read here and the
    decision is :func:`_flow_command`'s, which is handed neither the
    coordinator nor anything that reaches into it.
    """
    inp = coord.arbiter_inputs()
    state = state_for(coord)
    return _flow_command(inp, state)


def _flow_command(inp: ArbiterInputs, state: Any) -> FlowCommand | None:
    """What the held flow set-point (``state``'s written ``space_setpoint``
    record) commands, or ``None``.

    ``None`` unless the arbiter drives the pump through a flow set-point
    (Control, the flow unit, the optimizer not off) and holds a written
    value whose entity range reads, on an install whose plan does not write
    the compressor's power itself. Everywhere else the metered draw is the
    pump's own choice, or the plan's frequency echo, not a response capped
    by a set-point this module wrote -- the distinction ``draw_range``'s
    censoring guard keys on.
    """
    written = state.written.get("space_setpoint")
    if written is None or inp.mode == MODE_OFF or not flow_setpoint_driven(inp.config):
        return None
    gate = _gate_c(inp)
    ceiling = _bounded(
        inp, "space_setpoint", _heat_ceiling_c(inp.config), _gate_floor_c(inp.config),
        rounding="down",
    )
    if gate is None or ceiling is None or not isinstance(written[0], (int, float)):
        return None
    return FlowCommand(float(written[0]), gate, _full_draw_c(inp, ceiling))


def _full_draw_c(inp: ArbiterInputs, ceiling_c: float) -> float:
    """The set-point that commands the pump's maximum draw, °C.

    ``ceiling_c`` for a flow target: a supply target at the ceiling sits far
    above the water, so the pump may draw its top. A return target's
    controller is assumed to run harder the further the target sits above
    the measured return, so the ceiling commands the top only while the
    return-side inlet (:func:`_flow_inlet_c`) reads at least the floor's
    lift (:func:`_floor_lift_k`) below it. With less headroom, or no
    such reading, no writable set-point is known to command the top, and the
    answer is one lift above the ceiling: no write reaches it, so
    ``draw_range`` folds none of those draws as ceiling evidence, as a
    "full" sample or as an overdraw (R10-CEILING-PROBE), while the gate
    reading is untouched.
    """
    if not _return_unit(inp.config):
        return ceiling_c
    inlet, lift = _flow_inlet_c(inp), _floor_lift_k(inp)
    headroom = inlet is not None and ceiling_c - inlet >= lift
    return ceiling_c if headroom else ceiling_c + lift


def _floor_lift_k(inp: ArbiterInputs) -> float:
    """The floor write's lift, which the full-draw set-point reads too (class P3)."""
    return start_flow_min_lift_k(inp.config, getattr(inp.state, "space_start_hysteresis_k", None))


def _boost_ceiling_c(inp: ArbiterInputs) -> float | None:
    """The space water set-point a live boost writes, °C in the entity's own terms, or ``None``.

    The set-point entity's own maximum (tvofi, 2026-11-13: "set at the
    maximum value"), capped by a heating ceiling (``flow_heat_c``) set to
    anything but its default. The high limit caps the boost where it is
    written, in :func:`_map_inputs`. The default caps nothing: an
    absent key reads as it, and an untouched options page must change
    nothing (``tests/config_flow_steps.py``), so a stored default cannot be
    told from no setting.
    The maximum and the cap are both in the entity's own terms, so a return
    target is not moved. ``None``, and the boost follows the planned level as
    before, where the maximum does not read, sits at or below the gate, or
    sits above :data:`~.const.FLOW_HEAT_C_MAX`, the highest ceiling the options
    offer: such an entity is no heating-flow set-point to drive to its top.
    """
    entity = _entities(inp.config)["space_setpoint"]
    high = setpoint_range_c(inp.hass, entity)[1] if entity else None
    if high is None or not _gate_floor_c(inp.config) < high <= FLOW_HEAT_C_MAX:
        return None
    caps = [high]
    if (ceiling := _heat_ceiling_c(inp.config)) != DEFAULT_FLOW_HEAT_C:
        caps.append(ceiling)
    return min(caps)


def _flow_target(
    inp: ArbiterInputs, duty: str | None, now: datetime, *, boosted: bool = False,
    sweep_floor_c: float | None = None, settle: flow_anchor.Served | None = None,
) -> float | None:
    """A flow set-point per duty: heat, gate, or the fallback's hold.

    The model's weather curve is a pricing curve, not a set-point: it sizes
    the emitters to the pump's full output at ``emitter_design_delta_t``, so
    it runs 22-26 degC and a pump told to hold it barely heats (tvofi,
    2026-09-26). A step that heats writes a flow that follows the planned
    level: :data:`FLOW_HEAT_C` (or the configured ceiling, ``flow_heat_c``)
    at full power, sliding to the measured inlet plus a minimum lift
    (``thermal_model.start_flow_min_lift_k``: ``flow_min_lift_k``, never
    below the pump's own heating start hysteresis where one is read) at the
    modulation floor, so the pump's own water thermostat can realize a
    lower level. Under a boost (``boosted``) with a ceiling to write
    (:func:`_boost_ceiling_c`), the level is the band top and the ceiling
    that one, so a boost writes it on every step: at the band top the level
    formula gives the ceiling exactly. Through a power-response sweep the
    floor is the one its first pass read (``sweep_floor_c``,
    :func:`_hold_sweep`), not the inlet's now.
    With no inlet reading the floor is the rated :data:`FLOW_HOLD_C`, in
    return terms on a return target (:func:`_as_target`), as is the
    fallback's hold below. A fixed ceiling never cycles, and a sub-minimum
    slot then delivers the modulation floor. A step that does not heat
    writes the gate. The fallback leaves the pump on its own, so it holds
    the rated :data:`FLOW_HOLD_C`, or the curve where that is higher.
    """
    if duty == "space" and inp.mode == MODE_COMFORT:
        duty = None  # comfort has no plan step to map: a hot-water pin leaves its hold (#4452)
    if duty in ("space", "both"):
        m = _map_inputs(inp, now, boosted, sweep_floor_c, settle)
        return _bounded(
            inp,
            "space_setpoint",
            flow_setpoint_for_level(m.level_kw, m.low_kw, m.high_kw, m.heat_c, m.floor_c),
            _gate_floor_c(inp.config),
            lo=min(m.floor_c, m.heat_c),
            hi=m.heat_c,
        )
    if duty is not None:
        return _gate_c(inp)
    outdoor = float(inp.state.outdoor_temperature)
    curve = inp.thermal.curve_flow_temp(outdoor)
    ceiling = _heat_ceiling_c(inp.config)
    # The hold and the curve are supply temperatures: moved to the entity's
    # own terms before the ceiling, which already is in them, caps the curve.
    # A flow target's bare hold stays uncapped, as it always was; a return
    # target's is capped too, so it never sits above the ceiling it was given.
    target = _as_target(inp.config, FLOW_HOLD_C if curve is None else max(curve, FLOW_HOLD_C))
    capped = curve is not None or _return_unit(inp.config)
    hold = min(target, ceiling) if capped else target
    return _bounded(inp, "space_setpoint", hold, _gate_floor_c(inp.config), hi=_space_limit_c(inp))


class MapInputs(NamedTuple):
    """What a heating step's level is mapped on (:func:`_flow_target`)."""

    level_kw: float | None
    low_kw: Any
    high_kw: Any
    heat_c: float
    floor_c: float
    #: The heat ceiling is a live boost's (:func:`_boost_ceiling_c`).
    boost: bool


def _map_inputs(
    inp: ArbiterInputs, now: datetime, boosted: bool, sweep_floor_c: float | None = None,
    settle: flow_anchor.Served | None = None,
) -> MapInputs:
    """The level, band, heat ceiling and floor a heating step maps, read once
    for the write (:func:`_flow_target`) and the pass record (:func:`_pass_record`).
    ``sweep_floor_c``: the floor a sweep holds, in place of the inlet's now.

    ``settle``: the served record (:func:`_settle`), whose swap anchors the floor (:mod:`.flow_anchor`)."""
    p_min, p_max = _band_kw(inp)
    boost_c = _boost_ceiling_c(inp) if boosted else None
    # The level map's top is one the pump takes: under the high limit.
    heat_c = min(_heat_ceiling_c(inp.config) if boost_c is None else boost_c, _space_limit_c(inp) or math.inf)
    live = _flow_inlet_c(inp)
    anchor = live if settle is None else settle.anchor_c(
        live, _flow_inlet_c(inp, flow_anchor.SPACE_SIDE_KEYS), now, FEEDBACK_START_HOLD, timedelta(minutes=LEASE_MINUTES))
    floor_c = min(_floor_on_c(inp, c) for c in (live, anchor)) if sweep_floor_c is None else sweep_floor_c
    return MapInputs(_level_kw(inp, now, boost_c is not None), p_min, p_max, heat_c, floor_c, boost_c is not None)


def _floor_on_c(inp: ArbiterInputs, inlet_c: float | None) -> float:
    """The modulation floor's set-point on ``inlet_c``, °C: it (or the gate) plus the minimum lift; no read, the hold."""
    floor_c = modulation_floor_flow_c(inlet_c, _gate_c(inp), _floor_lift_k(inp))
    return _as_target(inp.config, FLOW_HOLD_C) if floor_c is None else floor_c


def _feedback_on(inp: ArbiterInputs, duty: str | None, now: datetime, boosts: Any) -> bool:
    """Whether this pass's water target (the caller's water unit) is the loop's.

    An Auto or Economy space-only step below the band top, on an install with a power meter and the option on,
    outside a boost (``boosts``, the coordinator's ``boost.BoostState``), an experiment and a defrost. Elsewhere
    the meter reads another draw (hot water, a reversed cycle), or the level is the ceiling or not the plan's.
    """
    cfg = EntryConfig.from_mapping(inp.config)
    if duty != "space" or inp.mode not in (MODE_AUTO, MODE_ECONOMY) or not (cfg.space_setpoint_power_feedback and cfg.heat_pump_power_entity):
        return False
    planned, top = _step_kw(inp, now), _band_kw(inp)[1]
    return bool(
        not defrost_interval(inp.defrosting) and _experiment_kw(inp) is None
        and not boosts.active(boost.CHANNEL_SPACE, now)
        and planned is not None and top is not None and planned < float(top)
    )


def _feedback(held: ArbiterState, inp: ArbiterInputs, now: datetime, base: float | None, on: bool) -> float | None:
    """The space water target under the power-feedback loop, else ``base``.

    ``base`` is today's open-loop target (:func:`_flow_target`). While the
    compressor runs on a qualifying pass (``on``, :func:`_feedback_on`), the
    target moves by :data:`FEEDBACK_RATE_K_PER_MIN` against the error
    between the windowed measured draw and the planned level, is held inside
    the deadband instead of re-anchored to the rising inlet, and stays
    within :func:`_feedback_bounds`. A run's first
    :data:`FEEDBACK_START_HOLD` writes ``base``, so its first write is
    today's. A stop on a qualifying pass keeps the run (:func:`_kept`); any
    other pass, a longer stop or a missing inlet resets it.
    """
    inlet = _flow_inlet_c(inp) if on else None
    if base is None or inlet is None:
        held.feedback = None
        return base
    power = finite_float(inp.measured_power_kw)
    rec = held.feedback
    if rec is not None and utc_elapsed_seconds(now, rec.seen) > FEEDBACK_WINDOW.total_seconds():
        rec = None  # passes that skipped the loop: a cooling or switched-off pump
    stopped = power is not None and power < ran_kw(inp)
    if power is None or (stopped and not _kept(rec, now)):
        if rec is not None and rec.running:
            _note_stop(held, rec, inlet, base)
        held.feedback = FeedbackRun(now, base, now)
        return base
    rec = held.feedback = rec or FeedbackRun(now, base, now)
    minutes = _sampled(held, rec, now, None if stopped else power, inlet, base)
    if utc_elapsed_seconds(now, rec.start) < FEEDBACK_START_HOLD.total_seconds():
        rec.w_c, rec.sent_c = base, None
        return base
    lo, hi = _feedback_bounds(held, rec, inp, inlet)
    rec.w_c = min(max(_nudged(rec, inp, now, minutes), lo), hi)
    out = _bounded(inp, "space_setpoint", rec.w_c, _gate_floor_c(inp.config), lo=lo, hi=hi)
    _note_sent(held, rec, out, base)
    return out


def _sampled(held: ArbiterState, rec: FeedbackRun, now: datetime, power: float | None, inlet: float, base: float) -> float:
    """Fold one pass into ``rec``'s window, a stopped one (``power`` None) as zero
    draw, noting the stop once; the minutes since the last pass."""
    if power is None and rec.running:
        _note_stop(held, rec, inlet, base)
        rec.stopped = now
    elif power is not None:
        rec.stopped = None
    rec.samples.append((now, power or 0.0))
    while utc_elapsed_seconds(now, rec.samples[0][0]) > FEEDBACK_WINDOW.total_seconds():
        rec.samples.popleft()
    minutes = max(0.0, utc_elapsed_seconds(now, rec.seen)) / 60.0
    rec.running, rec.seen = power is not None, now
    return minutes


def _kept(rec: FeedbackRun | None, now: datetime) -> bool:
    """A stop keeps ``rec`` and its target for one window (D16-s2-04)."""
    return rec is not None and (rec.running or rec.stopped is not None and (
        utc_elapsed_seconds(now, rec.stopped) <= FEEDBACK_WINDOW.total_seconds()))


def _nudged(rec: FeedbackRun, inp: ArbiterInputs, now: datetime, minutes: float) -> float:
    """``rec.w_c`` moved against the draw error, or held inside the deadband.

    The plan's ``power_schedule`` is electrical kW, the unit of the band it
    is mapped on (:func:`_band_kw`) and of the meter.
    """
    planned = float(_step_kw(inp, now) or 0.0)
    floor = finite_float(_band_kw(inp)[0]) or 0.0
    error = sum(kw for _at, kw in rec.samples) / len(rec.samples) - planned
    if abs(error) <= FEEDBACK_DEADBAND_SHARE * max(planned, floor):
        return rec.w_c
    return rec.w_c - math.copysign(FEEDBACK_RATE_K_PER_MIN * minutes, error)


def _feedback_bounds(held: ArbiterState, rec: FeedbackRun, inp: ArbiterInputs, inlet: float) -> tuple[float, float]:
    """``(lo, hi)`` the loop's target stays within, °C.

    Never more than :data:`FEEDBACK_DOWN_K` below the inlet, nor past a stop
    bound, a controller cut or the controller's own limits where their
    sensors are read (:func:`_setpoint_limits_c`), nor at the gate (I2);
    never above the ceiling.

    The gate is the value a step that does not heat writes, so a heating
    write at or below it tells the controller the step is off. A cut under the lowest heating write
    (:func:`_heating_floor_c`) is left out; the upper limit is :func:`_space_limit_c`'s, under the same rule.
    """
    clear, lowest = _heating_floor_c(inp)
    lows = [inlet - FEEDBACK_DOWN_K, rec.cut_lo_c, clear, _setpoint_limits_c(inp)[0]]
    if held.stop_gap_k is not None:
        lows.append(inlet - held.stop_gap_k + FEEDBACK_STOP_MARGIN_K)
    highs = [_heat_ceiling_c(inp.config)]
    highs += [v for v in (rec.cut_hi_c, _space_limit_c(inp)) if v is not None and v >= lowest]
    return (max(v for v in lows if v is not None), min(highs))


def _heating_floor_c(inp: ArbiterInputs) -> tuple[float, float]:
    """``(clear, lowest)``, degC: the gate plus :data:`FEEDBACK_GATE_CLEAR_K`, and that on the step, the
    lowest heating write; a limit below it (a misplaced sensor, a placeholder) leaves no heating value."""
    clear = (_gate_c(inp) or _gate_floor_c(inp.config)) + FEEDBACK_GATE_CLEAR_K
    return clear, _bounded(inp, "space_setpoint", clear, lo=clear) or clear


def _setpoint_limits_c(inp: ArbiterInputs) -> tuple[float | None, float | None]:
    """The controller's ``(lower, upper)`` limit on the space set-point, °C.

    Each from its optional sensor (:data:`SETPOINT_LIMIT_KEYS`) and ``None``
    where that is unset, unavailable, not a number or outside any water's range. Neither key has an age limit
    (``const.INPUT_MAX_AGE_MINUTES``): a limit is a setting, so its sensor reports when it changes. A pair that
    is not lower below upper is two sensors in each other's slot, and neither is used.
    """
    reader = _reader(inp.hass, inp.config)
    low, high = (
        reading.value if reading.ok else None
        for reading in (reader.read(key) for key in SETPOINT_LIMIT_KEYS)
    )
    if low is not None and high is not None and low >= high:
        return (None, None)
    return (low, high)


def _note_sent(held: ArbiterState, rec: FeedbackRun, out: float | None, base: float | None) -> None:
    """Send a loop target whenever it moves; remember it and what it replaces.

    ``_write`` skips a value within :data:`SETPOINT_TOLERANCE` of its record,
    and a loop move is smaller than that, yet enough past the inlet to stop a
    running compressor (:data:`FEEDBACK_DOWN_K`) or to stall the wind-down. So
    a target that moves at all drops the record, and an equal one is still not
    sent. The dropped record is the run's ``prev_c``, the bracket
    :func:`_cut_of` reads, and ``held.dropped`` until a restore ends it: the
    arbiter's last write, which :func:`_arm_space` reads after the run ended.
    """
    recorded = held.written.get("space_setpoint")
    if out is None or (recorded is not None and recorded[0] == out):
        return
    if recorded is not None:
        rec.prev_c = held.dropped["space_setpoint"] = recorded[0]
    rec.sent_c = out if out != base else None
    held.written.pop("space_setpoint", None)


def _note_stop(held: ArbiterState, rec: FeedbackRun, inlet: float, base: float) -> None:
    """A run stopped under a loop target below today's: the loop caused it.

    The inlet-to-target gap it stopped at bounds the target from then on,
    :data:`FEEDBACK_STOP_MARGIN_K` closer to the inlet, so a controller whose
    stop hysteresis is smaller than assumed restarts at most once.
    """
    if rec.sent_c is None or rec.sent_c >= base:
        return
    gap = inlet - rec.sent_c
    held.stop_gap_k = gap if held.stop_gap_k is None else min(held.stop_gap_k, gap)


def _cut_of(rec: FeedbackRun | None, value: Any, observed: Any) -> bool:
    """Whether ``observed`` is the controller cutting the loop write ``value``:
    a reading between the record the write replaced and the write, each end
    widened by :data:`SETPOINT_TOLERANCE`. Read by :func:`_clamp_cut` and,
    before it, by the off restore's :func:`_edited`.
    """
    if rec is None or rec.sent_c is None or rec.prev_c is None or value != rec.sent_c:
        return False
    low, high = sorted((rec.prev_c, value))
    return bool(low - SETPOINT_TOLERANCE <= observed <= high + SETPOINT_TOLERANCE)


def _clamp_cut(held: ArbiterState, slot: str, value: Any, observed: Any, at: datetime) -> bool:
    """Whether a differing reading is the controller clamping a loop write.

    A reading between the record the loop write replaced and the write
    (each within :data:`SETPOINT_TOLERANCE`) is the controller's own limit,
    not a person: the record adopts it, the run's target stops there for
    the rest of the run, and ``hold`` reads it as held. A cut of
    today's target, or any other reading (a person, a revert to the
    controller's default), is ``hold``'s as before and starts the run over.

    The limits are interface inputs 10104 (parameter 979) and 10103 (parameter 87) on the reporting install,
    clamping register 10001 (#3372 comment 6756915104). With their sensors configured the loop stays inside
    them (:func:`_setpoint_limits_c`); here they are inferred for an install that names or publishes none.
    """
    if slot != "space_setpoint":
        return False
    rec, held.feedback = held.feedback, None
    if rec is None or rec.prev_c is None or not _cut_of(rec, value, observed):
        return False
    held.feedback = rec
    if value > rec.prev_c:
        rec.cut_hi_c = observed
    else:
        rec.cut_lo_c = observed
    rec.w_c, rec.sent_c = observed, None
    held.written["space_setpoint"] = (observed, at)
    return True


def _silent_target(coord: Any, inp: ArbiterInputs, now: datetime) -> bool | None:
    """On inside a silent window, off outside; ``None`` when the slot is not ours.

    ``None`` when the capacity-limited entity is not a switch, or no silent
    row is configured: that install never has the switch written. A boost,
    a channel or the global boost mode, releases it for the boost.
    """
    if _entities(inp.config)["silent"] is None:
        return None
    cfg = EntryConfig.from_mapping(inp.config)
    spec = cfg.quiet_silent_windows
    if not quiet_windows.silent_rows(spec):
        return None
    if inp.mode == MODE_BOOST:
        return False
    held = boost.held_for(coord)
    if held.active(boost.CHANNEL_SPACE, now) or held.active(boost.CHANNEL_DHW, now):
        return False
    return quiet_windows.inside_silent(spec, cfg.quiet_off_windows, now)


def _dhw_write(inp: ArbiterInputs) -> float | None:
    """This step's target (:func:`_dhw_target`), °C on the entity's step; ``None`` with no entity state to write it to."""
    return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)


def _dhw_target(inp: ArbiterInputs) -> float:
    """This step's hot-water target, °C (``thermal_model.dhw_step_target_c``).

    A cycle step is one the plan books hot water on for the cycle (``dhw_reason`` legionella) or one on which
    the integration holds the pump's disinfection switch on; the target is on the set-point entity's grid, if any.
    """
    return dhw_step_target_c(inp.params, _disinfection_step(inp), _grid(inp, "dhw_setpoint"))


def _disinfection_step(inp: ArbiterInputs) -> bool:
    """A cycle step (:func:`_dhw_target`)."""
    return (inp.action or {}).get("dhw_reason") == REASON_LEGIONELLA or bool(inp.disinfecting)


@dataclass(frozen=True)
class CycleWrite:
    """A disinfection cycle's hot-water write and the entity's step around it.

    ``written_c`` is the arbiter's own write; ``below_c`` and ``above_c`` are
    the disinfection temperature on the step rounded down and up, inside the
    entity's range, in °C; ``step`` is the entity's own, in its unit.
    """

    written_c: float
    below_c: float
    above_c: float
    step: float


def cycle_write(hass: Any, config: Any, params: Any) -> CycleWrite | None:
    """The hot-water write a disinfection cycle holds under ``params``;
    ``None`` where the arbiter writes no hot-water set-point: not in control
    (``pump_duty_mode``), no hot-water set-point entity with a state, or no
    cycle temperature (``dhw_cycle_temp``). ``written_c`` is
    ``thermal_model.dhw_step_target_c`` on a cycle step, the write's own.
    """
    grid = setpoint_grid(hass, _entities(config)["dhw_setpoint"]) if duty_mode(config) == DUTY_CONTROL else None
    if grid is None or params.dhw_cycle_temp is None:
        return None
    target = float(params.dhw_legionella_temp)
    return CycleWrite(
        dhw_step_target_c(params, True, grid),
        grid.bounded(target, rounding="down"), grid.bounded(target, rounding="up"), grid.step,
    )


def desired(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime, *, frost: bool = False) -> PumpCommand:
    """The row of the module table for ``duty``; ``None`` is the baseline.
    ``frost``: a frost hold, served as space at :func:`_hold_floor_c`, with no loop or boost level."""
    result = inp.plan
    dhw = _dhw_write(inp)
    if cooling_mode(inp):  # hands off, the silent switch included
        return PumpCommand(None, None, None)
    silent = _silent_target(coord, inp, now)
    duty = _disinfecting(inp, duty)
    mode = _row_mode(coord, inp, duty, now)
    # A water set-point's state only: an indoor one maps no level, and a
    # caller may hand no coordinator for it.
    space = _hold_floor_c(inp) if frost else _space_target(
        inp, result, now, duty, boosted=_boost_live(coord, inp, now),
        sweep_floor_c=state_for(coord).sweep_floor_c if _flow_unit(inp.config) else None,
        settle=_settle(state_for(coord) if _flow_unit(inp.config) else None, inp))
    if _flow_unit(inp.config) and not frost:
        space = _feedback(state_for(coord), inp, now, space, _feedback_on(inp, duty, now, boost.held_for(coord)))
    if duty == "idle":
        return _idle_row(coord, inp, now, PumpCommand(mode, dhw, space, silent))
    if duty == "space" and mode != pump_mode.MODE_HEAT:
        return PumpCommand(mode, _bounded(inp, "dhw_setpoint", _dhw_gate_c(inp), rounding="down"), space, silent)
    if duty == "dhw" and mode != pump_mode.MODE_DHW and not _flow_unit(inp.config):
        return PumpCommand(mode, dhw, None if space is None else _bounded(inp, "space_setpoint", 5.0, rounding="down"), silent)
    return PumpCommand(mode, dhw, space, silent)


def _blocks(coord: Any, now: datetime) -> tuple[bool, bool]:
    """The space and the hot-water block in force (``coord`` may be ``None``)."""
    return (False, False) if coord is None else boost.blocks(boost.held_for(coord), now)


def _row_mode(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) -> str | None:
    """:func:`_mode_for`, but an idle step under a space block alone takes the hot-water mode, where there is a
    tank: a block satisfied nothing, so the mode left may be Heating (#4458)."""
    gated = duty == "idle" and getattr(inp.params, "dhw_enabled", False) and _blocks(coord, now) == (True, False)
    return _mode_for(inp, "dhw" if gated else duty)


def _idle_row(coord: Any, inp: ArbiterInputs, now: datetime, row: PumpCommand) -> PumpCommand:
    """``row`` with the set-points that keep an idle step idle on a pump that runs through it.

    The tank is gated as on a space step where a minimum run may hold the supply switch on in a mode serving hot
    water (#4408), and under a block (#4458), but not over a disinfection hold or the pump's own charge. A
    blocked space duty gates an indoor set-point; a water one is at its gate on every idle step.
    """
    reading = pump_mode.capability(getattr(_slot_state(inp, "mode"), "state", None))
    space_off, dhw_off = _blocks(coord, now)
    charges = row.mode is not None or dhw_off or bool (supply_on(inp) and reading.known and reading.dhw)
    if charges and _disinfecting(inp, "space") == "space":
        row = replace(row, dhw_setpoint=_bounded(inp, "dhw_setpoint", _dhw_gate_c(inp), rounding="down"))
    if space_off and row.space_setpoint is not None and not _flow_unit(inp.config):
        row = replace(row, space_setpoint=_bounded(inp, "space_setpoint", 5.0, rounding="down"))
    return row


def _boost_live(coord: Any, inp: ArbiterInputs, now: datetime) -> bool:
    """A space boost (``coord`` may be ``None``) or the global boost mode is live."""
    return inp.mode == MODE_BOOST or (
        coord is not None and boost.held_for(coord).active(boost.CHANNEL_SPACE, now))


def _hold_floor_c(inp: ArbiterInputs) -> float | None:
    """A frost hold's space set-point, °C: the entity's minimum (unstated: :func:`_gate_floor_c` on a water
    unit, 5 °C indoor, as :func:`desired`), raised to the controller's lower limit (:func:`_setpoint_limits_c`)."""
    low = setpoint_range_c(inp.hass, _entities(inp.config)["space_setpoint"])[0]
    low = (_gate_floor_c(inp.config) if _flow_unit(inp.config) else 5.0) if low is None else low
    limit = _setpoint_limits_c(inp)[0]
    return _bounded(inp, "space_setpoint", low if limit is None else max(low, limit), rounding="up")


def _boosted(coord: Any, inp: ArbiterInputs, now: datetime) -> bool:
    """:func:`_boost_live` on a water set-point."""
    return _flow_unit(inp.config) and _boost_live(coord, inp, now)


def pass_origin(inp: ArbiterInputs, duty: str | None, boost_on: bool, run: FeedbackRun | None, now: datetime) -> str:
    """Where this pass's space write came from: one of the ``ORIGIN_*``.

    ``duty`` is the duty served, ``boost_on`` whether a boost's ceiling was
    mapped (:attr:`MapInputs.boost`), ``run`` the feedback loop's run after
    this pass's :func:`_feedback`. The experiment's action names its kind
    (:func:`_experiment_kind`), whatever duty the pass served.
    """
    if (kind := _experiment_kind(inp)) is not None:
        return _EXPERIMENT_ORIGINS.get(kind, ORIGIN_FIT)
    if duty not in ("space", "both"):
        return ORIGIN_HOLD if duty is None else ORIGIN_GATE
    if boost_on:
        return ORIGIN_BOOST
    if run is None or not run.running:
        return ORIGIN_PLAN
    held_start = utc_elapsed_seconds(now, run.start) < FEEDBACK_START_HOLD.total_seconds()
    return ORIGIN_FEEDBACK_START if held_start else ORIGIN_FEEDBACK


def _experiment_kind(inp: ArbiterInputs) -> str | None:
    """The kind the experiment's action names (``sysid.KIND_*``; none is the fit's), ``None`` for any other action."""
    action = inp.action or {}
    if action.get("mode") != "system_identification":
        return None
    return str(action.get("kind") or "")


def _hold_sweep(held: ArbiterState, inp: ArbiterInputs) -> None:
    """Through a power-response sweep, hold the floor its levels map on.

    Read once, at the sweep's first pass, so every level maps to one set-point
    however the water warms under it (``dev/audit/harnesses/draw_map_sweep.py``,
    ``yield``). Any pass whose action is not a sweep's forgets it, so a sweep
    that ended leaves no set-point in force.
    """
    if _experiment_kind(inp) != KIND_SWEEP:
        held.sweep_floor_c = None
    elif held.sweep_floor_c is None:
        held.sweep_floor_c = _floor_on_c(inp, _flow_inlet_c(inp))


def sweep_band_k(inp: ArbiterInputs) -> float | None:
    """The heating ceiling less the floor set-point a level maps on now, K;
    ``None`` where no flow set-point is driven. What ``sysid`` gates a sweep on."""
    if not flow_setpoint_driven(inp.config):
        return None
    return _heat_ceiling_c(inp.config) - _floor_on_c(inp, _flow_inlet_c(inp))


def _note_served(held: ArbiterState, inp: ArbiterInputs, served: str | None, now: datetime) -> None:
    """Hand :func:`flow_anchor.note` this commanding pass: its duty, its inlet and its metered power."""
    held.served = flow_anchor.note(
        held.served, served, now, FEEDBACK_START_HOLD, _flow_inlet_c(inp), finite_float(inp.measured_power_kw), ran_kw(inp))


def _settle(held: ArbiterState | None, inp: ArbiterInputs) -> flow_anchor.Served | None:
    """The served record a heating floor settles on: none with no record (an indoor set-point), on a
    return target (I4) or while an experiment commands the level (I6), whose fit owns its level map."""
    return None if held is None or _return_unit(inp.config) or _experiment_kw(inp) is not None else held.served


def _note_pass(held: ArbiterState, inp: ArbiterInputs, duty: str | None, boosted: bool, now: datetime) -> None:
    """Record this Control pass on ``held`` (a frost hold's as ``idle``) and its swap log; hand it to ``inp.draw``."""
    held.last_pass = _pass_record(held, inp, "idle" if held.frost_holding else duty, boosted, now)
    draw_range.note_pass(inp.draw, held.last_pass)
    held.swaps.take(_settle(held, inp), held.last_pass, FEEDBACK_START_HOLD)


def _pass_record(held: ArbiterState, inp: ArbiterInputs, duty: str | None, boosted: bool, now: datetime) -> draw_range.PassRecord | None:
    """This Control pass as ``draw_range`` keeps it, or ``None`` where no
    flow set-point is held (:func:`_flow_command`). ``boosted``: :func:`_boosted`."""
    command = _flow_command(inp, held)
    if command is None:
        return None
    m = _map_inputs(inp, now, boosted, held.sweep_floor_c, _settle(held, inp))
    return draw_range.PassRecord(
        now, command.written_c, command.gate_c, command.ceiling_c, m.floor_c,
        m.level_kw, finite_float(m.low_kw), finite_float(m.high_kw), m.heat_c,
        _flow_inlet_c(inp), finite_float(inp.measured_power_kw),
        finite_float(getattr(inp.state, "outdoor_temperature", None)), duty,
        getattr(_slot_state(inp, "mode"), "state", None), defrost_interval(inp.defrosting),
        pass_origin(inp, duty, m.boost, held.feedback, now),
    )


def _disinfecting(inp: ArbiterInputs, duty: str | None) -> str | None:
    """A space-only step under a held disinfection or the pump's own charge (``pump_signals.own_charge``) is Heating + DHW."""
    return "both" if duty == "space" and (inp.disinfecting or pump_signals.own_charge(
        _reader(inp.hass, inp.config), getattr(inp.params, "dhw_enabled", True))) else duty


def _mode_for(inp: ArbiterInputs, duty: str | None) -> str | None:
    """The mode row of the module table for ``duty``, as the pass's select offers it.

    Idle writes no mode. The mode last written served the duty that just
    finished, whose thermostat the plan has just satisfied, so it is the one
    least likely to start anything; Heating + DHW would arm both thermostats
    the plan kept off, and the other single duty arms the one it did not just
    satisfy. The DHW-only lease keeps counting across idle (``_leased``).
    A single duty the select does not offer is Heating + DHW, where offered.
    """
    mode_state, duty = _slot_state(inp, "mode"), _disinfecting(inp, duty)
    if duty == "idle" or cooling_mode(inp):
        return None
    single = {"space": pump_mode.MODE_HEAT, "dhw": pump_mode.MODE_DHW}.get(duty or "")
    if single is not None and pump_mode.option_for(mode_state, single):
        return single
    return pump_mode.MODE_HEAT_DHW if pump_mode.option_for(mode_state, pump_mode.MODE_HEAT_DHW) else None


def dhw_gated(coord: Any, reading: float | None) -> bool:
    """Whether ``reading`` is the arbiter's own hot-water write, still as written.

    Its gate and its everyday set-point alike: the arbiter writes a cycle's
    temperature itself on a cycle step (``_dhw_write``), so its own write is
    a step decision, never the pump's set-point below the disinfection floor.
    A record exists only while the arbiter controls the pump (``_forget``).
    """
    written = state_for(coord).written.get("dhw_setpoint")
    return not (reading is None or written is None or _differs("dhw_setpoint", reading, written[0]))


def _planned_duty(coord: Any, inp: ArbiterInputs, now: datetime) -> str | None:
    """The duty to serve now, or ``None`` for the baseline.

    A boost adds its duty to the plan's step, not the baseline (tvofi,
    2026-09-27): Heating + DHW would hand the other duty to the pump's own
    thermostat for the boost's window, and when that duty runs is the
    plan's. So Boost Space Heating is heating only, DHW boost hot water
    only (leased like any), and ``both`` where the step or the other boost
    wants the other duty too. Comfort and boost: ``manual_plan.fixed_duty``.
    """
    if inp.mode in (MODE_BOOST, MODE_COMFORT):
        return manual_plan.fixed_duty(inp.mode, inp.action)
    if inp.mode not in (MODE_AUTO, MODE_ECONOMY):
        return None
    experiment = _experiment_kw(inp)
    if experiment is not None:
        return _experiment_duty(inp, experiment)
    held = boost.held_for(coord)
    result = None if inp.plan_stale else inp.plan
    duty = None if result is None else step_duty(result, now)
    space = held.active(boost.CHANNEL_SPACE, now)
    dhw = held.active(boost.CHANNEL_DHW, now)
    if not (space or dhw):
        return duty
    space = space or duty in ("space", "both")
    dhw = dhw or duty in ("dhw", "both")
    return "both" if space and dhw else "space" if space else "dhw"


def _experiment_duty(inp: ArbiterInputs, experiment_kw: float) -> str:
    """The duty an experiment's pass serves.

    Its own step, by the rule that books its ``heat_pump_on``: heating while
    it injects, the gate while it does not. Space only -- a hot-water charge
    would share the meter. A sweep runs for hours, so it alone stands down
    for a pass on which the pump's own tank thermostat would start a charge
    (:func:`_sweep_tank_cold`).
    """
    return "dhw" if _sweep_tank_cold(inp) else ("space" if planned_draw_runs(experiment_kw) else "idle")


def _sweep_tank_cold(inp: ArbiterInputs) -> bool:
    """A sweep's pass with the tank below the pump's hot-water start
    temperature (:func:`_dhw_start_below_c`; never with none read)."""
    tank, below = finite_float(getattr(inp.state, "dhw_temperature", None)), _dhw_start_below_c(inp)
    return _experiment_kind(inp) == KIND_SWEEP and tank is not None and below is not None and tank < below


def block_cold_lease(inp: ArbiterInputs, now: datetime, room_k: float = 0.0, outdoor_k: float = 0.0) -> bool:
    """Whether the cold rail would hand space heat back: outdoor below :data:`COLD_RAIL_C`
    and :func:`_below_plan`, without :func:`_leased`'s timer, so a block cannot keep space heat off on a missing reading.
    The ``_k`` margins raise both: the resume test of ``boost.hold_off``."""
    outdoor = getattr(inp.state, "outdoor_temperature", None)
    if outdoor is None or float(outdoor) >= COLD_RAIL_C + outdoor_k:
        return False
    return _below_plan(inp, None if inp.plan_stale else inp.plan, now, room_k)


def _below_plan(inp: ArbiterInputs, plan: Any, now: datetime, room_k: float = 0.0) -> bool:
    """The room under ``plan``'s set-point plus ``room_k`` for this step; an unknown room or plan counts as under."""
    room, planned = inp.room_c(), _planned_room(plan, now)
    return room is None or planned is None or float(room) < float(planned) + room_k


def ran_kw(inp: ArbiterInputs) -> float:
    """The MEASURED draw above which this step's ledger row counts a run.

    The meter's question, owned by ``draw_range.meter_on_kw`` and not the
    plan's: this reads the pass's measured draw
    (``ArbiterInputs.measured_power_kw``), so half the modulation floor,
    raised over the learned idle draw of ``ArbiterInputs.draw``, is the right
    separator, and the plan's own running rule (which the duty above takes)
    would count a standby draw as a run.
    """
    return draw_range.meter_on_kw(inp.draw, inp.thermal.params)


def _leased(inp: ArbiterInputs, held: ArbiterState, served: str | None, now: datetime) -> str | None:
    """``served`` (a both step's hot-water leg counts), or ``None`` once a hot-water-only stretch :func:`_lapsed`.
    An idle step keeps whatever mode is on the pump, so it keeps counting."""
    if served != "dhw" and (served != "idle" or held.dhw_since is None):
        held.dhw_since = None
        return served
    held.dhw_since = held.dhw_since or now
    return None if _lapsed(inp, held, now) else served


def _lapsed(inp: ArbiterInputs, held: ArbiterState, now: datetime) -> bool:
    """Whether the hot-water-only stretch has outlived its lease with the room under the plan. A
    comfort or boost pin has no plan to lapse to; ``judge_now`` releases it."""
    if held.dhw_since is None:
        return False
    cap = COLD_LEASE_MINUTES if float(inp.state.outdoor_temperature) < COLD_RAIL_C else LEASE_MINUTES
    return (utc_elapsed_seconds(now, held.dhw_since) > cap * 60.0
            and not manual_plan.space_held(inp.mode, inp.action) and _below_plan(inp, inp.plan, now))


def _differs(slot: str, observed: Any, value: Any) -> bool:
    """``observed`` is the select's state for the mode, degC for a set-point."""
    if slot in _NIGHT_KEYS:
        if observed is None or value is None:
            return False
        return int(observed) != int(value)
    if slot == "mode":
        return bool(pump_mode.resolve(observed) != value)
    if slot == "silent":
        return bool(observed is not value)
    if observed is None or value is None:
        return False
    return bool(abs(observed - value) > SETPOINT_TOLERANCE)


def _observed(inp: ArbiterInputs, slot: str) -> Any:
    """The reading, or ``None`` when there is none: an unavailable select is not a mode."""
    entity = _slot_entity(inp.config, slot)
    raw = getattr(inp.hass.states.get(entity) if entity else None, "state", None)
    if slot in _NIGHT_KEYS:
        if raw is None:
            return None
        try:
            return int(round(float(raw)))
        except (TypeError, ValueError, OverflowError):
            return None
    if slot == "mode":
        return raw if pump_mode.resolve(raw) is not None else None
    if slot == "silent":
        return None if raw is None else parse_bool(raw)
    return read_setpoint(inp.hass, entity)


def hold(coord: Any, now: datetime) -> None:
    """Drop the record of every slot the pump does not hold, so it is rewritten.

    The first differing reading is rewritten at once; one that still differs
    after that rewrite is warned about and retried every few minutes. Until the pump :func:`_settled` none is a miss.
    """
    held = state_for(coord)
    inp = coord.arbiter_inputs()
    settled = _settled(inp, now)
    _send_again(held, inp, settled, now)
    for slot, (value, at) in list(held.written.items()):
        observed = _observed(inp, slot)
        if not settled or observed is None or utc_elapsed_seconds(now, at) < ECHO_GRACE_S:
            continue
        if not _differs(slot, observed, value) or _clamp_cut(held, slot, value, observed, at):
            held.misses.pop(slot, None)
            _note_taken(held, slot, value)
            if held.retry.pop(slot, None) is not None and not held.retry:
                issues.clear_issue(coord.hass, ISSUE_IGNORED, inp.entry_id)
            continue
        del held.written[slot]
        held.misses[slot] = held.misses.get(slot, 0) + 1
        if held.misses[slot] > 1:
            entity = _slot_entity(inp.config, slot)
            _not_held(inp, held, slot, {"entity": str(entity), "observed": str(observed), "value": str(value)}, now)


def _note_taken(held: ArbiterState, slot: str, value: Any) -> None:
    """A space write sent as the pump woke is held: a later other reading is a person's edit (:func:`_edited`)."""
    if slot == "space_setpoint" and held.space_waking:
        held.space_before, held.space_waking = value, False


def _send_again(held: ArbiterState, inp: ArbiterInputs, settled: bool, now: datetime) -> None:
    """On a pump that wakes: drop, once and uncounted, each record from before the switch-on that reads otherwise."""
    age = switch_age(supply_switch(inp), now) if supply_on(inp) and not settled else None
    for slot, (value, at) in list(held.written.items()):
        observed = _observed(inp, slot)
        if age is not None and observed is not None and _differs(slot, observed, value) \
                and utc_elapsed_seconds(now, at) > max(age.total_seconds(), ECHO_GRACE_S):
            del held.written[slot]
            if slot == "space_setpoint":
                held.dropped[slot] = value  # still the arbiter's own last write (:func:`_arm_space`)


def _edited(held: ArbiterState, observed: float, now: datetime) -> bool:
    """The space reading is a person's edit, read before :func:`hold` rewrites it.

    One that differs from the arbiter's write after the grace, on the first
    miss (a second is a write the pump does not take), and not what the
    entity read when the write was sent (a refused write falls back to that),
    that reading known: after a restart or a power cycle (the pump's own
    reset) nothing is adopted. Nor is the controller's cut of a loop write
    (:func:`_cut_of`), which :func:`hold` adopts as the loop's bound.
    """
    record, before = held.written.get("space_setpoint"), held.space_before
    return record is not None and before is not None \
        and utc_elapsed_seconds(now, record[1]) >= ECHO_GRACE_S \
        and not held.misses.get("space_setpoint") \
        and _differs("space_setpoint", observed, record[0]) \
        and _differs("space_setpoint", observed, before) \
        and not _cut_of(held.feedback, record[0], observed)


def _not_held(inp: ArbiterInputs, held: ArbiterState, slot: str, seen: dict[str, str], now: datetime) -> None:
    """A rewrite did not hold either: warn, and send it again in a few minutes (#3798: ``seen`` fills the repair)."""
    held.retry[slot] = utc_shift(now, timedelta(minutes=RETRY_MINUTES))
    _LOGGER.warning("Pump duty: the pump does not hold a write, %s: %s (set by the optimizer: %s); retrying",
                    seen["entity"], seen["observed"], seen["value"])
    issues.create_issue(
        inp.hass,
        DOMAIN,
        ISSUE_IGNORED,
        inp.entry_id,
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ISSUE_IGNORED,
        translation_placeholders=seen,
    )


def _forget(held: ArbiterState) -> None:
    """Let go of the pump: every record goes, the hot-water lease too, but the arbiter's own last space write.

    That value stays on ``held.dropped`` until a restore replaces it on the
    entity (:func:`_space_restored`): with no baseline armed, Off writes
    nothing there, so the entity still reads the optimizer's number, and the
    arm after On must not capture it as the person's (:func:`_arm_space`).
    """
    own = _own_space_write(held)
    held.written, held.misses, held.retry, held.space_before, held.dhw_since = {}, {}, {}, None, None
    held.dropped = {} if own is None else {"space_setpoint": own}


def _own_space_write(held: ArbiterState) -> Any:
    """The arbiter's own last space write, or ``None``: its record, else the
    one a loop move dropped to be sent (:func:`_note_sent`), which
    ``held.dropped`` keeps across the run's end and an Off (:func:`_forget`)."""
    record = held.written.get("space_setpoint")
    return record[0] if record is not None else held.dropped.get("space_setpoint")


def _service(slot: str, state: Any, value: Any) -> tuple[str, dict[str, Any]] | None:
    """The service and its data that write ``value`` to ``slot``; ``None`` for a set-point (``inputs.write_setpoint_c``)."""
    if slot == "mode":
        return "select_option", {"option": pump_mode.option_for(state, value)}
    if slot == "silent":
        return ("turn_on" if value else "turn_off"), {}
    if slot in _NIGHT_KEYS:
        return "set_value", {"value": value}
    return None


async def _write(
    coord: Any, inp: ArbiterInputs, slot: str, value: Any, now: datetime, command: PumpCommand | None = None,
    *, release: bool = False, reason: str = "step",
) -> bool:
    """Send one slot's value if changed; False while still owed (``release`` arms nothing; ``reason`` feeds ``_report_write``)."""
    held = state_for(coord)
    entity = _slot_entity(inp.config, slot)
    state = inp.hass.states.get(entity) if entity else None
    # A night register's value on its entity's step: the record is the value sent (#3783).
    value = int(on_entity_grid(inp.hass, entity, value)) if entity and value is not None and slot in _NIGHT_KEYS else value
    recorded = held.written.get(slot)
    if value is None or entity is None or (recorded and not _differs(slot, recorded[0], value)):
        return True
    if not delivers_to(state):
        return not release  # a step skips an unavailable entity; a release still owes it (D16-k3-2)
    key = f"arbiter_write:{slot}"
    async with off_restore.writing(inp.hass, coord.entry, CONSUMER if slot == "space_setpoint" else ROW):  # one unit
        if await _held_back(inp, coord.entry, held, slot, entity, now, release):
            return slot not in held.retry
        service = _service(slot, state, value)
        try:
            if service is None:
                await write_setpoint_c(coord.hass, entity, value)
            else:
                await inp.hass.services.async_call(
                    entity.split(".", 1)[0], service[0], {"entity_id": entity, **service[1]}, blocking=True,
                )
        except Exception as err:  # noqa: BLE001 - retried on the next tick
            log_held(coord.entry, key, True, "Pump duty: writing %s to %s failed: %s", value, entity, err)
            return False
        log_held(coord.entry, key, False)
        held.written[slot] = (value, now)
    _report_write(duty_switch.record_for(coord), boost.held_for(coord), held, inp, slot, recorded, now, command,
                  "release" if release else reason)
    await _persist(coord)
    return True


def _reads_below(reading: Any, setpoint: Any) -> bool:
    """Whether a reading is known and under its known set-point: the duty has demand."""
    return reading is not None and setpoint is not None and float(reading) < float(setpoint)


def _report_write(
    learner: Any, boosts: Any, held: ArbiterState, inp: ArbiterInputs, slot: str,
    replaced: tuple[Any, datetime] | None, now: datetime, command: PumpCommand | None, reason: str = "step",
) -> None:
    """Tell the duty ledger (``reason``, :func:`duty_ledger.note_write`) and
    ``duty_switch`` of a landed mode write, the latter with its gates.

    Every mode write lands in :func:`_write`, a re-send after :func:`hold`
    dropped the record included (``replaced`` is then ``None``). The space
    set-point is the command's, written right after the mode: the one the
    controller judges the heating request on, and handed on only where it is
    a water temperature (:func:`_flow_unit`), never an indoor unit's room one. The source leg's age is the
    replaced mode record's; ``dhw_since`` is already reset on the pass that
    leaves hot water.
    """
    if slot != "mode":
        return
    context, mode = _switch_context(boosts, held, inp, now), held.written["mode"][0]
    duty_ledger.note_write(held, now, slot, str(_slot_entity(inp.config, slot)), mode, reason)
    target = pump_mode.SINGLE_DUTY.get(mode)
    if command is not None and target is not None and inp.plan is not None:
        room, tank = inp.room_c(), getattr(inp.state, "dhw_temperature", None)  # a stand-in house is no demand
        planned = _planned_room(inp.plan, now)
        context = replace(
            context,
            inlet_c=_flow_inlet_c(inp), water_setpoint_c=command.space_setpoint if _flow_unit(inp.config) else None,
            source_leg_s=utc_elapsed_seconds(now, replaced[1]) if replaced else None,
            target_demand=_reads_below(room, planned) if target == "space" else _reads_below(tank, inp.params.dhw_setpoint),
            plan_stays=all(step_duty(inp.plan, at) in (target, "both")
                           for at in (now, utc_shift(now, timedelta(seconds=duty_switch.STOP_WINDOW_S)))),
        )
    duty_switch.note_mode_write(learner, now, replaced[0] if replaced else None, mode, context)


def _lit(inp: ArbiterInputs, *keys: str) -> bool:
    """Whether any of the configured flag entities ``keys`` reads on, fresh."""
    reader = _reader(inp.hass, inp.config)
    return any(reading.ok and bool(reading.flag) for reading in map(reader.read_bool, keys))


def _switch_context(boosts: Any, held: ArbiterState, inp: ArbiterInputs, now: datetime) -> duty_switch.SwitchContext:
    """This pass's readings that ``duty_switch`` judges a duty switch by."""
    mode = held.written.get("mode")
    return duty_switch.SwitchContext(
        supply_on=not _pump_off(inp, held),
        plan_control=inp.mode in (MODE_AUTO, MODE_ECONOMY) and duty_mode(inp.config) == DUTY_CONTROL,
        defrosting=bool(defrost_interval(inp.defrosting)) or _lit(inp, CONF_HEAT_PUMP_DEFROST_ENTITY),
        disinfecting=bool(inp.disinfecting),
        boost_held=any(boosts.active(c, now) for c in (boost.CHANNEL_SPACE, boost.CHANNEL_DHW)),
        electric_heat=_lit(inp, CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY),
        fault=_lit(inp, CONF_HEAT_PUMP_FAULT_ENTITY),
        loop_moved=held.feedback is not None and held.feedback.sent_c is not None,
        mode_written_at=mode[1] if mode else None,
        last_write_at=max((at for _value, at in held.written.values()), default=None),
        **duty_switch.approach_inputs(_reader(inp.hass, inp.config), inp.params),
    )


async def _adopt(inp: ArbiterInputs, entry: Any, held: ArbiterState, now: datetime) -> None:
    """A space set-point a person set (:func:`_edited`), on a pump that has :func:`_settled`, becomes the baseline off restores."""
    entity = _entities(inp.config)["space_setpoint"]
    edit = _observed(inp, "space_setpoint")
    if edit is None or not _settled(inp, now) or not _edited(held, edit, now):
        return
    # Off writes the baseline back, so it is the edit inside the entity's own range, on its step
    # (#3402's bound at adoption). A reading implies a state, so _bounded answers a number.
    baseline = cast(float, _bounded(inp, "space_setpoint", edit))
    if await off_restore.async_rebaseline(inp.hass, entry, CONSUMER, entity, baseline):
        _LOGGER.info("Pump duty: %s was set to %s by hand; turning the optimizer off restores %s",
                     entity, edit, baseline)


async def _held_back(
    inp: ArbiterInputs, entry: Any, held: ArbiterState, slot: str, entity: str, now: datetime,
    release: bool = False,
) -> bool:
    """A write that differs but is not sent this pass: its retry is not due, the
    mode slot is read-only (D12-s2-02), or its off restore is not armed."""
    if slot in held.retry and utc_elapsed_seconds(now, held.retry[slot]) < 0:
        return True
    if slot == "mode" and entity.split(".", 1)[0] not in pump_mode.WRITABLE_DOMAINS:
        return True
    if slot == "space_setpoint":
        return not await _arm_space(inp, entry, held, entity, now)
    return not (release or await off_restore.async_arm(inp.hass, entry, inp.config, ROW))


async def _arm_space(inp: ArbiterInputs, entry: Any, held: ArbiterState, entity: str, now: datetime) -> bool:
    """Arm the off restore before a space write; False holds the write.

    The first arm captures the entity's reading as the baseline off restores (:mod:`off_restore`), but
    never the arbiter's own last write, from before this restore existed: the baseline row's space target
    is captured in its place and the write is sent (R10-HOTFIX-FLOW-SETPOINT-STUCK). Nor a reading taken
    before the pump :func:`_settled`, unless it has left the number read while off: the write waits, and
    the reading's change or the next tick starts a pass.
    """
    armed = await off_restore.async_armed_entry(inp.hass, entry, CONSUMER)
    first, settled = armed is None or armed["entity_id"] != entity, _settled(inp, now)
    reading = read_setpoint(inp.hass, entity)
    awake = settled or (supply_on(inp) and held.space_off is not None and _differs("space_setpoint", reading, held.space_off))
    if first and not awake:
        return False
    last = _own_space_write(held)
    own = first and last is not None and reading is not None and not _differs("space_setpoint", reading, last)
    baseline = None
    if own:
        baseline = _space_target(inp, inp.plan, now, None, boosted=False)
        _LOGGER.info("Pump duty: %s reads %s, the optimizer's own last write; turning the "
                     "optimizer off restores %s instead", entity, reading, baseline)
    held.space_before, held.space_waking = reading if settled else None, not settled
    return await off_restore.async_arm(inp.hass, entry, inp.config, CONSUMER, baseline_c=baseline)


async def _command(
    coord: Any, inp: ArbiterInputs, command: PumpCommand, now: datetime, *, release: bool = False,
) -> bool:
    """Write the row's slots; False while one of them is still owed."""
    done = True
    for slot in _SLOTS:
        done = await _write(coord, inp, slot, getattr(command, slot), now, command, release=release) and done
    return done


async def _write_night_schedule(coord: Any, inp: ArbiterInputs, now: datetime) -> None:
    """Hold the GCHV night-mode start/end for the next silent window (#1913).

    Off windows write nothing extra (D1). start==end is not a documented disable, so a daytime pass
    still holds tonight's window. At most the four numbers, and only when the window changes.
    """
    held = state_for(coord)
    spec = EntryConfig.from_mapping(inp.config).quiet_silent_windows
    if not spec or not quiet_windows.gchv_schedule_ready(
        inp.config, inp.hass.states.get
    ):
        for slot in _NIGHT_SLOTS:
            held.written.pop(slot, None)
        return
    nxt = quiet_windows.next_gchv_window(now, spec)
    if nxt is None:
        return
    start, end = quiet_windows.wall_clock(nxt[0]), quiet_windows.wall_clock(nxt[1])
    if start == end:
        return
    for slot, value in zip(_NIGHT_SLOTS, (*start, *end)):  # start hour, start minute, end hour, end minute
        if slot not in held.written and slot not in held.night_before and (before := _observed(inp, slot)) is not None:
            held.night_before[slot] = before  # the register's own value (D16-s3-01)
        await _write(coord, inp, slot, value, now)


def _observe(held: ArbiterState, inp: ArbiterInputs, duty: str | None, now: datetime,
             faulted: bool = False, dropped: bool = False) -> dict[str, Any] | None:
    """Fold this pass into the step ledger (:func:`duty_ledger.observe`) with what it read. A lapsed lease is the
    baseline, but a step of a ``dropped`` run (:func:`_effective`) stays the booked one: it reads ``not-startable``."""
    power, entities = inp.measured_power_kw, _entities(inp.config)
    echo = pump_mode.resolve(getattr(_slot_state(inp, "mode"), "state", None)) == pump_mode.MODE_DHW
    evidence = duty_ledger.dhw_evidence(pump_signals.read_duty(_reader(inp.hass, inp.config))[0],
                                        read_dhw_running(inp.hass, entities["dhw_setpoint"]), echo,
                                        reads_back(inp.hass, entities["mode"]))
    planned = None if not dropped and duty in ("dhw", "idle") and _lapsed(inp, held, now) else duty
    return duty_ledger.observe(held, inp, planned, now, ran=None if power is None else float(power) >= ran_kw(inp),
                               dhw_mode=evidence, dhw_echo=echo, start_below=_dhw_start_below_c(inp),
                               faulted=faulted, frost=held.frost_holding)


async def _save_closed_row(held: ArbiterState, hass: Any, entry: HeatPumpOptimizerConfigEntry, row: dict[str, Any] | None) -> None:
    """A pass that closed a ledger ``row`` saves the record and tells the duty step sensor:
    one save per step, Observe included, as it is awaited ahead of the duty mode's return."""
    if row is not None:
        await arbiter_record.persist_record(held, store_of(hass, entry.entry_id), entry)
        async_dispatcher_send(hass, DUTY_STEP_SIGNAL.format(entry.entry_id))


def _dhw_gate_c(inp: ArbiterInputs) -> float:
    """The tank set-point that asks no charge, °C: no hotter than the tank plus its read start
    hysteresis (D16-s1-02); :data:`DHW_GATE_C` with no tank reading."""
    tank = finite_float(getattr(inp.state, "dhw_temperature", None))
    hysteresis = finite_float(getattr(inp.state, "dhw_start_hysteresis_k", None)) or 0.0
    return DHW_GATE_C if tank is None else min(DHW_GATE_C, tank + hysteresis)


def _dhw_start_below_c(inp: ArbiterInputs) -> float | None:
    """The tank temperature under which the pump starts this step's charge, °C: :func:`_dhw_target` less the
    pump's hot-water start hysteresis (``thermal_model.dhw_start_below_c``); ``None`` with none read."""
    hysteresis = getattr(inp.state, "dhw_start_hysteresis_k", None)
    return None if hysteresis is None else dhw_start_below_c(_dhw_target(inp), hysteresis)


async def apply(coord: Any, now: datetime | None = None) -> None:
    """One arbitration pass; safe to call from the cycle and from the tick."""
    now = now or dt_util.now()
    held = state_for(coord)
    inp = coord.arbiter_inputs()
    faulted = fault_hold.consult(coord.entry, inp, now)  # every install, duty off too
    mode = duty_mode(inp.config)
    duty_switch.drop_run(duty_switch.record_for(coord), mode == DUTY_CONTROL)
    if mode == DUTY_OFF:
        release_listeners(coord)
        return
    async with held.lock:
        await _load(coord)
        inp = coord.arbiter_inputs()
        if inp.entry_released:
            return  # queued before the unload: arm and write nothing (D1-s3-02)
        _listen(coord)
        await _arbitrate(coord, held, inp, mode, now, faulted)


async def _arbitrate(coord: Any, held: ArbiterState, inp: ArbiterInputs, mode: str, now: datetime,
                     faulted: bool = False) -> None:
    if not _controls(inp):
        # Off writes nothing here: off_restore writes ROW and CONSUMER back at the mode
        # change and from the cycle until they land (tvofi, 2026-11-15); what is left
        # of the record is dropped here.
        if held.written or held.retry or held.space_before is not None:
            # A pending retry dies with control, and so does its warning.
            _forget(held)
            issues.clear_issue(coord.hass, ISSUE_IGNORED, inp.entry_id)
            await _persist(coord)
        if inp.mode == MODE_OFF:
            return
    rec = duty_switch.record_for(coord)
    booked = replace(inp, leg_rule=duty_switch.leg_rule(rec, EntryConfig.from_mapping(inp.config)))
    inp = _effective(rec, boost.held_for(coord), booked, now) if mode == DUTY_CONTROL else booked
    duty = _step_duty(coord, inp, now)
    closed = _observe(held, booked, _step_duty(coord, booked, now), now, faulted, dropped=inp is not booked)
    await _save_closed_row(held, coord.hass, coord.entry, closed)
    await duty_switch.note_pass(rec, now, _switch_context(boost.held_for(coord), held, inp, now))
    if mode != DUTY_CONTROL or _pump_off(inp, held) or _fault_stands(inp, held, faulted):
        return
    await _adopt(inp, coord.entry, held, now)
    hold(coord, now)
    served = _served(coord, inp, duty, now)
    _hold_sweep(held, inp)
    _note_served(held, inp, served, now)
    await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
    boosted = _boosted(coord, inp, now)
    _note_pass(held, inp, served, boosted, now)
    await _write_night_schedule(coord, inp, now)


def _fault_stands(inp: ArbiterInputs, held: ArbiterState, faulted: bool) -> bool:
    """Whether a latched fault suspends this pass (:mod:`fault_hold`).

    Nothing is compared or written. As in :func:`_pump_off`, the space reading is forgotten, so a reset the
    fault left is never adopted as a person's edit; a pending retry dies with its warning.
    """
    if faulted:
        held.space_before = None
        held.retry.clear()
        issues.clear_issue(inp.hass, ISSUE_IGNORED, inp.entry_id)
    return faulted


def _step_duty(coord: Any, inp: ArbiterInputs, now: datetime) -> str | None:
    """The step's duty after the block: what :func:`_served` splits and leases."""
    return boost.unblocked(boost.held_for(coord), _planned_duty(coord, inp, now), now)


def _served(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) -> str | None:
    """The duty this pass serves: a both step's share, its block dropped again; a frost
    hold is space past any block (it protects the unit); a sweep's hot-water stand-down keeps ``duty`` (#3859).
    The hot-water lease runs on that served duty, its expiry blocked again."""
    held, blocks = state_for(coord), boost.held_for(coord)
    if held.frost_holding:
        return _leased(inp, held, "space", now)
    share = boost.unblocked(blocks, duty if _sweep_tank_cold(inp) else _share(coord, inp, duty, now), now)
    return boost.unblocked(blocks, _leased(inp, held, share, now), now)


async def _lead_mode(coord: Any, on: bool) -> None:
    """On a switch-on, write the step's mode while the switch still reads off (#3420, part E).

    A pass writes nothing while the switch reads off (:func:`_pump_off`), so
    without this the pump starts in the last duty. Only the mode: the
    set-points the pump reports while off are its own, and the pass the
    switch-on itself starts (:func:`_listen`) compares and writes them. A failed write is
    logged by :func:`_write` and holds nothing: the switch follows at once.
    A mode the select reads unlike the record is written again.
    """
    now, held = dt_util.now(), state_for(coord)
    if not on or duty_mode(coord.arbiter_inputs().config) != DUTY_CONTROL:
        return
    async with held.lock:
        await _load(coord)
        inp = coord.arbiter_inputs()
        if inp.entry_released or inp.mode == MODE_OFF or not _pump_off(inp, held) or fault_hold.held(coord.entry):
            return
        inp = _effective(duty_switch.record_for(coord), boost.held_for(coord), inp, now)
        served = _served(coord, inp, _step_duty(coord, inp, now), now)
        # A select moved while off drops the record; an unreadable one keeps it (D16-s2-03).
        observed, recorded = _observed(inp, "mode"), held.written.get("mode")
        if observed is not None and recorded is not None and _differs("mode", observed, recorded[0]):
            del held.written["mode"]
        await _write(coord, inp, "mode", _row_mode(coord, inp, served, now), now, reason="lead")


def _effective(rec: Any, held: Any, inp: ArbiterInputs, now: datetime) -> ArbiterInputs:
    """``inp`` on the plan the pump can serve: a hot-water run it would not start is zero to its end.

    The one place a run is judged (``duty_switch.run_open``), on the install's ``duty_switch``
    record ``rec`` and boosts ``held``. A boost, a disinfection, an experiment and a plan
    that does not speak keep ``inp``, and a run judged closed is served there, so that judgement goes.
    """
    below = _dhw_start_below_c(inp)
    tank = duty_switch.note_charge(rec, _reader(inp.hass, inp.config), _entities(inp.config), getattr(inp.params, "combi_tank_active", False),
                                   supply_on(inp) is False, below, _dhw_target(inp))
    i = _covering_step(inp, now) if _plan_speaks(inp) else None
    dhw = list(getattr(inp.plan, "dhw_power_schedule", None) or [])
    if i is None or _disinfection_step(inp) or held.active(boost.CHANNEL_DHW, now) or held.active(boost.CHANNEL_SPACE, now) or i >= len(dhw):
        duty_switch.forget_closed(rec)
        return inp
    if duty_switch.run_open(rec, inp.plan.timestamps[i], dhw[i], tank, below):
        return inp
    plan = copy.copy(inp.plan)
    plan.dhw_power_schedule = dhw_start.without_run(dhw, i)
    return replace(inp, plan=plan)


def served_kw(coord: Any, split: tuple[float, float]) -> float:
    """``split``'s draw, kW, less the hot water of a run Control does not serve (:func:`_effective`)."""
    inp = coord.arbiter_inputs()
    served = duty_mode(inp.config) != DUTY_CONTROL or _effective(
        duty_switch.record_for(coord), boost.held_for(coord), inp, dt_util.now()) is inp
    return split[0] + (split[1] if served else 0.0)


def _share(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) -> str | None:
    """The duty the plan step serves now: ``duty_switch.served_leg``, its legs and minimum legs.

    Hot water goes first unless ``duty_switch`` has learned that only the
    switch from hot water to heating stops the compressor; the order, and
    whether the first duty keeps the whole step, is its latched decision.

    Heating + DHW leaves the split to the pump's own two thermostats (tvofi,
    2026-09-27). The share is the step's hot-water power over its total.
    A boost, block, disinfection hold or non-plan mode keeps ``duty`` (a sweep's stand-down: :func:`_served`).
    """
    held = boost.held_for(coord)
    i = plan_step_index(inp.plan, now)
    if (i is None or inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.disinfecting
            or any(held.active(c, now) or held.block_in_force(c, now) for c in (boost.CHANNEL_SPACE, boost.CHANNEL_DHW))):
        return duty
    return duty_switch.served_leg(
        duty_switch.record_for(coord), inp.plan, i, duty, now, EntryConfig.from_mapping(inp.config), PLAN_STEP_MINUTES,
        pump_signals.observed_duty(*pump_signals.read_duty(_reader(inp.hass, inp.config)), getattr(inp.params, "dhw_enabled", False)), late_min=_TICK.total_seconds() / 60.0)


def on_off_service(entity_id: str, on: bool) -> tuple[str, str]:
    """The ``(domain, service)`` that switches ``entity_id`` on or off (#1526).

    Routed by the target's own domain: Home Assistant resolves
    ``switch.turn_on`` only against ``switch.*`` entities, and the heat-pump
    slot also accepts ``input_boolean`` and ``climate`` targets.
    """
    return entity_id.split(".", 1)[0], "turn_on" if on else "turn_off"


async def _send_supply(hass: Any, entity_id: str, on: float) -> None:
    await hass.services.async_call(
        *on_off_service(entity_id, bool(on)), {"entity_id": entity_id}, blocking=True
    )


async def switch_supply(hass: Any, entry: Any, config: Any, entity_id: str, on: bool, reason: str) -> None:
    """Write the pump's power switch (one writer; off arms :data:`SUPPLY`; notes ``reason``); errors latched."""
    key = f"supply_write:{entity_id}"
    try:
        async with off_restore.writing(hass, entry, SUPPLY):  # armed and sent before any restore of it
            if await (off_restore.may_write(hass, entry) if on else off_restore.async_arm(hass, entry, config, SUPPLY)):
                await _send_supply(hass, entity_id, on)
                log_held(entry, key, False)
                if (coord := getattr(entry, "runtime_data", None)) is not None:
                    duty_ledger.note_write(state_for(coord), dt_util.now(), "supply", entity_id, bool(on), reason)
    except Exception as err:  # noqa: BLE001 -- the next cycle writes again
        log_held(entry, key, True, "Error toggling heat pump switch %s: %s", entity_id, err, exc_info=err)


async def write_supply(coord: Any, entity_id: str, on: bool, reason: str) -> None:
    """The cycle's and the step tick's switch write: the step's mode first.

    A switch-on (``on`` with the switch reading off) writes the mode the
    step owes ahead of it (:func:`_lead_mode`); every other write is
    :func:`switch_supply` alone, as before.
    """
    await _lead_mode(coord, on)
    await switch_supply(coord.hass, coord.entry, coord.arbiter_inputs().config, entity_id, on, reason)


def cooling_mode(inp: ArbiterInputs, signals: Any = None) -> Any:
    """The cooling mode the pump reads, or ``None``: the user's season, which no writer touches.

    The live select where it reads a known mode, else ``signals``, the cycle's
    last good reading across a dropout. Nothing writes Heating back over it.
    """
    live = pump_mode.capability(getattr(_slot_state(inp, "mode"), "state", None))
    mode = live if live.known else getattr(signals, "mode", live)
    return mode if mode.cooling else None


def step_supply(inp: ArbiterInputs, boosts: Any, now: datetime) -> bool | None:
    """The supply the plan commands for the step covering ``now``; ``None`` where the cycle's write is not the plan's:
    a non-plan mode, an experiment's override, a stale or missing plan, or an instant outside it. A full block
    (``boosts``, the coordinator's ``boost.BoostState``) is off, and a live boost on either channel is on.
    """
    if not _plan_speaks(inp):
        return None
    if boosts.full_block(now) or boosts.active(boost.CHANNEL_SPACE, now) or boosts.active(boost.CHANNEL_DHW, now):
        return not boosts.full_block(now)
    i = _covering_step(inp, now)
    return None if i is None else plan_step_runs(inp.plan, i)


def _covering_step(inp: ArbiterInputs, now: datetime) -> int | None:
    """The plan step covering ``now``, or ``None`` outside the plan or past its power schedule."""
    i = plan_step_index(inp.plan, now)
    return None if i is None or i >= len(inp.plan.power_schedule or ()) else i


def step_gate(inp: ArbiterInputs, now: datetime) -> bool:
    """The one gate of the step tick's halves: :func:`_plan_speaks` on a step :func:`_covering_step` reads."""
    return _plan_speaks(inp) and _covering_step(inp, now) is not None


def _plan_speaks(inp: ArbiterInputs) -> bool:
    """Auto or Economy on a fresh plan, no experiment's override."""
    if inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.plan_stale or inp.plan is None:
        return False
    return (inp.action or {}).get("mode") != "system_identification"


def stamp_step(held: ArbiterState, now: datetime) -> None:
    """The one cut stamps the step covering ``now``."""
    held.step_cut = plan_step_start(now)


def recut_late(held: ArbiterState, inputs: Callable[[], ArbiterInputs], recut: Callable[[], None], now: datetime) -> None:
    """Cut the action again where a step began since the cut: the solve's own tail (the experiment, the
    advisors) runs before the cycle writes, and step k-1's displace belongs to step k-1 (#4410)."""
    if held.step_cut is not None and held.step_cut != plan_step_start(now) and step_gate(inputs(), now):
        recut()


def cycle_supply(inp: ArbiterInputs, boosts: Any, on: bool, now: datetime | None = None) -> bool:
    """The cycle's supply: the plan's command for the step it is written in.

    A write ahead of the switch can cross a step boundary :func:`recut_late` did
    not see, and :func:`note_supply` stamps the switch with the step it lands in.
    ``on`` stands wherever :func:`step_supply` does not speak.
    """
    step = step_supply(inp, boosts, now or dt_util.now())
    return on if step is None else step


@dataclass(frozen=True)
class SupplyWiring:
    """What the step tick reads and writes through; built by :func:`note_supply`.

    The coordinator's ``arbiter_inputs`` builder, boost record and gated switch
    write, as ``early_cutoff`` takes them; they reach it, so :func:`release` drops this.
    """

    inputs: Callable[[], ArbiterInputs]
    boosts: Any
    write: Callable[[bool], Awaitable[None]]
    #: The entry's :meth:`~.entry_tasks.EntryTasks.run`, which an unload awaits.
    run: Callable[[Any], Awaitable[None]]
    #: Cut the action again for the step covering now, its boost overlay
    #: re-applied; called only where :func:`step_gate` holds.
    recut: Callable[[], None] = lambda: None
    #: The step-derived writers' one tail; returns whether a writer's rate
    #: limit refused a target that differs from its record.
    tail: Callable[..., Awaitable[bool]] | None = None


def note_supply(held: ArbiterState, wiring: SupplyWiring, on: bool, now: datetime | None = None) -> None:
    """Record the cycle's supply command for its step; arm the step tick once,
    on every install: its step half needs no supply switch.

    ``wiring.write`` is the coordinator's gated switch write, the cycle's
    own, so the tick passes the same cut-off hold and blocked-mode skip.
    """
    held.supply = (plan_step_start(now or dt_util.now()), on)
    if held.supply_unsub is not None:
        return
    inp, held.wiring = wiring.inputs(), wiring

    async def _tick(_now: Any = None) -> None:
        await wiring.run(supply_tick(held, wiring))

    held.supply_unsub = async_track_time_interval(inp.hass, _tick, _TICK)


async def supply_tick(held: ArbiterState, wiring: SupplyWiring, now: datetime | None = None) -> None:
    """At a step boundary, the step half (:func:`_step_writes`, every install, a
    new step or a pending target), then the supply half (a switch configured).
    A tick that finds a tail holding the lock returns, so ticks never queue.

    The cycle writes once per interval, so a step change would otherwise
    reach the pump up to one interval late (#2492). Only a change, a held write
    or one the cooling gate refused (``cooling_asked``) is written: an early
    cut-off holds until the next cycle, as ``early_cutoff`` documents.
    """
    now = now or dt_util.now()
    if held.tail_lock.locked():
        return  # the cycle's tail runs: the next minute decides again
    step = plan_step_start(now)
    if held.step_cut != step or held.step_pending:
        async with held.tail_lock:
            await _step_writes(held, wiring, now)
    if EntryConfig.from_mapping(wiring.inputs().config).heat_pump_switch_entity:
        await _supply_half(held, wiring, step, now)


async def _supply_half(held: ArbiterState, wiring: SupplyWiring, step: datetime, now: datetime) -> None:
    """Write the supply where the plan's command for ``step`` changes, or retry a held write."""
    retry = held.supply_held or held.cooling_asked
    if held.supply is None or (held.supply[0] == step and not retry):
        return
    inp = wiring.inputs()
    on = None if inp.entry_released else step_supply(inp, wiring.boosts, now)
    if on is None and held.supply_held and not inp.entry_released:
        on = _action_supply(inp)  # a held write the plan does not speak for
    if on is None:
        held.supply_held = False  # a held write dies with its command
        return
    last, held.supply = held.supply[1], (step, on)
    if on != last or retry:
        await wiring.write(on)


async def _step_writes(held: ArbiterState, wiring: SupplyWiring, now: datetime, **tail: Any) -> bool:
    """Under ``tail_lock``: where :func:`step_gate` holds, re-cut a new step's action and run the tail;
    stamp the step either way. False where the gate (a mode, a stale plan, an experiment, a released
    entry) refused: Off and a stale plan are the release's (D16-s2-01, D16-s2-02)."""
    step, inp = plan_step_start(now), wiring.inputs()
    run = wiring.tail if not inp.entry_released and step_gate(inp, now) else None
    if run is not None and held.step_cut != step:
        wiring.recut()
    held.step_cut = step
    await held.run_tail(run, **tail)
    return run is not None


async def step_transition(
    held: ArbiterState, publish: Callable[[], Awaitable[None]], reason: str, now: datetime | None = None,
) -> None:
    """A transition between ticks (the peak guard's): at a step the tick has not
    reached, its re-cut and tail under ``reason`` (class N-stale-step-actuation);
    else ``publish``."""
    now = now or dt_util.now()
    async with held.tail_lock:
        if held.wiring is None or held.step_cut == plan_step_start(now) \
                or not await _step_writes(held, held.wiring, now, reason=reason):
            await publish()


def _action_supply(inp: ArbiterInputs) -> bool | None:
    """The action's supply where the cycle would write it in a plan mode, or ``None``.

    The retry for a held write :func:`step_supply` gives no command for (an
    empty plan): a mode left, a stale plan or no action drops it, as the
    cycle would write nothing.
    """
    if inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.plan_stale or not inp.action:
        return None
    return bool(inp.action.get("heat_pump_on"))


def release_supply(held: ArbiterState) -> None:
    """Unload: drop the step tick; idempotent."""
    unsub, held.supply_unsub = held.supply_unsub, None
    if unsub is not None:
        unsub()


def supply_switch(inp: ArbiterInputs) -> Any:
    """The configured power switch's state object, or ``None``."""
    entity = EntryConfig.from_mapping(inp.config).heat_pump_switch_entity
    return inp.hass.states.get(entity) if entity else None


def supply_on(inp: ArbiterInputs) -> bool | None:
    """The configured power switch's reading: on, off, or ``None`` unreadable or unconfigured.

    The one reading of the slot, over each domain it accepts
    (``setup_slots.ASSIGNABLE_KEYS``): :func:`inputs.reads_on`.
    """
    entity = EntryConfig.from_mapping(inp.config).heat_pump_switch_entity
    return reads_on(getattr(supply_switch(inp), "state", None), entity)


def _settled(inp: ArbiterInputs, now: datetime) -> bool:
    """:func:`runs.supply_settled` of the supply switch; settled with none configured. Until then a set-point
    reading may be the number the pump reports while off: no edit, no miss, and a baseline only by :func:`_arm_space`."""
    configured = EntryConfig.from_mapping(inp.config).heat_pump_switch_entity
    return not configured or supply_settled(supply_switch(inp), supply_on(inp), now)


def _pump_off(inp: ArbiterInputs, held: ArbiterState) -> bool:
    """Whether the configured power switch reads off.

    Switched off, the pump reports set-points of its own (tvofi's reads 25
    degC), so nothing is compared or written until it is on again; then a
    reset that is still there is rewritten like any other difference, and
    never adopted as a person's edit: the space reading before the next
    write is forgotten here (:func:`_edited`), and the hot-water lease with it.
    """
    off = supply_on(inp) is False
    if off:
        held.space_before = held.dhw_since = None
        held.space_off = _observed(inp, "space_setpoint")
    return off


async def release(coord: Any) -> None:
    """Unload: let go of the listeners and the supply wiring, and save the record; nothing is written.

    The unload's restore (:mod:`off_restore`) has written the space set-point's
    baseline back, and the row unless deferred or held by a latched fault
    (:mod:`fault_hold`); the latch and its repair go here.
    """
    release_listeners(coord)
    held = state_for(coord)
    release_supply(held)
    held.wiring = None
    fault_hold.release(coord.hass, coord.entry)
    if held.loaded:
        await _persist(coord)


def baseline_row(coord: Any, inp: ArbiterInputs, now: datetime) -> PumpCommand:
    """The row the pump is handed back on: no duty, the cycle flags cleared, no space set-point.

    A disinfection hold or a booked cycle step is the live step's, not the
    baseline's: the tank is handed back at the configured set-point,
    whatever ran when the optimizer let go (D16-s3-03).
    """
    action = cast(CurrentAction, {k: v for k, v in (inp.action or {}).items() if k != "dhw_reason"})
    return replace(desired(coord, replace(inp, disinfecting=False, action=action), None, now), space_setpoint=None)


async def _release_row(_hass: Any, entry: Any, _config: Any, reason: str) -> bool:
    """The off restore of :data:`ROW`: write the baseline row, then each GCHV
    night register's own value (``night_before``); True once every slot took it.

    While the power switch reads off the pump takes no write (:func:`_pump_off`),
    so the row stays owed and the next cycle tries again. An unload has no next cycle
    and writes regardless, but not into a latched fault (:mod:`fault_hold`), also when run
    again after :func:`release`. Takes no arbiter lock: what a pass forgets is cleared here.
    """
    coord = getattr(entry, "runtime_data", None)
    if coord is None or (reason == "unload" and fault_hold.unload_holds(coord.entry)):
        return False
    await _load(coord)  # a setup's hand-back runs before the new runtime's first pass
    inp, held, now = coord.arbiter_inputs(), state_for(coord), dt_util.now()
    if reason != "unload" and _pump_off(inp, held):
        return False
    if not await _command(coord, inp, baseline_row(coord, inp, now), now, release=True):
        return False
    for slot, before in list(held.night_before.items()):
        if not await _write(coord, inp, slot, before, now, release=True):
            return False
        del held.night_before[slot]
    for record in (held.written, held.misses, held.retry):
        for slot in [s for s in record if s != "space_setpoint"]:
            del record[slot]
    if held.loaded:
        await _persist(coord)
    return True


def _retakes(entry: Any) -> bool:
    """A setup in the unload grace keeps :data:`ROW` for its first plan where it :func:`_controls` (#3529)."""
    coord = getattr(entry, "runtime_data", None)
    return coord is not None and _controls(coord.arbiter_inputs())


def release_listeners(coord: Any) -> None:
    held = state_for(coord)
    duty_switch.detach(coord)
    while held.unsubs:
        held.unsubs.pop()()


def _listen(coord: Any) -> None:
    held = state_for(coord)
    if held.unsubs:
        return
    hass = coord.hass
    inp = coord.arbiter_inputs()

    async def _tick(_now: Any = None) -> None:
        tasks: EntryTasks = coord.tasks
        await tasks.run(apply(coord))

    @callback
    def _changed(_event: Any) -> None:
        tasks: EntryTasks = coord.tasks
        tasks.spawn(apply(coord), stop=True)

    held.unsubs.append(async_track_time_interval(hass, _tick, _TICK))
    # The supply switch too: its switch-on lands the row's set-points, not the next tick (#4411).
    supply = EntryConfig.from_mapping(inp.config).heat_pump_switch_entity
    entities = [e for e in dict.fromkeys((*_entities(inp.config).values(), supply)) if e]
    prefix = package_prefix(EntryConfig.from_mapping(inp.config).heat_pump_capacity_limited_entity)
    if prefix:
        entities.extend(night_mode_write_ids(prefix).values())
    if entities:
        held.unsubs.append(async_track_state_change_event(hass, entities, _changed))
    duty_switch.attach(duty_switch.record_for(coord))


def _store(coord: Any) -> Any:
    """The coordinator's record store (:func:`~.arbiter_record.store_of`)."""
    return store_of(coord.hass, coord.entry.entry_id)


async def _persist(coord: Any) -> None:
    await arbiter_record.persist_record(state_for(coord), _store(coord), coord.entry)


async def _load(coord: Any) -> None:
    """Restore the coordinator's record once (:func:`~.arbiter_record.load_record`)."""
    await arbiter_record.load_record(state_for(coord), lambda: _store(coord), coord.hass)

boost.bind_cold_lease(block_cold_lease)

#: The off-restore keys: the power switch, the row's other slots, and the
#: space set-point (R10-ARBITER-OFF-RESTORE), registered in that order.
SUPPLY = "pump_arbiter_supply"
ROW = "pump_arbiter_row"
CONSUMER = "pump_arbiter_space"


def _supply_restorer(config: Any) -> off_restore.Restorer | None:
    """The power switch's restore: on, the pump's own thermostats in charge."""
    entity = EntryConfig.from_mapping(config).heat_pump_switch_entity
    return off_restore.Restorer(str(entity), _send_supply, neutral=1.0, restored=_supply_restored) if entity else None


def _supply_restored(entry: Any, _entity_id: str, _value: float) -> None:
    """The restore switched the pump on: the step tick's record of the switch goes."""
    coord = getattr(entry, "runtime_data", None)
    held = None if coord is None else _STATES.get(coord)
    if held is not None:
        release_supply(held)
        held.supply, held.supply_held = None, False


def _restorer(config: Any) -> off_restore.Restorer | None:
    """The space set-point's restore: the reading captured before the first write, degC."""
    entity = EntryConfig.from_mapping(config).space_setpoint_entity
    if not entity:
        return None
    return off_restore.Restorer(entity, write_setpoint_c, baseline_of=read_setpoint,
                                restored=_space_restored)


def _space_restored(entry: Any, _entity_id: str, _value: float) -> None:
    """The restore wrote the baseline: the slot is the arbiter's no longer.

    Its record goes, and the loop's run with it, so the next arm captures
    what the entity reads and :func:`hold` compares nothing against a write
    the entity was told over.
    """
    coord = getattr(entry, "runtime_data", None)
    held = None if coord is None else _STATES.get(coord)
    if held is not None:
        for record in (held.written, held.misses, held.retry, held.dropped):
            record.pop("space_setpoint", None)
        held.feedback = None  # its prev_c is that record too (_note_sent)


off_restore.register_consumer(SUPPLY, _supply_restorer, stale=True)
off_restore.register_release(ROW, _release_row, keeps=_retakes)
off_restore.register_consumer(CONSUMER, _restorer, write=write_setpoint_c)


def diagnostics_view(coord: Any) -> dict[str, Any]:
    """The diagnostics view."""
    held = state_for(coord)
    return {
        "duty_mode": duty_mode(coord.arbiter_inputs().config),
        "last_duty": held.last_duty,
        "misses": dict(held.misses),
        "retrying": sorted(held.retry),
        "written": {k: v for k, (v, _at) in held.written.items()},
        "ledger": {
            "counts": dict(Counter(r["verdict"] for r in held.log)),
            "steps": list(held.log),
        },
    }
