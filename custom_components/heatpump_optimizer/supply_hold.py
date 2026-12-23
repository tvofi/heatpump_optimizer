"""The supply switch's gate: a cooling mode, a blocked mode, the minimum run and pause.

While the pump's mode reads cooling the gate writes the switch in neither
direction (:func:`supply_write`): cooling is the user's season, as every
other writer keeps its hands off it. A plan or a boost asking for heat then
raises :data:`ISSUE_COOLING`, once per episode (:func:`note_cooling`).

**An install with no cooling circuit** (``no_cooling_circuit``, off by
default) declares that a cooling mode is never meant. There
:func:`return_heating` writes the heating counterpart to the select. It
runs at the cycle before the signals are read and at the gate before its
cooling check. The switch-on the plan or a boost asks then lands in the
same pass where the select takes the write, else at the step tick that
first reads it heating. It writes only over a live cooling reading on a
writable select, at most once per :data:`RETRY_MINUTES` in an episode. It
never writes with the optimizer Off, the entry released or the fault hold
holding (``fault_hold.consult``, the answer the fault gate gets).
:data:`ISSUE_RETURN` replaces :data:`ISSUE_COOLING` there,
raised once when the select still reads cooling :data:`ECHO_GRACE_S` after
a write.

The plan switches the supply at its 15-minute step boundaries, but a
re-solve, a cycle, a restart or a late write can land inside a step, and the
supply switch bypasses the compressor's own interlocks. So the one gate the
cycle and the step tick write through (``coordinator._write_supply``) holds a
write back that would

* end a run younger than :data:`MIN_RUN`.
* end a pause younger than :data:`MIN_PAUSE`.
* start a run the plan ends within :data:`MIN_RUN`: an on write inside a
  step whose next step is planned off. Not where the step heats the tank
  and the tank needs it now (:func:`tank_reason`): that run starts, and the
  minimum carries it past the boundary.

**One clock.** A run's and a pause's age is the switch's own ``last_changed``,
as ``early_cutoff`` measures its minimum run, so a run started by a boost, a
fixed mode, the user or the cut-off counts like one this gate wrote. A reload
of the integration leaves the stamp alone. A restart of Home Assistant builds
a new state machine whose first write stamps the restart
(``tests/ha_contract.py``, ``StateMachine.async_set``). So a pump found
running reads as a run that started then and is held on for at most
:data:`MIN_RUN`, and a pump found stopped is held off for at most
:data:`MIN_PAUSE`. A write that leaves the state keeps the stamp. A stamp missing or ahead of the clock is an unknown age and
holds nothing (#775: unknowable, never 0).

**Running and stopped** are read as ``pump_arbiter._pump_off`` reads them:
``off`` is stopped, any other readable state is running, so a ``climate`` or
``input_boolean`` target (``on_off_service``) is held like a switch.

**Only a delay.** The gate never makes a write. It returns ``None`` for one it
holds and sets :attr:`ArbiterState.supply_held`, and ``pump_arbiter.
supply_tick`` retries it each minute with the step's own command, or the
action's where the plan gives none, so it lands once its minimum has passed.
A write of ``None``, a non-plan mode, a live boost, system identification and
an unreadable switch pass unchanged. Both minimums sit below the plan's step,
so a write on a step boundary after a step-long run or pause is never held.

**The learners.** A held interval ran other than the plan commanded, so
:func:`freeze_reason` freezes it through ``_learning_frozen``
(:data:`FREEZE_HELD`), as ``early_cutoff`` freezes a cut one.

The minimums are constants, not options, for the reason ``early_cutoff``
gives for its margin; they are ``runs``', which ``early_cutoff`` and the
optimizer read too.
"""
from __future__ import annotations

import inspect
import logging
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from . import boost, fault_hold, issues, off_restore, pump_mode
from .boost import CHANNEL_DHW, CHANNEL_SPACE
from .const import MODE_AUTO, MODE_ECONOMY, MODE_OFF
from .drift import utc_elapsed_seconds, utc_shift
from .entry_config import EntryConfig
from .plan_step import PLAN_STEP_MINUTES, plan_step_start
from .pump_arbiter import (ECHO_GRACE_S, RETRY_MINUTES, ArbiterInputs, ArbiterState, cooling_mode, step_duty,
                           step_supply, supply_switch)
from .runs import MIN_PAUSE, MIN_RUN

#: The ``_learning_frozen`` reason for an interval in which a write was held.
FREEZE_HELD = "supply_held"

#: Switch states that say nothing about the pump.
_UNREADABLE = (None, "unavailable", "unknown")
#: Raised once per episode of the mode reading cooling while asked for heat;
#: its text is the mode's own, keyed ``<id>_<ModeCapability.text_key>``.
ISSUE_COOLING = "pump_mode_cooling"
#: Raised once per episode when the select still reads cooling after a return; keyed alike.
ISSUE_RETURN = "pump_mode_cooling_kept"

_LOGGER = logging.getLogger(__name__)


def hold_supply(held: ArbiterState, inputs: Any, boosts: Any, value: bool | None,
                now: datetime | None = None) -> bool | None:
    """``value``, or ``None`` while a minimum holds the write back.

    ``inputs`` is the coordinator's ``arbiter_inputs`` builder, called only
    for a write that is not ``None``.
    """
    held.supply_held = False
    if value is None:
        return value
    now = dt_util.as_utc(now or dt_util.now())
    inp = inputs()
    age = _held_for(inp, value, now)
    if age is None or _passes(inp, boosts, now):
        return value
    wait = (age < MIN_PAUSE or _ends_soon(inp, boosts, now)) if value else age < MIN_RUN
    if wait:
        held.supply_held, held.held_until = True, now + freeze_span(inp.config)
    return None if wait else value


def freeze_reason(held: ArbiterState, now: datetime | None = None) -> str | None:
    """:data:`FREEZE_HELD` while a learner's interval may have had a write held, else ``None``."""
    until = held.held_until
    held_now = until is not None and dt_util.as_utc(now or dt_util.now()) < until
    return FREEZE_HELD if held_now else None


def freeze_span(config: Any) -> timedelta:
    """Two plan intervals, as ``early_cutoff.CutoffState.interval_cut`` counts
    the open cycle and the one just closed: freezing one too many is the
    fail-closed side. Fixed when the write is held, where the config is in hand.
    """
    return 2 * timedelta(minutes=EntryConfig.from_mapping(config).optimization_interval)


def tank_reason(inp: ArbiterInputs) -> str | None:
    """Why the tank must be heated now: a disinfection hold or a cold tank."""
    if inp.disinfecting:
        return "disinfecting"
    params = inp.params
    cold = getattr(params, "dhw_enabled", False) and float(inp.state.dhw_temperature) < float(
        params.dhw_min_temp
    )
    return "tank_cold" if cold else None


def _held_for(inp: ArbiterInputs, value: bool, now: datetime) -> timedelta | None:
    """How long the switch has been in the state ``value`` would end, or ``None``.

    ``None`` where the write changes nothing, the switch is unreadable or its
    stamp is missing or ahead of ``now``.
    """
    switch = supply_switch(inp)
    state = getattr(switch, "state", None)
    if state in _UNREADABLE or (state != "off") is value:
        return None
    return switch_age(switch, now)


def switch_reads_on(inp: ArbiterInputs) -> bool | None:
    """The supply switch's reading: on, off, or ``None`` unreadable or unconfigured."""
    state = getattr(supply_switch(inp), "state", None)
    return None if state is None or state in _UNREADABLE else state == "on"


def block_link(coord: Any, inp: ArbiterInputs, signals: Any, value: bool | None) -> bool | None:
    """``boost.supply_link`` over this gate's readings: the cooling mode and the switch."""
    held = boost.held_for(coord)
    marked = held.cool_off
    out = boost.supply_link(held, value, cooling=cooling_mode(inp, signals) is not None,
                            switch_on=switch_reads_on(inp), now=dt_util.now())
    if held.cool_off != marked:
        boost.persist_soon(coord)
    return out


def switch_age(switch: Any, now: datetime) -> timedelta | None:
    """How long the switch has held its value, by its ``last_changed``, or ``None``.

    The run length is the age of the VALUE: ``inputs.state_stamp`` answers
    when the entity was last heard from, which a re-reported ``on`` resets.
    A stamp missing or ahead of ``now`` is unknowable, never 0 (#775).
    """
    since = getattr(switch, "last_changed", None)
    if since is None:
        return None
    since, now = dt_util.as_utc(since), dt_util.as_utc(now)
    return None if since > now else now - since


def _passes(inp: ArbiterInputs, boosts: Any, now: datetime) -> bool:
    """A write the gate never holds: a non-plan mode, an experiment, a boost."""
    return (inp.mode not in (MODE_AUTO, MODE_ECONOMY)
            or (inp.action or {}).get("mode") == "system_identification"
            or boosts.active(CHANNEL_SPACE, now) or boosts.active(CHANNEL_DHW, now))


def _ends_soon(inp: ArbiterInputs, boosts: Any, now: datetime) -> bool:
    """A start whose run the plan ends within :data:`MIN_RUN`, the tank not owed it."""
    nxt = utc_shift(plan_step_start(now), timedelta(minutes=PLAN_STEP_MINUTES))
    if utc_elapsed_seconds(nxt, now) >= MIN_RUN.total_seconds() or step_supply(inp, boosts, nxt) is not False:
        return False
    return not (step_duty(inp.plan, now) in ("dhw", "both") and tank_reason(inp))


async def gated(on: bool, entry: Any, held: ArbiterState, inputs: Any, boosts: Any, signals: Any,
                cutoff: Callable[[bool], bool], frost: Callable[[bool | None], bool | None],
                link: Callable[[bool | None], bool | None]) -> tuple[bool | None, str]:
    """``on`` through every supply gate, and the reason the write carries on the duty ledger.

    The gates run in order: the early cut-off (``cutoff``), this module's
    :func:`supply_write`, the block's link (``link``, :func:`block_link`),
    :func:`hold_supply`, the frost hold (``frost``), then the fault hold
    (``fault_hold.gate``); ``coordinator._write_supply`` passes ``cutoff``,
    ``frost`` and ``link``. A write the block's link changes is noted
    ``supply_hold``. The reason is the first gate whose
    output differs from its input, else the source of ``on``
    (:func:`supply_source`). The fault hold only turns an OFF into "leave",
    so it never names a write that lands, and ``duty_ledger.WRITE_REASONS``
    does not carry it.
    """
    gates: tuple[tuple[str, Callable[[Any], Any]], ...] = (
        ("early_cutoff", cutoff), ("supply_hold", lambda v: supply_write(entry, held, inputs(), v, signals)),
        ("supply_hold", link), ("supply_hold", lambda v: hold_supply(held, inputs, boosts, v)), ("frost_hold", frost),
        ("fault_hold", lambda v: fault_hold.gate(entry, held, inputs(), v)))
    value: bool | None = on
    reason = source = supply_source(inputs(), boosts)
    for name, gate in gates:
        passed = gate(value)
        passed = await passed if inspect.isawaitable(passed) else passed
        reason = name if passed != value and reason == source else reason
        value = passed
    return value, reason


def supply_source(inp: ArbiterInputs, boosts: Any, now: datetime | None = None) -> str:
    """Which command the cycle's ``on`` is (``pump_arbiter.cycle_supply``): a ``boost``, the ``plan``'s step, the cut ``action``."""
    now = now or dt_util.now()
    if step_supply(inp, boosts, now) is None:
        return "action"
    return "boost" if any(boosts.active(c, now) for c in (CHANNEL_SPACE, CHANNEL_DHW)) else "plan"


async def supply_write(entry: Any, held: ArbiterState, inp: ArbiterInputs, on: bool, signals: Any) -> bool | None:
    """The switch value to write for ``on``, or ``None`` to leave the switch.

    :func:`return_heating` first, so a select that takes the write lets
    ``on`` through. Neither direction while the mode reads cooling (:func:`note_cooling`).
    OFF is also skipped when the mode blocks both channels: an empty plan is
    then this integration's doing, not a decision to stop the pump. A
    single-channel block (DHW-only, heating-only) still commands OFF, or a
    summer DHW pulse would leave the supply latched while the tank is
    supposed to drift.
    """
    await return_heating(entry, held, inp)
    if note_cooling(held, inp, signals, on) is None and (on or not (signals.space_blocked and signals.dhw_blocked)):
        return on
    _LOGGER.debug("Not switching %s: mode %s is cooling or blocks both channels", "on" if on else "off", signals.mode.label)
    return None


def note_cooling(held: ArbiterState, inp: ArbiterInputs, signals: Any, asks_heat: bool = False) -> Any:
    """``cooling_mode``; :data:`ISSUE_COOLING` once per episode asked for heat,
    unless the install declares no cooling circuit (:func:`return_heating`).

    The supply gate passes ``asks_heat``; the cycle calls it without, so the
    notices clear when the mode leaves cooling whatever the optimizer's mode.
    """
    mode = cooling_mode(inp, signals)
    if mode is None:
        _end_return(held, inp)
    if mode is None and held.cooling_asked:
        issues.clear_issue(inp.hass, ISSUE_COOLING)
    elif mode is not None and asks_heat and not held.cooling_asked:
        if not EntryConfig.from_mapping(inp.config).no_cooling_circuit:
            _LOGGER.warning("Pump duty: the pump's mode reads %s while asked for heat; leaving it alone", mode.label)
            issues.set_issue(inp.hass, ISSUE_COOLING, True, translation_key=f"{ISSUE_COOLING}_{mode.text_key}")
    else:
        return mode
    held.cooling_asked = mode is not None
    return mode


async def cycle_pass(entry: Any, held: ArbiterState, inp: ArbiterInputs, signals: Any) -> None:
    """The cycle's cooling pass, before it reads the signals: :func:`return_heating`
    where due, then :func:`note_cooling` asking no heat, which clears the notices;
    in cooling the space circuit's writers hand back what they armed (``off_restore``'s
    ``cooling=True`` keys), which a latched fault holds."""
    await return_heating(entry, held, inp)
    if note_cooling(held, inp, signals) is not None and not fault_hold.held(entry):
        await off_restore.async_cycle(inp.hass, entry, inp.config, off=False, stale=False, cooling=True)


async def return_heating(entry: Any, held: ArbiterState, inp: ArbiterInputs, now: datetime | None = None) -> bool:
    """Write the heating counterpart of the cooling mode the live select reads,
    on an install declared to have no cooling circuit; whether a write was sent.

    Nothing with the option off, the optimizer Off or the entry released.
    Nothing with the select unreadable or not cooling (never the cycle's last
    good reading), a read-only mode slot or no heating mode offered. Nothing
    after a write in this episode under :data:`RETRY_MINUTES` old, or with
    the fault hold holding. The fault is
    consulted last, so a pass that writes nothing for another reason moves no
    latch. :data:`ISSUE_RETURN` once the select still reads cooling
    :data:`ECHO_GRACE_S` after a write.
    """
    cfg, now = EntryConfig.from_mapping(inp.config), dt_util.as_utc(now or dt_util.now())
    entity = cfg.heat_pump_mode_entity or ""
    state = inp.hass.states.get(entity)
    live = pump_mode.capability(getattr(state, "state", None))
    if not cfg.no_cooling_circuit or inp.mode == MODE_OFF or inp.entry_released or not live.cooling:
        return False
    last = held.cooling_returned
    if last is not None and not held.return_unheld and utc_elapsed_seconds(now, last) >= ECHO_GRACE_S:
        held.return_unheld = True
        issues.set_issue(inp.hass, ISSUE_RETURN, True, translation_key=f"{ISSUE_RETURN}_{live.text_key}")
    key = pump_mode.heating_for(state, live.key)
    if entity.split(".", 1)[0] not in pump_mode.WRITABLE_DOMAINS or key is None \
            or (last is not None and utc_elapsed_seconds(now, last) < RETRY_MINUTES * 60.0) or fault_hold.consult(entry, inp, now):
        return False
    held.cooling_returned = now
    _LOGGER.warning("Pump duty: the pump's mode reads %s on an install with no cooling circuit; writing %s",
                    live.label, key)
    return await pump_mode.write_mode(inp.hass, entity, key)


def _end_return(held: ArbiterState, inp: ArbiterInputs) -> None:
    """The cooling episode ended: clear :data:`ISSUE_RETURN` and the return's record."""
    if held.return_unheld:
        issues.clear_issue(inp.hass, ISSUE_RETURN)
    held.cooling_returned, held.return_unheld = None, False
