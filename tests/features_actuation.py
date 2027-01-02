"""Feature checks of the actuation seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_actuation.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span whose production modules
are mostly the actuation seam's runs here instead, in its own process. Its
fixtures are built below rather than imported: a seam script shares no
process and no kill path with the frozen file.

The first span is R11-OWNER-COOLING-AUTORETURN. On an install declared to
have no cooling circuit (``no_cooling_circuit``) a cooling mode the select
reads is written back to heating. It runs through ``supply_hold`` (the
return, the cooling gate and its notices), ``pump_arbiter`` (the step tick)
and ``pump_mode`` (the write primitive). The switch-on R11-OWNER-COOLING-GUARD
refuses in cooling then lands without a second cycle.
"""
from __future__ import annotations

import asyncio as _asyncio
import importlib
import logging
import sys
from datetime import datetime, timedelta
from types import SimpleNamespace

from homeassistant.util import dt as _ca_dt

from harness import SEPARATE_TANK, LEARNERS_CODE, learners_of, FakeEntry, FakeHass, FakeState, Results, UTC
from plants import _run_supply  # noqa: E402
from plants import (  # the shared fixture plants, not local copies
    _cp_begin,
    _cp_coord,
    _CP_LEAKY,
    _CP_OPTS,
    _CP_PROBE_CFG,
    _cp_sysid_cycle,
    _CP_TIGHT,
    _CP_WEE,
    _CPD_CAP,
    _CpOnCfg,
    _FB_IDS,
    _fb_sim,
    _FB_T0,
    _FbCoord,
    _LC_DATA,
    _MR_MIN0,
    _mr_now,
    _mr_pass,
    _mr_plain,
    _MR_T0,
    _MrParams,
    _PA_T0,
    _PA_TUYA,
    _pa_run,
    _pa_settled,
    _PaCoord,
    _SA_T0,
    _sh_inputs,
    _ShClock,
    _sh_none,
    _t2_coord,
)

from heatpump_optimizer import boost as _ca_boost
from heatpump_optimizer import step_pass as _step_pass  # noqa: E402
from heatpump_optimizer import pump_arbiter as _ca_pa
from heatpump_optimizer import pump_mode as _ca_pm
from heatpump_optimizer.drift import departed
from heatpump_optimizer import supply_hold as _ca_sh
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

R = Results("Feature modules: the actuation seam")

R.section("Batch D: what the arbiter reads back, holds and returns")

from plants import _BrSwap, _R9F13_NOW, _br_at_noon, _bb_later, _br_tables  # noqa: E402

from heatpump_optimizer import pump_arbiter as _bb_arb  # noqa: E402

_br_table = _br_tables(R)
_bb_ns = SimpleNamespace


# The band and the flow it reads.
def _bb_band(stamp=None, mode="space"):
    hub = _bb_ns(min_electrical_power=0.5, max_electrical_power=3.0)
    return _bb_arb._band_kw(_bb_ns(plan=_bb_ns(solve_band=stamp), params=hub, action={"mode": mode, "power": 1.0}))


_bb_stamp = {"planned_min_kw": 1.0, "planned_max_kw": 2.0}
_br_table("a step's power is read on the band its plan was solved on, an experiment's or an unstamped one's on the house's",
          lambda case: _bb_band(**case), (({"stamp": _bb_stamp},), (1.0, 2.0)), (({},), (0.5, 3.0)),
          (({"stamp": _bb_stamp, "mode": "system_identification"},), (0.5, 3.0)))


def _bb_inlet(readings, returns=False):
    skipped = _bb_arb.flow_anchor.RETURN_SKIPPED_RUNG
    reader = _bb_ns(read=lambda key: _bb_ns(ok=readings.get(key) is not None, value=readings.get(key)))
    with _BrSwap(_bb_arb, _reader=lambda *_args: reader, _return_unit=lambda _config: returns):
        return _bb_arb._flow_inlet_c(_bb_ns(hass=None, config={}), (skipped, "b", "c"))


_bb_first = _bb_arb.flow_anchor.RETURN_SKIPPED_RUNG
_br_table("the water's temperature is the first usable reading in their order, without the one a return target skips; none is none",
          _bb_inlet, (({_bb_first: 30.0, "b": 31.0},), 30.0), (({"b": 31.0, "c": 32.0},), 31.0), (({_bb_first: 30.0, "b": 31.0}, True), 31.0), (({},), None))


class _BbOwner:
    """A coordinator, as the arbiter's side table keys on it."""


def _bb_owner(**fields):
    """A coordinator whose record holds ``fields``."""
    owner = _BbOwner()
    owner.hass = owner.entry = None
    owner.arbiter_inputs = lambda: _bb_ns(hass=None, config={}, entry_id="e")
    for name, value in fields.items():
        setattr(_bb_arb.state_for(owner), name, value)
    return owner


def _bb_commanded(written):
    owner = _bb_owner(written=written)
    with _BrSwap(_bb_arb, _flow_command=lambda inp, state: (inp.entry_id, state.written)):
        return _bb_arb.flow_command(owner)


_br_table("the flow in force is read off the coordinator's own inputs and its own record", _bb_commanded, (({"space_setpoint": 1},), ("e", {"space_setpoint": 1})), (({},), ("e", {})))


# A write that does not hold.
def _bb_unheld(passes, reads="off"):
    """The warnings after ``passes`` passes that each wrote ``auto`` a minute before, and whether it is still on record."""
    told, owner = [], _bb_owner()
    held = _bb_arb.state_for(owner)
    with _BrSwap(_bb_arb, _settled=lambda *_args: True, _observed=lambda *_args: reads, _clamp_cut=lambda *_args: False,
                 _differs=lambda _slot, seen, value: seen != value, _slot_entity=lambda *_args: "select.m", _not_held=lambda *_args: told.append(1)):
        for _pass in range(passes):
            held.written["mode"] = ("auto", _R9F13_NOW - timedelta(minutes=1))
            _bb_arb.hold(owner, _R9F13_NOW)
    return len(told), "mode" in held.written


_br_table("a write the pump does not hold is sent again at once, and warned about from the second time in a row on",
          _bb_unheld, ((1,), (0, False)), ((2,), (1, False)), ((3,), (2, False)), ((3, "auto"), (0, True)))


# A slot's write, held first.
def _bb_kept_own(armed):
    asked = []

    async def arm(_hass, _entry, _config, key, *, before=None):
        asked.append((key, before))
        return armed

    with _BrSwap(_bb_arb.off_restore, async_arm=arm):
        return _br_at_noon(lambda: _bb_arb._held_back(
            _bb_ns(hass=None, config={}), None, _bb_arb.state_for(_bb_owner()), "silent", "switch.s", _R9F13_NOW)), asked


_br_table("a switch is written once its hold is made; until then it waits",
          _bb_kept_own, ((True,), (False, [("pump_arbiter_silent", None)])), ((False,), (True, [("pump_arbiter_silent", None)])))


# One step's writers.
def _bb_writers(running=True, owes=(), released_after=None):
    """The writers run, ``running`` telling after them whether their step still runs, and whether a write is owed."""
    ran = []

    def writer(name):
        async def write():
            ran.append(name)
            return name in owes
        return write

    with _BrSwap(_step_pass, in_step=lambda *_args: running):
        owed = _br_at_noon(lambda: _step_pass.run_writers(
            _bb_arb.ArbiterState(), lambda: _bb_ns(entry_released=len(ran) == released_after), [writer("a"), writer("b")]))
    return "".join(ran), owed


_br_table("a step's writers run once and stop at a released entry; a write owed, or a step that ended meanwhile, is told to the tick",
          lambda case: _bb_writers(**case), (({},), ("ab", False)), (({"owes": "a"},), ("ab", True)), (({"running": False},), ("ab", True)),
          (({"released_after": 0},), ("", False)), (({"released_after": 1},), ("a", False)))


R.section("Ledgered survivors, actuation seam: the peak guard at its bounds, and the valve advice")

from heatpump_optimizer import power_guard as _sa2_pg  # noqa: E402

_SA2_T0 = datetime(2026, 1, 7, 7, 0, tzinfo=UTC)


def _sa2_guard(*events):
    """(what each update answered, whether hot water is held back) over (window, projected kW, floor hold) events."""
    guard = _sa2_pg.GuardState()
    said = [guard.update(_SA2_T0 + timedelta(minutes=i), window, kw, 5.0, 1.0, floor_hold=hold) for i, (window, kw, hold) in enumerate(events)]
    return said, guard.suppressing


def _sa2_mean(*args):
    try:
        return _sa2_pg.project_window_mean(*args)
    except Exception as err:  # noqa: BLE001 - its name is the reading
        return type(err).__name__


_sa2_g = _sa2_pg.GuardState(_last_event=_SA2_T0)
_sa2_got = [_sa2_g.throttled(_SA2_T0 + timedelta(seconds=s)) for s in (9, 10, 15)]
R.check("a meter event ten seconds after the last is read; null: one at nine is not", _sa2_got == [True, False, False], str(_sa2_got))
_sa2_got = _sa2_guard(("a", 4.0, False), ("a", 4.0, False)), _sa2_guard(("a", 4.1, False), ("a", 4.1, False))
R.check("a projection exactly at the threshold less the margin holds nothing back; null: two past it do",
        _sa2_got == (([False, False], False), ([False, True], True)), str(_sa2_got))
_sa2_got = _sa2_guard(("a", 9.0, True), ("a", 9.0, False)), _sa2_guard(("a", 9.0, False), ("a", 9.0, False))
R.check("a projection read while a floor is in charge is no evidence: one past it still holds nothing back; null: two do",
        _sa2_got == (([False, False], False), ([False, True], True)), str(_sa2_got))
_sa2_got = _sa2_mean(None, 0.0, 4.0, 0.0), _sa2_mean(2.0, 30.0, 4.0, 60.0)
R.check("a window without a length answers the draw of now; null: half an hour at 2 kW and half at 4 is 3", _sa2_got == (4.0, 3.0), str(_sa2_got))


R.section("R11-OWNER-COOLING-AUTORETURN: a cooling mode returned to heating with no cooling circuit")
# Each check's null control is the option off or the guard's own case; the
# select's ``select_option`` sets its state (``ack``) or leaves it, the lag of
# a cloud pump. The cycle is driven as the coordinator drives it: its read
# (``_update_current_state``), then the supply gate (``_write_supply``) with
# the plan's or the boost's command (``cycle_supply``).
_CA_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
_CA_COOLING = _ca_sh.ISSUE_COOLING


async def _ca_read(coord, minute):
    """The cycle's own read at ``minute`` past 06:00."""
    _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
    try:
        await coord._update_current_state()
    finally:
        _ca_dt.freeze(None)


async def _ca_cycle(coord, *, boosted=True, minute=0):
    """The cycle's supply write at ``minute``, a space boost held where ``boosted``."""
    now = _CA_T0 + timedelta(minutes=minute)
    if boosted:
        _ca_boost.held_for(coord).until[_ca_boost.CHANNEL_SPACE] = _CA_T0 + timedelta(hours=1)
    _ca_dt.freeze(now)
    try:
        on = _ca_pa.cycle_supply(coord.arbiter_inputs(), _ca_boost.held_for(coord), False, now)
        await coord._write_supply(on)
    finally:
        _ca_dt.freeze(None)
    return on, [c for c in coord.hass.services.calls if c[0] == "switch"]


_CA_OPTIONS = ("Heating", "Cooling", "DHW (Hot Water)", "Cooling + DHW", "Heating + DHW")
_CA_KEPT = "pump_mode_cooling_kept"
_CA_FAULT = "binary_sensor.pump_fault"


def _ca_mode(hass, entity, value, options=_CA_OPTIONS, minute=-60):
    hass.states.set(entity, FakeState(value, last_updated=_CA_T0 + timedelta(minutes=minute),
                                      attributes={"options": list(options)}))


def _ca_coord(mode_state, *, option=True, ack=True, options=_CA_OPTIONS, entity="select.hp_mode",
              fault=None, power=0.0, refuse=False):
    """A Cooling-season install: a power switch, the option, a select offering ``options``
    and a fault alarm reading ``fault`` = (state, since minute) where given."""
    hass = FakeHass({"switch.hp": FakeState("off", last_updated=_CA_T0 - timedelta(hours=1))})
    _ca_mode(hass, entity, mode_state, options)
    extra = {}
    if fault is not None:
        extra["heat_pump_fault_entity"] = _CA_FAULT
        hass.states.set(_CA_FAULT, FakeState(fault[0], last_updated=_CA_T0 + timedelta(minutes=fault[1])))
    coord = Coord(hass, FakeEntry(data={
        **_LC_DATA, "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": entity,
        "pump_duty_mode": "observe", "no_cooling_circuit": option, **extra,
    }))
    coord._mode = "auto"
    coord._optimization_result = SimpleNamespace(
        timestamps=[_CA_T0 + timedelta(minutes=15 * i) for i in range(4)],
        power_schedule=[power] * 4, dhw_power_schedule=[0.0] * 4, optimal_setpoints=[21.0] * 4)

    async def _select(call):
        if refuse:
            raise RuntimeError("refused")
        if ack:
            _ca_mode(hass, call.data["entity_id"], call.data["option"], options, minute=0)

    hass.services.async_register("select", "select_option", _select)
    return hass, coord


def _ca_calls(hass):
    return [(c[0], c[1], (c[2] or {}).get("option")) for c in hass.services.calls
            if c[0] == "switch" or c[1] == "select_option"]


def _ca_issues(hass, ids=(_CA_COOLING, _CA_KEPT, "pump_fault_hold")):
    return sorted({i[1] for i in getattr(hass, "issues", []) if i[1] in ids})


def _ca_run(coro):
    try:
        return _asyncio.run(coro)
    except Exception as err:  # noqa: BLE001 -- the check reports what raised
        return repr(err)


_CA_HEAT = ("select", "select_option", "Heating")
_CA_ON = ("switch", "turn_on", None)


# E1. The entry state, a select that takes the write at once: one cycle's read
# writes Heating before the signals are read (they read Heating), then the
# boost's switch-on lands. Null control: the option off writes neither and
# raises the cooling repair, as R11-OWNER-COOLING-GUARD does.
async def _ca_entry(option):
    hass, coord = _ca_coord("Cooling", option=option)
    await _ca_read(coord, 0)
    after_read = (_ca_calls(hass), coord._pump_signals.mode.label)
    await _ca_cycle(coord)
    return after_read, _ca_calls(hass), _ca_issues(hass)


for _ca_name, _ca_opt, _ca_want in (
    ("the cycle's read writes Heating, its signals read Heating, then the boost's switch-on lands",
     True, (([_CA_HEAT], "Heating"), [_CA_HEAT, _CA_ON], [])),
    ("null control: the option off writes no mode and no switch-on, and raises the cooling repair",
     False, (([], "Cooling"), [], [_CA_COOLING])),
):
    _ca_got = _ca_run(_ca_entry(_ca_opt))
    R.check(f"cooling return: {_ca_name}", _ca_got == _ca_want, f"{_ca_got}")


# E1b. The gate alone (no cycle read first): it returns the mode before its own
# cooling check, so the same write lets the switch-on through.
async def _ca_gate(option):
    hass, coord = _ca_coord("Cooling", option=option)
    await _ca_cycle(coord)
    return _ca_calls(hass)


for _ca_name, _ca_opt, _ca_want in (
    ("the supply gate alone writes Heating, then the switch-on", True, [_CA_HEAT, _CA_ON]),
    ("null control: the gate alone with the option off writes nothing", False, []),
):
    _ca_got = _ca_run(_ca_gate(_ca_opt))
    R.check(f"cooling return: {_ca_name}", _ca_got == _ca_want, f"{_ca_got}")


# E2. A lagged acknowledgement: one select call, no switch-on; the state set to
# Heating, the step tick at +1 min writes the refused ON with no second cycle.
# Null control: the state left Cooling writes nothing at the tick (the return
# is not due again within RETRY_MINUTES). It raises the kept-cooling repair
# once ECHO_GRACE_S has passed, never the cooling one. The select then set to
# Heating clears it and the ON lands at the next tick.
async def _ca_lag(acked):
    hass, coord = _ca_coord("Cooling", ack=False, power=1.5)
    held = _ca_pa.state_for(coord)
    held.supply_unsub = lambda: None  # the tick is driven by hand below
    await _ca_read(coord, 0)
    on, _calls = await _ca_cycle(coord, boosted=False)
    wiring = _step_pass.SupplyWiring(coord.arbiter_inputs, _ca_boost.held_for(coord), coord._write_supply, _run_supply)
    _step_pass.note_supply(held, wiring, on, _CA_T0)
    seen = [(_ca_calls(hass), _ca_issues(hass))]
    if acked:
        _ca_mode(hass, "select.hp_mode", "Heating", minute=0)
    for minute in (1, 2):
        _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
        try:
            await _step_pass.supply_tick(held, wiring)
        finally:
            _ca_dt.freeze(None)
        seen.append((_ca_calls(hass), _ca_issues(hass)))
        _ca_mode(hass, "select.hp_mode", "Heating", minute=minute)
    return seen


_ca_got = _ca_run(_ca_lag(True))
R.check("cooling return, lagged: one select call and no switch-on at the cycle, the ON at the next tick",
        _ca_got[:2] == [([_CA_HEAT], []), ([_CA_HEAT, _CA_ON], [])], f"{_ca_got}")
_ca_got = _ca_run(_ca_lag(False))
R.check("cooling return, lagged: null control: the select still Cooling, the tick writes nothing and "
        "raises the kept-cooling repair; Heating then clears it and the ON lands",
        _ca_got == [([_CA_HEAT], []), ([_CA_HEAT], [_CA_KEPT]), ([_CA_HEAT, _CA_ON], [])], f"{_ca_got}")


# E2b. The kept-cooling repair reads the live select only: after a write the
# select going unavailable (the cycle's last good reading still Cooling) raises
# nothing at +ECHO_GRACE_S. Null control: the select still reading Cooling raises it.
async def _ca_kept(live):
    hass, coord = _ca_coord("Cooling", ack=False)
    held = _ca_pa.state_for(coord)
    coord._pump_signals = SimpleNamespace(**{**vars(coord._pump_signals), "mode": _ca_pm.MODES["cool"]})
    for minute in (0, _ca_pa.ECHO_GRACE_S / 60):  # the notice is due at ECHO_GRACE_S exactly
        _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
        try:
            await _ca_sh.cycle_pass(coord.entry, held, coord.arbiter_inputs(), coord._pump_signals)
        finally:
            _ca_dt.freeze(None)
        _ca_mode(hass, "select.hp_mode", live, minute=minute)
    return len(_ca_calls(hass)), _ca_issues(hass)


for _ca_name, _ca_live, _ca_want in (
    ("an unavailable select after a write raises no kept-cooling repair", "unavailable", (1, [])),
    ("null control: the select still Cooling raises it", "Cooling", (1, [_CA_KEPT])),
):
    _ca_got = _ca_run(_ca_kept(_ca_live))
    R.check(f"cooling return: {_ca_name}", _ca_got == _ca_want, f"{_ca_got}")


# E3. The counterpart, as the select offers it.
async def _ca_counter(mode_state, options):
    hass, coord = _ca_coord(mode_state, options=options)
    held = _ca_pa.state_for(coord)
    _ca_dt.freeze(_CA_T0)
    try:
        sent = await _ca_sh.return_heating(coord.entry, held, coord.arbiter_inputs())
    finally:
        _ca_dt.freeze(None)
    return sent, [c[2] for c in _ca_calls(hass)], held.cooling_returned is not None


for _ca_name, _ca_args, _ca_want in (
    ("Cooling + DHW returns to Heating + DHW", ("Cooling + DHW", _CA_OPTIONS), (True, ["Heating + DHW"], True)),
    ("Cooling + DHW returns to Heating where the select offers no Heating + DHW",
     ("Cooling + DHW", ("Heating", "Cooling", "Cooling + DHW")), (True, ["Heating"], True)),
    ("Cooling returns to Heating + DHW where the select offers no Heating",
     ("Cooling", ("Cooling", "Heating + DHW")), (True, ["Heating + DHW"], True)),
    ("a select offering no heating mode is written nothing and starts no cadence",
     ("Cooling", ("Cooling", "DHW (Hot Water)")), (False, [], False)),
):
    _ca_got = _ca_run(_ca_counter(*_ca_args))
    R.check(f"cooling return: {_ca_name}", _ca_got == _ca_want, f"{_ca_got}")


# E4. No write, one guard each; every case's null control is the first row,
# the same pass on a live Cooling select with nothing else changed.
async def _ca_guard(case):
    hass, coord = _ca_coord("Cooling + DHW" if case == "sensor" else ("Heating" if case == "heating" else "Cooling"),
                            entity="sensor.hp_mode" if case == "sensor" else "select.hp_mode")
    if case == "off":
        coord._mode = "off"
    if case == "released":
        coord._entry_released = True
    if case in ("dropout", "dropout-null"):  # the cycle's last good reading Cooling
        cap = _ca_pm.MODES["cool"]
        coord._pump_signals = SimpleNamespace(**{**vars(coord._pump_signals), "mode": cap})
        if case == "dropout":
            _ca_mode(hass, "select.hp_mode", "unavailable")
    else:
        await _ca_read(coord, 0)
    await _ca_cycle(coord)
    return [c for c in _ca_calls(hass) if c[1] == "select_option"]


for _ca_name, _ca_case, _ca_want in (
    ("null control: a live Cooling select is written Heating", "none", [_CA_HEAT]),
    ("optimizer Off: no write", "off", []),
    ("the select unavailable over the cycle's last good Cooling: no write", "dropout", []),
    ("null control: the same last good Cooling with the select readable: the write", "dropout-null", [_CA_HEAT]),
    ("a sensor mode slot reading Cooling + DHW: no write", "sensor", []),
    ("a select reading Heating: no write", "heating", []),
    ("the entry released: no write", "released", []),
):
    _ca_got = _ca_run(_ca_guard(_ca_case))
    R.check(f"cooling return guard: {_ca_name}", _ca_got == _ca_want, f"{_ca_got}")


# E4, the fault hold (R1): the fault slot on for 11 minutes (FAULT_HOLD_AFTER
# passed) writes no mode and no switch-on at the cycle or at the tick, raises
# only pump_fault_hold. Null control: the alarm reading a fresh off writes the
# mode, then the switch-on. Then the clear: the alarm set off, the tick at
# +1 min writes the mode and then the switch-on.
async def _ca_fault(state):
    hass, coord = _ca_coord("Cooling", fault=(state, -11))
    held = _ca_pa.state_for(coord)
    held.supply_unsub = lambda: None
    await _ca_read(coord, 0)
    on, _calls = await _ca_cycle(coord)
    wiring = _step_pass.SupplyWiring(coord.arbiter_inputs, _ca_boost.held_for(coord), coord._write_supply, _run_supply)
    _step_pass.note_supply(held, wiring, on, _CA_T0)
    seen = [(_ca_calls(hass), _ca_issues(hass))]
    for minute, alarm in ((1, state), (2, "off")):
        hass.states.set(_CA_FAULT, FakeState(alarm, last_updated=_CA_T0 + timedelta(minutes=-11 if alarm == state else minute)))
        _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
        try:
            await _step_pass.supply_tick(held, wiring)
        finally:
            _ca_dt.freeze(None)
        seen.append((_ca_calls(hass), _ca_issues(hass)))
    return seen


_ca_got = _ca_run(_ca_fault("on"))
R.check("cooling return guard: the fault on for 11 minutes: no mode and no switch-on at the cycle or the tick, "
        "only pump_fault_hold raised",
        _ca_got[:2] == [([], ["pump_fault_hold"]), ([], ["pump_fault_hold"])], f"{_ca_got}")
R.check("cooling return guard: the fault cleared: the next tick writes Heating, then the switch-on",
        _ca_got[2:] == [([_CA_HEAT, _CA_ON], [])], f"{_ca_got}")
_ca_got = _ca_run(_ca_fault("off"))
R.check("cooling return guard: null control: the alarm reading off: Heating, then the switch-on, at the cycle",
        _ca_got[0] == ([_CA_HEAT, _CA_ON], []), f"{_ca_got}")


# E5. The cadence: a select that never takes the write is written once inside
# RETRY_MINUTES and again after it; leaving cooling clears the record, so the
# next episode is written at once.
async def _ca_cadence():
    hass, coord = _ca_coord("Cooling", ack=False)
    held, counts = _ca_pa.state_for(coord), []
    for minute in (0, 2, _ca_pa.RETRY_MINUTES):  # due again at RETRY_MINUTES exactly
        _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
        try:
            await _ca_sh.cycle_pass(coord.entry, held, coord.arbiter_inputs(), coord._pump_signals)
        finally:
            _ca_dt.freeze(None)
        counts.append(len(_ca_calls(hass)))
    for minute, value in ((7, "Heating"), (8, "Cooling")):
        _ca_mode(hass, "select.hp_mode", value, minute=minute)
        _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
        try:
            await _ca_sh.cycle_pass(coord.entry, held, coord.arbiter_inputs(), coord._pump_signals)
        finally:
            _ca_dt.freeze(None)
        counts.append(len(_ca_calls(hass)))
    return counts


_ca_got = _ca_run(_ca_cadence())
R.check("cooling return cadence: one write inside RETRY_MINUTES, a second once it has passed, and leaving cooling "
        "lets the next episode write at once", _ca_got == [1, 1, 2, 2, 3], f"{_ca_got}")


# The write primitive: a refused call and an option the select does not offer
# answer False; null control: a call the select takes answers True.
async def _ca_prim(case):
    hass, _coord = _ca_coord("Cooling", refuse=case == "refused", options=("Cooling", "Heating"))
    return await _ca_pm.write_mode(hass, "select.hp_mode", "HEATDHW" if case == "absent" else "heat"), \
        len(_ca_calls(hass))


for _ca_name, _ca_case, _ca_want in (
    ("a refused select call answers False", "refused", (False, 1)),
    ("a mode the select does not offer answers False and calls nothing", "absent", (False, 0)),
    ("null control: a call the select takes answers True", "ok", (True, 1)),
):
    _ca_got = _ca_run(_ca_prim(_ca_case))
    R.check(f"pump_mode.write_mode: {_ca_name}", _ca_got == _ca_want, f"{_ca_got}")


R.section("R11-D12-cooling-writers: the space circuit's writers leave the user's cooling season alone")
# P2-G3 (D12 survey pass 2). The space circulation pump, the heat-curve displace
# (ECL110 topic and curve entity) and the valve target read the one predicate the
# supply switch reads (``pump_arbiter.cooling_mode``, via ``coordinator._space_let_go``).
# What they armed is handed back by ``supply_hold.cycle_pass`` on the
# ``cooling=True`` keys. The writers run as the cycle and the step tick run them
# (``_async_step_tail``) at a warm idle step, with a displace the plan asks.
from heatpump_optimizer import circulation as _cw_circ  # noqa: E402
from heatpump_optimizer import fault_hold as _cw_fh  # noqa: E402
from heatpump_optimizer import heat_curve as _cw_hc  # noqa: E402
from heatpump_optimizer import number_restore as _cw_nr  # noqa: E402
from heatpump_optimizer import off_restore as _cw_or  # noqa: E402

_CW_T0 = datetime(2026, 7, 10, 12, 0, tzinfo=UTC)
_CW_OPTS = ["Heating", "DHW", "Heating + DHW", "Cool", "Cool + DHW", "Auto"]
_CW_SURF = {"pump": "switch.circ", "valve": "number.valve", "ecl110": "ecl110/displace/set",
            "curve": "number.curve_off", "supply": "switch.hp"}
_CW_NUM = {"unit_of_measurement": "°C", "step": 1}


def _cw_coord(mode, *, pump=True, valve=True, curve=True, dhw=False, zones=1, displace=-2.0, fault=False):
    """A warm idle step (indoor 24.5, outdoor 24 C) on a fresh plan; ``mode`` the select's state, None unmapped."""
    hass = FakeHass({"sensor.indoor": FakeState("24.5", unit="°C"), "sensor.outdoor": FakeState("24.0", unit="°C"),
                     "switch.hp": FakeState("on"), "switch.circ": FakeState("on"),
                     "number.valve": FakeState("21", attributes={**_CW_NUM, "min": 15, "max": 30}),
                     "number.curve_off": FakeState("-3", attributes={**_CW_NUM, "min": -4, "max": 4})})
    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "heat_pump_switch_entity": "switch.hp"}
    if mode is not None:
        hass.states.set("select.hp_mode", FakeState(mode, attributes={"options": _CW_OPTS}))
        cfg["heat_pump_mode_entity"] = "select.hp_mode"
    if pump:
        cfg["space_circulation_pump_entity"] = "switch.circ"
    if valve:
        cfg.update(mixing_valve_mode="smart_write", mixing_valve_write_entity="number.valve", mixing_valve_target=22.0)
    if curve:
        cfg.update(ecl110_displace_set_topic="ecl110/displace/set", ecl110_displace_min=-5.0, ecl110_displace_max=5.0,
                   heat_curve_displace_entity="number.curve_off", heat_curve_target_kind="offset")
    if fault:
        cfg["heat_pump_fault_entity"] = "binary_sensor.fault"
        hass.states.set("binary_sensor.fault", FakeState("off", last_updated=_CW_T0 - timedelta(hours=1)))
    if dhw:
        cfg.update(dhw_temp_entity="sensor.dhw", dhw_tank_volume=180.0)
        hass.states.set("sensor.dhw", FakeState("47", unit="°C"))
    if zones == 2:
        cfg.update(two_zone_mode="on", upper_floor_temp_entity="sensor.up", lower_floor_temp_entity="sensor.lo")
        hass.states.set("sensor.up", FakeState("24", unit="°C"))
        hass.states.set("sensor.lo", FakeState("24.2", unit="°C"))
    # Each install its own entry: the off-restore record is persisted per entry id.
    coord = Coord(hass, FakeEntry(data=cfg, entry_id=f"cw_{mode}_{pump}{valve}{curve}{dhw}{zones}{displace}{fault}"))
    coord._mode = "auto"
    coord._optimization_result = SimpleNamespace(
        power_schedule=[0.0] * 8, dhw_power_schedule=[0.0] * 8, optimal_setpoints=[21.0] * 8,
        timestamps=[_CW_T0 + timedelta(minutes=15 * i) for i in range(8)])
    coord._current_action = {"heat_pump_on": False, "displace_value": displace}
    coord._plan_is_stale = lambda *a, **k: False  # a fresh plan; staleness is not the axis
    return hass, coord


async def _cw_pass(coord, apply=False):
    """The cycle's read, its restore pass where ``apply``, then the step-derived writers."""
    _ca_dt.freeze(_CW_T0)
    try:
        await coord._update_current_state()
        if apply:
            await coord._apply_action()
        await coord._async_step_tail()
    finally:
        _ca_dt.freeze(None)


def _cw_writes(hass, since=0):
    """Service calls production sent per surface, from call ``since`` on."""
    out = dict.fromkeys(_CW_SURF, 0)
    for _dom, _svc, data in hass.services.calls[since:]:
        for k, target in _CW_SURF.items():
            out[k] += (data or {}).get("entity_id") == target or (data or {}).get("topic") == target
    return out


# The matrix: the mode slot (heating, cooling, cooling with hot water, a mode the
# pump table does not know, unmapped) x hot water x zones x the curve surfaces x
# the space pump x the valve. Each row's expectation: one write per configured
# space writer outside cooling, none in it; the supply switch none (the step
# writers never write it). The heating rows are the null control: they read the
# same at the merge base. Each row asserts its own preconditions (two zones and hot
# water as configured), so a row that stopped building its axis refuses.
_CW_MODES = ("Heating", "Cool", "Cool + DHW", "Auto", None)
_cw_rows, _cw_bad = 0, []
for _m in _CW_MODES:
    for _dhw in (False, True):
        for _z in (1, 2):
            for _curve in (False, True):
                for _pump in (False, True):
                    for _valve in (False, True):
                        _h, _c = _cw_coord(_m, pump=_pump, valve=_valve, curve=_curve, dhw=_dhw, zones=_z)
                        _ca_run(_cw_pass(_c))
                        _cool = _m is not None and _ca_pm.capability(_m).cooling
                        _want = {"pump": _pump, "valve": _valve, "ecl110": _curve, "curve": _curve, "supply": False}
                        _want = {k: int(v and not _cool) for k, v in _want.items()}
                        _pre = (_c._thermal_params.two_zone_enabled == (_z == 2)
                                and _c._thermal_params.dhw_enabled == _dhw)
                        _cw_rows += 1
                        if _cw_writes(_h) != _want or not _pre:
                            _cw_bad.append((_m, _dhw, _z, _curve, _pump, _valve, _cw_writes(_h), _pre))
R.check(
    "every row of the matrix: the space writers write outside cooling and not in it "
    "(mode Cool and Cool + DHW), the null control rows (Heating, Auto, unmapped) unchanged",
    _cw_rows == 160 and not _cw_bad,
    f"rows={_cw_rows} bad_by_mode={ {m: sum(b[0] == m for b in _cw_bad) for m in _CW_MODES} }",
)


# The hand-back. A heating pass arms each writer (and the cycle writes the supply
# switch off). The select turned to cooling restores each to its baseline once:
# curve offset and topic to neutral 0, the valve to the 21 it read, the pump idled
# off by the heating pass back on. So is the supply switch the idle step had
# off (D16-s3-06). A second cooling pass writes nothing. Null control: back to Heating, the pump, the
# valve and the topic are written again (the curve entity's own rate guard holds).
async def _cw_handback():
    hass, coord = _cw_coord("Heating", displace=0.0)
    await _cw_pass(coord, apply=True)
    heat = _cw_writes(hass)
    hass.states.set("select.hp_mode", FakeState("Cool", attributes={"options": _CW_OPTS}))
    n0 = len(hass.services.calls)
    await _cw_pass(coord, apply=True)
    n1 = len(hass.services.calls)
    back = hass.services.calls[n0:n1]
    await _cw_pass(coord, apply=True)
    n2 = len(hass.services.calls)
    hass.states.set("select.hp_mode", FakeState("Heating", attributes={"options": _CW_OPTS}))
    hass.states.set("switch.circ", FakeState("on"))
    await _cw_pass(coord, apply=True)
    return heat, back, n2 - n1, _cw_writes(hass, n2)


_cw_hb = _ca_run(_cw_handback())
R.check(
    "the cooling hand-back: each armed space writer restored once to its baseline, the "
    "supply switch on again, nothing at the next cooling pass, the writers back in heating",
    not isinstance(_cw_hb, str)
    and _cw_hb[0] == {"pump": 1, "valve": 1, "ecl110": 1, "curve": 1, "supply": 1}
    and sorted((c[1], (c[2] or {}).get("entity_id") or (c[2] or {}).get("topic"),
                (c[2] or {}).get("value", (c[2] or {}).get("payload"))) for c in _cw_hb[1])
    == [("publish", "ecl110/displace/set", "0"), ("set_value", "number.curve_off", 0),
        ("set_value", "number.valve", 21), ("turn_on", "switch.circ", None), ("turn_on", "switch.hp", None)]
    and _cw_hb[2] == 0
    and (_cw_hb[3]["pump"], _cw_hb[3]["valve"], _cw_hb[3]["ecl110"]) == (1, 1, 1),
    f"{_cw_hb}",
)


# hacs/default#14201: the restore returns each pump to the state read before the
# optimizer's first write, never to a fixed on. Rows: the pump's prior state x the
# optimizer's writes (on alone, on then off, off alone, off then on); each restore
# writes the prior state once. The legacy row: a record an earlier release armed
# without a baseline (``null``, its neutral on) still switches the pump back on, so
# a pump held off across the upgrade is not left off. Null control: the prior-on rows
# restore on, as the fixed neutral did.
from homeassistant.helpers import storage as _cw_storage  # noqa: E402


async def _cw_prior_restore(prior, writes, legacy=False):
    hass = FakeHass({"switch.circ": FakeState(prior)})
    cfg = {"space_circulation_pump_entity": "switch.circ"}
    entry = FakeEntry(data=cfg, entry_id=f"cw_prior_{prior}_{'_'.join(map(str, writes))}_{legacy}")
    if legacy:
        _cw_storage._DISK[f"heatpump_optimizer_{entry.entry_id}_off_restore"] = '{"armed": {"circulation_space": null}}'
    for on in writes:
        await _cw_circ.command(hass, entry, cfg, _cw_circ.SPACE, on, "test")
    armed = await _cw_or.async_armed_entry(hass, entry, _cw_circ.SPACE)
    n0 = len(hass.services.calls)
    await _cw_or.async_restore(hass, entry, cfg, "mode_off")
    return [(svc, (data or {}).get("entity_id")) for _d, svc, data in hass.services.calls[n0:]], armed.before


async def _cw_legacy_hold():
    """What a stored record of an earlier release with no state gives back to."""
    from heatpump_optimizer import hold_migration
    entry = FakeEntry(data={"space_circulation_pump_entity": "switch.circ"}, entry_id="cw_legacy_hold")
    new = await hold_migration.async_migrated(FakeHass({}), entry, {"armed": {_cw_circ.SPACE: None}}, _cw_or._FACTORIES)
    return new["armed"][_cw_circ.SPACE]["value"]


_cw_prior_rows = [(p, w, False) for p in ("off", "on") for w in ((True,), (True, False), (False,), (False, True))]
_cw_prior_rows.append(("off", (), True))
_cw_prior_got = {row: _ca_run(_cw_prior_restore(*row)) for row in _cw_prior_rows}
# The captured baseline is the pump's own on/off value (1.0, 0.0); the legacy row holds on.
_cw_prior_want = {row: ([("turn_on" if row[0] == "on" or row[2] else "turn_off", "switch.circ")],
                        1.0 if row[0] == "on" or row[2] else 0.0)
                  for row in _cw_prior_rows}
_cw_legacy_value = _ca_run(_cw_legacy_hold())
R.check(
    "the circulation restore returns each pump to the state it read before the first write "
    "(a pump the user had off stays off); a legacy baseline-less record still restores on",
    len(_cw_prior_rows) == 9 and _cw_prior_got == _cw_prior_want and _cw_legacy_value == 1.0,
    f"legacy={_cw_legacy_value} { {k: v for k, v in _cw_prior_got.items() if v != _cw_prior_want[k]} }",
)

# The hand-back waits out a latched fault hold, as the stale one does. With the alarm
# on for 11 minutes (past FAULT_HOLD_AFTER, latched by the production consult) and
# the select turned to cooling, a pass restores nothing. Once the alarm clears, the
# next pass hands them back. Null control: the same install with no alarm hands them
# back at the first cooling pass (the hand-back check above).
async def _cw_fault_hold():
    hass, coord = _cw_coord("Heating", displace=0.0, fault=True)
    await _cw_pass(coord, apply=True)
    hass.states.set("select.hp_mode", FakeState("Cool", attributes={"options": _CW_OPTS}))
    seen = []
    for alarm, since in (("on", -11), ("off", 0)):
        hass.states.set("binary_sensor.fault", FakeState(alarm, last_updated=_CW_T0 + timedelta(minutes=since)))
        held = _cw_fh.consult(coord.entry, coord.arbiter_inputs(), _CW_T0)
        n0 = len(hass.services.calls)
        await _cw_pass(coord, apply=True)
        seen.append((held, sorted(_cw_writes(hass, n0).items())))
    return seen


_cw_fhb = _ca_run(_cw_fault_hold())
_cw_all = sorted({"pump": 1, "valve": 1, "ecl110": 1, "curve": 1, "supply": 1}.items())
R.check(
    "the cooling hand-back is held while the fault hold latches, and lands once it clears",
    _cw_fhb == [(True, sorted(dict.fromkeys(_CW_SURF, 0).items())), (False, _cw_all)],
    f"{_cw_fhb}",
)


# The table of exits, whole: every hold carries a deliberate disposition for a stale plan, a cooling mode, Home
# Assistant's stop and an unload, and one added without is refused here. In cooling the space circuit's are given back
# and a power switch the plan had off; the hot-water loop and the frequency serve hot water there too.
_CW_EXITS = {
    _ca_pa.SUPPLY: "plan_stale cooling stop unload", _ca_pa.CONSUMER: "unload",
    **{key: "grace unload" for slot, key in _ca_pa.HOLD_KEYS.items() if slot != "space_setpoint"},
    _cw_hc.CONSUMER: "plan_stale cooling unload", _cw_hc.MQTT_CONSUMER: "plan_stale cooling unload",
    _cw_nr.FREQUENCY_RESTORE: "plan_stale unload", _cw_nr.VALVE_RESTORE: "plan_stale cooling unload",
    _cw_circ.SPACE: "plan_stale cooling unload", _cw_circ.DHW: "unload",
}
_cw_exits = {key: kind.exits - {"mode_off", "remove"} for key, kind in _cw_or.HOLDS.items()}
R.check(
    "the one table names every writer's hold, each given back on Off and on removal, and its other exits are as decided",
    _cw_exits == {key: set(exits.split()) for key, exits in _CW_EXITS.items()}
    and all({"mode_off", "remove"} <= kind.exits for kind in _cw_or.HOLDS.values())
    and set(_CW_EXITS) <= set(_cw_or._FACTORIES) and next(iter(_cw_or.HOLDS)) == _ca_pa.SUPPLY,
    f"{_cw_exits}",
)


# --- R10-DRAW-MAP-EVIDENCE part B (design/R10-DRAW-MAP-EVIDENCE at 9aa450f5,
# approved at design-verdict f10dd418, its notes r12 and r14 to r18, and the
# owner's rulings of 2026-11-14). This is the power-response sweep, armed only by its
# own button. It holds up to five levels of the band at one set-point each. Its
# intervals feed the map rows and, at the band top, the ceiling store, and
# nothing else; and the button arms the ceiling probe before the fit where
# the pump's top is unlearned. Synthetic fixtures throughout.
R.section("R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence")
# The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState, Results, UTC, SHIPPED_CATALOGUES, TRANSLATED_LANGS, minutes_ago, with_config
from profiles import solve_inputs  # noqa: E402
import numpy as np
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.sysid import (
    HousePlant,
    PHASE_ARMED,
    PHASE_DONE,
    SysIdConfig,
    SystemIdentification,
)
from heatpump_optimizer.thermal_model import (
    ThermalModel, ThermalParameters, ThermalState, WeatherSeries)
from datetime import datetime, timezone as _tz_wf
from types import SimpleNamespace as _PaNS  # noqa: E402
from harness import FakeEntry as _pa_entry  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
import asyncio as _cp_aio  # noqa: E402
from types import SimpleNamespace as _CpNS  # noqa: E402
from harness import FakeEntry as _CpEntry  # noqa: E402
from heatpump_optimizer import boost as _cp_boost  # noqa: E402
from heatpump_optimizer import coordinator as _cp_cmod  # noqa: E402
from heatpump_optimizer import draw_range as _cp_dr  # noqa: E402
from heatpump_optimizer import sysid as _cp_sid  # noqa: E402
import asyncio as _fb_aio  # noqa: E402
import random as _fb_random  # noqa: E402
from heatpump_optimizer import pump_arbiter as _fb_pa  # noqa: E402
import asyncio as _fb_aio  # noqa: E402
import asyncio as _mr_aio  # noqa: E402
from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402
from heatpump_optimizer import pump_arbiter as _mr_pa  # noqa: E402
from heatpump_optimizer import store as _mr_store  # noqa: E402
from dataclasses import replace as _mr_dc_replace  # noqa: E402
from heatpump_optimizer import button as _sw_button  # noqa: E402
from heatpump_optimizer import sysid as _sw_sid  # noqa: E402
from heatpump_optimizer.thermal_model import FLOW_MIN_LIFT_K as _SW_LIFT  # noqa: E402
from heatpump_optimizer.thermal_model import flow_setpoint_for_level as _sw_map  # noqa: E402

_SW_T0 = datetime(2026, 1, 12, 23, 0, tzinfo=UTC)
_SW_S0 = _SW_T0.timestamp()
_SW_LEVELS = tuple((0, kw) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0))
_SW_HEAVY = HousePlant(ua=0.15, capacity=20.0, gains=0.3, slab_mass=10.0, slab_transfer=1.0)
_SW_FLAT = np.full(96, 0.5)


def _sw_cfg(**kw):
    return _sw_sid.SysIdConfig(**kw)


def _sw_store(n, days_ago, source=_mr_dr.SOURCE_PROBE, kw=3.0):
    d = _mr_dr.DrawRange()
    for i in range(n):
        d.observe_ceiling(kw, _SW_S0 - days_ago * 86400.0 - (n - 1 - i) * 1800.0, source)
    return d


# The levels and the arm (sysid.armable, the one place a press becomes a kind).
R.check(
    "the sweep's levels are the band's five fractions in run order, low first; a "
    "band with no minimum drops the level the plan books as off; a fixed-speed "
    "band is one level",
    _sw_sid.SWEEP_FRACTIONS == (0.0, 0.5, 0.25, 1.0, 0.75)
    and _sw_sid.sweep_levels_kw(1.0, 4.0) == (1.0, 2.5, 1.75, 4.0, 3.25)
    and _sw_sid.sweep_levels_kw(0.0, 4.0) == (2.0, 1.0, 4.0, 3.0)
    and _sw_sid.sweep_levels_kw(3.0, 3.0) == (3.0,),
    f"{_sw_sid.sweep_levels_kw(1.0, 4.0)} {_sw_sid.sweep_levels_kw(0.0, 4.0)}",
)
_sw_unasked = {
    _sw_sid.armable(_sw_cfg(), _SW_T0, last, samples, probe, None)[0]
    for last in (None, _SW_T0 - timedelta(days=3))
    for samples in (150, 482)
    for probe in (None, _mr_dr.DrawRange(), _sw_store(12, 31), _sw_store(4, 3))
}
_sw_asked = _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS)
R.check(
    "no press but the sweep button's arms a sweep: over 16 arms without its levels "
    "the kind is the fit, the probe or none; with them it is the sweep, on a house "
    "converged or not, and its reason is the upper cost bound, every level at the "
    "band top (5 x 0.5 h x 4.0 kW)",
    _sw_unasked == {"fit", "ceiling_probe", None}
    and _sw_asked[0] == _sw_sid.KIND_SWEEP == "power_sweep"
    and _sw_asked[1].startswith("up to 10.0 kWh (5 levels of 30 minutes at the 4.0 kW band top)")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(12, 1), _SW_T0, _SW_LEVELS)[0] == "power_sweep"
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None,
                        ((0, 1.0), (0, 4.0), (0, 2.5)))[1].startswith("up to 6.0 kWh (3 levels"),
    f"{_sw_unasked} {_sw_asked}",
)
R.check(
    "a sweep is refused, with the reason, where the install has no metered flow "
    "set-point, and where the band holds fewer than two levels (one refuses, two arm)",
    _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, None, None, _SW_LEVELS)
    == (None, "no metered flow set-point to sweep")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS[:1])
    == (None, "the configured power band is too narrow to sweep")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS[:2])[0] == "power_sweep",
)
# [CE] 2 (owner ruling S3): the probe before the fit where the top is unlearned.
_sw_ce = {
    "unlearned": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None),
    "no probe": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, None, None),
    "learned": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(12, 31), None),
    "learned, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(12, 1), None),
    "unlearned, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(4, 3), None),
    "unlearned, due": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(4, 7), None),
    "converged, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 3), None),
    "attempt": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), _SW_T0 - timedelta(days=3)),
}
R.check(
    "[CE] 2: an unconverged house whose pump's top is unlearned arms the probe first, "
    "with the reason; only unlearned, capable and clock-allowed moves -- with no "
    "probe install (null), a learned top, or the probe's clock waiting, the fit arms "
    "as before, naming the probe's wait where there is one",
    _sw_ce["unlearned"] == ("ceiling_probe", "the pump's top is not learned yet")
    and _sw_ce["unlearned, due"] == ("ceiling_probe", "the pump's top is not learned yet")
    and _sw_ce["no probe"] == ("fit", "") and _sw_ce["learned"] == ("fit", "")
    and _sw_ce["learned, waits"] == ("fit", "the ceiling probe ran 1.0 days ago, waiting for the 30 day minimum")
    and _sw_ce["unlearned, waits"] == ("fit", "the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum")
    and _sw_ce["attempt"] == ("fit", "the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum")
    and _sw_ce["converged, waits"] == (
        None, "house already converged; the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum"),
    f"{_sw_ce}",
)
# r14: the probe's clock reads probe rows only; the lapse and the solve band read every row.
_sw_mixed = _sw_store(11, 50)
_sw_mixed.observe_ceiling(3.0, _SW_S0 - 86400.0, _mr_dr.SOURCE_SWEEP)
_sw_only = _sw_store(12, 1, _mr_dr.SOURCE_SWEEP)
_sw_over = _sw_store(6, 2)
for _sw_i in range(6):
    _sw_over.observe_ceiling(3.0, _SW_S0 - 3600.0, _mr_dr.SOURCE_SWEEP)
_sw_over_n = len(_sw_over.ceiling)
for _sw_i in range(_mr_dr.CEILING_OVERDRAWS):
    _sw_over.observe(4.0, 4.0, 1.0, 5.0, (55.0, 55.0))
R.check(
    "r14: twelve sweep-only samples learn a top and leave the probe's clock unset, so "
    "a sweep sample never postpones a probe (four sweep samples a day old still arm "
    "it, four probe samples a day old do not); the lapse runs from the newest sample "
    "of either source; and an overdraw clears both sources alike",
    _sw_only.learned_max_kw(_SW_S0) == 3.0 and _sw_only.probe_since() is None
    and _sw_only.ceiling_since() == _SW_S0 - 86400.0
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 1, _mr_dr.SOURCE_SWEEP), None)[0] == "ceiling_probe"
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 1), None)[0] is None
    and _sw_mixed.learned_max_kw(_SW_S0) == 3.0 and _sw_store(11, 50).learned_max_kw(_SW_S0) is None
    and _sw_mixed.probe_since() == _SW_S0 - 50 * 86400.0
    and _sw_mixed.ceiling_since() == _SW_S0 - 86400.0
    and _sw_over_n == 12 and len(_sw_over.ceiling) == 0,
    f"{_sw_only.probe_since()} {_sw_mixed.probe_since()} {len(_sw_over.ceiling)}",
)
_sw_src_doc = _sw_mixed.as_dict()
_sw_src_back = _mr_dr.DrawRange.from_dict(_sw_src_doc)
R.check(
    "the ceiling row's source: a sweep's is a third cell, a probe's row keeps its two "
    "(a store with no sweep is unchanged); a two-cell row reads the probe's, an "
    "unknown source is dropped alone, and store.DOMAINS declares the cell",
    _sw_src_doc["ceiling"][0] == [3.0, _SW_S0 - 50 * 86400.0 - 18000.0]
    and _sw_src_doc["ceiling"][-1] == [3.0, _SW_S0 - 86400.0, "sweep"]
    and [c[2] for c in _sw_src_back.ceiling] == ["probe"] * 11 + ["sweep"]
    and list(_sw_src_back.ceiling) == list(_sw_mixed.ceiling)
    and [c[2] for c in _mr_dr.DrawRange.from_dict(
        {"ceiling": [[3.0, 1.0], [3.0, 2.0, "x"], [3.0, 3.0, "sweep"]]}).ceiling] == ["probe", "sweep"]
    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": _sw_src_doc}}) == []
    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": {
        **_sw_src_doc, "ceiling": [[3.0, 1.0, 7]]}}}) == ["accuracy/draw/ceiling/0/2"],
    f"{_sw_src_doc['ceiling'][-2:]}",
)


def _sw_arm(samples=150, probe=True, sweep=None, **cfg):
    s = _sw_sid.SystemIdentification(_sw_cfg(**cfg))
    before = s.result
    probe = _mr_dr.DrawRange() if probe is True else probe or None
    return s, s.arm(_SW_T0, learner_samples=samples, probe=probe, sweep=sweep), before


_sw_a_probe, _sw_a_fit, _sw_a_none, _sw_a_sweep = (
    _sw_arm(), _sw_arm(probe=_sw_store(4, 3)), _sw_arm(probe=False), _sw_arm(sweep=_SW_LEVELS))
R.check(
    "what the button says: the armed result names the kind and why (the probe first, "
    "the fit beside the probe's wait, the sweep with its cost bound); an install that "
    "cannot probe arms the fit and its result is the object it was (null)",
    all(a[1] for a in (_sw_a_probe, _sw_a_fit, _sw_a_none, _sw_a_sweep))
    and _sw_a_probe[0].result.reason == "armed the ceiling probe: the pump's top is not learned yet"
    and _sw_a_fit[0].result.reason
    == "armed the fit: the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum"
    and (_sw_a_none[0].kind, _sw_a_none[0].result) == ("fit", _sw_a_none[2])
    and _sw_a_none[0].result is _sw_a_none[2]
    and _sw_a_sweep[0].result.reason.startswith("armed the power-response sweep: up to 10.0 kWh")
    and _sw_a_sweep[0].result.completed is False and _sw_a_sweep[0].kind == "power_sweep"
    and _sw_a_sweep[0]._sweep == _SW_LEVELS and _sw_a_probe[0]._sweep == (),
    f"{_sw_a_probe[0].result.reason!r} {_sw_a_fit[0].result.reason!r} {_sw_a_sweep[0].result.reason!r}",
)
_sw_two = ThermalParameters(two_zone_enabled=True)
R.check(
    "a sweep arms on the probe's branch: no slab identifiability gate, no slab pair, "
    "and a two-zone plant kept for the comfort prediction",
    (lambda s: s.arm(_SW_T0, plant=_sw_two, learner_samples=150, probe=_mr_dr.DrawRange(), sweep=_SW_LEVELS)
     and s._slab_pair is None and s._two_zone_plant is not None)(_sw_sid.SystemIdentification(_sw_cfg())),
)

# The comfort pre-check (r12): every level at the band top, and every level at none.
_sw_cc = lambda house, outdoor, top, most=5: _sw_sid.sweep_level_count(  # noqa: E731
    house, None, 21.0, outdoor, top, _sw_cfg(), most)
_sw_one = lambda house, outdoor, q, k: _sw_sid._predict_step_excursion_plant(  # noqa: E731
    house, 21.0, outdoor, q, k * 0.5, 2.0)[0]
R.check(
    "the sweep's comfort bound, both sides: on the leaky house at -5 degC five levels "
    "at the band top fit 0.8 K but five with no heat do not, so four run (r12's zero "
    "lower bound); on the tight house five with no heat fit but five at the top do "
    "not, so three run; the heavy house runs five",
    _sw_cc(_CP_LEAKY, -5.0, 12.0) == 4 and _sw_one(_CP_LEAKY, -5.0, 12.0, 5) <= 0.8 < _sw_one(_CP_LEAKY, -5.0, 0.0, 5)
    and _sw_cc(_CP_TIGHT, -5.0, 12.0) == 3 and _sw_one(_CP_TIGHT, -5.0, 0.0, 5) <= 0.8 < _sw_one(_CP_TIGHT, -5.0, 12.0, 5)
    and _sw_cc(_SW_HEAVY, 2.0, 12.0) == 5,
    f"{_sw_cc(_CP_LEAKY, -5.0, 12.0)} {_sw_cc(_CP_TIGHT, -5.0, 12.0)}",
)
R.check(
    "the count never exceeds the levels on offer, and under two it is None: the wee "
    "house fits none, and no house fits a sweep of one",
    _sw_cc(_SW_HEAVY, 2.0, 12.0, 3) == 3 and _sw_cc(_SW_HEAVY, 2.0, 12.0, 2) == 2
    and _sw_cc(_SW_HEAVY, 2.0, 12.0, 1) is None and _sw_cc(_CP_WEE, 2.0, 15.0) is None,
)
R.check(
    "a two-zone plant is predicted on its own model under the two-zone headroom",
    _sw_sid._whole_bound(_sw_cfg(), None) == (0.8, None)
    and _sw_sid._whole_bound(_sw_cfg(), _sw_two)[0] == 0.8 - _sw_sid.TWO_ZONE_SIZING_HEADROOM_C
    and _sw_sid._whole_bound(_sw_cfg(), _sw_two)[1].params is _sw_two,
)

# The hour, the price and the start gate.
_SW_SPIKE = np.where(np.arange(96) == 5, 2.0, 0.5)
R.check(
    "the cheap night cycles from now: twelve from 23:00 on a flat horizon or with "
    "none, three from 03:30; a dear quarter in the third half hour leaves two, and "
    "counted from the fourth it leaves the nine after it; a horizon that ends leaves "
    "the cycles it covers whole",
    _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT) == 12
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, None) == 12
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0.replace(hour=3, minute=30), _SW_FLAT) == 3
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0.replace(hour=12), _SW_FLAT) == 0
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE) == 2
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE, 3) == 9
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT, 11) == 1
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT, 12) == 0
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, np.full(5, 0.5)) == 2
    and _sw_sid.cheap_night_cycles(_sw_cfg(start_hour=0, end_hour=24), _SW_T0, _SW_FLAT) == 48,
    f"{_sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE)}",
)
_SW_NARROW = "the band between the water and the heating ceiling is too narrow for a sweep"
_sw_gate = lambda at, horizon: _sw_sid._sweep_start_refusal(_sw_cfg(), at, horizon)  # noqa: E731
R.check(
    "the sweep's start gate: two levels must fit the cheap night hours left once the "
    "settle and the cycle after it are over (02:30 starts, 03:00 does not); a dear "
    "quarter in the second level's half hour defers, one during the settle or in the "
    "third level's does not",
    _sw_gate(_SW_T0, _SW_FLAT) is None
    and _sw_gate(_SW_T0.replace(hour=2, minute=30), _SW_FLAT) is None
    and _sw_gate(_SW_T0.replace(hour=3), _SW_FLAT) == "too few cheap night hours are left for a sweep"
    and _sw_gate(_SW_T0, np.where(np.arange(96) == 8, 2.0, 0.5))
    == "too few cheap night hours are left for a sweep"
    and _sw_gate(_SW_T0, _SW_SPIKE) is None
    and _sw_gate(_SW_T0, np.where(np.arange(96) == 10, 2.0, 0.5)) is None,
)


def _sw_at(kind, phase, band, calls=None):
    s = _sw_sid.SystemIdentification(_sw_cfg())
    s.kind, s.phase = kind, phase

    def read():
        if calls is not None:
            calls.append(kind)
        return band

    return _sw_sid.sweep_hold_reason(s, read)


_sw_band_reads = []
R.check(
    "the sweep's hold on the water: armed or settling, a band of 8 K passes and one "
    "under it names the band, not the water (D6-s11-10); with no band read it says "
    "so; once the levels run, and for any other kind, nothing is held and the band is "
    "not even read",
    _sw_at("power_sweep", _sw_sid.PHASE_ARMED, 8.0) is None
    and _sw_at("power_sweep", _sw_sid.PHASE_ARMED, 7.9) == _sw_sid.SWEEP_WARM_REASON
    == _SW_NARROW
    and _sw_at("power_sweep", _sw_sid.PHASE_SETTLING, 7.9) == _sw_sid.SWEEP_WARM_REASON
    and _sw_at("power_sweep", _sw_sid.PHASE_SETTLING, 8.0) is None
    and _sw_at("power_sweep", _sw_sid.PHASE_ARMED, None) == "no flow set-point band is read"
    and all(_sw_at("power_sweep", phase, 1.0, _sw_band_reads) is None for phase in (
        _sw_sid.PHASE_STEP, _sw_sid.PHASE_DONE, _sw_sid.PHASE_ABORTED, _sw_sid.PHASE_IDLE))
    and all(_sw_at(kind, _sw_sid.PHASE_ARMED, 1.0, _sw_band_reads) is None for kind in ("fit", "ceiling_probe"))
    and _sw_band_reads == [],
    f"{_sw_band_reads}",
)


def _sw_run(prices=_SW_FLAT, price=0.5, band=20.0, cycles=10, at=_SW_T0, house=_SW_HEAVY, levels=_SW_LEVELS,
            sweep=True, **cfg):
    """An armed sweep (or, ``sweep`` False, a probe) stepped ``cycles`` times;
    ``prices``, ``price`` and ``band`` may be callables of the cycle index."""
    s = _sw_sid.SystemIdentification(_sw_cfg(**cfg))
    s.arm(at, learner_samples=482, probe=_mr_dr.DrawRange(), sweep=levels if sweep else None)
    call = lambda v, k: v(k) if callable(v) else v  # noqa: E731
    out = []
    for k in range(cycles):
        # The coordinator's order: the hold first, then the step.
        why = _sw_sid.sweep_hold_reason(s, lambda: call(band, k))
        if why is not None:
            s.stand_down(why)
        out.append(None if why is not None else s.step(
            at + timedelta(minutes=30 * k), 21.0, 2.0, call(price, k), call(prices, k), 482, 4.0,
            cop=3.0, plan_power_kw=2.0, house=house))
    return s, out


_sw_full, _sw_full_out = _sw_run()
R.check(
    "a sweep night on a flat price (owner ruling S1): it settles an hour on the plan, "
    "commands its five levels for one cycle each in run order, then hands back to the "
    "plan; it fits and adopts nothing, never sets the fit's last run or the probe's "
    "clock, and its outcome counts the levels held",
    _sw_full_out == [None, None, None, 1.0, 2.5, 1.75, 4.0, 3.25, None, None]
    and _sw_full.phase == _sw_sid.PHASE_DONE and _sw_full.result.completed is False
    and _sw_full.result.reason
    == "power-response sweep held 5 of 5 levels; per-level yield in the draw diagnostics"
    and _sw_full.last_run is None and _sw_full.probe_run is None and _sw_full.held is None
    and _sw_full.as_dict()["kind"] == "power_sweep",
    f"{_sw_full_out} {_sw_full.result.reason!r}",
)
_sw_probe_flat, _sw_probe_flat_out = _sw_run(sweep=False)
R.check(
    "null: the same flat night arms a probe that never starts (only the probe "
    "refuses a flat price)",
    _sw_probe_flat.kind == "ceiling_probe" and _sw_probe_flat.phase == _sw_sid.PHASE_ARMED
    and _sw_probe_flat_out == [None] * 10,
)


def _sw_starve(prices, house, max_kw, nights=2):
    """[CE] 2's precondition (fix review of #3933): presses on an unconverged
    house with an unlearned top, one per night, each night stepped ten cycles;
    the kind, phase and reason each press ends in."""
    s, store, out = _sw_sid.SystemIdentification(_sw_cfg()), _mr_dr.DrawRange(), []
    for night in range(nights):
        at = _SW_T0 + timedelta(days=night)
        s.arm(at, learner_samples=150, probe=store)
        for k in range(10):
            s.step(at + timedelta(minutes=30 * k), 21.0, 2.0, 0.5, prices, 150, max_kw,
                   cop=3.0, plan_power_kw=2.0, house=house)
        out.append((s.kind, s.phase, s.result.reason))
    return out


_SW_SPREAD = np.linspace(0.5, 2.0, 96)
_SW_LIGHT = HousePlant(ua=0.10, capacity=1.5, gains=0.3)
_sw_starved = {
    "flat": _sw_starve(_SW_FLAT, _SW_HEAVY, 4.0),
    "no step": _sw_starve(_SW_SPREAD, _SW_LIGHT, 8.0),
    "spread": _sw_starve(_SW_SPREAD, _SW_HEAVY, 4.0, nights=1),
}
R.check(
    "[CE] 2's precondition: a probe-first arm that cannot learn the top hands the next "
    "press to the fit -- on a flat price the armed probe stands down at its first night "
    "cycle, where no two-cycle step fits it aborts as before -- and the next press runs "
    "the fit; null, a spread price on the heavy house runs the probe itself",
    _sw_starved["flat"][0] == ("ceiling_probe", _sw_sid.PHASE_ABORTED,
                               "a flat price has no cheap hour to probe in; the next press arms the fit")
    and _sw_starved["flat"][1][:2] == ("fit", _sw_sid.PHASE_RELAX)
    and _sw_starved["no step"][0] == ("ceiling_probe", _sw_sid.PHASE_ABORTED,
                                      "no probe step of two cycles fits within the comfort bound")
    and _sw_starved["no step"][1][0] == "fit" and _sw_starved["no step"][1][1] != _sw_sid.PHASE_ARMED
    and _sw_starved["spread"] == [("ceiling_probe", _sw_sid.PHASE_DONE, "ceiling probe ran 2.0 h at 4.00 kW")],
    f"{_sw_starved}",
)
R.check(
    "[CE] 2's precondition, the arm: a missed probe skips the probe-first arm only while "
    "the fit may arm; a fit armed since clears it, and with the fit waiting or the house "
    "converged the probe arms on its clock as before",
    _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, probe_missed=True) == ("fit", "")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _mr_dr.DrawRange(), None, probe_missed=True)
    == ("ceiling_probe", "")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, _SW_T0 - timedelta(days=1), 150, _mr_dr.DrawRange(), None,
                        probe_missed=True) == ("ceiling_probe", ""),
    "",
)
_sw_cleared = _sw_sid.SystemIdentification(_sw_cfg())
_sw_cleared.probe_missed = True
_sw_cleared.arm(_SW_T0, learner_samples=150, probe=_mr_dr.DrawRange())
_sw_cleared_kind = _sw_cleared.kind
_sw_cleared.phase = _sw_sid.PHASE_IDLE
_sw_cleared.arm(_SW_T0, learner_samples=150, probe=_mr_dr.DrawRange())
R.check(
    "a press after the fit armed tries the probe first again (the miss is cleared by "
    "the fit's arm, not by time)",
    (_sw_cleared_kind, _sw_cleared.kind, _sw_cleared.probe_missed) == ("fit", "ceiling_probe", False),
    f"{_sw_cleared_kind} {_sw_cleared.kind} {_sw_cleared.probe_missed}",
)
_sw_warm, _sw_warm_out = _sw_run(band=6.0, cycles=3)
_sw_cooled, _sw_cooled_out = _sw_run(band=lambda k: 6.0 if k < 2 else 20.0, cycles=4)
R.check(
    "an armed sweep on too narrow a band stays armed and publishes the reason as its "
    "hold; once the band opens it starts and the hold clears",
    _sw_warm.phase == _sw_sid.PHASE_ARMED and _sw_warm.held == _SW_NARROW
    and _sw_warm_out == [None] * 3 and _sw_warm.as_dict()["held"] == _sw_warm.held
    and _sw_cooled.phase == _sw_sid.PHASE_SETTLING and _sw_cooled.held is None,
    f"{_sw_warm.phase} {_sw_warm.held!r} / {_sw_cooled.phase} {_sw_cooled.held!r}",
)
_sw_stale = _sw_sid.SystemIdentification(_sw_cfg())
_sw_stale.arm(_SW_T0, learner_samples=482, probe=_mr_dr.DrawRange(), sweep=_SW_LEVELS)
_sw_stale.stand_down("an open window")
_sw_stale.step(_SW_T0.replace(hour=12), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
_sw_stale_noon = (_sw_stale.phase, _sw_stale.held)
_sw_stale.step(_SW_T0.replace(hour=3), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
_sw_stale_probe = _sw_sid.SystemIdentification(_sw_cfg())
_sw_stale_probe.arm(_SW_T0, learner_samples=482, probe=_mr_dr.DrawRange())
_sw_stale_probe.stand_down("an open window")
_sw_stale_probe.step(_SW_T0.replace(hour=12), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
_sw_stale_probe_noon = (_sw_stale_probe.phase, _sw_stale_probe.held)
_sw_stale_probe.stand_down("a defrost")
_sw_stale_fit = _sw_sid.SystemIdentification(_sw_cfg())
_sw_stale_fit.probe_missed = True
_sw_stale_fit.arm(_SW_T0, learner_samples=150, probe=_mr_dr.DrawRange())
_sw_stale_fit.stand_down("an open window")
_sw_stale_fit.step(_SW_T0.replace(hour=12), 21.0, 2.0, 0.5, _SW_FLAT, 150, 4.0, house=_SW_HEAVY)
_sw_short_probe = _sw_sid.SystemIdentification(_sw_cfg())
_sw_short_probe.arm(_SW_T0, learner_samples=482, probe=_mr_dr.DrawRange())
_sw_short_at = _SW_T0.replace(hour=3) + timedelta(days=1)
_sw_short_probe.step(_sw_short_at, 21.0, 2.0, 0.5, _SW_SPREAD, 482, 4.0, cop=3.0, plan_power_kw=2.0, house=_SW_HEAVY)
R.check(
    "an armed sweep's hold is the cycle's own: a cycle nothing stood down clears an "
    "earlier hold while the hour is wrong, and at 03:00 names the short night; so does "
    "an armed probe's and fit's (R11-RECUT-sysid); null, a cycle that stands the probe "
    "down again holds it with that cycle's reason; a probe waits at 03:00 too, since "
    "one cheap cycle is left after its settle and it needs two (D6-s1-88's probe window)",
    _sw_stale_noon == (_sw_sid.PHASE_ARMED, None)
    and (_sw_stale.phase, _sw_stale.held) == (_sw_sid.PHASE_ARMED, "too few cheap night hours are left for a sweep")
    and _sw_stale_probe.kind == _sw_sid.KIND_PROBE and _sw_stale_probe_noon == (_sw_sid.PHASE_ARMED, None)
    and (_sw_stale_probe.phase, _sw_stale_probe.held) == (_sw_sid.PHASE_ARMED, "a defrost")
    and _sw_stale_fit.kind == _sw_sid.KIND_FIT
    and (_sw_stale_fit.phase, _sw_stale_fit.held) == (_sw_sid.PHASE_ARMED, None)
    and _sw_sid._sweep_start_refusal(_sw_cfg(), _sw_short_at, _SW_SPREAD) is not None
    and (_sw_short_probe.kind, _sw_short_probe.phase, _sw_short_probe.held)
    == (_sw_sid.KIND_PROBE, _sw_sid.PHASE_ARMED, "too few cheap night hours are left for a probe"),
    f"{_sw_stale_noon} {_sw_stale.held!r} {_sw_stale_probe_noon} {_sw_stale_probe.held!r} "
    f"{_sw_stale_fit.kind} {_sw_stale_fit.phase} {_sw_stale_fit.held!r} "
    f"{_sw_short_probe.phase} {_sw_short_probe.held!r}",
)
_sw_r15, _sw_r15_out = _sw_run(band=lambda k: 20.0 if k < 2 else 7.0)
_sw_running, _sw_running_out = _sw_run(band=lambda k: 20.0 if k < 3 else 2.0)
R.check(
    "r15: the band is read through the settle, to the cycle that maps the levels; "
    "collapsed there, the sweep ends with the reason and commands nothing; collapsed "
    "only once the levels run (the water has warmed under a held floor), it runs on",
    _sw_r15.phase == _sw_sid.PHASE_ABORTED and _sw_r15.result.reason == _SW_NARROW
    and _sw_r15_out == [None] * 10 and _sw_running_out == _sw_full_out,
    f"{_sw_r15.phase} {_sw_r15.result.reason!r}",
)
_sw_late, _sw_late_out = _sw_run(at=_SW_T0.replace(hour=2) + timedelta(days=1), cycles=8)
_sw_edge, _sw_edge_out = _sw_run(at=_SW_T0.replace(hour=2, minute=30) + timedelta(days=1), cycles=6)
R.check(
    "r15: the levels are cut to the cheap night cycles left after the settle: armed at "
    "02:00 three levels run (03:30 to 05:00), those first in run order since none "
    "holds a row; armed at 02:30 two do",
    _sw_late_out == [None, None, None, 1.0, 2.5, 1.75, None, None]
    and _sw_late.result.reason.startswith("power-response sweep held 3 of 3 levels")
    and _sw_edge_out == [None, None, None, 1.0, 2.5, None],
    f"{_sw_late_out} {_sw_edge_out}",
)
_sw_short, _ = _sw_run(prices=lambda k: _SW_FLAT if k < 2 else np.where(np.arange(96) == 4, 2.0, 0.5), cycles=4)
_sw_cold, _ = _sw_run(house=_CP_WEE, cycles=4)
R.check(
    "after the settle a sweep with under two cheap cycles left, or one no two levels "
    "of which fit the comfort bound, aborts with its own reason",
    _sw_short.phase == _sw_sid.PHASE_ABORTED
    and _sw_short.result.reason == "too few cheap night hours are left for a sweep"
    and _sw_cold.phase == _sw_sid.PHASE_ABORTED
    and _sw_cold.result.reason == "no sweep fits within the comfort bound",
    f"{_sw_short.result.reason!r} {_sw_cold.result.reason!r}",
)
_sw_dear, _sw_dear_out = _sw_run(price=lambda k: 0.5 if k < 5 else 1.5,
                                 prices=lambda k: _SW_FLAT if k < 5 else np.linspace(0.5, 2.0, 96))
_sw_unpriced, _sw_unpriced_out = _sw_run(price=lambda k: 0.5 if k < 6 else None)
_sw_noon, _ = _sw_run(cycles=5)
_sw_noon_kept = _sw_sid._sweep_level(_sw_noon, _SW_T0.replace(hour=12), 1.5, 0.5, _SW_FLAT)
R.check(
    "at a level boundary the hour and the price are read again: a price past the "
    "cutoff before the third level ends the sweep with two held, a price gone unread "
    "before the fourth with three, and an hour outside the night window ends it too; "
    "nothing is aborted and the levels held are counted",
    _sw_dear_out == [None, None, None, 1.0, 2.5, None, None, None, None, None]
    and _sw_dear.phase == _sw_sid.PHASE_DONE
    and _sw_dear.result.reason.startswith("power-response sweep held 2 of 5 levels")
    and _sw_unpriced_out == [None, None, None, 1.0, 2.5, 1.75, None, None, None, None]
    and _sw_unpriced.phase == _sw_sid.PHASE_DONE
    and _sw_unpriced.result.reason.startswith("power-response sweep held 3 of 5 levels")
    and _sw_noon_kept is False and _sw_noon.phase == _sw_sid.PHASE_DONE
    and _sw_noon.result.reason.startswith("power-response sweep held 2 of 5 levels"),
    f"{_sw_dear_out} {_sw_dear.result.reason!r} / {_sw_unpriced_out} / {_sw_noon.result.reason!r}",
)


def _sw_level_at(elapsed_h):
    s = _sw_sid.SystemIdentification(_sw_cfg())
    s.kind, s._sweep = _sw_sid.KIND_SWEEP, ((0, 1.0), (0, 2.5))
    s._first_command = _sw_sid.CYCLE_HOURS
    try:
        return _sw_sid._sweep_level(s, _SW_T0, elapsed_h, 0.5, _SW_FLAT), s._step_power, s.phase
    except IndexError as err:
        return f"IndexError: {err}"


_sw_lv = {h: _sw_level_at(h) for h in (0.0, 0.1, _sw_sid.CYCLE_HOURS, 2 * _sw_sid.CYCLE_HOURS,
                                         3 * _sw_sid.CYCLE_HOURS, 9 * _sw_sid.CYCLE_HOURS)}
R.check(
    "a sweep's level index is clamped at both ends of its run: a pass at or minutes "
    "into the step, before the first boundary, holds the first level (not the last), "
    "and a tick landing a cycle or more past the last level holds the last one, still "
    "running, rather than indexing past the levels",
    _sw_lv[0.0][:2] == _sw_lv[0.1][:2] == _sw_lv[_sw_sid.CYCLE_HOURS][:2] == (True, 1.0)
    and _sw_lv[2 * _sw_sid.CYCLE_HOURS][:2] == (True, 2.5)
    and _sw_lv[3 * _sw_sid.CYCLE_HOURS][:2] == _sw_lv[9 * _sw_sid.CYCLE_HOURS][:2] == (True, 2.5)
    and all(v[2] != _sw_sid.PHASE_DONE for v in _sw_lv.values()),
    f"{_sw_lv}",
)
_sw_first_dear, _sw_first_dear_out = _sw_run(price=lambda k: 0.5 if k < 3 else 1.5,
                                             prices=lambda k: _SW_FLAT if k < 3 else np.linspace(0.5, 2.0, 96),
                                             cycles=5)
R.check(
    "the first level runs on the start's own judgement: a price that turned dear by "
    "its command still holds it, and the second boundary ends the sweep with one",
    _sw_first_dear_out == [None, None, None, 1.0, None]
    and _sw_first_dear.result.reason.startswith("power-response sweep held 1 of 5 levels"),
    f"{_sw_first_dear_out}",
)
_sw_rows = tuple((rows, kw) for rows, kw in zip((2, 0, 1, 3, 0), _sw_sid.sweep_levels_kw(1.0, 4.0)))
_sw_pick, _sw_pick_out = _sw_run(levels=_sw_rows, at=_SW_T0.replace(hour=2) + timedelta(days=1), cycles=8)
R.check(
    "successive presses complete the set: of three levels the night admits, the three "
    "holding the fewest rows at the arm run (2.5, 1.75 and 3.25 kW; the bottom and "
    "the top, with 2 and 3 rows, wait), still in run order",
    _sw_pick_out == [None, None, None, 2.5, 1.75, 3.25, None, None]
    and _sw_pick._sweep == ((0, 2.5), (1, 1.75), (0, 3.25)),
    f"{_sw_pick_out} {_sw_pick._sweep}",
)
_sw_p_run, _ = _sw_run(prices=np.linspace(0.5, 2.0, 96), sweep=False)
R.check(
    "a probe's outcome is worded as before, and its step power is not the sweep's to set",
    _sw_p_run.result.reason == "ceiling probe ran 2.0 h at 4.00 kW" and _sw_p_run.probe_run is not None,
    f"{_sw_p_run.result.reason!r}",
)
_sw_act = _sw_sid.override_action(
    {"power": 2.0, "dhw_power": 1.0, "mode": "eco", "space_reason": "cheap", "dhw_reason": "cheap"},
    3.25, "power_sweep", 4.0)
R.check(
    "the experiment's action has one owner: the plan's action with the command, its "
    "normalised power, the supply it books, the experiment's mode, its kind, and the "
    "experiment as both channels' reason; a zero command books the supply off and a "
    "zero band top does not divide by zero",
    _sw_act == {"power": 3.25, "dhw_power": 1.0, "mode": "system_identification", "kind": "power_sweep",
                "power_normalized": 0.8125, "heat_pump_on": True,
                "space_reason": "system_identification", "dhw_reason": "system_identification"}
    and _sw_sid.override_action({}, 0.0, "fit", 4.0)["heat_pump_on"] is False
    and _sw_sid.override_action({}, 0.05, "fit", 0.0)["power_normalized"] == 0.5,
    f"{_sw_act}",
)

# The arbiter: the origin, the held floor, the hot-water bound.
_sw_in = _FbCoord().arbiter_inputs()
_sw_action = lambda kind, kw=2.0: {"mode": "system_identification", "power": kw, "kind": kind}  # noqa: E731
R.check(
    "pass_origin maps the sweep kind to the sweep origin, whatever duty the pass "
    "served; draw_range's routing reads the same word",
    _mr_pa.pass_origin(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep")), "space", False, None, _mr_now)
    == _mr_pa.pass_origin(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep")), "dhw", False, None, _mr_now)
    == _mr_pa.ORIGIN_SWEEP == _mr_dr.ORIGIN_SWEEP == "sweep"
    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep"))) == "power_sweep"
    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action={"mode": "system_identification"})) == ""
    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action={"mode": "eco", "kind": "power_sweep"})) is None
    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action=None)) is None,
)


class _SwCoord:
    """The arbiter's coordinator surface on a flow set-point install with a
    return sensor, a meter and a tank: band 1.0-4.0 kW, ceiling 55 degC."""

    SET, INLET = "number.sw_set", "sensor.sw_return"

    def __init__(self, inlet=30.0, step=0.5):
        self.hass = FakeHass({
            self.SET: FakeState("35", attributes={"min": 25, "max": 63, "step": step}),
            self.INLET: FakeState(f"{inlet:.2f}", unit="°C"),
            "select.sw_mode": FakeState("Heating", attributes={"options": list(_CP_OPTS)}),
            "number.sw_dhw": FakeState("48", attributes={"min": 40, "max": 63}),
        })
        self._config = EntryConfig.from_mapping({
            "pump_duty_mode": "control", "space_setpoint_entity": self.SET, "space_setpoint_unit": "flow",
            "heat_pump_return_temp_entity": self.INLET, "heat_pump_power_entity": "sensor.sw_power",
            "heat_pump_mode_entity": "select.sw_mode", "dhw_setpoint_entity": "number.sw_dhw",
        })
        self._current_action = {"mode": "eco", "power": 2.0}
        self._thermal_params = _PaNS(dhw_setpoint=48.0, dhw_tank_setpoint=48.0, dhw_max_temp=48.0, min_electrical_power=1.0,
                                     max_electrical_power=4.0, **SEPARATE_TANK)
        self._optimization_result = _PaNS(
            timestamps=[_SW_T0 + timedelta(minutes=15 * i) for i in range(48)], power_schedule=[2.0] * 48,
            dhw_power_schedule=[0.0] * 48, optimal_setpoints=[21.0] * 48)
        self.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=None,
                           dhw_start_hysteresis_k=None)
        self.entry = _pa_entry(entry_id=f"sw{next(_FB_IDS)}")
        self.draw, self.power = _mr_dr.DrawRange(), None

    def _plan_is_stale(self):
        return False

    def arbiter_inputs(self):
        return _mr_pa.ArbiterInputs(
            hass=self.hass, config=self._config, mode=_PA_AUTO, plan=self._optimization_result,
            plan_stale=False, entry_released=False, state=self.state,
            thermal=_PaNS(params=self._thermal_params, curve_flow_temp=lambda _o: 34.2),
            params=self._thermal_params, action=self._current_action, measured_power_kw=self.power,
            disinfecting=False, draw=self.draw)


class _SwPump:
    """A synthetic pump behind ``_SwCoord``. It runs while the register sits
    above the inlet. It draws 0.4 kW + 0.25 kW per K of lift up to a 3.2 kW
    top under the configured 4.0. The inlet rises ``drift`` K a minute."""

    def __init__(self, coord, inlet=30.0, drift=0.02):
        self.coord, self.inlet, self.drift = coord, inlet, drift
        self.held = _mr_pa.state_for(coord)
        self.held.loaded = True
        self.register, self.seen, self.starts, self.running = 35.0, 0, 0, False
        self.readings = []

    def kw(self):
        lift = self.register - self.inlet
        return min(0.4 + 0.25 * lift, 3.2) if lift > 0.0 else 0.05

    def minute(self, now):
        c = self.coord
        c.power = round(self.kw(), 3)
        self.readings.append((now, c.power))
        c.hass.states.get(c.INLET).state = f"{self.inlet:.2f}"
        _mr_aio.run(_mr_pa._arbitrate(c, self.held, c.arbiter_inputs(), "control", now))
        sent = [float(d["value"]) for _dom, _s, d in c.hass.services.calls[self.seen:]
                if (d or {}).get("entity_id") == c.SET]
        self.seen = len(c.hass.services.calls)
        if sent:
            self.register = sent[-1]
            c.hass.states.get(c.SET).state = f"{self.register}"
        runs = self.register > self.inlet
        self.starts += runs and not self.running
        self.running = runs
        self.inlet += self.drift
        return self.register


def _sw_hold(kind, drift=0.05, minutes=30):
    """Five levels of ``minutes`` each under an experiment action naming
    ``kind``: the set-points written per level, and the floor held."""
    coord = _SwCoord(32.0, step=1.0)
    pump = _SwPump(coord, 32.0, drift)
    written, floors = [], []
    for i, kw in enumerate(_sw_sid.sweep_levels_kw(1.0, 4.0)):
        coord._current_action = {"mode": "system_identification", "power": kw, **kind}
        written.append(sorted({pump.minute(_SW_T0 + timedelta(minutes=minutes * i + m)) for m in range(minutes)}))
        floors.append(pump.held.sweep_floor_c)
    return written, floors, coord, pump


_sw_held, _sw_held_floors, _sw_held_c, _sw_held_p = _sw_hold({"kind": "power_sweep"})
_sw_remap, _sw_remap_floors, _, _ = _sw_hold({"kind": "fit"})
_sw_floor0 = _sw_held_floors[0]
R.check(
    "through the production _arbitrate, the inlet rising 0.05 K a minute: a sweep "
    "writes one set-point per level, each the map of its level on the floor its "
    "first pass read (the inlet then plus the lift), five distinct; the same levels "
    "under the fit's kind (null) re-map on the inlet of each pass and write several",
    all(len(w) == 1 for w in _sw_held) and len({w[0] for w in _sw_held}) == 5
    and _sw_held_floors == [_sw_floor0] * 5 and _sw_floor0 == 32.0 + _SW_LIFT
    and [w[0] for w in _sw_held] == [
        float(round(_sw_map(kw, 1.0, 4.0, 55.0, _sw_floor0))) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0)]
    and max(len(w) for w in _sw_remap) > 1 and _sw_remap_floors == [None] * 5,
    f"held {_sw_held} floor {_sw_held_floors} remap {_sw_remap}",
)
_sw_held_c._current_action = {"mode": "eco", "power": 2.0}
_sw_after = _sw_held_p.minute(_SW_T0 + timedelta(minutes=151))
_sw_after_floor = _sw_held_p.held.sweep_floor_c
_sw_live_floor = _sw_held_p.held.last_pass.floor_c
R.check(
    "r16: the first pass whose action is not a sweep's forgets the held floor, and "
    "the plan's level maps on the inlet of that pass (r1: a reload starts from a "
    "fresh state, which holds none)",
    _sw_after_floor is None and _mr_pa.ArbiterState().sweep_floor_c is None
    and abs(_sw_live_floor - (_sw_held_p.inlet - 0.05 + _SW_LIFT)) < 1e-6
    and _sw_live_floor > _sw_floor0 + 5.0,
    f"{_sw_after_floor} live {_sw_live_floor} held {_sw_floor0}",
)
_sw_idle_c = _SwCoord()
_sw_idle_c._current_action = _sw_action("power_sweep", 0.0)
_sw_idle_p = _SwPump(_sw_idle_c)
_sw_idle_p.held.sweep_floor_c = 40.0
_sw_idle_c._current_action = _sw_action("ceiling_probe", 4.0)
_sw_idle_p.minute(_SW_T0)
R.check(
    "r16: a probe's pass forgets a sweep's floor too (any kind but the sweep's)",
    _sw_idle_p.held.sweep_floor_c is None,
)
_sw_band_c = _SwCoord(30.0)
_sw_indoor = _SwCoord(30.0)
_sw_indoor._config = EntryConfig.from_mapping({**_sw_indoor._config.raw, "space_setpoint_unit": "indoor"})
R.check(
    "the band a sweep is gated on is the heating ceiling less the floor a level maps "
    "on now (55 - (30 + lift)); a warmer inlet narrows it; an install driving no flow "
    "set-point reads none",
    _mr_pa.sweep_band_k(_sw_band_c.arbiter_inputs()) == 55.0 - (30.0 + _SW_LIFT)
    and _mr_pa.sweep_band_k(_SwCoord(45.0).arbiter_inputs()) == 55.0 - (45.0 + _SW_LIFT)
    and _mr_pa.sweep_band_k(_sw_indoor.arbiter_inputs()) is None,
    f"{_mr_pa.sweep_band_k(_sw_band_c.arbiter_inputs())}",
)


def _sw_duty(kind, tank, hysteresis, kw=2.0):
    c = _SwCoord()
    c._current_action = _sw_action(kind, kw)
    c.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
                    dhw_start_hysteresis_k=hysteresis)
    return _mr_pa._planned_duty(c, c.arbiter_inputs(), _SW_T0)


R.check(
    "the sweep's hot-water bound: with the tank below the pump's own start "
    "temperature (48 - 5 = 43 degC) the pass serves hot water; at it, above it, with "
    "no tank reading or no hysteresis read it stays space; a probe and a fit keep "
    "today's suspension on the same cold tank",
    _sw_duty("power_sweep", 42.9, 5.0) == "dhw" and _sw_duty("power_sweep", 43.0, 5.0) == "space"
    and _sw_duty("power_sweep", 47.0, 5.0) == "space" and _sw_duty("power_sweep", None, 5.0) == "space"
    and _sw_duty("power_sweep", 30.0, None) == "space" and _sw_duty("power_sweep", 30.0, 5.0, kw=0.0) == "dhw"
    and _sw_duty("ceiling_probe", 30.0, 5.0) == "space" and _sw_duty("fit", 30.0, 5.0) == "space",
)
_sw_fb = _FbCoord(unit="flow", feedback=True, plan_kw=1.0)
_sw_fb_in = _sw_fb.arbiter_inputs()
R.check(
    "the power feedback is off in a sweep's hold: a plan step at the level is the "
    "loop's, the same level under the sweep's action is not",
    _mr_pa._feedback_on(_sw_fb_in, "space", _FB_T0, _cp_boost.BoostState()) is True
    and _mr_pa._feedback_on(_mr_dc_replace(_sw_fb_in, action=_sw_action("power_sweep", 1.0)), "space",
                            _FB_T0, _cp_boost.BoostState()) is False,
)

# draw_range: the routing invariant, the yield, the store.
_SW_CEIL, _SW_MID, _SW_GATE = (_mr_pa.FlowCommand(w, 25.0, 55.0) for w in (55.0, 40.0, 25.0))


def _sw_fold(draw, drawn, command, experiment=True, *, sweep_pass=True, split=(2.0, 0.0), **flags):
    if sweep_pass:
        _mr_dr.note_pass(draw, _mr_pass(0, origin="sweep"))
    kw = {"frozen": False, "distorted": False, "defrost": False, **flags}
    _mr_dr.fold(draw, drawn, split, _MrParams(), command=command,
                span=_mr_dr.Span(_SW_S0, _SW_S0, experiment=True) if experiment else None, **kw)
    return len(draw.samples), len(draw.idle), [c[2] for c in draw.ceiling]


R.check(
    "the routing invariant (draw_range.fold, the one place): a sweep's interval below "
    "the band top reaches no window, no idle reading and no ceiling row; at the band "
    "top it is a ceiling row marked sweep and still no window sample; held at the "
    "gate it is no idle reading",
    _sw_fold(_mr_dr.DrawRange(), 2.0, _SW_MID) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL) == (0, 0, ["sweep"])
    and _sw_fold(_mr_dr.DrawRange(), 0.3, _SW_GATE, split=(0.0, 0.0)) == (0, 0, []),
)


def _sw_approach(sweep_pass):
    """A store whose approach learned three runs from off at 1.2 kW over a
    0.5 kW ask, then one more entry whose first interval holds the band top:
    a sweep's (``sweep_pass``) or the plan's own. Returns the entry bin's
    sample count after it and the ceiling rows' sources."""
    d, t = _mr_dr.DrawRange(), _SW_S0
    for ask, drawn in [(0.0, 0.05)] * 2 + ([(0.5, 1.2)] * 3 + [(0.0, 0.05)] * 2) * 3:
        _mr_dr.fold(d, drawn, (ask, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False,
                    span=_mr_dr.Span(t, t + 300.0))
        t += 300.0
    before = len(d.approach.entry[0])
    if sweep_pass:
        _mr_dr.note_pass(d, _mr_pass(0, origin="sweep"))
    _mr_dr.fold(d, 3.9, (0.5, 0.0), _MrParams(), command=_SW_CEIL, frozen=False, distorted=False,
                defrost=False, span=_mr_dr.Span(t, t + 300.0, experiment=True))
    return before, len(d.approach.entry[0]), [c[2] for c in d.ceiling]


R.check(
    "a sweep's interval is no approach sample (draw_range.fold): at an entry the learned "
    "approach covers, the sweep's band-top draw leaves the entry bin as it was and is "
    "still its ceiling row; the plan's own interval there is a sample (the control)",
    _sw_approach(True) == (3, 3, ["sweep"]) and _sw_approach(False) == (3, 4, []),
)


def _sw_after_charge(charged):
    """Window samples after a sweep pass whose interval charged hot water
    (``charged``) or ran space, then one plan interval running space."""
    d = _mr_dr.DrawRange()
    _mr_dr.note_pass(d, _mr_pass(0, origin="sweep"))
    for k, split in enumerate([(0.0, 2.0) if charged else (2.0, 0.0), (2.0, 0.0)]):
        _mr_dr.fold(d, 2.0, split, _MrParams(), command=_SW_MID, frozen=False, distorted=False, defrost=False,
                    span=_mr_dr.Span(_SW_S0 + 300.0 * k, _SW_S0 + 300.0 * (k + 1), charged=charged and k == 0))
    return len(d.samples)


R.check(
    "a sweep's mark ends with its interval (draw_range.fold commits the map rows before a "
    "hot-water interval returns): the plan's next space interval is a window sample after "
    "the sweep's charge as after its space interval",
    _sw_after_charge(True) == 1 and _sw_after_charge(False) == 1,
)
R.check(
    "null: the same three intervals with no sweep pass in them route as before -- "
    "the window, a ceiling row marked probe, an idle reading",
    _sw_fold(_mr_dr.DrawRange(), 2.0, _SW_MID, sweep_pass=False) == (1, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, sweep_pass=False) == (0, 0, ["probe"])
    and _sw_fold(_mr_dr.DrawRange(), 0.3, _SW_GATE, split=(0.0, 0.0), sweep_pass=False) == (0, 1, []),
)
R.check(
    "a sweep's band-top interval is ceiling evidence only by the probe's own rule: "
    "not frozen, distorted or defrosting, running above standby, an experiment's "
    "interval, with no hot water asked",
    _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, frozen=True) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, distorted=True) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, defrost=True) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 0.2, _SW_CEIL) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), None, _SW_CEIL) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, experiment=False) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, split=(2.0, 1.0)) == (0, 0, []),
)
_sw_seq = _mr_dr.DrawRange()
_sw_seq_first = _sw_fold(_sw_seq, 2.0, _SW_MID)
_sw_seq_flag = _sw_seq.map.sweep_seen
_sw_seq_next = _sw_fold(_sw_seq, 2.0, _SW_MID, experiment=False, sweep_pass=False)
_sw_dhw_pass = _mr_dr.DrawRange()
_mr_dr.note_pass(_sw_dhw_pass, _mr_pass(0, origin="sweep", duty="dhw"))
R.check(
    "the flag is the interval's: the fold reads and clears it, so the first plan "
    "interval after a sweep reaches the window again; a hot-water stand-down pass "
    "marks its interval a sweep's too",
    _sw_seq_first == (0, 0, []) and _sw_seq_flag is False and _sw_seq_next == (1, 0, [])
    and _sw_dhw_pass.map.sweep_seen is True
    and _sw_fold(_sw_dhw_pass, 2.0, _SW_MID, sweep_pass=False) == (0, 0, []),
)
R.check(
    "the idle rule by name: the gate held, no hot water asked, nothing blocked on the "
    "meter; one set-point step above the gate tolerance is not idle; and an interval "
    "with no reading is none",
    _mr_dr.is_idle_reading(0.0, _SW_GATE, blocked=False) is True
    and _mr_dr.is_idle_reading(0.0, _mr_pa.FlowCommand(25.25, 25.0, 55.0), blocked=False) is True
    and _mr_dr.is_idle_reading(0.0, _mr_pa.FlowCommand(25.3, 25.0, 55.0), blocked=False) is False
    and _mr_dr.is_idle_reading(1.0, _SW_GATE, blocked=False) is False
    and _mr_dr.is_idle_reading(0.0, _SW_GATE, blocked=True) is False
    and _mr_dr.is_idle_reading(0.0, None, blocked=False) is False
    and _sw_fold(_mr_dr.DrawRange(), None, _SW_GATE, split=(0.0, 0.0), sweep_pass=False) == (0, 0, []),
)


# R11-D12-idle-floor: every surface no flow set-point drives learns its idle
# draw from the intervals the plan asked nothing of (survey gap G5).
R.check(
    "the plan's idle rule by name: neither circuit asked, nothing blocked, and "
    "IDLE_MARGIN times the reading under the configured minimum (strict: 0.4 kW "
    "against a 0.5 kW minimum is refused, 0.39 taken); a space or hot-water ask, "
    "or a blocked meter, is no idle reading",
    _mr_dr.is_plan_idle_reading(0.39, (0.0, 0.0), 0.5, blocked=False) is True
    and _mr_dr.is_plan_idle_reading(0.4, (0.0, 0.0), 0.5, blocked=False) is False
    and _mr_dr.is_plan_idle_reading(0.3, (1.0, 0.0), 0.5, blocked=False) is False
    and _mr_dr.is_plan_idle_reading(0.3, (0.0, 1.0), 0.5, blocked=False) is False
    and _mr_dr.is_plan_idle_reading(0.3, (0.0, 0.0), 0.5, blocked=True) is False
    and _mr_dr.is_plan_idle_reading(0.3, (0.5, 0.0), 0.5, blocked=False) is False
    and _mr_dr.is_plan_idle_reading(0.3, (0.06, 0.06), 0.5, blocked=False) is False,
)
_pi_default = _mr_dr.DrawRange()
for _pi_k in range(12):
    _mr_dr.fold(_pi_default, 0.3, (0.0, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False,
                span=_mr_dr.Span(_SW_S0 + 1800.0 * _pi_k, _SW_S0 + 1800.0 * (_pi_k + 1)))
R.check(
    "a span not marked plan_idle keeps the gate rule: twelve asked-nothing readings "
    "with no flow command learn no idle draw (the default is the flow-set-point "
    "route, which every caller before this rule took)",
    len(_pi_default.idle) == 0,
    f"{list(_pi_default.idle)}",
)


def _pi_day(idle_kw, *, plan_idle, running_kw=None, n_idle=24, command=None):
    """A day folded with no flow command: ``n_idle`` intervals the plan asked
    nothing of, metered at ``idle_kw``, then 24 asking 1.5 kW of space metered
    at ``running_kw`` (default the idle draw: the pump's own controller kept
    the compressor off)."""
    d, t = _mr_dr.DrawRange(), _SW_S0
    for k in range(n_idle + 24):
        asked = 0.0 if k < n_idle else 1.5
        drawn = idle_kw if asked == 0.0 or running_kw is None else running_kw
        _mr_dr.fold(d, drawn, (asked, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False,
                    command=command, span=_mr_dr.Span(t, t + 1800.0, plan_idle=plan_idle))
        t += 1800.0
    return d


_pi_on, _pi_off = _pi_day(0.35, plan_idle=True), _pi_day(0.35, plan_idle=False)
R.check(
    "a pump idling at 0.35 kW, above RUNNING_FLOOR_KW, on a surface no flow set-point "
    "drives: the plan's idle intervals learn the idle draw, so the space draw booked "
    "for an idle reading is 0.0 and none of the 24 idle readings the plan asked space "
    "of is run evidence; null: the gate rule alone (Span.plan_idle False, no command) learns "
    "nothing and books the 0.35 kW as running, as before",
    _pi_on.idle_kw() == 0.35 and _mr_dr.running_kw(_pi_on, 0.35) == 0.0 and _pi_on._evidence() == []
    and _pi_off.idle_kw() is None and _mr_dr.running_kw(_pi_off, 0.35) == 0.35
    and len(_pi_off._evidence()) == 24,
    f"{_pi_on.idle_kw()} {len(_pi_on._evidence())} {_pi_off.idle_kw()} {len(_pi_off._evidence())}",
)
_pi_low = _pi_day(0.15, plan_idle=True, running_kw=0.26)
_pi_few = _pi_day(0.35, plan_idle=True, n_idle=11)
_pi_cap = _pi_day(0.39, plan_idle=True, running_kw=0.5)
R.check(
    "both ends of the idle range: a pump idling at 0.15 kW (under RUNNING_FLOOR_KW / "
    "IDLE_MARGIN) keeps every run at 0.26 kW, as before; eleven idle readings, one "
    "short of MIN_IDLE, learn nothing and leave the 0.35 kW runs as evidence; and "
    "the highest idle the cap takes (0.39 kW on a 0.5 kW minimum) still keeps a run "
    "drawn at the configured minimum",
    _pi_low.idle_kw() == 0.15 and len(_pi_low._evidence()) == 24
    and _pi_few.idle_kw() is None and len(_pi_few._evidence()) == 24
    and _pi_cap.idle_kw() == 0.39 and len(_pi_cap._evidence()) == 24,
    f"{_pi_low.idle_kw()} {len(_pi_low._evidence())} {_pi_few.idle_kw()} {_pi_cap.idle_kw()} "
    f"{len(_pi_cap._evidence())}",
)
_pi_run = _pi_day(0.6, plan_idle=True)
_pi_flow = _pi_day(0.35, plan_idle=False, command=_SW_GATE)
R.check(
    "a pump the plan cannot stop, drawing 0.6 kW (over the 0.5 kW minimum) while "
    "asked nothing, teaches no idle draw; null: a flow-set-point install learns its "
    "idle from the held gate alone, all 48 intervals of a day held there",
    _pi_run.idle_kw() is None and len(_pi_run._evidence()) == 24
    and _pi_flow.idle_kw() == 0.35 and list(_pi_flow.idle) == [0.35] * 48,
    f"{_pi_run.idle_kw()} {_pi_flow.idle_kw()} {len(_pi_flow.idle)}",
)


def _pi_coord_plan_idle(cfg):
    """The ``Span.plan_idle`` the coordinator's interval close hands ``draw_range.fold``
    for an entry ``cfg``: the production call, the fold itself captured."""
    coord = Coord(FakeHass({}), FakeEntry(data={**_LC_DATA, "heat_pump_power_entity": "sensor.p", **cfg}))
    coord._measured_power = 0.35
    coord._pending_prediction = {
        "when": _ca_dt.now() - timedelta(minutes=30), "split": (0.0, 0.0), "flow_command": None,
        "predicted_temp": 20.5, "power": 0.0, "space_power": 0.0, "dhw_power": 0.0,
        "outdoor_temp": 8.0, "indoor_entity": "sensor.indoor"}
    seen, real = [], _mr_dr.fold
    _mr_dr.fold = lambda *a, **kw: seen.append(kw["span"].plan_idle)
    try:
        coord._record_accuracy()
    except Exception:  # noqa: BLE001 -- the fold is the call measured; what follows it is not
        pass
    finally:
        _mr_dr.fold = real
    return seen


_PI_FLOW = {"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow"}
R.check(
    "the coordinator marks the fold's span plan_idle on every surface no flow set-point drives "
    "(a power switch, an indoor set-point, a heat-curve displace, a frequency write, a flow "
    "set-point only observed); null: a flow-set-point install keeps the gate rule (plan_idle False)",
    _pi_coord_plan_idle({"pump_duty_mode": "control", "heat_pump_switch_entity": "switch.hp"}) == [True]
    and _pi_coord_plan_idle({"pump_duty_mode": "control", "space_setpoint_entity": "climate.hp",
                             "space_setpoint_unit": "indoor"}) == [True]
    and _pi_coord_plan_idle({"pump_duty_mode": "control",
                             "heat_curve_displace_entity": "number.curve"}) == [True]
    and _pi_coord_plan_idle({**_PI_FLOW, "compressor_freq_entity": "number.hz",
                             "freq_control_mode": "control"}) == [True]
    and _pi_coord_plan_idle({**_PI_FLOW, "pump_duty_mode": "observe"}) == [True]
    and _pi_coord_plan_idle(_PI_FLOW) == [False],
    f"{_pi_coord_plan_idle(_PI_FLOW)}",
)

from heatpump_optimizer import const as _pi_c  # noqa: E402

# The surface decision's whole input domain, each axis from the constant that defines it:
# pump duty x set-point unit (or none) x compressor-frequency write x heat-curve displace.
_PI_DOMAIN = [
    (duty, unit, freq, curve)
    for duty in _pi_c.PUMP_DUTY_MODES
    for unit in (None, *_pi_c.SPACE_SETPOINT_UNITS)
    for freq in (None, _pi_c.FREQ_MODE_OBSERVE, _pi_c.FREQ_MODE_CONTROL)
    for curve in (False, True)
]


def _pi_domain_cfg(duty, unit, freq, curve):
    cfg = {"pump_duty_mode": duty}
    if unit is not None:
        cfg.update(space_setpoint_entity="number.sp", space_setpoint_unit=unit)
    if freq is not None:
        cfg.update(compressor_freq_entity="number.hz", freq_control_mode=freq)
    if curve:
        cfg["heat_curve_displace_entity"] = "number.curve"
    return cfg


_pi_seen = {row: _pi_coord_plan_idle(_pi_domain_cfg(*row)) for row in _PI_DOMAIN}
_pi_gate_rows = sorted((row for row, seen in _pi_seen.items() if seen != [True]), key=repr)
R.check(
    "census of the coordinator's surface decision over its whole input domain (every pump duty "
    "x set-point unit or none x frequency write absent/observed/written x heat-curve displace or "
    "not, 72 installs): only a controlled water set-point (flow or return) with no frequency "
    "write keeps the gate rule (one fold, plan_idle False), with or without a heat-curve "
    "displace beside it; every other install's one fold is marked plan_idle",
    len(_PI_DOMAIN) == 72
    and all(seen in ([True], [False]) for seen in _pi_seen.values())
    and _pi_gate_rows == sorted((
        ("control", unit, freq, curve)
        for unit in ("flow", "return") for freq in (None, "observe") for curve in (False, True)), key=repr),
    f"{_pi_gate_rows}",
)


# R11-D12-METER-STANDBY-RESIDUAL: the meter's running threshold reads the
# learned idle draw (carry 0 of R11-D12-idle-floor, body item 2606d5c3).
from heatpump_optimizer import running_signal as _ms_rs  # noqa: E402
from heatpump_optimizer import wear as _ms_wear  # noqa: E402
from heatpump_optimizer.thermal_model import on_threshold_kw as _ms_on_kw  # noqa: E402


def _ms_draw(idle_kw):
    """A window with ``MIN_IDLE`` idle readings at ``idle_kw``, or none."""
    d = _mr_dr.DrawRange()
    for _ in range(_mr_dr.MIN_IDLE if idle_kw is not None else 0):
        d.observe_idle(idle_kw)
    return d


def _ms_params(min_kw):
    return SimpleNamespace(min_electrical_power=min_kw, max_electrical_power=6.0)


#: (configured minimum, learned idle) -> (threshold kW, running class of
#: 0.15, 0.40, 0.45 kW and of a draw at the minimum or 0.5 kW where unset).
_MS_MATRIX = {
    (0.5, None): (0.25, [False, True, True, True]),
    (0.5, 0.1): (0.25, [False, True, True, True]),
    (0.5, 0.4): (0.5, [False, False, False, True]),
    (0.5, 0.6): (0.5, [False, False, False, True]),
    (0.8, None): (0.4, [False, True, True, True]),
    (0.8, 0.1): (0.4, [False, True, True, True]),
    (0.8, 0.4): (0.5, [False, False, False, True]),
    (0.8, 0.8): (0.8, [False, False, False, True]),
    (1.5, None): (0.75, [False, False, False, True]),
    (1.5, 0.1): (0.75, [False, False, False, True]),
    (1.5, 0.4): (0.75, [False, False, False, True]),
    (0.0, None): (0.1, [True, True, True, True]),
    (0.0, 0.1): (0.1, [True, True, True, True]),
    (0.0, 0.4): (0.1, [True, True, True, True]),
    (0.0, 2.0): (0.1, [True, True, True, True]),
}
_ms_seen = {}
for (_ms_min, _ms_idle) in _MS_MATRIX:
    _ms_thr = _mr_dr.meter_on_kw(_ms_draw(_ms_idle), _ms_params(_ms_min))
    _ms_seen[(_ms_min, _ms_idle)] = (round(_ms_thr, 6), [
        _ms_wear.compressor_running(None, kw, _ms_thr, False) for kw in (0.15, 0.4, 0.45, _ms_min or 0.5)])
R.check(
    "the meter's running threshold over configured minimum {0.5, 0.8, 1.5 kW, unset} x learned "
    "idle {absent, 0.1 kW, 0.4 kW, at or over the minimum}: a 0.40 kW standby learned as idle is no "
    "run on a 0.5 or 0.8 kW minimum (threshold IDLE_MARGIN x idle = 0.5 kW), an idle learned at or "
    "over the minimum is capped there, so a draw at the minimum still runs (the claim's scope: a set "
    "minimum); with no minimum nothing caps the raise, so none is taken (verdict/4226 9dfb3559); null: with no idle learned, one under the threshold's margin, or no "
    "minimum, the threshold is on_threshold_kw bit for bit, and a 1.5 kW minimum reads as before",
    _ms_seen == _MS_MATRIX
    and all(_mr_dr.meter_on_kw(_ms_draw(i), _ms_params(m)) == _ms_on_kw(_ms_params(m))
            for (m, i) in _MS_MATRIX if i is None or m in (0.0, 1.5) or (m, i) in ((0.5, 0.1), (0.8, 0.1)))
    and _mr_dr.meter_on_kw(None, _ms_params(0.8)) == _ms_on_kw(_ms_params(0.8)),
    f"{_ms_seen}",
)


def _ms_folded(min_kw, kw, plan_idle):
    """(learned idle, threshold, ``kw`` counted a run) after ``MIN_IDLE`` folds of
    ``kw`` with the plan asking nothing: held at the gate on a flow set-point, or
    marked ``plan_idle`` (every other surface)."""
    d, p = _mr_dr.DrawRange(), _ms_params(min_kw)
    span = _mr_dr.Span(0.0, 300.0, plan_idle=True) if plan_idle else None
    for _ in range(_mr_dr.MIN_IDLE):
        _mr_dr.fold(d, kw, (0.0, 0.0), p, frozen=False, distorted=False, defrost=False,
                    command=None if plan_idle else _SW_GATE, span=span)
    thr = _mr_dr.meter_on_kw(d, p)
    return d.idle_kw(), round(thr, 6), _ms_wear.compressor_running(None, kw, thr, False)


#: (minimum: none 0.0 / 0.8 / the default 1.0, metered kW: a pump running on its own
#: 2.0 / a standby 0.4, plan_idle surface) -> what ``_ms_folded`` returns.
_MS_FOLD = {
    (0.0, 2.0, False): (2.0, 0.1, True),
    (0.0, 0.4, False): (0.4, 0.1, True),
    (0.0, 2.0, True): (None, 0.1, True),
    (0.0, 0.4, True): (None, 0.1, True),
    (0.8, 2.0, False): (2.0, 0.8, True),
    (0.8, 0.4, False): (0.4, 0.5, False),
    (0.8, 2.0, True): (None, 0.4, True),
    (0.8, 0.4, True): (0.4, 0.5, False),
    (1.0, 2.0, False): (2.0, 1.0, True),
    (1.0, 0.4, False): (0.4, 0.5, False),
    (1.0, 2.0, True): (None, 0.5, True),
    (1.0, 0.4, True): (0.4, 0.5, False),
}
_ms_fold_seen = {row: _ms_folded(*row) for row in _MS_FOLD}
R.check(
    "census of the learned threshold through fold over minimum {none, 0.8 kW, default 1.0 kW} x "
    "surface {flow set-point held at the gate, plan_idle} x meter {pump running on its own at "
    "2.0 kW, 0.4 kW standby}: a pump running on its own is counted on every row, at no minimum too, "
    "where the gate learner takes its draw as idle (verdict/4226 9dfb3559); a 0.4 kW standby is no "
    "run wherever a minimum bounds the raise; null: at no minimum the threshold is on_threshold_kw",
    _ms_fold_seen == _MS_FOLD
    and all(t == _ms_on_kw(_ms_params(m)) for (m, _k, _s), (_i, t, _r) in _ms_fold_seen.items() if m == 0.0),
    f"{_ms_fold_seen}",
)

# D12 scope of the standby claim (verdict/4226 9dfb3559, narrowed): the cells are
# `enumerate.py d12-cells --pairs`'s `pair pump_duty_mode=* & space_setpoint_unit=*`
# lines, built from the same const tuples the enumerator's population reads. The
# claim holds at a SET minimum under every gate state; minimum unset is out of
# scope, and its arm below is the null control measuring what the code does there.
from heatpump_optimizer.thermal_model import flow_setpoint_driven as _ms_driven  # noqa: E402

_MS_CELLS = [(d, u) for d in _pi_c.PUMP_DUTY_MODES for u in _pi_c.SPACE_SETPOINT_UNITS]


def _ms_cell(duty, unit, min_kw, asked, kw):
    """(gate surface, learned idle, threshold, ``kw`` counted a run) after ``MIN_IDLE``
    folds of ``kw`` on the enumerated cell: on a flow set-point surface held at the gate
    or written above it (``asked``), elsewhere the plan asking nothing or space."""
    gate = _ms_driven({"pump_duty_mode": duty, "space_setpoint_unit": unit})
    d, p = _mr_dr.DrawRange(), _ms_params(min_kw)
    for _ in range(_mr_dr.MIN_IDLE):
        _mr_dr.fold(d, kw, (1.0, 0.0) if asked else (0.0, 0.0), p, frozen=False, distorted=False, defrost=False,
                    command=(_SW_MID if asked else _SW_GATE) if gate else None,
                    span=None if gate else _mr_dr.Span(0.0, 300.0, plan_idle=True))
    thr = _mr_dr.meter_on_kw(d, p)
    return gate, d.idle_kw(), round(thr, 6), _ms_wear.compressor_running(None, kw, thr, False)


_ms_cells = {(c, m, a, kw): _ms_cell(*c, m, a, kw) for c in _MS_CELLS for m in (0.8, 1.0, 0.0)
             for a in (False, True) for kw in (0.4, 2.0)}
_ms_set = {k: v for k, v in _ms_cells.items() if k[1] > 0.0}
_ms_unset = {k: v for k, v in _ms_cells.items() if k[1] == 0.0}
R.check(
    "the standby claim's D12 scope, over enumerate.py's 9 pump_duty_mode x space_setpoint_unit pair "
    "cells x gate state {held or plan idle, written above the gate or plan asking}: at a set minimum "
    "(0.8, 1.0 kW) a 2.0 kW draw counts on every cell, the threshold never passes the minimum, and a "
    "0.4 kW standby learned as idle is no run on every cell whose surface learns it",
    len(_MS_CELLS) == 9 and {g for g, *_ in _ms_cells.values()} == {True, False}
    and all(r and t <= k[1] for k, (_g, _i, t, r) in _ms_set.items() if k[3] == 2.0)
    and all(not r for k, (_g, i, _t, r) in _ms_set.items() if k[3] == 0.4 and i == 0.4)
    and sum(1 for k, (_g, i, _t, _r) in _ms_set.items() if k[3] == 0.4 and i == 0.4) == 9 * 2,
    f"{_ms_set}",
)
R.check(
    "null control, minimum unset (out of the claim's scope, carried): on every enumerated cell and "
    "gate state the threshold is on_threshold_kw (0.1 kW), so a pump running on its own at 2.0 kW "
    "while the gate is held counts though its draw is learned as idle, and a 0.4 kW standby also counts",
    all(t == _ms_on_kw(_ms_params(0.0)) and r for (_g, _i, t, r) in _ms_unset.values())
    and all(i == 2.0 for (c, _m, a, kw), (g, i, _t, _r) in _ms_unset.items() if g and not a and kw == 2.0)
    and any(g for (g, *_r) in _ms_unset.values()),
    f"{_ms_unset}",
)


def _ms_bound(min_kw, idle_kw, top_kw):
    """Carry f25536b5's probe: the window's learned floor and running low end. The draws are ``MIN_IDLE``
    idle readings at ``idle_kw``, then 96 runs asked at the minimum (1.0 kW where unset) drawing 0.8 kW to
    0.8 + ``top_kw``. It also gives the threshold a cap at that low end would give where no minimum is set."""
    d, p = _ms_draw(idle_kw), _ms_params(min_kw)
    for i in range(96):
        d.observe(0.8 + top_kw * (i % 12) / 11, min_kw or 1.0, min_kw, 6.0)
    seen = d.observed()
    low = None if seen is None else seen[0]
    capped = max(_ms_on_kw(p), min(_mr_dr.IDLE_MARGIN * idle_kw, min_kw or (low or 0.0)))
    return d.floor_kw, low, capped


_ms_b = {(m, i, t): _ms_bound(m, i, t) for m in (0.0, 0.8) for i, t in ((2.0, 2.2), (2.0, 3.4), (0.4, 2.2))}
R.check(
    "carry f25536b5, minimum unset has no learned bound: the floor learner never sets one (its evidence band is "
    "AGREE_TOLERANCE around a floor in force of 0), and the window's running low end, read only above "
    "IDLE_MARGIN x the idle it would bound, is absent or above that raise where a pump's own 2.0 kW run is the "
    "learned idle, so a cap at it loses that run; null: at a 0.8 kW minimum the floor learner learns 1.0 kW",
    all(v[0] is None for k, v in _ms_b.items() if k[0] == 0.0)
    and _ms_b[(0.0, 2.0, 2.2)][1] is None
    and _ms_b[(0.0, 2.0, 3.4)][1] > _mr_dr.IDLE_MARGIN * 2.0 and _ms_b[(0.0, 2.0, 3.4)][2] > 2.0
    and _ms_b[(0.8, 0.4, 2.2)][0] == 1.0,
    str(_ms_b),
)

def _ms_signal(extra, idle_kw, reading_kw="0.4"):
    """The start counter's running class of one meter reading, read through the
    coordinator's own ``running_signal.source`` wiring, with ``idle_kw`` learned
    into the coordinator's window."""
    hass = FakeHass({"sensor.p": FakeState(reading_kw, unit="kW"), "sensor.hz": FakeState("0")})
    coord = Coord(hass, FakeEntry(data={**_LC_DATA, "heat_pump_power_entity": "sensor.p",
                                        "heat_pump_min_power": 0.8, **extra}))
    for _ in range(_mr_dr.MIN_IDLE if idle_kw is not None else 0):
        coord._accuracy.draw.observe_idle(idle_kw)
    reader = _ms_rs.signal_for(coord).reader
    return None if reader is None else _ms_wear.compressor_running(*reader())


R.check(
    "the coordinator's start-counter signal on a meter install (0.8 kW minimum) reads the learned "
    "idle: a 0.40 kW standby is no run once 0.40 kW is learned, and a 0.8 kW draw still is; null: "
    "with no idle learned it reads running, as before; a frequency sensor's class (0 Hz, stopped) "
    "ignores the idle, and an install with neither source has no reader",
    _ms_signal({}, 0.4) is False and _ms_signal({}, 0.4, "0.8") is True
    and _ms_signal({}, None) is True
    and _ms_signal({"compressor_freq_sensor": "sensor.hz"}, 0.4) is False
    and _ms_signal({"compressor_freq_sensor": "sensor.hz"}, None) is False
    and _ms_signal({"heat_pump_power_entity": None}, 0.4) is None,
    f"{_ms_signal({}, 0.4)} {_ms_signal({}, None)} {_ms_signal({'heat_pump_power_entity': None}, 0.4)}",
)


def _ms_ran(idle_kw, min_kw=0.8):
    inp = SimpleNamespace(draw=_ms_draw(idle_kw), thermal=SimpleNamespace(params=_ms_params(min_kw)))
    return _mr_pa.ran_kw(inp)


R.check(
    "the pump-duty arbiter's ledger threshold is the same one: ran_kw is 0.5 kW over a learned "
    "0.40 kW idle on a 0.8 kW minimum, so a 0.40 kW standby books no run; null: no idle learned "
    "keeps on_threshold_kw (0.4 kW), and a 1.5 kW minimum keeps 0.75 kW",
    _ms_ran(0.4) == 0.5 and _ms_ran(None) == 0.4 and _ms_ran(0.4, 1.5) == 0.75
    and _ms_ran(None, 1.5) == _ms_on_kw(_ms_params(1.5)),
    f"{_ms_ran(0.4)} {_ms_ran(None)} {_ms_ran(0.4, 1.5)}",
)


def _sw_level_pass(minute, level, written, drawn=2.0, duty="space", origin="sweep"):
    return _mr_dc_replace(_mr_pass(minute, written=written, drawn=drawn, level=level, duty=duty, origin=origin),
                          band_low_kw=1.0, band_high_kw=4.0)


_sw_y = _mr_dr.DrawRange()
for _sw_m in range(30):
    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 1.0, 37.0, drawn=1.5 if _sw_m < 20 else 1.8))
for _sw_m in range(30, 60):  # a level whose compressor never ran: a level, and no row
    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 2.5, 46.0, drawn=0.1))
for _sw_m in range(60, 70):  # the hot-water stand-down: its draw is the sweep's cost, no level
    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 4.0, 25.0, drawn=3.0, duty="dhw"))
for _sw_m in range(70, 90):
    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 4.0, 55.0, drawn=3.2))
_mr_dr.note_pass(_sw_y, _mr_pass(90, origin="plan"))
_mr_dr.note_pass(_sw_y, _mr_pass(91, origin="plan", drawn=9.0))
_mr_dr.fold(_sw_y, 2.0, (2.0, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False, command=_SW_MID)
_sw_yield = _mr_dr.sweep_yield(_sw_y)
_sw_kwh = (20 * 1.5 + 10 * 1.8 + 30 * 0.1 + 10 * 3.0 + 20 * 3.2) / 60.0
R.check(
    "the yield report: per commanded level its fraction of the band, the set-point "
    "held, and its rows' steady minutes with the minute-weighted drawn and inlet "
    "means; a level whose compressor never ran is a level with zero steady minutes "
    "and no means, never a point; a hot-water stand-down is no level",
    [(lv["fraction"], lv["level_kw"], lv["held_c"], lv["steady_minutes"]) for lv in _sw_yield["levels"]]
    == [(0.0, 1.0, 37.0, 27), (0.5, 2.5, 46.0, 0), (1.0, 4.0, 55.0, 17)]
    and _sw_yield["levels"][0]["drawn_mean_kw"] == round((17 * 1.5 + 10 * 1.8) / 27, 3)
    and _sw_yield["levels"][0]["inlet_mean_c"] == 30.0
    and (_sw_yield["levels"][1]["drawn_mean_kw"], _sw_yield["levels"][1]["inlet_mean_c"]) == (None, None)
    and _sw_yield["levels"][2]["drawn_mean_kw"] == 3.2,
    f"{_sw_yield}",
)
R.check(
    "the sweep's metered energy is each sweep pass's reading held to the next pass, "
    "the stand-down's draw included, closed by the first pass after it and no "
    "further (null: the 9.0 kW plan minute after it adds nothing)",
    abs(_sw_yield["metered_kwh"] - round(_sw_kwh, 3)) < 1e-9 and _sw_yield["started_s"] == _MR_T0.timestamp()
    and _sw_y.map.sweep.open_kw is None,
    f"{_sw_yield['metered_kwh']} vs {_sw_kwh}",
)
_sw_y_doc = _sw_y.as_dict()
_sw_y_back = _mr_dr.DrawRange.from_dict(_sw_y_doc)
R.check(
    "the last sweep is stored beside the rows and read back to the same yield; "
    "store.DOMAINS declares its leaves; a record with none keeps no key; one that "
    "does not read whole reads none",
    _mr_dr.sweep_yield(_sw_y_back) == _sw_yield
    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": _sw_y_doc}}) == []
    and "sweep" not in _mr_plain.as_dict() and _mr_dr.sweep_yield(_mr_plain) is None
    and all(_mr_dr.DrawRange.from_dict({"sweep": bad}).map.sweep is None for bad in (
        None, "x", {}, {**_sw_y_doc["sweep"], "kwh": "x"}, {**_sw_y_doc["sweep"], "kwh": float("nan")},
        {**_sw_y_doc["sweep"], "levels": [[1.0, 1.0, 4.0]]}, {**_sw_y_doc["sweep"], "levels": 3})),
    f"{_sw_y_doc['sweep']}",
)
_sw_again = _mr_dr.DrawRange.from_dict(_sw_y_doc)
_mr_dr.note_pass(_sw_again, _sw_level_pass(89 + _mr_dr.SWEEP_GAP_MIN, 1.75, 41.0))
_sw_same = _sw_again.map.sweep.start_s
_mr_dr.note_pass(_sw_again, _sw_level_pass(90 + 2 * _mr_dr.SWEEP_GAP_MIN, 3.25, 50.0))
R.check(
    "sweep passes within SWEEP_GAP_MIN of the last are the same sweep; past it a new "
    "one opens, its levels and energy its own",
    _sw_same == _MR_T0.timestamp() and _sw_again.map.sweep.start_s > _sw_same
    and [lv[0] for lv in _sw_again.map.sweep.levels] == [3.25] and _sw_again.map.sweep.kwh == 0.0,
    f"{_sw_again.map.sweep}",
)
R.check(
    "the rows a level already holds (sysid's choice of levels reads it): sweep rows "
    "at that level only, to a stored cell's precision; none without a store",
    _mr_dr.sweep_rows_at(_sw_y, 1.0) == 1 and _mr_dr.sweep_rows_at(_sw_y, 1.0004) == 1
    and _mr_dr.sweep_rows_at(_sw_y, 1.002) == 0 and _mr_dr.sweep_rows_at(_sw_y, 2.5) == 0
    and _mr_dr.sweep_rows_at(_sw_y, 2.0) == 0 and _mr_dr.sweep_rows_at(None, 1.0) == 0,
)
R.check(
    "the draw diagnostics publish the last sweep (none: null)",
    _mr_dr.diagnostics_view(_sw_y, _MrParams(), _CPD_CAP, _SW_S0)["last_sweep"] == _sw_yield
    and _mr_dr.diagnostics_view(_mr_dr.DrawRange(), _MrParams(), _CPD_CAP, _SW_S0)["last_sweep"] is None,
)


# One sweep night through the production experiment, arbiter and fold, on the
# synthetic pump: the coordinator's pairing (an interval's own mode, split and
# command, folded a cycle later).
def _sw_night(sweep=True, levels=None, tank=None):
    coord = _SwCoord(30.0)
    if tank is not None:
        coord.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
                            dhw_start_hysteresis_k=5.0)
    pump = _SwPump(coord)
    s = _sw_sid.SystemIdentification(_sw_cfg())
    if sweep:
        assert s.arm(_SW_T0, learner_samples=482, probe=coord.draw, sweep=levels or tuple(
            (_mr_dr.sweep_rows_at(coord.draw, kw), kw) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0)))
    pending, taken, run_minutes = None, [], []
    for k in range(10):
        now = _SW_T0 + timedelta(minutes=30 * k)
        if pending is not None:
            before = len(coord.draw.ceiling)
            _mr_dr.fold(coord.draw, round(pump.kw(), 3), (pending["kw"], 0.0), coord._thermal_params,
                        frozen=False, distorted=False, defrost=False, command=pending["cmd"],
                        span=_mr_dr.Span(pending["when"], pending["when"], experiment=True) if pending["sid"] else None)
            taken += [round(pump.kw(), 3)] * (len(coord.draw.ceiling) - before)
        why = _sw_sid.sweep_hold_reason(s, lambda: _mr_pa.sweep_band_k(coord.arbiter_inputs()))
        assert why is None, why
        override = s.step(now, 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, cop=3.0, plan_power_kw=2.0,
                          house=_SW_HEAVY) if sweep else None
        coord._current_action = ({"mode": "eco", "power": 2.0} if override is None else
                                 _sw_sid.override_action({"mode": "eco"}, override, s.kind, 4.0))
        for m in range(30):
            pump.minute(now + timedelta(minutes=m))
            run_minutes += [pump.readings[-1][1]] if override is not None else []
        pending = {"sid": override is not None, "kw": 2.0 if override is None else override,
                   "when": now.timestamp(), "cmd": _mr_pa._flow_command(coord.arbiter_inputs(), pump.held)}
    return _PaNS(coord=coord, pump=pump, sysid=s, taken=taken, run_kwh=sum(run_minutes) / 60.0)


_sw_n, _sw_n_plan = _sw_night(), _sw_night(sweep=False)
_sw_n_y = _mr_dr.sweep_yield(_sw_n.coord.draw)
_sw_n_rows = [r for r in _sw_n.coord.draw.map.rows if r[15] == "sweep"]
R.check(
    "the synthetic sweep night: five levels held at five distinct set-points mapped "
    "on the floor the first step pass read, each one segment of 27 steady minutes "
    "(the rule's 30 less the settle), their draws rising with the set-point up to "
    "the pump's 3.2 kW top, every row marked sweep and space",
    [lv["fraction"] for lv in _sw_n_y["levels"]] == [0.0, 0.5, 0.25, 1.0, 0.75]
    and len({lv["held_c"] for lv in _sw_n_y["levels"]}) == 5
    and [lv["steady_minutes"] for lv in _sw_n_y["levels"]] == [27] * 5
    and len(_sw_n_rows) == 5 and all(r[16] == "space" for r in _sw_n_rows)
    and len({r[5] for r in _sw_n_rows}) == 1
    and _sw_n_y["levels"][0]["drawn_mean_kw"] < _sw_n_y["levels"][2]["drawn_mean_kw"]
    < _sw_n_y["levels"][3]["drawn_mean_kw"] == 3.2,
    f"{_sw_n_y}",
)
R.check(
    "the cost: the published metered energy equals the meter's own minute readings "
    "summed over the run, and sits under the published bound (5 x 0.5 h x 4.0 kW)",
    abs(_sw_n_y["metered_kwh"] - round(_sw_n.run_kwh, 3)) < 1e-9 and _sw_n_y["metered_kwh"] < 10.0
    and _sw_n.sysid.result.reason.startswith("power-response sweep held 5 of 5 levels"),
    f"{_sw_n_y['metered_kwh']} vs {_sw_n.run_kwh}",
)
R.check(
    "where the night's draws went: the band-top level is the one ceiling row, marked "
    "sweep, and the probe's clock is unmoved; no sweep interval reached the window "
    "(4 plan intervals folded, against 9 on the same night with no sweep) or an idle "
    "reading",
    [c[2] for c in _sw_n.coord.draw.ceiling] == ["sweep"] and _sw_n.coord.draw.probe_since() is None
    and len(_sw_n.coord.draw.samples) == 4 and len(_sw_n_plan.coord.draw.samples) == 9
    and not _sw_n.coord.draw.idle and not _sw_n_plan.coord.draw.ceiling,
    f"{list(_sw_n.coord.draw.ceiling)} window {len(_sw_n.coord.draw.samples)}",
)
_sw_no_top = _sw_night(levels=tuple((0, kw) for kw in (1.0, 2.5, 1.75, 3.25)))
R.check(
    "null: the same night without its band-top level leaves the ceiling store empty",
    not _sw_no_top.coord.draw.ceiling and len(_mr_dr.sweep_yield(_sw_no_top.coord.draw)["levels"]) == 4,
)
_sw_top_row = [r for r in _sw_n_rows if r[6] == 4.0][0]
R.check(
    "r17: the store takes the meter's reading at the close of the band-top interval, "
    "the probe's pairing; on this run it equals that segment's steady drawn mean",
    _sw_n.taken == [3.2] and abs(_sw_top_row[13] - _sw_n.taken[0]) < 1e-9
    and _sw_n.coord.draw.ceiling[0][0] == 3.2,
    f"{_sw_n.taken} row {_sw_top_row[13]}",
)
R.check(
    "r2: the sweep night starts the compressor no more often than the same night "
    "under the plan at one level; and the floor it held is forgotten by the night's end",
    _sw_n.pump.starts <= _sw_n_plan.pump.starts == 1 and _sw_n.pump.held.sweep_floor_c is None,
    f"{_sw_n.pump.starts} vs {_sw_n_plan.pump.starts}",
)
_sw_readers = lambda n: (  # noqa: E731
    _mr_dr.ask_evidence(n.coord.draw), n.coord.draw.engaged, list(n.coord.draw.idle),
    _mr_dr.power_floor_kw(n.coord.draw, _MrParams()))
_sw_plan_only = _mr_dr.DrawRange()
for _sw_s, _sw_c in zip(_sw_n.coord.draw.samples, _sw_n.coord.draw.commands):
    _sw_plan_only.observe(_sw_s[0], _sw_s[1], 1.0, 4.0, _sw_c)
R.check(
    "null: the window after the sweep night holds only its plan intervals -- "
    "samples, commands, the latch and the ask evidence are those of a window fed "
    "those four intervals and nothing else",
    list(_sw_plan_only.samples) == list(_sw_n.coord.draw.samples)
    and list(_sw_plan_only.commands) == list(_sw_n.coord.draw.commands)
    and _sw_plan_only.engaged == _sw_n.coord.draw.engaged
    and _mr_dr.ask_evidence(_sw_plan_only) == _mr_dr.ask_evidence(_sw_n.coord.draw)
    and all(a == 2.0 for _d, a in _sw_n.coord.draw.samples),
)
_sw_tank = _sw_night(tank=30.0)
_sw_tank_y = _mr_dr.sweep_yield(_sw_tank.coord.draw)
R.check(
    "a sweep night on a tank below its start temperature serves hot water on every "
    "pass: no level is held and no row kept, the passes are still the sweep's (the "
    "window gets none of them), and the energy is metered",
    _sw_tank_y["levels"] == [] and not [r for r in _sw_tank.coord.draw.map.rows if r[15] == "sweep"]
    and len(_sw_tank.coord.draw.samples) == 4 and not _sw_tank.coord.draw.ceiling
    and _sw_tank_y["metered_kwh"] > 0.0,
    f"{_sw_tank_y}",
)

# The sweep's hot-water stand-down and the minimum mode legs (#3859). The
# stand-down passes them by, as a boost, a block and a disinfection hold do.
# A pass outside the experiment, on the same tank, leg and plan, still keeps
# the heating leg the pump is in.
_sw_ds, _sw_pm = _mr_pa.duty_switch, _mr_pa.pump_mode  # the arbiter's own, the module under test


def _sw_legged(action):
    """(planned duty, the duty a hot-water ask is served, the minimum hot-water
    leg, the minutes the plan keeps hot water) on a tank at 30 degC below its
    43 degC start, a heating leg one minute old."""
    coord = _SwCoord(30.0)
    coord._config = EntryConfig.from_mapping({**coord._config, "mode_leg_dhw_min_minutes": 10})
    coord.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=30.0,
                        dhw_start_hysteresis_k=5.0)
    coord._current_action = action
    rec = _sw_ds.record_for(coord)
    rec.loaded, rec.leg = True, (_sw_pm.MODE_HEAT, _SW_T0 - timedelta(minutes=1), None)
    inp = coord.arbiter_inputs()
    i = _mr_pa.plan_step_index(inp.plan, _SW_T0)
    rule = _sw_ds.leg_rule(rec, inp.config)
    legs = _sw_ds._plan_legs(inp.plan, rule, _mr_pa.PLAN_STEP_MINUTES)
    return (_mr_pa._planned_duty(coord, inp, _SW_T0), _mr_pa._served(coord, inp, "dhw", _SW_T0),
            _mr_pa._share(coord, inp, "dhw", _SW_T0),
            rule.dhw_min, _sw_ds._planned_minutes(legs[i:], inp.plan.timestamps[i], _SW_T0, "dhw"))


_sw_leg_sweep = _sw_legged({**_sw_action("power_sweep"), "heat_pump_on": True})
_sw_leg_plan = _sw_legged({"mode": "eco", "power": 2.0})
R.check(
    "a sweep pass on a tank below its start temperature serves hot water at once, "
    "past a 10-minute minimum hot-water leg the plan keeps for 0 minutes and a "
    "heating leg one minute old; the plan step's own share still keeps that leg "
    "(null: a plan pass on the same tank, leg and plan, asked for hot water, "
    "is served the heating leg)",
    _sw_leg_sweep == ("dhw", "dhw", "space", 10.0, 0.0) and _sw_leg_plan == ("space", "space", "space", 10.0, 0.0),
    f"sweep {_sw_leg_sweep} plan {_sw_leg_plan}",
)


# The coordinator and the buttons.
_sw_c_sweep = _cp_coord(samples=150, **_CP_PROBE_CFG)
_sw_c_sweep._sysid.phase = _sw_sid.PHASE_IDLE
_sw_c_sweep.arm_system_identification(sweep=True)
_sw_c_none = _cp_coord(samples=150)
_sw_c_none._sysid.phase = _sw_sid.PHASE_IDLE
_sw_c_none_refused = _sw_c_none.arm_system_identification(sweep=True)
_sw_c_first = _cp_coord(samples=150, **_CP_PROBE_CFG)
_sw_c_p = _sw_c_sweep._ctx._thermal_params if hasattr(_sw_c_sweep, "_ctx") else _sw_c_sweep._thermal_params
R.check(
    "the coordinator's route: the sweep press arms the sweep on a flow-metered "
    "install, its levels the hub's band beside the rows held, and is refused with the "
    "reason on one that cannot run it; the system-identification press on an "
    "unconverged, unlearned install arms the probe first and says so",
    _sw_c_sweep._sysid.kind == "power_sweep" and _sw_c_sweep._sysid.active
    and [kw for _n, kw in _sw_c_sweep._sysid._sweep]
    == list(_sw_sid.sweep_levels_kw(_sw_c_p.min_electrical_power, _sw_c_p.max_electrical_power))
    and all(n == 0 for n, _kw in _sw_c_sweep._sysid._sweep)
    and not _sw_c_none._sysid.active and _sw_c_none._sysid.result.reason == "no metered flow set-point to sweep"
    and _sw_c_none_refused == "no metered flow set-point to sweep"
    and _sw_c_first._sysid.kind == "ceiling_probe"
    and _sw_c_first._sysid.result.reason == "armed the ceiling probe: the pump's top is not learned yet",
    f"{_sw_c_sweep._sysid.kind} {_sw_c_sweep._sysid._sweep} {_sw_c_none._sysid.result.reason!r}",
)
_sw_seen_band = []
_sw_band_real = _mr_pa.sweep_band_k
_sw_hold_real = _sw_sid.hold_reason
_sw_band_now = [20.0]
_mr_pa.sweep_band_k = lambda inp: _sw_seen_band.append(inp) or _sw_band_now[0]
_sw_sid.hold_reason = lambda *args: None  # these stub installs configure no room sensor
try:
    _sw_band_now[0] = 3.0
    _cp_sysid_cycle(_sw_c_sweep)
    _sw_c_held = (_sw_c_sweep._sysid.phase, _sw_c_sweep._sysid.held)
    _sw_band_now[0] = 20.0
    _cp_sysid_cycle(_sw_c_sweep)
    _sw_band_calls = len(_sw_seen_band)
    _cp_sysid_cycle(_sw_c_first)
finally:
    _mr_pa.sweep_band_k, _sw_sid.hold_reason = _sw_band_real, _sw_hold_real
R.check(
    "through the coordinator's cycle: an armed sweep on warm water waits, held with "
    "the reason, and once the band opens that hold is gone; the band is read from the "
    "arbiter's inputs for a sweep's cycle only -- an armed probe's cycle reads no "
    "entity for it",
    _sw_c_held == (_sw_sid.PHASE_ARMED, _SW_NARROW)
    and _sw_c_sweep._sysid.held is None
    and _sw_band_calls == 2 and len(_sw_seen_band) == 2
    and all(isinstance(i, _mr_pa.ArbiterInputs) for i in _sw_seen_band),
    f"{_sw_c_held} {_sw_c_sweep._sysid.phase} {_sw_band_calls} {len(_sw_seen_band)}",
)


class _SwPress:
    """The coordinator half a button press reaches."""

    system_identification_active = False
    last_update_success = True

    def __init__(self):
        self.armed = []
        self._accuracy_store = SimpleNamespace(async_wait_for_read=self.async_request_refresh)
        learners_of(self).store = self._accuracy_store

    def arm_system_identification(self, sweep=False):
        self.armed.append(sweep)

    async def _async_save_accuracy(self):
        pass

    async def async_request_refresh(self):
        pass


class _SwEntry:
    """The entry a press hands its work to; run here, after the press returned."""

    def __init__(self):
        self.work = []

    def async_create_background_task(self, hass, work, name=None):
        self.work.append(work)


_sw_press, _sw_entry = _SwPress(), _SwEntry()
for _sw_cls in (_sw_button.SystemIdentificationButton, _sw_button.PowerResponseSweepButton):
    _sw_b = object.__new__(_sw_cls)
    _sw_b.coordinator, _sw_b.hass, _sw_b._entry = _sw_press, None, _sw_entry
    _cp_aio.run(_sw_cls.async_press(_sw_b))
    _cp_aio.run(_sw_entry.work.pop())
R.check(
    "the two buttons: the system-identification press asks for no sweep, the "
    "power-response press asks for one, and the sweep button is the "
    "system-identification button's kind (its gate and its busy state)",
    _sw_press.armed == [False, True]
    and issubclass(_sw_button.PowerResponseSweepButton, _sw_button.SystemIdentificationButton),
    f"{_sw_press.armed}",
)


# The boundaries and wiring the block above does not reach on its way.
_sw_pred_real = _sw_sid._predict_step_excursion_plant
_sw_sid._predict_step_excursion_plant = lambda *args, **kw: (0.8, 5.0)
try:
    _sw_at_bound = _sw_cc(_SW_HEAVY, 2.0, 12.0)
finally:
    _sw_sid._predict_step_excursion_plant = _sw_pred_real
R.check(
    "the comfort bound reads the predicted peak, not the final, and a peak exactly on "
    "the bound fits",
    _sw_at_bound == 5,
    f"{_sw_at_bound}",
)
_sw_night_of = lambda start, end: [  # noqa: E731
    h for h in range(24) if _sw_sid._in_night(_sw_cfg(start_hour=start, end_hour=end), h)]
R.check(
    "the night window: 23 to 5 wraps midnight and excludes 5; 1 to 5 does not wrap; "
    "a window whose two ends are the same hour is empty",
    _sw_night_of(23, 5) == [0, 1, 2, 3, 4, 23] and _sw_night_of(1, 5) == [1, 2, 3, 4]
    and _sw_night_of(3, 3) == [],
    f"{_sw_night_of(23, 5)} {_sw_night_of(1, 5)} {_sw_night_of(3, 3)}",
)
_sw_hp = lambda price, horizon, spread=False, at=_SW_T0: _sw_sid._hour_price_refusal(  # noqa: E731
    _sw_cfg(), at, price, horizon, spread)
_SW_RAMP = np.linspace(0.5, 1.0, 96)
R.check(
    "the hour and the price: outside the window refuses first; a price above the "
    "horizon's 30th percentile refuses and one on it does not; with no horizon no "
    "price refuses; and only a kind that needs a spread (the probe) refuses a flat "
    "horizon or none, a spread of half a krona being one",
    _sw_hp(0.5, _SW_FLAT, at=_SW_T0.replace(hour=12)) == "outside the night window"
    and _sw_hp(float(np.percentile(_SW_RAMP, 30.0)), _SW_RAMP) is None
    and _sw_hp(float(np.percentile(_SW_RAMP, 30.0)) + 1e-9, _SW_RAMP) == "electricity is not cheap enough"
    and _sw_hp(9.0, None) is None and _sw_hp(0.5, _SW_FLAT) is None
    and _sw_hp(0.5, _SW_FLAT, True) == _sw_hp(0.5, None, True) == "a flat price has no cheap hour to probe in"
    and _sw_hp(0.5, _SW_RAMP, True) is None,
)
_SW_THIN = HousePlant(ua=0.05, capacity=0.8, gains=0.3, slab_mass=0.1, slab_transfer=1.0)
R.check(
    "the COP floor a probe's heat is sized on is 0.1, not more: at a COP of 0.15 the "
    "thin house's top is 0.75 kW of heat, which holds no two cycles, and the probe "
    "aborts; at 0.2 it is 1.0 kW and the probe steps",
    _cp_begin(_SW_THIN, cop=0.15, kind="probe")[2] == _sw_sid.PHASE_ABORTED
    and _cp_begin(_SW_THIN, cop=0.2, kind="probe")[0] is True,
    f"{_cp_begin(_SW_THIN, cop=0.15, kind='probe')} {_cp_begin(_SW_THIN, cop=0.2, kind='probe')}",
)
R.check(
    "the cheap-cycle count stops at a day: an all-day window with no horizon is 48",
    _sw_sid.cheap_night_cycles(_sw_cfg(start_hour=0, end_hour=24), _SW_T0, None) == 48,
)
R.check(
    "an experiment never armed holds no sweep levels, so a step driven on it reads none",
    _sw_sid.SystemIdentification()._sweep == (),
)
_sw_p_wee, _ = _sw_run(prices=np.linspace(0.5, 2.0, 96), sweep=False, house=_CP_WEE, cycles=4)
_sw_edge8, _sw_edge8_out = _sw_run(band=8.0)
_sw_two_wee, _ = _sw_run(house=_CP_WEE, at=_SW_T0.replace(hour=2, minute=30) + timedelta(days=1), cycles=4)
R.check(
    "after the settle: a probe no two cycles of which fit aborts with its own reason "
    "and leaves its clock unset (it never ran); a sweep on a band of exactly 8 K "
    "runs; and with exactly two cheap cycles left a sweep the comfort bound refuses "
    "says so, not that the night is short",
    _sw_p_wee.phase == _sw_sid.PHASE_ABORTED
    and _sw_p_wee.result.reason == "no probe step of two cycles fits within the comfort bound"
    and _sw_p_wee.probe_run is None
    and _sw_edge8_out == _sw_full_out and _sw_edge8.phase == _sw_sid.PHASE_DONE
    and _sw_two_wee.result.reason == "no sweep fits within the comfort bound",
    f"{_sw_p_wee.result.reason!r} {_sw_edge8_out} {_sw_two_wee.result.reason!r}",
)
_sw_afc_draw = _mr_dr.DrawRange()
_sw_afc_draw.map.rows.append((_MR_MIN0, 5) + (None,) * 4 + (2.5,) + (None,) * 8 + ("sweep", "space"))
_sw_afc_plant = ThermalParameters(min_electrical_power=1.0, max_electrical_power=4.0)
_sw_afc, _sw_afc_sweep = (_sw_sid.SystemIdentification(_sw_cfg()) for _ in range(2))
_sw_afc_armed = (
    _sw_sid.arm_from_config(_sw_afc, _SW_T0, _CpOnCfg(_CP_PROBE_CFG), _sw_afc_plant, 482, _sw_afc_draw),
    _sw_sid.arm_from_config(_sw_afc_sweep, _SW_T0, _CpOnCfg(_CP_PROBE_CFG), _sw_afc_plant, 482, _sw_afc_draw, True),
)
R.check(
    "arm_from_config arms no sweep unless told the press was the sweep button's; "
    "told so, the levels are the plant's band, each beside the sweep rows the store "
    "holds for it",
    _sw_afc_armed == (True, True) and _sw_afc.kind == "ceiling_probe" and _sw_afc._sweep == ()
    and _sw_afc_sweep.kind == "power_sweep"
    and _sw_afc_sweep._sweep == ((0, 1.0), (1, 2.5), (0, 1.75), (0, 4.0), (0, 3.25)),
    f"{_sw_afc.kind} {_sw_afc_sweep._sweep}",
)
_sw_c_sweep._sysid.phase = _sw_sid.PHASE_STEP
_sw_c_sweep._sysid.phase_started = _cp_cmod.dt_util.now() - timedelta(minutes=30)
_sw_c_sweep._sysid._baseline_temp = _sw_c_sweep._current_state.room_temperature
_sw_c_sweep._sysid._step_hours = 2.5
_sw_sid.hold_reason = lambda *args: None
_sw_price_real = _sw_c_sweep._get_current_price
_sw_c_sweep._get_current_price = lambda: 1.0
try:
    _cp_sysid_cycle(_sw_c_sweep)
finally:
    _sw_sid.hold_reason = _sw_hold_real
R.check(
    "a sweep's step cycle through the coordinator adopts the experiment's action: its "
    "mode, the sweep kind and the first level's power",
    _sw_c_sweep._current_action.get("mode") == "system_identification"
    and _sw_c_sweep._current_action.get("kind") == "power_sweep"
    and _sw_c_sweep._current_action.get("power") == _sw_c_sweep._sysid._sweep[0][1],
    f"{_sw_c_sweep._current_action}",
)
R.check(
    "the sweep's stored energy is rounded to four decimals, a ceiling sample to three",
    _mr_dr.SweepRun(0.0, 0.0, 0.123456).as_dict()["kwh"] == 0.1235
    and (lambda d: d.observe_ceiling(3.14159, 1.0) or d.as_dict()["ceiling"])(_mr_dr.DrawRange()) == [[3.142, 1.0]],
)
_sw_e = _mr_dr.DrawRange()
_mr_dr.note_pass(_sw_e, _sw_level_pass(0, 1.0, 37.0, drawn=3.6))
_mr_dr.note_pass(_sw_e, _mr_dc_replace(_sw_level_pass(0, 1.0, 37.0, drawn=1.2), at=_MR_T0 + timedelta(seconds=30)))
_sw_e_30s = _sw_e.map.sweep.kwh
_mr_dr.note_pass(_sw_e, _mr_dc_replace(_sw_level_pass(0, 1.0, 37.0, drawn=7.2), at=_MR_T0 + timedelta(seconds=10)))
_sw_e_behind = _sw_e.map.sweep.kwh
_mr_dr.note_pass(_sw_e, _mr_dc_replace(_mr_pass(0, origin="plan"),
                                       at=_MR_T0 + timedelta(seconds=30, minutes=_mr_dr.SWEEP_GAP_MIN)))
_sw_e_gap = _sw_e.map.sweep.kwh
_sw_e2 = _mr_dr.DrawRange()
_mr_dr.note_pass(_sw_e2, _sw_level_pass(0, 1.0, 37.0, drawn=3.6))
_mr_dr.note_pass(_sw_e2, _mr_dc_replace(_mr_pass(0, origin="plan"),
                                        at=_MR_T0 + timedelta(seconds=1, minutes=_mr_dr.SWEEP_GAP_MIN)))
R.check(
    "the energy between passes: a listener's pass 30 seconds on holds the reading for "
    "those 30 seconds; a pass stamped behind the last holds it for none; the pass "
    "that closes a sweep exactly SWEEP_GAP_MIN later counts that whole gap, one a "
    "second later counts none",
    abs(_sw_e_30s - 3.6 * 30 / 3600.0) < 1e-12 and _sw_e_behind == _sw_e_30s
    and abs(_sw_e_gap - (_sw_e_behind + 7.2 * _mr_dr.SWEEP_GAP_MIN / 60.0)) < 1e-12
    and _sw_e2.map.sweep.kwh == 0.0,
    f"{_sw_e_30s} {_sw_e_behind} {_sw_e_gap} {_sw_e2.map.sweep.kwh}",
)
_sw_w = _mr_dr.DrawRange()
for _sw_m in range(30):  # one stop at minute 13: two runs of one level
    _mr_dr.note_pass(_sw_w, _mr_dc_replace(
        _sw_level_pass(_sw_m, 2.0, 41.0, drawn=0.1 if _sw_m == 13 else 2.0 if _sw_m < 13 else 2.6),
        inlet_c=30.0 if _sw_m < 13 else 32.0))
for _sw_m in range(30, 40):
    _mr_dr.note_pass(_sw_w, _mr_dc_replace(_sw_level_pass(_sw_m, 1.23456, 39.0), band_low_kw=4.0))
_sw_w.map.take_pass(None)
_sw_w.map.commit_runs(True)
_sw_w.map.rows.append((_MR_MIN0 + 50, 5) + (None,) * 13 + ("sweep", "space"))
_sw_w_y = _mr_dr.sweep_yield(_sw_w)
R.check(
    "the yield's arithmetic: two runs of one level weigh by their steady minutes (10 "
    "and 13: the drawn mean 2.339, the inlet mean 31.13); the fraction is to three "
    "decimals (a third is 0.333) and none on a band with no width; the level is to "
    "three decimals; a sweep row with an unread level belongs to no level",
    [lv["steady_minutes"] for lv in _sw_w_y["levels"]] == [23, 7]
    and _sw_w_y["levels"][0]["drawn_mean_kw"] == round((10 * 2.0 + 13 * 2.6) / 23, 3) == 2.339
    and _sw_w_y["levels"][0]["inlet_mean_c"] == round((10 * 30.0 + 13 * 32.0) / 23, 3)
    and _sw_w_y["levels"][0]["fraction"] == 0.333
    and (_sw_w_y["levels"][1]["fraction"], _sw_w_y["levels"][1]["level_kw"]) == (None, 1.235)
    and _mr_dr.sweep_rows_at(_sw_w, 2.0) == 2 and _mr_dr.sweep_rows_at(_sw_w, 1.2346) == 1,
    f"{_sw_w_y}",
)
R.check(
    "a stored ceiling row drawing exactly RUNNING_FLOOR_KW is dropped, as one under "
    "it; hot water asked at any level is no idle reading",
    [c[0] for c in _mr_dr.DrawRange.from_dict(
        {"ceiling": [[_mr_dr.RUNNING_FLOOR_KW, 1.0], [0.26, 2.0], [0.1, 3.0]]}).ceiling] == [0.26]
    and _mr_dr.is_idle_reading(0.5, _SW_GATE, blocked=False) is False,
)
_sw_loop = _fb_sim(minutes=30, unit="flow")
R.check(
    "the feedback loop still runs through desired on a water set-point (the state "
    "it and the sweep's floor are read from)",
    _sw_loop["held"].feedback is not None,
)
_sw_built = []
_sw_c_first.config_entry.runtime_data = _sw_c_first
_cp_aio.run(_sw_button.async_setup_entry(None, _sw_c_first.config_entry, _sw_built.extend))
R.check(
    "the platform adds the sweep button beside the system-identification one, under "
    "its own key and translation key",
    [type(b).__name__ for b in _sw_built].count("PowerResponseSweepButton") == 1
    and len(_sw_built) == 7
    and [(b._key, b._attr_translation_key) for b in _sw_built if type(b) is _sw_button.PowerResponseSweepButton]
    == [("power_response_sweep", "learning_measure_power_response")],
    f"{[type(b).__name__ for b in _sw_built]}",
)


# --- R11-D12-no-indoor-house: the cold rails with no indoor reading ---------
R.section("R11-D12-no-indoor-house: the cold rails with no indoor reading")
from plants import _NH_NOW, _NH_ROOMS_COLD, _NH_ROOMS_WARM, _nh_cycle, _nh_plan  # noqa: E402

# The pump arbiter's cold rails (Carry 0): below COLD_RAIL_C an unknown room
# counts as cold. With neither an indoor reading nor a room quorum the house is
# house_level's stand-in -- here the plan's own 21.0, equal to its set-point, so
# a rail reading it as a room sees no deficit. ``ArbiterInputs.house_measured``
# is that unknown. Matrix: indoor present/absent x room quorum yes/no, at
# -15 degC outside with a plan at 21.0. On two zones no room quorum measures
# the house, since the rooms are no floor's. Each cell drives block_cold_lease,
# boost's space floor and the hot-water lease past its cap from one real cycle.
from heatpump_optimizer import pump_arbiter as _nh_pa  # noqa: E402
from heatpump_optimizer import boost as _nh_boost  # noqa: E402
_NH_ROOMS_NOQUORUM = {"climate.a": 17.0, "climate.b": None, "climate.c": None}


def _nh_rails(indoor, rooms, two_zone=False, outdoor=-15.0, plan_c=21.0):
    c = _nh_cycle(indoor, rooms, two_zone=two_zone, outdoor=outdoor,
                  plan=_nh_plan([plan_c] * 8, start=_NH_NOW - timedelta(minutes=15)))
    inp = c.arbiter_inputs()
    held = _nh_pa.ArbiterState()
    held.dhw_since = _NH_NOW - timedelta(hours=2)
    return (inp.house_measured, _nh_pa.block_cold_lease(inp, _NH_NOW),
            _nh_boost.block_release_reason(c, "space", _NH_NOW, inp), _nh_pa._leased(inp, held, "dhw", _NH_NOW))


_nh_rail_cells = {
    "indoor 22, quorum": _nh_rails(22.0, _NH_ROOMS_COLD),
    "indoor 22, no quorum": _nh_rails(22.0, _NH_ROOMS_NOQUORUM),
    "indoor 20, quorum": _nh_rails(20.0, _NH_ROOMS_WARM),
    "absent, quorum warm": _nh_rails(None, _NH_ROOMS_WARM),
    "absent, quorum cold": _nh_rails(None, _NH_ROOMS_COLD),
    "absent, no quorum": _nh_rails(None, _NH_ROOMS_NOQUORUM),
    "absent, no rooms": _nh_rails(None, None),
    "two-zone, absent, quorum warm": _nh_rails(None, _NH_ROOMS_WARM, two_zone=True),
    "two-zone, indoor 22": _nh_rails(22.0, _NH_ROOMS_WARM, two_zone=True),
}
R.check(
    "R11-D12-no-indoor-house: the cold rails read a stand-in house as unknown -- below -10 degC "
    "the lease hands space heat back, the space block releases cold and the hot-water lease ends; "
    "an indoor reading (either quorum) and a room quorum stay the room they measure",
    _nh_rail_cells == {
        "indoor 22, quorum": (True, False, None, "dhw"),
        "indoor 22, no quorum": (True, False, None, "dhw"),
        "indoor 20, quorum": (True, True, _nh_boost.RELEASE_COLD, None),
        "absent, quorum warm": (True, False, None, "dhw"),
        "absent, quorum cold": (True, True, _nh_boost.RELEASE_ROOM, None),
        "absent, no quorum": (False, True, _nh_boost.RELEASE_COLD, None),
        "absent, no rooms": (False, True, _nh_boost.RELEASE_COLD, None),
        "two-zone, absent, quorum warm": (False, True, _nh_boost.RELEASE_COLD, None),
        "two-zone, indoor 22": (True, False, None, "dhw"),
    },
    str(_nh_rail_cells),
)


# Carry 978065f9 (R11-D12-no-indoor-learners): the duty-switch learner opens
# an episode only on a space write with target_demand, the room under the plan.
# A stand-in house is no room: with no indoor reading and no quorum the cycle
# holds 21.0, and a plan at 22.0 would read that as demand. The room is
# ``ArbiterInputs.room_c``, as the rails read it.
def _nh_demand(indoor, rooms, two_zone=False):
    c = _nh_cycle(indoor, rooms, two_zone=two_zone)
    c._optimization_result = _nh_plan([22.0] * 8, start=_NH_NOW - timedelta(minutes=15))
    held = _nh_pa.ArbiterState()
    held.written["mode"] = (_nh_pa.pump_mode.MODE_HEAT, _NH_NOW)
    seen, real = [], _nh_pa.duty_switch.note_mode_write
    _nh_pa.duty_switch.note_mode_write = lambda learner, now, old, mode, ctx: seen.append(ctx.target_demand)
    try:
        _nh_pa._report_write(None, _nh_boost.held_for(c), held, c.arbiter_inputs(), "mode", None, _NH_NOW,
                             _nh_pa.PumpCommand(mode=_nh_pa.pump_mode.MODE_HEAT, dhw_setpoint=None, space_setpoint=30.0))
    finally:
        _nh_pa.duty_switch.note_mode_write = real
    return seen


from unittest import mock as _nh_mock  # noqa: E402


def _nh_tank_demand(tank, **house):
    """Whether a hot-water write with the tank at ``tank`` counts as demand."""
    seen, real, params = [], _nh_pa.duty_switch.note_mode_write, ThermalParameters(dhw_enabled=True, dhw_setpoint=50.0, dhw_min_temp=45.0, buffer_tank_volume=300.0,
                                                                                   mixing_valve_mode="manual", dhw_legionella_enabled=False, **house)
    inp = SimpleNamespace(plan=_nh_plan([21.0] * 8, start=_NH_NOW - timedelta(minutes=15)), params=params, action={}, disinfecting=False, hass=FakeHass({}), config={},
                          state=SimpleNamespace(dhw_temperature=tank), room_c=lambda: None)
    held = _nh_pa.ArbiterState()
    held.written["mode"] = (_nh_pa.pump_mode.MODE_DHW, _NH_NOW)
    _nh_pa.duty_switch.note_mode_write = lambda learner, now, old, mode, ctx: seen.append(ctx.target_demand)
    try:
        with _nh_mock.patch.object(_nh_pa, "_switch_context", lambda *a: _nh_pa.duty_switch.SwitchContext()):
            _nh_pa._report_write(None, None, held, inp, "mode", None, _NH_NOW, _nh_pa.PumpCommand(mode=_nh_pa.pump_mode.MODE_DHW, dhw_setpoint=50.0, space_setpoint=30.0))
    finally:
        _nh_pa.duty_switch.note_mode_write = real
    return seen


_nh_tank = [_nh_tank_demand(t, one_store=c, dhw_effectiveness=0.85 if c else 1.0) for c, t in ((True, 55.0), (True, 56.5), (False, 49.5), (False, 50.5))]
R.check("a hot-water write is demand while the tank reads under the target written: 55.9 C in a combi store (effectiveness 0.85) with a limit of 50 C; null: a tank of its own is judged by its limit",
        _nh_tank == [[True], [False], [True], [False]], repr(_nh_tank))

_nh_demands = {
    "indoor 21": _nh_demand(21.0, None), "indoor 23": _nh_demand(23.0, None),
    "absent, quorum cold": _nh_demand(None, _NH_ROOMS_COLD), "absent, quorum warm": _nh_demand(None, _NH_ROOMS_WARM),
    "absent, no quorum": _nh_demand(None, _NH_ROOMS_NOQUORUM), "absent, no rooms": _nh_demand(None, None),
    "two-zone, absent, quorum cold": _nh_demand(None, _NH_ROOMS_COLD, two_zone=True),
}
R.check(
    "R11-D12-no-indoor-learners: the duty-switch learner's space demand reads a measured room under the "
    "plan's 22.0 (indoor 21, a cold quorum) and none from a warm one or from the 21.0 stand-in (no "
    "quorum, no rooms, two zones)",
    _nh_demands == {
        "indoor 21": [True], "indoor 23": [False], "absent, quorum cold": [True], "absent, quorum warm": [False],
        "absent, no quorum": [False], "absent, no rooms": [False], "two-zone, absent, quorum cold": [False],
    },
    str(_nh_demands),
)


# arbiter_inputs reads the disinfection memo by attribute (the payment for the
# house_measured line): True only on a True memo, never on None.
_nh_dis = _nh_cycle(None, None)
_nh_memo = {}
for _nh_m in (None, False, True):
    _nh_dis._legionella.disinfect.memo = _nh_m
    _nh_memo[_nh_m] = _nh_dis.arbiter_inputs().disinfecting
R.check(
    "R11-D12-no-indoor-house: the arbiter's disinfecting flag is the legionella guard's memo, True only on True",
    _nh_memo == {None: False, False: False, True: True},
    str(_nh_memo),
)

# Boost's room floor (the space block releases at 19 - 1.5 + 0.3 degC) at 5 degC
# outside: a plan at 15.0 is the stand-in with no quorum, not a room at the floor.
_NH_ROOMS_FLOOR = {"climate.a": 15.0, "climate.b": 15.2}
_nh_floor = {k: _nh_rails(i, r, outdoor=5.0, plan_c=15.0)[2] for k, i, r in (
    ("indoor 15", 15.0, _NH_ROOMS_NOQUORUM), ("absent, quorum at the floor", None, _NH_ROOMS_FLOOR),
    ("absent, no quorum", None, _NH_ROOMS_NOQUORUM))}
R.check(
    "R11-D12-no-indoor-house: boost's room floor releases the space block on a measured house at "
    "the floor (indoor or room quorum), never on the plan's stand-in",
    _nh_floor == {"indoor 15": _nh_boost.RELEASE_ROOM, "absent, quorum at the floor": _nh_boost.RELEASE_ROOM,
                  "absent, no quorum": None},
    str(_nh_floor),
)

# The resume test (boost.hold_off's, margins RESUME_OUTDOOR_K and RESUME_ROOM_K)
# reads the same room. At -9.5 degC, inside the outdoor margin, with a plan at
# 21.0, a stand-in house keeps the space block released. So does a measured
# room inside the room margin. Neither releases outside the resume test.
_nh_resume_q = {}
for _nh_k, _nh_i, _nh_r in (("indoor 22", 22.0, _NH_ROOMS_COLD), ("indoor 21.2", 21.2, _NH_ROOMS_COLD),
                            ("absent, quorum warm", None, _NH_ROOMS_WARM), ("absent, no quorum", None, _NH_ROOMS_NOQUORUM)):
    _nh_c = _nh_cycle(_nh_i, _nh_r, outdoor=-9.5, plan=_nh_plan([21.0] * 8, start=_NH_NOW - timedelta(minutes=15)))
    _nh_inp = _nh_c.arbiter_inputs()
    _nh_resume_q[_nh_k] = tuple(_nh_boost.block_release_reason(_nh_c, "space", _NH_NOW, _nh_inp, resume=_nh_x)
                                for _nh_x in (False, True))
R.check(
    "R11-D12-no-indoor-house: the resume test's margins apply to the measured room and leave a stand-in house unknown",
    _nh_resume_q == {"indoor 22": (None, None), "indoor 21.2": (None, _nh_boost.RELEASE_COLD),
                     "absent, quorum warm": (None, None), "absent, no quorum": (None, _nh_boost.RELEASE_COLD)},
    str(_nh_resume_q),
)

# The merge with main's resume margins (boost.RESUME_ROOM_K, RESUME_OUTDOOR_K):
# a held-off space block resumes only past each threshold plus its margin, and
# the stand-in house stays unknown there too. Cells (resume, plain): the room
# floor 0.2 K above its line (plan 18.0 at 5 degC); the cold lease 0.3 K over a
# 21.0 plan at -15 degC; and 0.5 K above the cold rail with a warm room.
def _nh_resume(indoor, rooms, outdoor, plan_c):
    c = _nh_cycle(indoor, rooms, outdoor=outdoor, plan=_nh_plan([plan_c] * 8, start=_NH_NOW - timedelta(minutes=15)))
    inp = c.arbiter_inputs()
    return tuple(_nh_boost.block_release_reason(c, "space", _NH_NOW, inp, resume=r) for r in (True, False))


_NH_RAIL_NEAR = _nh_pa.COLD_RAIL_C + 0.5
_nh_resumes = {
    "floor, indoor 18.0": _nh_resume(18.0, None, 5.0, 18.0),
    "floor, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, 5.0, 18.0),
    "cold, indoor 21.3": _nh_resume(21.3, None, -15.0, 21.0),
    "cold, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, -15.0, 21.0),
    "near rail, indoor 23": _nh_resume(23.0, None, _NH_RAIL_NEAR, 21.0),
    "near rail, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, _NH_RAIL_NEAR, 21.0),
}
R.check(
    "R11-D12-no-indoor-learners x resume margins: a held-off space block's resume test widens a measured "
    "room's floor and cold lease by their margins, never reads the stand-in as a room at the floor, and "
    "below the widened rail reads it as unknown (cold)",
    _nh_resumes == {
        "floor, indoor 18.0": (_nh_boost.RELEASE_ROOM, None),
        "floor, absent, no quorum": (None, None),
        "cold, indoor 21.3": (_nh_boost.RELEASE_COLD, None),
        "cold, absent, no quorum": (_nh_boost.RELEASE_COLD, _nh_boost.RELEASE_COLD),
        "near rail, indoor 23": (None, None),
        "near rail, absent, no quorum": (_nh_boost.RELEASE_COLD, None),
    },
    str(_nh_resumes),
)



R.section("D17-s3-02: a space block holds the heat off down to the economy floor, not to 15.25 degC (#5108)")


from heatpump_optimizer import away as _bf_away  # noqa: E402
from heatpump_optimizer import zone_answers as _bf_za  # noqa: E402
from heatpump_optimizer import zone_groups as _bf_zg  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _BfTP  # noqa: E402

_BF_REST = _bf_za.ZoneAnswer("Living", day_c=21.0, area_m2=60.0)


def _bf_form(*answers):
    """Zones as the options form stores them: a target of their own at most, never a lowest temperature."""
    return _bf_za.build_groups(answers, {}, _BfTP())


def _bf_stored(*floors):
    """Zones stored with a lowest temperature of their own, which the form never writes."""
    return _bf_zg.serialize_zone_groups([
        _bf_zg.ZoneGroupSpec(f"z{i}", "Zone", emitter_share=0.5, comfort_min_c=f, comfort_day_c=f + 1.0, comfort_max_c=f + 4.0)
        for i, f in enumerate(floors)])


def _bf_reason(indoor, floor=19.0, away_to=None, two_zone=False, **config):
    """Why a space block is released for a room at ``indoor`` with the house's comfort floor ``floor``."""
    c = _nh_cycle(indoor, None, two_zone=two_zone, outdoor=5.0, min_temperature=floor, **config,
                  plan=_nh_plan([21.0] * 8, start=_NH_NOW - timedelta(minutes=15)))
    if away_to is not None:
        c._away_state = _bf_away.AwayState(active=True, target_temperature=away_to)
    return _nh_boost.block_release_reason(c, "space", _NH_NOW, c.arbiter_inputs())


# Each cell: at 0.1 K inside the release line, then 0.1 K above it. The form's zones keep the house's
# margin under their own target: 0.5 K here, from the night target of 19.5 to the floor of 19.
_bf = {name: tuple(_bf_reason(t + d, **kw) for d in (-0.1, 0.1)) for name, t, kw in (
    ("floor 19", 17.8, {}), ("floor 21", 19.8, {"floor": 21.0}), ("floor 18", 16.8, {"floor": 18.0}),
    ("floor 16: the 15 degC guard", 15.3, {"floor": 16.0}), ("floor 14: the 15 degC guard", 15.3, {"floor": 14.0}),
    ("away to 16", 15.3, {"away_to": 16.0}), ("two floors", 17.8, {"two_zone": True}),
    ("form, first 23/23", 21.3, {"zone_groups": _bf_form(_bf_za.ZoneAnswer("Bath", day_c=23.0, night_c=23.0), _BF_REST)}),
    ("form, first 20/18.5", 16.8, {"zone_groups": _bf_form(_bf_za.ZoneAnswer("Hall", day_c=20.0, night_c=18.5), _BF_REST)}),
    ("form, first 17/17", 15.3, {"zone_groups": _bf_form(_bf_za.ZoneAnswer("Bedrooms", day_c=17.0, night_c=17.0), _BF_REST)}),
    ("form, first 23/23, away to 18", 16.8, {
        "away_to": 18.0, "zone_groups": _bf_form(_bf_za.ZoneAnswer("Bath", day_c=23.0, night_c=23.0), _BF_REST)}),
    ("form, no target of its own", 17.8, {"zone_groups": _bf_form(_bf_za.ZoneAnswer("Hall"), _BF_REST)}),
    ("form, one zone at 23", 21.3, {"zone_groups": _bf_form(_bf_za.ZoneAnswer("House", day_c=23.0))}),
    ("form, unheated first at 12", 15.3, {"zone_groups": _bf_form(_bf_za.ZoneAnswer("Store", emitter="none", day_c=12.0), _BF_REST)}),
    ("form, unheated first without a target, second at 23", 17.8, {"zone_groups": _bf_form(
        _bf_za.ZoneAnswer("Store", emitter="none"), _bf_za.ZoneAnswer("Bath", day_c=23.0))}),
    ("stored at 17, 20", 15.8, {"zone_groups": _bf_stored(17.0, 20.0)}),
    ("stored at 21, 17", 19.8, {"zone_groups": _bf_stored(21.0, 17.0)}))}
R.check(
    "D17-s3-02: the block is released within 0.3 K of the first zone's comfort floor in force less 1.5 K, "
    "never below 15 degC, and not above it, whichever way the zones were made",
    _bf == {name: (_nh_boost.RELEASE_ROOM, None) for name in _bf},
    str({name: cell for name, cell in _bf.items() if cell != (_nh_boost.RELEASE_ROOM, None)}),
)

R.section("R11-D12-peak-guard-lever: the peak guard latches only with a lever, and always feeds the tariff")
# The guard holds back exactly two things: the hot-water plan
# (``peak_guard_active``) and the displace nudge, which reaches only the ECL110
# topics and the heat-curve entity. With neither it would latch and publish
# ``peak_guard_suppressing`` while nothing is held back, so it never engages
# (``power_guard.has_lever``, ``GuardState.lever``). It still registers
# wherever a meter exists: the listener is also the capacity-tariff
# tracker's only time-weighted feed (``_on_power_event``'s fold, #7).
from heatpump_optimizer.power_guard import GuardState as _pg_Guard
from heatpump_optimizer.power_guard import MIN_EVENT_SPACING_S as _PG_SPACING
from heatpump_optimizer.power_guard import has_lever as _pg_has_lever
from plants import _t2_coord as _pg_coord


def _pg_listeners(coord):
    """The listeners the guard's own setup adds (the running signal listens from construction)."""
    before = list(getattr(coord.hass, "state_listeners", []))
    _asyncio.run(coord._async_setup_peak_guard())
    return [e for e in getattr(coord.hass, "state_listeners", []) if e not in before]


# The D12 matrix: DHW {absent, present} x curve surface {none, ECL110 set,
# ECL110 legacy, number offset, persistent} x meter {absent, present}, every
# row through the real construction and registration.
_PG_SURFACES = {
    "none": {},
    "ecl110_set": {"ecl110_displace_set_topic": "ecl110/displace/set"},
    "ecl110_legacy": {"ecl110_command_topic": "ecl110/command"},
    "number_offset": {"heat_curve_displace_entity": "number.curve_off", "heat_curve_target_kind": "offset"},
    "persistent": {"heat_curve_displace_entity": "number.curve", "heat_curve_target_kind": "persistent"},
}
_PG_DHW = {"absent": {}, "present": {"dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw"}}
_PG_METER = {"absent": {}, "present": {"house_power_entity": "sensor.house_power"}}
_pg_wrong = []
for _sn, _sk in _PG_SURFACES.items():
    for _dn, _dk in _PG_DHW.items():
        for _mn, _mk in _PG_METER.items():
            _cfg = {**_sk, **_dk, **_mk}
            _lever = _sn != "none" or _dn == "present"
            _c = _pg_coord(peak_guard_enabled=True, **_cfg)
            _got = len(_pg_listeners(_c)) == 1
            if _got != (_mn == "present") or _c._peak_guard.lever is not _lever \
                    or _pg_has_lever(_cfg) is not _lever:
                _pg_wrong.append((_sn, _dn, _mn, _got, _c._peak_guard.lever))
R.check(
    "the guard registers wherever a meter exists, lever or not, over all 20 D12 rows",
    not _pg_wrong,
    f"wrong rows (surface, dhw, meter, registered, lever): {_pg_wrong}",
)
R.check(
    "an explicit dhw_enabled False with a tank volume is no lever; an empty topic is none",
    not _pg_has_lever({"dhw_enabled": False, "dhw_tank_volume": 200.0, "ecl110_displace_set_topic": ""}),
)
R.check(
    "the dormant reasons name the meter first, then the lever",
    _pg_Guard(lever=False).dormant_reason(None) == "no power meter configured"
    and "nothing to hold back" in (_pg_Guard(lever=False).dormant_reason("sensor.m") or "")
    and _pg_Guard(lever=True).dormant_reason("sensor.m") is None,
)

# Two over-fuse events through the real handler: a 16 A single-phase fuse is
# 3.68 kW and a steady 6.5 kW house is projected over it. With the ECL110
# lever the second event engages (the null); without a lever nothing latches.
_pg_event = SimpleNamespace(data={"new_state": FakeState("6500", unit="W")})


def _pg_two_events(**lever):
    c = _pg_coord(peak_guard_enabled=True, house_power_entity="sensor.house_power",
                  main_fuse_amperes=16.0, main_fuse_phases=1, **lever)
    c._on_power_event(_pg_event)
    c._peak_guard._last_event = None  # past the throttle
    c._guard_last_fold -= timedelta(seconds=_PG_SPACING + 1)
    c._on_power_event(_pg_event)
    return c


_pg_on = _pg_two_events(ecl110_displace_set_topic="ecl110/displace/set")
_pg_off = _pg_two_events()
R.check(
    "with a lever two over-fuse events engage the guard and the state flag the solver reads",
    _pg_on._peak_guard.suppressing is True and _pg_on._current_state.peak_guard_active is True,
    f"suppressing {_pg_on._peak_guard.suppressing}",
)
R.check(
    "without a lever the same two events engage nothing and publish no suppression",
    _pg_off._peak_guard.suppressing is False
    and _pg_off._current_state.peak_guard_active is False
    and not _pg_off._peak_guard.evidence,
    f"suppressing {_pg_off._peak_guard.suppressing}, evidence {_pg_off._peak_guard.evidence}",
)

# The peak-tariff axis the registration reaches (D12): tariff {off, on} x
# guard {off, on} x meter {absent, present} x lever {absent, present}, 16
# rows. Each row runs the registration, then three over-fuse meter readings
# delivered as live HA delivers them -- only to a registered listener -- and
# one per-cycle tick. Every row: the capacity tracker observes the meter
# exactly where the tariff is on (the listener's weighted fold where it is
# registered, the tick everywhere), and a lever-less guard publishes nothing.
_PG_TARIFF_KW = (6.5, 7.0, 6.0)


def _pg_tariff_row(tariff, guard, meter, lever):
    cfg = {"main_fuse_amperes": 16.0, "main_fuse_phases": 1}
    if tariff:
        cfg["peak_tariff_enabled"] = True
    if meter:
        cfg["house_power_entity"] = "sensor.house_power"
    if lever:
        cfg["ecl110_displace_set_topic"] = "ecl110/displace/set"
    c = _pg_coord(peak_guard_enabled=guard, **cfg)
    registered = len(_pg_listeners(c)) == 1
    t = c._peak_tracker
    before = t._window_samples
    for kw in _PG_TARIFF_KW:
        if registered:
            c._peak_guard._last_event = None  # past the throttle
            if c._guard_last_fold is not None:
                c._guard_last_fold -= timedelta(seconds=_PG_SPACING + 1)
            c._on_power_event(SimpleNamespace(data={"new_state": FakeState(str(kw * 1000), unit="W")}))
    fed = t._window_samples - before
    c._measured_house_power = 6.5 if meter else None
    c._track_realised_peak()
    ticked = t._window_samples - before - fed
    return registered, fed, ticked, c._peak_guard.suppressing, c._current_state.peak_guard_active


_pg_tariff_rows = {
    (tn, gn, mn, ln): _pg_tariff_row(tn == "on", gn == "on", mn == "present", ln == "present")
    for tn in ("off", "on") for gn in ("off", "on")
    for mn in ("absent", "present") for ln in ("absent", "present")
}
_pg_tariff_wrong = []
for (tn, gn, mn, ln), (reg, fed, ticked, sup, active) in _pg_tariff_rows.items():
    want_reg = gn == "on" and mn == "present"
    want_fed = len(_PG_TARIFF_KW) if want_reg and tn == "on" else 0
    want_tick = 1 if tn == "on" else 0
    want_sup = want_reg and ln == "present"
    if (reg, fed, ticked, sup, active) != (want_reg, want_fed, want_tick, want_sup, want_sup):
        _pg_tariff_wrong.append(((tn, gn, mn, ln), (reg, fed, ticked, sup, active)))
R.check(
    "over all 16 peak-tariff D12 rows the tracker observes the meter wherever the tariff is on, "
    "the listener feeds it wherever a meter and the guard exist, and no lever-less row engages",
    not _pg_tariff_wrong,
    f"wrong rows ((tariff, guard, meter, lever), (registered, event samples, tick samples, "
    f"suppressing, peak_guard_active)): {_pg_tariff_wrong}",
)
R.check(
    "the reviewer's row (tariff on, guard on, meter present, no lever) keeps all three weighted "
    "meter samples and publishes no suppression",
    _pg_tariff_rows[("on", "on", "present", "absent")] == (True, 3, 1, False, False),
    f"{_pg_tariff_rows[('on', 'on', 'present', 'absent')]}",
)

# A lever-less install still names why the guard stays dormant, once, at setup.
_pg_log = []
_pg_handler = logging.Handler()
_pg_handler.emit = lambda rec: _pg_log.append(rec.getMessage())
for _pg_name in ("heatpump_optimizer.power_guard", "custom_components.heatpump_optimizer.power_guard"):
    logging.getLogger(_pg_name).addHandler(_pg_handler)
try:
    _pg_listeners(_pg_coord(peak_guard_enabled=True, house_power_entity="sensor.house_power"))
finally:
    for _pg_name in ("heatpump_optimizer.power_guard", "custom_components.heatpump_optimizer.power_guard"):
        logging.getLogger(_pg_name).removeHandler(_pg_handler)
R.check(
    "a lever-less install with a meter registers and warns that the guard stays dormant",
    any("nothing to hold back" in m and "stays dormant" in m for m in _pg_log),
    f"log {_pg_log}",
)

# The pure guard: a lever-less GuardState reports no change on crossing
# projections, so the coordinator neither publishes nor spawns a transition;
# the same projections engage a guard with a lever (the null).
_PG_T0 = datetime(2026, 1, 15, 7, 3, tzinfo=UTC)


def _pg_changes(lever):
    g = _pg_Guard(lever=lever)
    return [g.update(_PG_T0 + timedelta(seconds=20 * i), "w", 9.0, 4.0, 0.0, floor_hold=False)
            for i in range(3)], g.suppressing


R.check(
    "a GuardState built without the flag has a lever, so every direct user engages as before",
    _pg_Guard().lever is True,
)
R.check(
    "a lever-less guard reports no change and never engages on crossing projections",
    _pg_changes(False) == ([False, False, False], False) and _pg_changes(True) == ([False, True, False], True),
    f"lever-less {_pg_changes(False)}, with a lever {_pg_changes(True)}",
)


R.section("R11-SEAM-product-text: the diagnose button's refusal carries no worker text (#3798)")
# The button's twin of the diagnose_interval action's check in
# tests/features_surface.py. When the worker cannot run the diagnosis, the
# worker's English goes to the log, never into the refusal: not into a
# placeholder and not into the English fallback str(err) returns.
from harness import ha_setup_entry as _dg_setup_entry  # noqa: E402
from homeassistant.exceptions import HomeAssistantError as _DgHAE  # noqa: E402

import heatpump_optimizer as _dg_integ  # noqa: E402
from heatpump_optimizer import button as _dg_button  # noqa: E402
from heatpump_optimizer.coordinator import ProcessWorkerUnavailable as _DgWorkerDown  # noqa: E402

_dg_hass = FakeHass()
_dg_at = _ca_dt.now().replace(minute=0, second=0, microsecond=0)
_dg_hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
    {"start": (_dg_at + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
_dg_entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices",
                            "weather_entity": "weather.home"})
_asyncio.run(_dg_setup_entry(_dg_integ, _dg_hass, _dg_entry))


async def _dg_worker_down():
    raise _DgWorkerDown("process worker cannot start: dg-planted")


_dg_log_recs = []


class _DgCap(logging.Handler):
    def emit(self, record):
        _dg_log_recs.append((record.levelname, record.getMessage()))


_dg_cap = _DgCap()
_dg_logger = logging.getLogger("heatpump_optimizer")
_dg_prev_lvl = _dg_logger.level
_dg_logger.addHandler(_dg_cap)
_dg_logger.setLevel(logging.DEBUG)
_dg_coord = _dg_entry.runtime_data
_dg_coord.async_diagnose_interval = _dg_worker_down
try:
    _asyncio.run(_dg_button.DiagnoseIntervalButton(_dg_coord, _dg_entry).async_press())
    _dg_err = None
except Exception as _dg_raised:  # noqa: BLE001 - the refusal IS the measurement
    _dg_err = _dg_raised
finally:
    del _dg_coord.async_diagnose_interval
    _dg_logger.removeHandler(_dg_cap)
    _dg_logger.setLevel(_dg_prev_lvl)
R.check(
    "the diagnose button refuses a worker failure as diagnose_interval_failed with no "
    "worker text in its placeholders or its English fallback (#3798)",
    isinstance(_dg_err, _DgHAE)
    and _dg_err.translation_key == "diagnose_interval_failed"
    and dict(_dg_err.translation_placeholders or {}) == {"entry_ids": _dg_entry.entry_id}
    and "dg-planted" not in str(_dg_err),
    f"raised {type(_dg_err).__name__}: key={getattr(_dg_err, 'translation_key', None)!r} "
    f"placeholders={getattr(_dg_err, 'translation_placeholders', None)!r} str={str(_dg_err)!r}",
)
R.check(
    "#4467: DiagnoseIntervalButton.async_press raises without logging WARNING/ERROR first "
    "(cause chained, worker text kept at DEBUG)",
    isinstance(_dg_err, _DgHAE)
    and isinstance(_dg_err.__cause__, _DgWorkerDown)
    and not [r for r in _dg_log_recs if r[0] in ("WARNING", "ERROR", "CRITICAL")]
    and any(r[0] == "DEBUG" and "dg-planted" in r[1] for r in _dg_log_recs),
    f"logs={_dg_log_recs!r} cause={getattr(_dg_err, '__cause__', None)!r}",
)


R.section("R11-MUTPIN-pump-arbiter: the arbiter's boundaries -- the echo window, the set-point tolerance, the lease's warm room")


# The echo window is half-open, as _edited reads it: a differing reading at
# exactly ECHO_GRACE_S after the write is past it and written back; one a
# second earlier is not.
def _mp_grace_pass(seconds):
    coord = _PaCoord(_PA_TUYA)
    _pa_run(coord, 0)
    coord.device("number.dhw_set", "48")
    coord.device("number.water_set", "25")
    coord.device("select.pump_mode", "Heating")
    coord.hass.services.calls.clear()
    _asyncio.run(_ca_pa.apply(coord, _PA_T0 + timedelta(seconds=seconds)))
    return coord.writes()


_mp_grace_at = _mp_grace_pass(_ca_pa.ECHO_GRACE_S)
_mp_grace_in = _mp_grace_pass(_ca_pa.ECHO_GRACE_S - 1.0)
R.check(
    "a differing reading at exactly the echo window's end is written back; one a second inside it is not",
    _mp_grace_at == [("select", "select_option", "DHW (Hot Water)")] and _mp_grace_in == [],
    f"at {_mp_grace_at} / inside {_mp_grace_in}",
)

# A set-point reading exactly SETPOINT_TOLERANCE from the write is held, the
# inclusive band _cut_of and the misdeclared-indoor bound read too; a larger
# gap differs. Two doubles differ by exactly fl(0.3) only below about 0.5
# degC (the ulp of a larger value is coarser than fl(0.3)'s last bit), so the
# edge is driven with the write at 0.0.
R.check(
    "a set-point reading exactly the tolerance from the write is held; 0.5 K from it differs",
    not _ca_pa._differs("space_setpoint", _ca_pa.SETPOINT_TOLERANCE, 0.0)
    and _ca_pa._differs("space_setpoint", 0.5, 0.0),
    f"{_ca_pa._differs('space_setpoint', _ca_pa.SETPOINT_TOLERANCE, 0.0)=}",
)


# The lease's warm test is inclusive: a room exactly at the plan's
# temperature is not cold, as block_cold_lease reads the same pair, so the
# lease keeps hot water; a room just below it is released.
def _mp_warm_lease(room):
    coord = _PaCoord(_PA_TUYA, duties="d" + "-" * 11)
    coord._current_state.room_temperature = room
    _pa_settled(coord, 0)
    _pa_settled(coord, 89)
    _pa_run(coord, 91)
    return coord.writes()


_mp_warm_at = _mp_warm_lease(21.0)
_mp_warm_below = _mp_warm_lease(20.9)
R.check(
    "a room exactly at the plan's temperature keeps the DHW-only lease past it; "
    "one 0.1 K below is handed Heating + DHW",
    _mp_warm_at == []
    and ("select", "select_option", "Heating + DHW") in _mp_warm_below,
    f"at {_mp_warm_at} / below {_mp_warm_below}",
)


R.section("R11-OUTSIDE-RESTART-BASELINE-WRITE: a reload keeps the plan's mode until the first plan (#3529, ruling B)")
# #3529: after a reload the mode select read Heating + DHW for the 11-12 minutes
# before the first solve. The writer was the unload's hand-back of the row
# (off_restore, through the exit table), not a start-up write. The owner's
# ruling "B" (tvofi, 2026-12-12) defers that hand-back by off_restore's unload
# grace: a setup inside it into a plan mode under duty control keeps the row
# armed; removal, disable, the window's end and any other setup hand it back.
# Each scenario drives the real ``async_unload_entry`` / ``async_setup_entry``
# (tests/harness.py's manager halves) over the arbiter plant of tests/plants.py,
# every call applied to the state machine as the device would.
import heatpump_optimizer as _rb_integ  # noqa: E402
from harness import ha_setup_entry as _rb_setup, ha_stop as _rb_stop, ha_unload_entry as _rb_unload  # noqa: E402
from homeassistant.helpers import storage as _rb_storage  # noqa: E402
from plants import (  # noqa: E402
    _R11AR_IDS, _R11AR_T0, _r11ar_config, _r11ar_coord, _r11ar_drive, _r11ar_hass, _r11ar_plan, _r11ar_settle,
    _r11ar_try,
)

from heatpump_optimizer import off_restore as _rb_or  # noqa: E402
from heatpump_optimizer.const import MODE_OFF as _RB_OFF  # noqa: E402

_RB_ROW = ("select.pump_mode", "number.dhw_set")
#: The GCHV night registers (D16-s3-01) and what each reads before the optimizer's first write.
_RB_NIGHT = {"number.hp_night_mode_start_hour": "21", "number.hp_night_mode_start_minute": "0",
             "number.hp_night_mode_end_hour": "5", "number.hp_night_mode_end_minute": "0"}
_RB_FLAG = "binary_sensor.hp_night_mode_frequency_reduction_active"


def _rb_prices(hass):
    """The entity price source, 48 hourly rows from the frozen clock: setup refreshes offline."""
    hour = _ca_dt.now().replace(minute=0, second=0, microsecond=0)
    rows = [{"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": rows}))


def _rb_cfg(select=True, dhw=True, duty_entity=False, duty="control", night=False):
    """The plant's config over the D12 axes the row reaches: the mode select, hot water, the actual-duty role."""
    cfg = {**_r11ar_config(duty=duty), "price_source": "entity", "price_entity": "sensor.prices",
           "dhw_enabled": dhw}
    if not select:
        cfg.pop("heat_pump_mode_entity")
    if dhw:
        cfg["dhw_temp_entity"] = "sensor.dhw"
    if duty_entity:
        cfg["heat_pump_duty_entity"] = "sensor.duty"
    if night:  # a silent window over a capacity-limited flag: the arbiter holds the night registers
        cfg.update(heat_pump_capacity_limited_entity=_RB_FLAG, quiet_silent_windows="22:00-06:00",
                   silent_mode_fraction=0.7)
    return cfg


def _rb_row(hass):
    return tuple(hass.states.get(e).state for e in _RB_ROW)


def _rb_row_writes(calls):
    return [(d.get("entity_id"), d.get("option", d.get("value"))) for _do, _s, d in calls
            if (d or {}).get("entity_id") in _RB_ROW]


async def _rb_plant(duties, **axes):
    """(hass, entry, coord, row after the plan's first pass); the duty sensor reads the pump charging hot water."""
    hass = _r11ar_hass()
    hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
    hass.states.set("sensor.duty", FakeState("hot water"))
    hass.states.set(_RB_FLAG, FakeState("off"))
    for eid, v in _RB_NIGHT.items():
        hass.states.set(eid, FakeState(v, attributes={"min": 0, "max": 59 if eid.endswith("minute") else 23}))
    entry = FakeEntry(data=_rb_cfg(**axes), entry_id=f"rb_{next(_R11AR_IDS)}")
    c = _r11ar_coord(hass, entry)
    await _r11ar_drive(c, duties=duties, idle=False)
    _rb_prices(hass)
    return hass, entry, c, _rb_row(hass)


async def _rb_pass(c, duties, after):
    """One cycle of the set-up coordinator at T0+2: ``plan`` a fresh plan, ``stale`` one four hours old,
    ``off`` the stored Off landed (the stub never runs the store loads the coordinator spawns)."""
    from heatpump_optimizer.const import MODE_AUTO
    c._mode = _RB_OFF if after == "off" else MODE_AUTO
    c._optimization_result = _r11ar_plan(duties)
    c._current_action = {"heat_pump_on": True, "displace_value": 0.0, "valve_target": 22.0}
    _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=2))
    c._last_optimization = _R11AR_T0 - timedelta(hours=4 if after == "stale" else 0)
    await c._apply_action()


async def _rb_scn(duties="ssssssss", kind="reload", duty_after=None, after=None, **axes):
    """(row before, row writes from the unload through ``kind``, row after, armed keys, timers left, entry id).

    ``kind`` is the restart. ``reload``: unload, then setup. ``restart``: Home Assistant stops, which
    unloads nothing (tests/harness.py's ``ha_stop``), then a new process: a new hass and entry object and
    a setup over the same store. ``unload-stop``: an unload, then that stop inside its grace window, then
    the new process. ``expire``: unload, then the grace timer fires.
    ``remove`` and ``disable`` as named. ``loss``: the pump unavailable for one pass, no unload.
    ``none``: no unload, the null control. ``duty_after`` is the duty mode the setup takes, and
    ``after`` a cycle of the set-up coordinator (:func:`_rb_pass`).
    """
    hass, entry, c, before = await _rb_plant(duties, **axes)
    if kind == "disable":
        entry.disabled_by = "user"
    calls = []
    if kind not in ("none", "loss", "restart"):
        await _rb_unload(_rb_integ, hass, entry)
        calls += _r11ar_settle(hass)
    if kind in ("reload", "restart", "unload-stop"):
        if duty_after is not None:
            entry.data["pump_duty_mode"] = duty_after
        if kind != "reload":  # the entry manager holds the entry; its stop runs no unload
            hass.config_entries.entries.append(entry)
            _rb_stop(hass)
            old, hass = hass, _r11ar_hass()
            for st in ("sensor.dhw", "sensor.duty", "sensor.prices", _RB_FLAG, *_RB_ROW, *_RB_NIGHT):
                hass.states.set(st, old.states.get(st))
            entry = FakeEntry(data=dict(entry.data), entry_id=entry.entry_id)
        if kind != "reload" and after == "remove":  # removed before any setup in the new process
            await _rb_integ.async_remove_entry(hass, entry)
            after = None
        else:
            await _rb_setup(_rb_integ, hass, entry)
        calls += _r11ar_settle(hass)
        if after == "unload":  # a second reload's unload: the deferral is armed afresh
            await _rb_unload(_rb_integ, hass, entry)
            calls += _r11ar_settle(hass)
        elif after is not None:
            await _rb_pass(entry.runtime_data, duties, after)
            calls += _r11ar_settle(hass)
    elif kind == "expire":
        for _delay, action in list(getattr(hass, "timers", [])):
            if _delay == _rb_or.UNLOAD_GRACE_S:
                await action(_R11AR_T0)
        calls += _r11ar_settle(hass)
    elif kind == "remove":
        await _rb_integ.async_remove_entry(hass, entry)
        calls += _r11ar_settle(hass)
    elif kind == "loss":  # the pump's connection drops for a pass and returns: no unload at all
        held = {e: hass.states.get(e) for e in _RB_ROW}
        for e in _RB_ROW:
            hass.states.set(e, FakeState("unavailable", attributes=dict(held[e].attributes)))
        await _rb_pass(c, duties, "plan")
        calls += _r11ar_settle(hass)
        for e in _RB_ROW:
            hass.states.set(e, held[e])
        await _rb_pass(c, duties, "plan")
        calls += _r11ar_settle(hass)
    timers = [d for d, _a in getattr(hass, "timers", []) if d == _rb_or.UNLOAD_GRACE_S]
    night = {e: hass.states.get(e).state for e in _RB_NIGHT}
    return before, _rb_row_writes(calls), _rb_row(hass), _rb_or.diagnostics(entry)["armed"], timers, entry.entry_id, night


def _rb_run(*a, **k):
    try:
        return _asyncio.run(_rb_scn(*a, **k))
    except Exception as err:  # noqa: BLE001 - a check on a missing symbol fails by name
        return err
    finally:
        _ca_dt.freeze(None)


_RB_HD = "Heating + DHW"
for _rb_d in ("ssssssss", "dddddddd"):
    _rb_r, _rb_n = _rb_run(_rb_d), _rb_run(_rb_d, kind="none")
    R.check(
        f"#3529 ({_rb_d[:4]}): a reload ends with the select on the plan's mode, never {_RB_HD}, and the "
        "row armed for the first plan; null control: with no unload the select reads the same",
        not isinstance(_rb_r, BaseException) and not isinstance(_rb_n, BaseException)
        and _rb_r[1] == [] and _rb_r[2] == _rb_r[0] == _rb_n[2] and _rb_r[2][0] != _RB_HD
        and "pump_arbiter_mode" in _rb_r[3] and _rb_r[4] == [],
        f"reload {_rb_r!r} / none {_rb_n!r}",
    )

# The window's other ends: removal and disable at once, an unload with no setup at the expiry.
_rb_rm, _rb_dis, _rb_exp, _rb_held = (_rb_run("dddddddd", kind=k) for k in ("remove", "disable", "expire", "unload"))
R.check(
    f"ruling B: a removal hands the row back at once ({_RB_HD}, the configured 50), leaves no timer and drops "
    "the entry's off-restore record",
    not isinstance(_rb_rm, BaseException) and _rb_rm[2] == (_RB_HD, "50") and _rb_rm[4] == []
    and f"heatpump_optimizer_{_rb_rm[5]}_off_restore" not in _rb_storage._DISK,
    f"{_rb_rm!r}",
)
R.check(
    f"ruling B: a disable hands the row back at the unload itself ({_RB_HD}, 50), arming no timer",
    not isinstance(_rb_dis, BaseException) and _rb_dis[2] == (_RB_HD, "50") and _rb_dis[4] == []
    and ("select.pump_mode", _RB_HD) in _rb_dis[1],
    f"{_rb_dis!r}",
)
R.check(
    f"ruling B: an unload with no setup hands the row back when the grace window expires ({_RB_HD}, 50)",
    not isinstance(_rb_exp, BaseException) and _rb_exp[2] == (_RB_HD, "50") and _rb_exp[3] == []
    and _rb_exp[4] == [],
    f"{_rb_exp!r}",
)
_rb_held_rec = "" if isinstance(_rb_held, BaseException) else _rb_storage._DISK.get(
    f"heatpump_optimizer_{_rb_held[5]}_off_restore", "")
R.check(
    "null control: inside the window, before it expires, the unload alone writes no row, arms one "
    f"timer of {_rb_or.UNLOAD_GRACE_S:.0f} s and keeps the row on disk",
    not isinstance(_rb_held, BaseException) and _rb_held[1] == [] and _rb_held[2] == _rb_held[0]
    and _rb_held[4] == [_rb_or.UNLOAD_GRACE_S] and "pump_arbiter_mode" in _rb_held_rec,
    f"{_rb_held!r} {_rb_held_rec}",
)

# A setup the ruling does not keep: under duty observe or duty off the setup hands the row back.
for _rb_lbl in ("observe", "off"):
    _rb_x = _rb_run("dddddddd", duty_after=_rb_lbl)
    R.check(
        f"ruling B: a reload into duty {_rb_lbl} hands the row back at the setup ({_RB_HD}, 50), no timer left",
        not isinstance(_rb_x, BaseException) and _rb_x[2] == (_RB_HD, "50") and _rb_x[4] == []
        and "pump_arbiter_mode" not in _rb_x[3],
        f"{_rb_x!r}",
    )


_rb_keeps = {d: {key for key in _rb_or.HOLDS if key.startswith("pump_arbiter_") and key != _ca_pa.SUPPLY
                 and _rb_or._restorer(key, {"pump_duty_mode": d, "dhw_enabled": True, "quiet_silent_windows": "22:00-06:00"}).ours}
             for d in ("control", "observe", "off")}
R.check(
    "ruling B: only duty control keeps the arbiter's holds over a reload; observe and duty off do not; null: with no "
    "silent window control keeps neither the silent switch nor the night registers",
    _rb_keeps == {"control": set(_ca_pa.HOLD_KEYS.values()), "observe": set(), "off": set()}
    and {key for key in _ca_pa.HOLD_KEYS.values() if _rb_or._restorer(key, {"pump_duty_mode": "control", "dhw_enabled": True}).ours}
    == {_ca_pa.HOLD_KEYS[slot] for slot in ("mode", "dhw_setpoint", "space_setpoint")},
    f"{_rb_keeps}",
)

# Operation mode Off: the setup may decide before the stored Off lands, which it reads in a spawned load;
# either way Off's first cycle hands the kept row back (off_restore.async_cycle).
_rb_off = _rb_run("dddddddd", after="off")
R.check(
    f"ruling B: a reload into Off hands the row back by Off's first cycle at the latest ({_RB_HD}, 50)",
    not isinstance(_rb_off, BaseException) and _rb_off[2] == (_RB_HD, "50") and "pump_arbiter_mode" not in _rb_off[3],
    f"{_rb_off!r}",
)

# The first plan retakes the pump; the stale-plan hand-back (D16-s1-04) is unchanged by the deferral.
_rb_take, _rb_stale = _rb_run("dddddddd", after="plan"), _rb_run("dddddddd", after="stale")
R.check(
    f"ruling B: after a kept reload the first plan retakes the pump on the plan's mode, writing no {_RB_HD}; "
    f"null control (D16-s1-04): a stale plan in its place gets the baseline row ({_RB_HD})",
    not isinstance(_rb_take, BaseException) and not isinstance(_rb_stale, BaseException)
    and ("select.pump_mode", _RB_HD) not in _rb_take[1] and _rb_take[2][0] == "DHW (Hot Water)"
    and _rb_stale[2][0] == _RB_HD,
    f"{_rb_take!r} / {_rb_stale!r}",
)

# A Home Assistant restart runs no unload: upstream's stop is ConfigEntry.async_shutdown (tests/ha_contract.py).
# So there is no hand-back to defer, and the next start writes no row, at the merge base as at this head. The
# keys the plan's pass armed stay armed. The null control is the reload, whose unload hands the rest back.
def _rb_armed_disk(r):
    """The armed keys of the scenario's persisted off-restore record, as the next process reads them."""
    import json
    raw = "{}" if isinstance(r, BaseException) else _rb_storage._DISK.get(f"heatpump_optimizer_{r[5]}_off_restore", "{}")
    return sorted(json.loads(raw).get("armed", {}))


for _rb_d in ("ssssssss", "dddddddd"):
    _rb_tr, _rb_tl = _rb_run(_rb_d, kind="restart"), _rb_run(_rb_d)
    R.check(
        f"#3529 ({_rb_d[:4]}): a Home Assistant restart unloads nothing, so its next start writes no row and the "
        "select reads the plan's mode, the row and the space set-point still armed in the record; null control: a reload's unload leaves only the row armed",
        not isinstance(_rb_tr, BaseException) and not isinstance(_rb_tl, BaseException)
        and _rb_tr[1] == [] and _rb_tr[2] == _rb_tr[0] and _rb_tr[4] == []
        and {"pump_arbiter_mode", "pump_arbiter_space"} <= set(_rb_armed_disk(_rb_tr))
        and _rb_tl[3] == ["pump_arbiter_dhw_setpoint", "pump_arbiter_mode"],
        f"restart {_rb_tr!r} / reload {_rb_tl!r}",
    )

# The restart the persisted deferral serves: an unload whose window is still open when Home Assistant stops.
# Its timer dies with the process; the deferral read from the store is the next start's setup's to end.
_rb_rs, _rb_rs_obs = _rb_run("dddddddd", kind="unload-stop"), _rb_run("dddddddd", kind="unload-stop", duty_after="observe")
R.check(
    "ruling B: an unload whose window is still open when Home Assistant stops: the persisted deferral keeps the "
    f"plan's mode for the next start's plan-mode setup; null control: set up under duty observe it hands the row "
    f"back ({_RB_HD}, 50)",
    not isinstance(_rb_rs, BaseException) and not isinstance(_rb_rs_obs, BaseException)
    and _rb_rs[1] == [] and _rb_rs[2] == _rb_rs[0] and _rb_rs[2][0] != _RB_HD
    and _rb_rs_obs[2] == (_RB_HD, "50"),
    f"{_rb_rs!r} / {_rb_rs_obs!r}",
)
# The D12 matrix (tools/audit/enumerate.py d12-cells --pairs): the mode select mapped (CONF_HEAT_PUMP_MODE_ENTITY),
# hot water (CONF_DHW_TEMP_ENTITY with dhw_enabled), the actual-duty role (CONF_HEAT_PUMP_DUTY_ENTITY, #4223's
# sensor reading the pump's own charge) x the restart kind. Each cell: the restart writes no row and leaves it as
# the plan's pass left it; null control: the same plant unloaded with no setup is handed back at the expiry,
# exactly when the plan's pass had displaced the row.
_rb_cells = {}
for _rb_sel in (True, False):
    for _rb_dhw in (True, False):
        for _rb_de in (True, False):
            _rb_ax = {"select": _rb_sel, "dhw": _rb_dhw, "duty_entity": _rb_de}
            _rb_ctl = _rb_run("dddddddd", kind="expire", **_rb_ax)
            for _rb_kind in ("reload", "restart", "unload-stop", "loss"):
                _rb_c = _rb_run("dddddddd", kind=_rb_kind, **_rb_ax)
                _rb_ok = (not isinstance(_rb_c, BaseException) and not isinstance(_rb_ctl, BaseException)
                          and ("select.pump_mode", _RB_HD) not in _rb_c[1] and _rb_c[2] == _rb_c[0]
                          and _rb_ctl[3] == [] and (_rb_ctl[2] != _rb_ctl[0]) == bool(_rb_ctl[1]))
                _rb_cells[(_rb_sel, _rb_dhw, _rb_de, _rb_kind)] = (_rb_ok, _rb_c, _rb_ctl)
for (_rb_sel, _rb_dhw, _rb_de, _rb_kind), (_rb_ok, _rb_c, _rb_ctl) in _rb_cells.items():
    R.check(
        f"D12 cell CONF_HEAT_PUMP_MODE_ENTITY={'present' if _rb_sel else 'absent'} & "
        f"CONF_DHW_TEMP_ENTITY={'present' if _rb_dhw else 'absent'} & "
        f"CONF_HEAT_PUMP_DUTY_ENTITY={'present' if _rb_de else 'absent'} & restart={_rb_kind}: no row written, "
        "the row as the plan left it; null control: unloaded alone, handed back at the expiry",
        _rb_ok, f"{_rb_c!r} / control {_rb_ctl!r}",
    )
# The setup's hand-back reads the arbiter's persisted record first: after an unload-stop into observe the night
# registers go back to what they read before the first write (D16-s3-01, each register a hold of its own).
_rb_nt, _rb_nt_null = (_rb_run("dddddddd", kind=k, night=True, duty_after="observe") for k in ("unload-stop", "reload"))
R.check(
    "ruling B: started under duty observe after a stop inside the window, the setup hands the night registers "
    "back to 21:00-05:00 from the "
    "persisted record; null control: the same hand-back after an in-process reload",
    not isinstance(_rb_nt, BaseException) and not isinstance(_rb_nt_null, BaseException)
    and _rb_nt[6] == _RB_NIGHT == _rb_nt_null[6] and _rb_nt[2] == (_RB_HD, "50"),
    f"{_rb_nt!r} / {_rb_nt_null!r}",
)

# A removal with no runtime in the process (after a stop inside the window, before any setup) gives the row back from
# its own record; a second reload's unload arms its own window.
_rb_rmr, _rb_twice = _rb_run("dddddddd", kind="unload-stop", after="remove"), _rb_run("dddddddd", after="unload")
R.check(
    f"ruling B: a removal after a stop inside the window hands the row back ({_RB_HD}, 50) with no runtime to go through; "
    f"null control: a second reload's unload writes none and arms a fresh {_rb_or.UNLOAD_GRACE_S:.0f} s window",
    not isinstance(_rb_rmr, BaseException) and not isinstance(_rb_twice, BaseException)
    and _rb_rmr[2] == (_RB_HD, "50") and _rb_twice[1] == [] and _rb_twice[4] == [_rb_or.UNLOAD_GRACE_S],
    f"{_rb_rmr!r} / {_rb_twice!r}",
)
R.check(
    "ruling B: the grace window is five minutes, a third of a plan step: a reload's setup skips the cold solve "
    "and lands well inside it",
    _rb_or.UNLOAD_GRACE_S == 300.0, f"{_rb_or.UNLOAD_GRACE_S}",
)
# The table's contract, on a hold of its own under GRACE: the unload writes nothing, the timer gives it back, a setup
# whose config commands it keeps it, and any other gives it back at once.
async def _rb_registry(ours, end):
    sent, key = [], "_rb_hold"

    async def write(_hass, entity_id, value):
        sent.append((entity_id, value))
    _rb_or.HOLDS[key] = _rb_or.Kind("a hold", frozenset(("mode_off", "unload", "remove", "grace")))
    _rb_or.register_consumer(key, lambda cfg: _rb_or.Restorer("number.g", write, neutral=5.0, ours=cfg.get("ours", True)))
    try:
        hass, entry = FakeHass({"number.g": FakeState("9")}), FakeEntry(data={}, entry_id=f"rb_reg_{next(_R11AR_IDS)}")
        await _rb_or.async_arm(hass, entry, {}, key)
        await _rb_or.async_unload(hass, entry, {}, final=False)
        deferred = list(sent)
        if end == "expire":
            for _delay, action in list(hass.timers):
                await action(_R11AR_T0)
        else:
            await _rb_or.async_setup(hass, entry, {"ours": ours})
        return deferred, sent, _rb_or.diagnostics(entry)["armed"]
    finally:
        _rb_or.HOLDS.pop(key), _rb_or._FACTORIES.pop(key)


_rb_reg = {(k, e): _asyncio.run(_rb_registry(k, e)) for k, e in ((True, "expire"), (True, "setup"), (False, "setup"))}
R.check(
    "the grace on a hold of its own: the unload writes nothing; the timer gives it back; a setup that commands it "
    "keeps it; null control: a setup that does not gives it back",
    _rb_reg[(True, "expire")] == ([], [("number.g", 5.0)], [])
    and _rb_reg[(True, "setup")] == ([], [], ["_rb_hold"])
    and _rb_reg[(False, "setup")] == ([], [("number.g", 5.0)], []),
    f"{_rb_reg}",
)


R.section("R11-SEAM-MODE-LABEL-SPLICE: a repair names the pump's mode in the user's language")
# ``ModeCapability.label`` is English, written for the log. A repair that
# passes it as a placeholder splices that English into every translated
# sentence (#3798's class). The census drives each repair that names a mode,
# for every mode it can name. Each goes through its production path: the
# supply gate, the cycle's cooling pass, the coordinator's expiry check. It
# renders the raised key with its placeholders in every shipped catalogue.
# Its preconditions are asserted: each site raised its issue for each mode,
# and the mode sets are read from ``pump_mode.MODES``, not listed here.
import json as _ml_json  # noqa: E402
import re as _ml_re  # noqa: E402
from dataclasses import replace as _ml_replace  # noqa: E402
from pathlib import Path as _MlPath  # noqa: E402

from heatpump_optimizer.coordinator import pump_signals as _ml_ps  # noqa: E402

_ML_PKG = _MlPath(_ca_sh.__file__).parent
_ML_CATS = {lang: _ml_json.loads((_ML_PKG / "translations" / f"{lang}.json").read_text(encoding="utf-8"))
            for lang in ("en", *TRANSLATED_LANGS)}
_ML_COOLING = [m for m in _ca_pm.MODES.values() if m.cooling]
_ML_EVERY = [*_ca_pm.MODES.values(), _ca_pm.FULL_CAPABILITY, None]  # None: no mode reported yet


def _ml_raised(hass, issue_id):
    """The (translation key, placeholders) ``issue_id`` was raised with, or None."""
    got = [i[2] for i in getattr(hass, "issues", []) if i[1] == issue_id]
    return (got[-1].get("translation_key"), dict(got[-1].get("translation_placeholders") or {})) if got else None


async def _ml_cooling(mode):
    """The supply gate asked for heat with the mode reading ``mode`` and no return option."""
    hass, coord = _ca_coord(mode.options[0], option=False)
    await _ca_cycle(coord)
    return _ml_raised(hass, _ca_sh.ISSUE_COOLING)


async def _ml_kept(mode):
    """The cycle's cooling pass, the select still reading ``mode`` ECHO_GRACE_S after a return."""
    hass, coord = _ca_coord(mode.options[0], ack=False)
    held = _ca_pa.state_for(coord)
    coord._pump_signals = SimpleNamespace(**{**vars(coord._pump_signals), "mode": mode})
    for minute in (0, _ca_pa.ECHO_GRACE_S / 60):
        _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
        try:
            await _ca_sh.cycle_pass(coord.entry, held, coord.arbiter_inputs(), coord._pump_signals)
        finally:
            _ca_dt.freeze(None)
    return _ml_raised(hass, _ca_sh.ISSUE_RETURN)


async def _ml_unreadable(mode):
    """The coordinator's expiry check, the last mode the entity reported being ``mode``."""
    hass, coord = _ca_coord("Heating")
    coord._pump_mode_last_good = mode
    coord._pump_signals = _ml_replace(coord._pump_signals, mode_source=_ml_ps.MODE_SOURCE_EXPIRED)
    coord._check_pump_mode_expired()
    return _ml_raised(hass, "pump_mode_unreadable")


def _ml_render(text, placeholders):
    """``text`` with each placeholder filled, as the frontend fills it; an unfilled one stays."""
    return _ml_re.sub(r"\{(\w+)\}", lambda m: str(placeholders.get(m.group(1), m.group(0))), text)


def _ml_census(site, modes):
    """Per mode: (its label, {lang: rendered title + description}), or the reason the site raised nothing."""
    out = {}
    for mode in modes:
        label = (mode or _ca_pm.FULL_CAPABILITY).label
        row = label if mode is not None else f"{label} (none reported)"
        got = _ca_run(site(mode))
        if not isinstance(got, tuple):
            out[row] = f"raised nothing: {got!r}"
            continue
        key, placeholders = got
        out[row] = label, {
            lang: _ml_render(" ".join(cat.get("issues", {}).get(key or "", {}).get(f, "<no key>")
                                      for f in ("title", "description")), placeholders)
            for lang, cat in _ML_CATS.items()}
    return out


_ML_SITES = (("pump_mode_cooling", _ml_cooling, _ML_COOLING), ("pump_mode_cooling_kept", _ml_kept, _ML_COOLING),
             ("pump_mode_unreadable", _ml_unreadable, _ML_EVERY))
R.check("census preconditions: the cooling repairs name two modes, the unreadable one every mode and the fallback, "
        "and sv and de are among the shipped languages",
        len(_ML_COOLING) == 2 and len(_ML_EVERY) == len(_ca_pm.MODES) + 2 and {"sv", "de"} <= set(TRANSLATED_LANGS),
        f"{[m.label for m in _ML_COOLING]} {TRANSLATED_LANGS}")
for _ml_name, _ml_site, _ml_modes in _ML_SITES:
    _ml_got = _ml_census(_ml_site, _ml_modes)
    _ml_silent = {k: v for k, v in _ml_got.items() if not isinstance(v, tuple)}
    R.check(f"{_ml_name}: raised for every mode it can name", not _ml_silent, f"{_ml_silent}")
    _ml_rendered = {k: v for k, v in _ml_got.items() if isinstance(v, tuple)}
    _ml_spliced = sorted((lang, label) for label, texts in _ml_rendered.values() for lang, text in texts.items()
                         if (lang != "en" and _ml_re.search(rf"\b{_ml_re.escape(label)}\b", text))
                         or "<no key>" in text or _ml_re.search(r"\{\w+\}", text))
    R.check(f"{_ml_name}: every shipped language but en renders each mode's notice in its own words: "
            "no English mode name, no missing text, no unfilled placeholder (en included)", not _ml_spliced and bool(_ml_rendered), f"{_ml_spliced}")
    _ml_same = sorted(lang for lang in TRANSLATED_LANGS
                      if len({texts[lang] for _l, texts in _ml_rendered.values()}) != len({_l for _l, _t in _ml_rendered.values()}))
    R.check(f"{_ml_name}: each language's notice differs between any two modes", not _ml_same, f"{_ml_same}")
    _ml_en = {texts["en"].replace(f'"{label}"', '"<mode>"') for label, texts in _ml_rendered.values()}
    R.check(f"{_ml_name}: en names each mode by its label, quoted, in one shared sentence",
            len(_ml_en) == 1 and all(f'"{label}"' in texts["en"] for label, texts in _ml_rendered.values()),
            f"{sorted(_ml_en)[:2]}")


R.section("R11-OUTSIDE-WOOD-MASONRY-HEATER: a releasing room source writes nothing in observe and off")
# Design row "compressor_modulation, pump_duty_mode ...: observe and off write nothing" (#4301 review).
# The design names features_plan.py; the features.py freeze homes a span by its production modules, here the
# pump arbiter's, so it runs in this seam script.
# One arbitration pass and the step-derived writers (_async_step_tail: frequency in observe, valve, pumps)
# per pump_duty_mode, with a releasing masonry slot and with none. The null arm is the no-source install;
# the control arm is the recorder's own control: it writes the step's mode, source or not. Each arm has its
# own entry id: the pump's duty record is kept per entry, and a shared one carries the last arm's write.
from heatpump_optimizer import room_source as _rsp_rs  # noqa: E402

_RSP_T0 = datetime(2026, 2, 1, 6, 0, tzinfo=UTC)
_RSP_OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW"]


async def _rsp_pass(duty, source, arm):
    select = f"select.hp_mode_{arm}"
    hass = FakeHass({
        "switch.hp": FakeState("on", last_updated=_RSP_T0 - timedelta(hours=1)),
        "sensor.ms": FakeState("35.0", last_updated=_RSP_T0),
        "number.freq": FakeState("40", last_updated=_RSP_T0, attributes={"min": 20, "max": 90, "step": 1}),
        select: FakeState("DHW (Hot Water)", last_updated=_RSP_T0 - timedelta(hours=1), attributes={"options": _RSP_OPTS}),
    })
    src = {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.ms"} if source else {}
    c = Coord(hass, FakeEntry(data={
        **_LC_DATA, "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": select, "pump_duty_mode": duty,
        "compressor_freq_entity": "number.freq", "freq_control_mode": "observe", **src}, entry_id=f"rsp_{arm}"))
    c._mode = "auto"
    c._optimization_result = SimpleNamespace(
        timestamps=[_RSP_T0 + timedelta(minutes=15 * i) for i in range(4)],
        power_schedule=[2.0] * 4, dhw_power_schedule=[0.0] * 4, optimal_setpoints=[21.0] * 4)

    async def _sel(call):
        return None

    hass.services.async_register("select", "select_option", _sel)
    _ca_dt.freeze(_RSP_T0)
    try:
        await c._update_current_state()
        if source:
            _rsp_rs._STATES[c] = {"a": _rsp_rs.SlotState(release_kw=2.5, stored_kwh=25.0, mean_kw=2.5, last_at=_RSP_T0)}
        releasing = _rsp_rs.freeze_fields(_rsp_rs.states_for(c), c._ctx._config).get("room_source_releasing", False)
        await _ca_pa.apply(c, _RSP_T0)
        await c._async_step_tail()
    finally:
        _ca_dt.freeze(None)
    return releasing, [(d, s, (data or {}).get("option")) for d, s, data, *_ in hass.services.calls]


_rsp_got = {}
for _rsp_i, (_rsp_duty, _rsp_src) in enumerate((d, s) for d in ("observe", "off", "control") for s in (False, True)):
    _rsp_got[(_rsp_duty, _rsp_src)] = _asyncio.run(_rsp_pass(_rsp_duty, _rsp_src, _rsp_i))
R.check(
    "pump_duty_mode observe and off: a releasing room source writes nothing, as the no-source install; "
    "control writes the step's mode either way",
    all(_rsp_got[(d, True)][0] and not _rsp_got[(d, False)][0] for d in ("observe", "off", "control"))
    and all(_rsp_got[(d, s)][1] == [] for d in ("observe", "off") for s in (False, True))
    and _rsp_got[("control", False)][1] == _rsp_got[("control", True)][1] == [("select", "select_option", "Heating + DHW")],  # no hot water here: out of DHW only, once (#5092)
    str(_rsp_got),
)


# ---------------------------------------------------------------------------
# R12-SEAM-climate-state (ADR-R12-011): the climate entity shows what the pump
# delivers now. Every row adopts a step, lays the real overlay on it and
# publishes through ``_build_data_dict``; the entities read that payload.
# ---------------------------------------------------------------------------
R.section("The climate entity shows the running state (R12-SEAM-climate-state)")
import itertools as _cs_itertools  # noqa: E402

from homeassistant.util import dt as _cs_dt  # noqa: E402
from heatpump_optimizer import boost as _cs_boost, climate as _cs_climate, entity as _cs_entity  # noqa: E402
from heatpump_optimizer import sensor as _cs_sensor  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _CsResult  # noqa: E402

_CS_BASE = {"tibber_token": "x", "weather_entity": "weather.home",
            "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
_CS_DHW = {"dhw_tank_volume": 180.0}
_CS_NO_DHW = {"dhw_enabled": False}
_CS_ACTUATORS = {
    "supply switch": {"heat_pump_switch_entity": "switch.hp"},
    "heat curve": {"ecl110_command_topic": "ecl/cmd"},
    "frequency": {"compressor_frequency_entity": "number.freq"},
}
_CS_ZONES = {"one zone": {}, "two zones": {"two_zone_enabled": True}}
# (space kW, hot-water kW, power fraction, the plan's mode)
_CS_STEPS = {"space": (3.0, 0.0, 0.5, "normal"), "hot water": (0.0, 1.6, 0.0, "hot_water"),
             "both": (3.0, 1.6, 0.5, "normal")}


def _cs_step(space, dhw, fraction, mode, **extra):
    return {"mode": mode, "power": space, "power_normalized": fraction, "heat_pump_on": True,
            "dhw_power": dhw, "dhw_heating_active": dhw > 0.1, "displace_value": 1.0,
            "space_reason": "cheap_price", "dhw_reason": "dhw_window", **extra}


def _cs_coord(config):
    return Coord(FakeHass({"switch.hp": FakeState("on")}), FakeEntry(data={**_CS_BASE, **config}))


def _cs_plan(action, n=8):
    """A plan holding ``action``'s draws on every step, so the step tick and the action agree."""
    start = _cs_dt.now()
    return _CsResult(
        power_schedule=[action["power"]] * n, dhw_power_schedule=[action["dhw_power"]] * n,
        room_temp_trajectory=[21.0] * (n + 1), slab_temp_trajectory=[22.0] * (n + 1),
        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[1.0] * n,
        predicted_cost=1.0, baseline_cost=1.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=[21.0] * n, status="optimal")


def _cs_show(coord, action, *, block=(), boost=(), solved=False):
    """Adopt ``action``, overlay and publish for real; what the entities then show."""
    held = _cs_boost.held_for(coord)
    now = _cs_dt.now()
    for channel in block:
        held.set(channel, True, now, block=True)
    for channel in boost:
        held.set(channel, True, now)
    _cs_boost.adopt_plan(coord, dict(action))
    coord._overlay_boost()
    coord._optimization_result = _cs_plan(action) if solved else None
    coord.data = coord._build_data_dict()
    climate = _cs_climate.HeatPumpOptimizerClimate(coord, coord.entry)
    attrs = climate.extra_state_attributes
    return {"action": climate.hvac_action, "mode": attrs["optimizer_mode"], "attrs": attrs, "data": coord.data,
            "sensor": _cs_sensor.HeatPumpActionSensor(coord, coord.entry), "on": coord._cycle_on()}


_CS_BLOCKS = {"none": (), "space": ("space",), "hot water": ("dhw",), "both": ("space", "dhw")}


def _cs_expected(step, block):
    """(heats, mode): the shown state is what still draws, else the plan's own."""
    space, dhw, _fraction, mode = _CS_STEPS[step]
    space_left, dhw_left = space and "space" not in block, dhw and "dhw" not in block
    if not block:
        return True, mode
    return bool(space_left or dhw_left), mode if space_left else "hot_water" if dhw_left else "idle"


_cs_bad, _cs_views, _cs_switch, _cs_sensor_bad, _cs_rows, _cs_stale = [], [], [], [], 0, 0
for (_cs_a, _cs_ac), (_cs_z, _cs_zc), _cs_s, (_cs_b, _cs_bc) in _cs_itertools.product(
        _CS_ACTUATORS.items(), _CS_ZONES.items(), _CS_STEPS, _CS_BLOCKS.items()):
    _cs_rows += 1
    _cs_got = _cs_show(_cs_coord({**_CS_DHW, **_cs_ac, **_cs_zc}), _cs_step(*_CS_STEPS[_cs_s]), block=_cs_bc, solved=True)
    _cs_row = f"{_cs_a}/{_cs_z}/{_cs_s}/block {_cs_b}"
    _cs_heats, _cs_mode = _cs_expected(_cs_s, _cs_bc)
    if (_cs_got["action"] == "heating", _cs_got["mode"]) != (_cs_heats, _cs_mode):
        _cs_bad.append(f"{_cs_row}: {_cs_got['action']} {_cs_got['mode']}")
    _cs_stale += _cs_got["action"] == "heating" and _cs_got["attrs"]["recommended_power_kw"] == 0.0
    if _cs_got["sensor"].native_value != _cs_got["mode"]:
        _cs_sensor_bad.append(_cs_row)
    if (_cs_got["data"]["space_plan"]["active_now"] or _cs_got["data"]["dhw_plan"]["active_now"]) != (_cs_got["action"] == "heating"):
        _cs_views.append(_cs_row)
    # The command: off exactly under a full block, whatever is shown.
    if _cs_got["on"] is not (_cs_b != "both") or _cs_got["attrs"]["heat_pump_on"] is not (_cs_b != "both"):
        _cs_switch.append(_cs_row)
R.check(
    "a block shows what still draws: idle at zero, hot_water with space blocked; no block keeps the plan's (D8-s1-02)",
    _cs_rows == 72 and not _cs_bad, f"{len(_cs_bad)} of {_cs_rows}: {_cs_bad[:4]}")
R.check("no row shows heating at 0.0 kW (D8-s1-02)", _cs_stale == 0, f"{_cs_stale} of {_cs_rows}")
R.check("Heat Pump Action states the mode the climate shows (D8-s1-02)", not _cs_sensor_bad, f"{_cs_sensor_bad[:4]}")
R.check("the plan views' active_now agrees with hvac_action on every row", not _cs_views, f"{_cs_views[:4]}")
R.check("null control: the supply command and heat_pump_on go off under a full block only", not _cs_switch, f"{_cs_switch[:4]}")

_cs_thin = _cs_step(0.07, 1.6, 0.02, "hot_water")
_cs_thin_got = _cs_show(_cs_coord(_CS_DHW), _cs_thin, block=("dhw",))
R.check(
    "a thin space draw left by a hot-water block is not shown as hot water; null control: unblocked it is",
    (_cs_thin_got["action"], _cs_thin_got["mode"]) == ("heating", "eco")
    and _cs_show(_cs_coord(_CS_DHW), _cs_thin)["mode"] == "hot_water",
    f"{_cs_thin_got['action']} {_cs_thin_got['mode']}")
_cs_swap = _cs_show(_cs_coord(_CS_DHW), _cs_step(*_CS_STEPS["space"]), block=("space",), boost=("dhw",))
R.check(
    "space blocked under a hot-water boost shows hot_water",
    (_cs_swap["action"], _cs_swap["mode"]) == ("heating", "hot_water"), f"{_cs_swap['action']} {_cs_swap['mode']}")
_cs_partial = _cs_show(_cs_coord(_CS_DHW), {})
R.check(
    "an action naming no mode leaves the sensor empty and the climate unknown, and is idle with no hot water running",
    (_cs_partial["action"], _cs_partial["mode"], _cs_partial["sensor"].native_value) == ("idle", "unknown", None)
    and _cs_partial["attrs"]["dhw_heating_active"] is False
    and (_cs_entity.action_heating(None), _cs_entity.action_mode(None)) == (False, None),
    f"{_cs_partial['action']} {_cs_partial['mode']} {_cs_partial['sensor'].native_value}")

# D8-s1-03: the unsolved half takes hot water's flag from the running action.
_cs_idle = _cs_step(0.0, 0.0, 0.0, "idle", heat_pump_on=False)
_cs_flag_bad = []
for _cs_solved, _cs_tank, (_cs_b, _cs_bc) in _cs_itertools.product(
        (False, True), (_CS_DHW, _CS_NO_DHW), _CS_BLOCKS.items()):
    _cs_got = _cs_show(_cs_coord(_cs_tank), _cs_idle, boost=_cs_bc, solved=_cs_solved)
    _cs_want = "dhw" in _cs_bc and _cs_tank is _CS_DHW
    if _cs_got["attrs"]["dhw_heating_active"] is not _cs_want:
        _cs_flag_bad.append(f"solved={_cs_solved} tank={_cs_tank is _CS_DHW} boost {_cs_b}")
R.check(
    "a hot-water boost reads active with and without a plan, on installs with hot water only (D8-s1-03)",
    not _cs_flag_bad, f"{_cs_flag_bad}")

# D8-s1-05: both entities show the payload's displacement, its fallback included.
# Changed with #4589: the rows without a command output (the state topic alone,
# which only reads, and no output) show nothing, whatever the action names,
# since nothing leaves the integration there.
_cs_disp_bad, _cs_last_known = [], 0
for _cs_wired, _cs_value in _cs_itertools.product(
        ("ecl110_command_topic", "ecl110_displace_set_topic", "ecl110_state_topic", "heat_curve_displace_entity", None),
        (None, 0.0, 2.5, -4.0)):
    _cs_c = _cs_coord({_cs_wired: "number.curve"} if _cs_wired else {})
    _cs_c._ecl110_current_displace = 3.5 if _cs_wired else 0.0
    _cs_act = {k: v for k, v in _cs_idle.items() if k != "displace_value"}
    if _cs_value is not None:
        _cs_act["displace_value"] = _cs_value
    _cs_got = _cs_show(_cs_c, _cs_act)
    _cs_commands = _cs_wired not in ("ecl110_state_topic", None)
    _cs_want = None if not _cs_commands else 3.5 if _cs_value is None else _cs_value
    _cs_seen = (_cs_got["attrs"]["ecl110_displace"], _cs_got["sensor"].extra_state_attributes["ecl110_displace"])
    if _cs_seen != (_cs_want, _cs_want):
        _cs_disp_bad.append(f"wired={_cs_wired} action={_cs_value}: {_cs_seen}")
    _cs_last_known += _cs_commands and _cs_value is None and _cs_seen == (3.5, 3.5)
R.check(
    "with a command output the action's displacement shows, without one nothing (D8-s1-05, #4589)",
    not _cs_disp_bad, f"{len(_cs_disp_bad)} of 20: {_cs_disp_bad}")
R.check(
    "a commanded curve whose action names no displacement shows the last known one (D8-s1-05)",
    _cs_last_known == 3, f"{_cs_last_known} of 3")

# D8-s1-06: a set-point only where there is hot water; the key stays. The
# tank sensor carries the key too, and is unavailable without hot water, so
# Home Assistant publishes none of its attributes there.
_cs_set_bad = []
for _cs_tank, _cs_zc, _cs_valve, _cs_probe in _cs_itertools.product(
        ({**_CS_DHW, "dhw_setpoint": 52.0}, _CS_NO_DHW), _CS_ZONES.values(),
        ({}, {"mixing_valve_entity": "number.valve"}), ({}, {"dhw_temp_entity": "sensor.tank"})):
    _cs_c = _cs_coord({**_cs_tank, **_cs_zc, **_cs_valve, **_cs_probe})
    _cs_got = _cs_show(_cs_c, _cs_idle, solved=True)
    _cs_want = 52.0 if "dhw_setpoint" in _cs_tank else None
    _cs_c.last_update_success = True
    _cs_tank_sensor = _cs_sensor.DHWTemperatureSensor(_cs_c, _cs_c.entry)
    _cs_plan_attrs = _cs_sensor.SpaceHeatingPlanSensor(_cs_c, _cs_c.entry).extra_state_attributes
    _cs_seen = (_cs_got["attrs"].get("dhw_setpoint", "absent"), _cs_plan_attrs.get("dhw_setpoint"),
                _cs_tank_sensor.extra_state_attributes["dhw_setpoint"] if _cs_want or _cs_tank_sensor.available else None)
    if _cs_seen != (_cs_want,) * 3:
        _cs_set_bad.append(f"{_cs_tank} {_cs_seen}")
R.check(
    "the hot-water set-point is empty without hot water and the configured one with it (D8-s1-06)",
    not _cs_set_bad, f"{len(_cs_set_bad)} of 16: {_cs_set_bad[:3]}")


R.section("#4457: a thermostat override reaches the comfort learner's store before the reload")

# D17-k3-7: the thermostat's target write updates the entry options, and Home
# Assistant's update listener answers that with a reload that tears this
# coordinator down without saving its learners. An override recorded after
# the write, or recorded but left in memory, is gone with it, so the opt-in
# learner never counted one. The property: by the time the options write
# fires, the override is on disk. The store below keeps what was saved; the
# entry write reads it at the moment it happens. Null control: with comfort
# learning off no override is saved at that moment.
from heatpump_optimizer import climate as _ov_climate  # noqa: E402
from plants import _t2_coord as _ov_coord  # noqa: E402


class _OvSavingStore:
    def __init__(self):
        self.saved = None

    async def async_wait_for_read(self):
        return None

    async def async_save_if_changed(self, payload):
        self.saved = payload


def _ov_saved_at_write(learning, temperature=23.0):
    c = _ov_coord(comfort_learning_enabled=learning)
    c._current_action = {"setpoint": 21.0}
    c._prices = [{"total": 0.0}, {"total": 0.0}]
    c._accuracy_store = _OvSavingStore()
    at_write = []
    _orig_update = c.hass.config_entries.async_update_entry

    def _update(entry, options=None, **kwargs):
        saved = c._accuracy_store.saved
        at_write.append(None if saved is None else saved["comfort"]["overrides"])
        return _orig_update(entry, options=options, **kwargs)

    c.hass.config_entries.async_update_entry = _update
    ent = _ov_climate.HeatPumpOptimizerClimate(c, c.entry)
    _asyncio.run(ent.async_set_temperature(temperature=temperature))
    return at_write, c._comfort_learner.overrides


_ov_on = _ov_saved_at_write(True)
_ov_off = _ov_saved_at_write(False)
# A target written by anything but the thermostat is no user override.
_ov_plain = _ov_coord(comfort_learning_enabled=True)
_ov_plain._current_action = {"setpoint": 21.0}
_ov_plain._prices = [{"total": 0.0}, {"total": 0.0}]
_ov_plain._accuracy_store = _OvSavingStore()
_asyncio.run(_ov_plain.async_set_target_temperature(23.0))
R.check(
    "a target set without override=True records no override and saves nothing (#4457)",
    _ov_plain._comfort_learner.overrides == 0 and _ov_plain._accuracy_store.saved is None,
    f"overrides={_ov_plain._comfort_learner.overrides!r} saved={_ov_plain._accuracy_store.saved!r}",
)
R.check(
    "a thermostat override is on disk before the options write that reloads the entry (#4457)",
    _ov_on == ([1], 1) and _ov_off[0] in ([None], [0]) and _ov_off[1] == 0,
    f"learning on: saved overrides at the write / live = {_ov_on!r}; "
    f"learning off (null): {_ov_off!r} -- the reload the write fires "
    "discards an override that only reached memory",
)


# A target that is not a finite number ("nan" from a template passes Home
# Assistant's own min/max comparison) is refused before the live config, the
# comfort learner, its store or the entry options take it. The null control is
# the 23.0 write above, which reaches all four.
def _ov_nonfinite(value):
    c = _ov_coord(comfort_learning_enabled=True)
    c._current_action = {"setpoint": 21.0}
    c._prices = [{"total": 0.0}, {"total": 0.0}]
    c._accuracy_store = _OvSavingStore()

    def _held():
        L = c._comfort_learner
        return (c._ctx._opt_config.target_temp, L.learned_weight, L.evidence, L.overrides,
                c._accuracy_store.saved, dict(c.entry.options))

    before = _held()
    ent = _ov_climate.HeatPumpOptimizerClimate(c, c.entry)
    try:
        _asyncio.run(ent.async_set_temperature(temperature=value))
        why = None
    except Exception as err:  # noqa: BLE001
        why = getattr(err, "translation_key", repr(err))
    return why, _held() == before


_ov_bad = {v: _ov_nonfinite(v) for v in ("nan", "inf", "-inf")}
R.check(
    "a non-finite thermostat target is refused and leaves learner, store and options as they were",
    all(got == ("target_temperature_not_finite", True) for got in _ov_bad.values()),
    f"(refusal key, held state unchanged) = {_ov_bad!r}",
)


R.section("#4698: setpoint override obeys the comfort freeze gate")

# D7-k2-3: record_setpoint_override must consult the same freeze predicate
# (Sample.COMFORT on indoor temp) as the curve learner and quiet-period sibling,
# so overrides made under ventilation, external heat, defrost or away are not
# folded into comfort_weight. Null control: the clean arm still records one.
from dataclasses import replace as _frz_replace  # noqa: E402
from heatpump_optimizer import away as _frz_away  # noqa: E402
from heatpump_optimizer import const as _frz_const  # noqa: E402
from heatpump_optimizer import coordinator as _frz_cm  # noqa: E402


def _ov_freeze_arm(arm):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    entry = FakeEntry(data={
        _frz_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        _frz_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        _frz_const.CONF_COMFORT_LEARNING_ENABLED: True,
    })
    c = _frz_cm.HeatPumpOptimizerCoordinator(hass, entry)
    _asyncio.run(c._update_current_state())
    c._current_action["setpoint"] = 19.0
    if arm == "ventilation":
        learners_of(c).vent_cusum.tripped = True
    elif arm == "external_heat":
        c._external_heat_active = True
    elif arm == "defrost":
        c._pump_signals = _frz_replace(c._pump_signals, defrosting=True)
    elif arm == "away":
        c._away_state = _frz_away.AwayState(active=True, source="test")
    before, w0 = c._comfort_learner.overrides, c._comfort_learner.learned_weight
    c.record_setpoint_override(21.0)
    return c._comfort_learner.overrides - before, round(c._comfort_learner.learned_weight - w0, 6)


_ov_frz = {arm: _ov_freeze_arm(arm) for arm in ("clean", "ventilation", "external_heat", "defrost", "away")}
R.check(
    "a setpoint override is ignored under ventilation, external heat, defrost or away, and recorded when clean (#4698)",
    _ov_frz["clean"][0] == 1 and _ov_frz["clean"][1] > 0.0
    and all(_ov_frz[a] == (0, 0.0) for a in ("ventilation", "external_heat", "defrost", "away")),
    str(_ov_frz),
)


R.section("#4444: learned-values factory reset voids the room-source store and undo restores it")

# D17-k1-E3: room_source persists learned surface_coeff and decay_hours in its
# own store; a Learned-values factory reset must drop it (and keep it in the
# undo snapshot), while a Settings-only reset leaves it intact.
from homeassistant.config_entries import ConfigEntryState as _rs_EntryState  # noqa: E402
from homeassistant.helpers import storage as _rs_storage  # noqa: E402
from heatpump_optimizer import boost as _rs_boost  # noqa: E402
from heatpump_optimizer import const as _rs_const  # noqa: E402
from heatpump_optimizer import coordinator as _rs_cm  # noqa: E402
from heatpump_optimizer import room_source as _rs_mod  # noqa: E402


async def _rs_reset_case(scope, entry_id, undo=False, flush_first=True):
    _rs_storage._DISK.clear()
    _rs_storage._VERSIONS.clear()
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set("sensor.stove_surface", FakeState("45.0"))
    entry = FakeEntry(entry_id=entry_id, data={
        _rs_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        _rs_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        _rs_const.CONF_ROOM_SOURCE_A_KIND: "stove",
        _rs_const.CONF_ROOM_SOURCE_A_ZONE: "both",
        _rs_const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.stove_surface",
    })

    async def _boot():
        c = _rs_cm.HeatPumpOptimizerCoordinator(hass, entry)
        for load in (c._dhw_learner.async_load_profile, c._dhw_learner.async_load_draws,
                     learners_of(c).async_load, c._async_load_price_model,
                     c._async_load_accuracy, c._async_load_snapshots):
            await load()
        await _rs_boost.restore_room_source(c, c.effective_config)
        entry.runtime_data, entry.state = c, _rs_EntryState.LOADED
        return c

    booted = []

    async def _unload(_eid):
        return True

    async def _setup(_eid):
        booted.append(await _boot())
        return True

    hass.config_entries.async_unload = _unload
    hass.config_entries.async_setup = _setup
    c0 = await _boot()
    _rs_mod.states_for(c0)["a"] = _rs_mod.SlotState(
        coeff_kw_per_k=0.9, coeff_samples=40, tau_h=3.0, tau_samples=12, stored_kwh=2.0, last_at=_ca_dt.now()
    )
    if flush_first:
        await _rs_boost.persist_room_source(c0, c0.effective_config, throttle=False)
    done = await _rs_cm.async_factory_reset(c0, scope)
    after = booted[-1]
    if undo:
        await after.async_restore_learned_snapshot()
        after = booted[-1]
    disk_raw = _rs_storage._DISK.get(f"heatpump_optimizer_{entry_id}_room_source")
    if scope == "settings":
        import json as _rs_json
        doc = _rs_json.loads(disk_raw) if disk_raw else {}
        return done, doc.get("a", {}).get("surface_coeff"), doc.get("a", {}).get("coeff_samples"), None
    spec = {s.slot: s for s in _rs_mod.specs(after.effective_config)}["a"]
    st = _rs_mod.states_for(after).get("a", _rs_mod.SlotState())
    return done, _rs_mod.learned_spec(spec, st).surface_coeff, st.coeff_samples, spec.surface_coeff


_rs_learners = _asyncio.run(_rs_reset_case("learners", "rs_fr_l"))
_rs_unflushed = _asyncio.run(_rs_reset_case("learners", "rs_fr_u", undo=True, flush_first=False))
_rs_settings = _asyncio.run(_rs_reset_case("settings", "rs_fr_s"))
R.check(
    "learners factory reset clears room_source learned coeff/samples, undo restores an unflushed one, and settings reset keeps the store (#4444)",
    _rs_learners[0] is True and _rs_learners[1] == _rs_learners[3] and _rs_learners[2] == 0
    and _rs_unflushed[0] is True and _rs_unflushed[1] == 0.9 and _rs_unflushed[2] == 40
    and _rs_settings[0] is True and _rs_settings[1] == 0.9 and _rs_settings[2] == 40,
    f"learners={_rs_learners!r} undo_unflushed={_rs_unflushed!r} settings={_rs_settings!r}",
)

R.section("#4481: a boost or block a clock ahead stamped is not re-armed at every restart")
import json as _ba_json  # noqa: E402
from homeassistant.helpers import storage as _ba_storage  # noqa: E402

_BA_T0 = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)
_BA_KEY = "heatpump_optimizer_ba_boost"


def _ba_restarts(record, stamp_ahead_h):
    """Per restart at 0, 3, 6 and 12 h: whether ``record`` is live, and how often the store was written.

    ``stamp_ahead_h`` past the honest two hours is the writer's clock error:
    48 h is beyond the store's lead (the load bounds it), 3 h inside it.
    """
    channel = record.removeprefix("block_")
    until = _BA_T0 + timedelta(hours=2 + stamp_ahead_h)
    _ba_storage._DISK[_BA_KEY] = _ba_json.dumps({record: {"until": until.isoformat()}})
    before = _ba_storage.SAVE_COUNTS.get(_BA_KEY, 0)
    live = []
    for hours in (0, 3, 6, 12):
        now = _BA_T0 + timedelta(hours=hours)
        _ca_dt.freeze(now)
        coord = type("C", (), {})()
        coord.hass, coord.entry = FakeHass({}), SimpleNamespace(entry_id="ba")
        _asyncio.run(_ca_boost.restore(coord))
        held = _ca_boost.held_for(coord)
        live.append(held.block_active(channel, now) if record != channel else held.active(channel, now))
    _ba_storage._DISK.pop(_BA_KEY, None)
    return live, _ba_storage.SAVE_COUNTS.get(_BA_KEY, 0) - before


try:
    _ba_got = {(r, h): _ba_restarts(r, h) for r in ("dhw", "space", "block_dhw", "block_space") for h in (0, 3, 48)}
finally:
    _ca_dt.freeze(None)
R.check(
    "#4481: a boost or block stamped 3 h or 48 h ahead runs its own two hours once, on either channel",
    all(live == [True, False, False, False] for live, _ in _ba_got.values()), repr(_ba_got),
)
R.check(
    "#4481 (control): an honest stamp is restored without a write; an ahead one is written back",
    all((saves == 0) == (h == 0) for (_, h), (_, saves) in _ba_got.items()), repr(_ba_got),
)

R.section("R12-SEAM-config-validation: a compressor declared on/off has no frequency to command (D12-s3-05)")
# A stored control mode only observes there, and what an earlier release wrote
# is handed back in the next cycle with nobody asked. The null controls are
# the compressor undeclared and declared modulating.
from heatpump_optimizer import fault_hold as _oo_fh, freq_control as _oo_fc  # noqa: E402
from heatpump_optimizer import number_restore as _oo_nr, off_restore as _oo_or  # noqa: E402

_OO_NUMBER, _OO_CONTROL = {"compressor_freq_entity": "number.freq"}, {"freq_control_mode": "control"}
_OO_OFF, _OO_MOD = {"compressor_modulation": "on_off"}, {"compressor_modulation": "modulating"}


def _oo_coord(declared):
    """A control-stage coordinator whose map has evidence for 45 Hz at 2 kW."""
    hass = FakeHass({"number.freq": FakeState("45", attributes={"min": 20.0, "max": 120.0})})
    c = Coord(hass, FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
                                    **_OO_NUMBER, **_OO_CONTROL, **declared}))
    c._measured_power, c._freq_last_write = 2.0, None
    c._current_action = {"power": 1.5, "dhw_power": 0.5}
    for _ in range(_oo_fc.FREQ_MIN_SAMPLES + 1):
        learners_of(c).freq_map.observe(45.0, 2.0, 20.0, 120.0)
    return c


def _oo_sent(c):
    return [d["value"] for dom, svc, d in c.hass.services.calls if (dom, svc) == ("number", "set_value")]


def _oo_commanded(declared):
    c = _oo_coord(declared)
    _asyncio.run(c._command_frequency())
    return _oo_sent(c), c._freq_view()["mode"]


def _oo_cycle(declared, fault=False):
    """A record an earlier release armed, then one cycle: what was written first, why it was restored."""
    c = _oo_coord(declared)
    _asyncio.run(_oo_or.async_arm(c.hass, c.entry, c._config, _oo_nr.FREQUENCY_RESTORE))
    real, _oo_fh.held = _oo_fh.held, lambda _entry: fault
    try:
        _asyncio.run(c._apply_action())
    finally:
        _oo_fh.held = real
    return _oo_sent(c)[:1], _oo_or.diagnostics(c.entry)["last_restore"]


_oo_got = [_oo_commanded(d) for d in ({}, _OO_MOD, _OO_OFF, {"clamp_planned_levels": True})]
R.check(
    "frequency control on a compressor declared on/off writes nothing and reads as observe; null controls, "
    "undeclared and modulating are written",
    _oo_got == [([45.0], "control"), ([45.0], "control"), ([], "observe"), ([], "observe")], repr(_oo_got),
)
_oo_back = [_oo_cycle(_OO_OFF), _oo_cycle(_OO_MOD), _oo_cycle(_OO_OFF, fault=True)]
R.check(
    "the first cycle on an on/off compressor writes back the frequency an earlier release held; null control, "
    "a modulating one's cycle restores nothing; a latched fault holds it as it holds every write",
    _oo_back[0] == ([45.0], "not_ours") and _oo_back[1][1] is None and _oo_back[2] == ([], None), repr(_oo_back),
)
_oo_modes = [_oo_fc.mode_in_force(cfg, down) for cfg, down in (
    ({}, False), (_OO_CONTROL, False), ({"compressor_freq_sensor": "sensor.hz", **_OO_CONTROL}, False),
    ({**_OO_NUMBER, **_OO_CONTROL}, True), ({**_OO_NUMBER, **_OO_CONTROL}, False),
    ({**_OO_NUMBER, **_OO_CONTROL, **_OO_OFF}, False))]
R.check(
    "the frequency rules answer with a stage and with an empty refusal: nothing to observe, a sensor alone "
    "observes under control, a stood-down controller observes, and an allowed save refuses nothing",
    _oo_modes == ["unconfigured", "unconfigured", "observe", "observe", "control", "observe"]
    and _oo_fc.mode_errors({**_OO_NUMBER, **_OO_CONTROL}, {}) == {} == _oo_fc.modulation_errors(_OO_OFF, _OO_NUMBER),
    repr(_oo_modes),
)

_OO_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=timezone.utc)
_oo_wd = _oo_fc.FrequencyWatchdog(commanded=25.0)
_oo_ahead = [_oo_wd.due(duty, "heat", kw, 9.0, lambda kw: 20.0 * kw, _OO_T0 + timedelta(minutes=m))
             for duty, kw, m in (("heat", 2.0, 60), ("DHW", 1.0, 60), ("heat", 1.5, 60))]
_oo_ahead.append(_oo_wd.due("heat", "DHW", 2.0, 9.0, lambda kw: 20.0 * kw, _OO_T0))
R.check("#5209: a frequency booked ahead of a clock set back is of no known age: the one that stands is held, not it",
        _oo_ahead == [40.0, 25.0, 30.0, 25.0], f"{_oo_ahead}")

R.section("R12-SEAM-modes-F — away recovery buys in the cheap hours before the return (D6-s11-14)")
import asyncio  # noqa: E402
from dataclasses import replace  # noqa: E402
from types import SimpleNamespace as _MfNs  # noqa: E402

import numpy as np  # noqa: E402

from heatpump_optimizer import away as _mf_away  # noqa: E402
from heatpump_optimizer import coordinator as _mf_coord  # noqa: E402
from heatpump_optimizer import optimizer as _mf_opt  # noqa: E402
from heatpump_optimizer import slot_drivers as _mf_sd  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from profiles import solve_inputs as _mf_inputs  # noqa: E402

_MF_DHW = _MfNs(dhw_min_temp=45.0, dhw_idle_min_temp=42.0)

_MF_T0 = datetime(2026, 1, 15, 8, 0, tzinfo=UTC)
_MF_BASE = OptimizationConfig(min_temp=19.0)
_MF_HOUSES = {
    "space only": {"dhw_enabled": False, "mixing_valve_mode": "none"},
    "with hot water": {"dhw_enabled": True, "mixing_valve_mode": "none"},
    "two-zone": {"dhw_enabled": False, "mixing_valve_mode": "none", "two_zone_mode": "on",
                 "upper_floor_area": 80, "lower_floor_area": 80},
    "buffer store": {"dhw_enabled": False, "mixing_valve_mode": "manual", "buffer_tank_volume": 500},
}


def _mf_state(hours, **over):
    return _mf_away.AwayState(**{
        "active": True, "target_temperature": 21.0, "setback_temperature": 16.0, "recovery_active": True,
        "return_time": _MF_T0 + timedelta(hours=hours), "hours_until_return": float(hours), **over})


def _mf_plan(house, bands):
    """The house's parameters and its day's plan: 0 °C out, the first 2 h priced 10x."""
    params = ThermalParameters.from_config({"heat_pump_max_power": 5.0, **house})
    price = np.ones(96)
    price[:8] = 10.0
    start = ThermalState(room_temperature=18.6, slab_temperature=19.6, outdoor_temperature=0.0,
                         upper_floor_temperature=18.6, lower_floor_temperature=18.6, dhw_temperature=50.0)
    return params, _mf_opt.HeatPumpOptimizer(ThermalModel(params), replace(_MF_BASE, **bands)).optimize(
        inputs=_mf_inputs(initial_state=start, prices=price, outdoor_temps=np.zeros(96), start_time=_MF_T0))


def _mf_solve(house, bands):
    """kWh in the first 2 h (priced 10x), and the room at the 14:00 return."""
    params, plan = _mf_plan(house, bands)
    rooms = plan.sensor_trajectory(params.two_zone_enabled)
    return float(np.sum(plan.power_schedule[:8])) * 0.25, float(rooms[24])


_mf_built = {name: ThermalParameters.from_config(house) for name, house in _MF_HOUSES.items()}
R.check(
    "the houses below are the ones they are named for",
    {n: (p.two_zone_enabled, p.dhw_enabled, p.buffer_is_store) for n, p in _mf_built.items()}
    == {"space only": (False, False, False), "with hot water": (False, True, False),
        "two-zone": (True, False, False), "buffer store": (False, False, True)},
    f"{ {n: (p.two_zone_enabled, p.dhw_enabled, p.buffer_is_store) for n, p in _mf_built.items()} }",
)
_mf_bands, _ = _mf_away.solve_bands(_MF_BASE, _MF_DHW, _mf_state(6))
_mf_flat, _ = _mf_away.solve_bands(_MF_BASE, _MF_DHW, _mf_away.AwayState())
_mf_rows = {name: (_mf_solve(house, _mf_bands), _mf_solve(house, _mf_flat)) for name, house in _MF_HOUSES.items()}
R.check(
    "recovery with the return in the plan buys less at the 10x price than one band for the whole plan, "
    "and the room is at the configured floor at the return, on each supported house",
    all(new[0] < 0.6 * old[0] and new[1] >= 19.0 - 0.1 for new, old in _mf_rows.values()),
    f"(kWh at 10x, room at return) per step vs one band: {_mf_rows}",
)
_mf_cfg = replace(_MF_BASE, **_mf_bands)
_mf_at = lambda h: _mf_cfg.in_force_at(_MF_T0 + timedelta(hours=h))  # noqa: E731
R.check(
    "the setback ends one margin before the return, to the instant",
    [(_mf_at(h).get_comfort_temp(12.0), _mf_at(h).get_temp_bounds(12.0)[0]) for h in (0.0, 4.99, 5.0, 6.0)]
    == [(16.0, 16.0), (16.0, 16.0), (21.0, 19.0), (21.0, 19.0)]
    and _mf_cfg.in_force_at(None) is _mf_cfg,
    f"{[(h, _mf_at(h).get_comfort_temp(12.0)) for h in (0.0, 4.99, 5.0, 6.0)]}",
)
_mf_edges = {
    "home": _mf_away.AwayState(),
    "away, no return": _mf_state(6, recovery_active=False, return_time=None, hours_until_return=None, target_temperature=16.0),
    "return past the plan": _mf_state(26, recovery_active=False, target_temperature=16.0),
    "past the plan, recovering": _mf_state(25.5),
    "margin reached": _mf_state(1.0),
    "half an hour to the margin": _mf_state(1.5),
    "return passed": _mf_state(-2),
    "at the plan's end": _mf_state(25.0),
    "in the plan, not recovering": _mf_state(20, recovery_active=False, target_temperature=16.0),
}
_mf_edge_rows = {
    k: ((b := _mf_away.solve_bands(_MF_BASE, _MF_DHW, st))[0]["min_temp"], "away_until" in b[0], b[1]["dhw_min_temp"],
        _mf_away.setback_floor_c(_MF_BASE, st))
    for k, st in _mf_edges.items()
}
R.check(
    "a return the plan cannot see, or that has passed, keeps one band; hot water returns with recovery",
    _mf_edge_rows == {
        "home": (19.0, False, 45.0, None), "away, no return": (16.0, False, 20.0, 16.0),
        "return past the plan": (16.0, False, 20.0, 16.0), "past the plan, recovering": (19.0, False, 45.0, None),
        "margin reached": (19.0, False, 45.0, None), "half an hour to the margin": (19.0, True, 45.0, 16.0), "return passed": (19.0, False, 45.0, None),
        "at the plan's end": (19.0, True, 45.0, 16.0), "in the plan, not recovering": (19.0, True, 20.0, 16.0)},
    f"{_mf_edge_rows}",
)
R.check(
    "null control: at home with nothing widened the solve gets the configured fields and no other",
    _mf_flat == {n: getattr(_MF_BASE, n) for n in ("target_temp", "min_temp", "comfort_temp_day", "comfort_temp_night")},
    f"{_mf_flat}",
)
_mf_wide = replace(_MF_BASE, **_mf_away.solve_bands(_MF_BASE, _MF_DHW, _mf_state(6), (1.5,))[0])
R.check(
    "economy widens both sides of the return",
    [_mf_wide.in_force_at(_MF_T0 + timedelta(hours=h)).get_temp_bounds(12.0)[0] for h in (0, 6)] == [15.0, 17.5],
    f"{_mf_wide.away_band} then {_mf_wide.min_temp}",
)
_mf_rail = [
    _mf_away.delivered_floor_c(_MF_BASE, st, _MF_T0, frozenset(), 0.0, lambda _o: None)
    for st in (_mf_state(6), _mf_state(1.0), _mf_away.AwayState())]
R.check(
    "the rails' floor follows the setback",
    _mf_rail == [16.0, 19.0, 19.0],
    f"rails {_mf_rail}",
)
_mf_why = {}
for _mf_name, _mf_st in (("return in the plan", _mf_state(6)), ("no return", _mf_edges["away, no return"])):
    _, _mf_day = _mf_plan(_MF_HOUSES["space only"], _mf_away.solve_bands(_MF_BASE, _MF_DHW, _mf_st)[0])
    _mf_run = _mf_day.run_why[_mf_sd.SPACE]
    _mf_why[_mf_name] = _mf_sd.why_now_at(_mf_day, _mf_run.steps.start)["channels"][0]["floor"]
R.check(
    "why now names the minimum the plan holds while away: the setback's own with no return, the configured one after it with one",
    _mf_why["no return"]["limit_c"] == 16.0 and _mf_why["return in the plan"]["limit_c"] == 19.0
    and datetime.fromisoformat(_mf_why["return in the plan"]["at"]) > _MF_T0 + timedelta(hours=5),
    f"{_mf_why}",
)
_mf_resolved = [asyncio.run(_mf_away.resolve(
    _mf_away.AwayConfig(away_temperature=15.5, presence_entity="calendar.away"), now=_MF_T0, presence_raw=raw,
    presence_attributes=None, return_raw=None, comfort_temp=21.0,
    estimate_recovery=lambda _t: asyncio.sleep(0, 10.0),
    override_active=raw is None, override_return_time=_MF_T0 + timedelta(hours=6))) for raw in (None, "on")]
R.check(
    "resolve keeps the away target beside the recovery target, switched on or by presence",
    [(st.source, st.recovery_active, st.target_temperature, st.setback_temperature) for st in _mf_resolved]
    == [("service", True, 21.0, 15.5), ("calendar.away", True, 21.0, 15.5)],
    f"{_mf_resolved}",
)

R.section("R12-SEAM-modes-F: what is written and published reads the band in force at its time")
from heatpump_optimizer import pump_arbiter as _mf_arb  # noqa: E402
from heatpump_optimizer.const import CONF_SPACE_SETPOINT_ENTITY  # noqa: E402

_MF_INDOOR = _MfNs(
    config={CONF_SPACE_SETPOINT_ENTITY: "number.room"}, action={},
    hass=FakeHass({"number.room": FakeState("20", attributes={"min": 10, "max": 30, "step": 0.5})}))
_MF_ROWS = {
    "home": _mf_edges["home"], "no return": _mf_edges["away, no return"],
    "past the plan": _mf_edges["return past the plan"],
    **{f"in {h} h": _mf_state(h, recovery_active=h < 10, target_temperature=16.0) for h in (6, 12, 23)},
}


def _mf_plan(house, state):
    """One real solve at a flat price in an 18 C house, and the optimizer that made it."""
    params = ThermalParameters.from_config({"heat_pump_max_power": 5.0, **house})
    opt = _mf_opt.HeatPumpOptimizer(
        ThermalModel(params), replace(_MF_BASE, **_mf_away.solve_bands(_MF_BASE, _MF_DHW, state)[0]))
    start = ThermalState(room_temperature=18.0, slab_temperature=19.0, outdoor_temperature=0.0,
                         upper_floor_temperature=18.0, lower_floor_temperature=18.0, dhw_temperature=50.0)
    return opt, opt.optimize(inputs=_mf_inputs(
        initial_state=start, prices=np.ones(96), outdoor_temps=np.zeros(96), start_time=_MF_T0))


def _mf_floor_gaps(opt, plan, state):
    """Steps whose set-points are not the step's power between ITS floor and max_temp."""
    p, bad = opt.model.params, []
    until = None if opt.config.away_until is None else state.return_time - timedelta(hours=1)
    for i, (when, kw) in enumerate(zip(plan.timestamps, plan.power_schedule)):
        low = 16.0 if state.active and (until is None or when < until) else 19.0
        share = min(1.0, max(0.0, (kw - p.min_electrical_power) / (p.max_electrical_power - p.min_electrical_power)))
        rows = [plan.optimal_setpoints] + ([plan.upper_setpoints, plan.lower_setpoints] if p.two_zone_enabled else [])
        if any(row[i] != round(low + share * (opt.config.max_temp - low), 1) for row in rows):
            bad.append((i, low, kw, [row[i] for row in rows]))
    return bad


_mf_sp = {(house, name): (*_mf_plan(cfg, st), st) for house, cfg in _MF_HOUSES.items() for name, st in _MF_ROWS.items()}
_mf_written = {
    key: (plan.power_schedule[0], _mf_arb._space_target(_MF_INDOOR, plan, _MF_T0, None, boosted=False))
    for key, (_, plan, _st) in _mf_sp.items()}
R.check(
    "an indoor set-point is written at the setback floor while the plan holds heat off, whether or not the "
    "plan reaches the return, on each supported house",
    all(sp == 16.0 for (_, name), (kw, sp) in _mf_written.items() if name != "home" and kw == 0.0)
    and sum(kw == 0.0 for (_, name), (kw, _sp) in _mf_written.items() if name.startswith("in ")) >= 8
    and all(sp >= 19.0 for (_, name), (_kw, sp) in _mf_written.items() if name == "home"),
    f"(kW, written C) now: {_mf_written}",
)
_mf_gaps = {k: g for k, (opt, plan, st) in _mf_sp.items() if (g := _mf_floor_gaps(opt, plan, st))}
R.check(
    "every step's set-point maps its power from the floor in force at that step, before and after the setback ends",
    not _mf_gaps, f"{_mf_gaps}",
)
_mf_o, _mf_p, _ = _mf_sp["space only", "in 12 h"]
_mf_empty = _MfNs(timestamps=[])
_mf_idle = [_mf_o.get_current_action(_mf_empty, _MF_T0 + timedelta(hours=h))["setpoint"] for h in (0, 11, 12)]
_mf_early = _mf_o.get_current_action(_mf_p, _MF_T0 - timedelta(hours=2))
R.check(
    "the idle action holds the target in force: an empty plan's before and after the setback ends, a clock before the plan",
    _mf_idle == [16.0, 21.0, 21.0] and (_mf_early["mode"], _mf_early["setpoint"]) == ("idle", 16.0),
    f"{_mf_idle}, {_mf_early}",
)
_mf_folds = {k: _mf_coord._fold_away(st, _MF_BASE) for k, st in _mf_edges.items()}
_mf_floors = {k: (v.get("min_temperature"), v.get("configured_min_temperature")) for k, v in _mf_folds.items()}
_mf_solved = {k: replace(_MF_BASE, **_mf_away.solve_bands(_MF_BASE, _MF_DHW, st)[0]).in_force_at(_MF_T0).min_temp
              for k, st in _mf_edges.items()}
R.check(
    "the published floor is the one the solve holds now, recovery included, and names the configured one only below it",
    _mf_floors == {k: (None, None) if v == 19.0 else (v, 19.0) for k, v in _mf_solved.items()}
    and _mf_floors["half an hour to the margin"] == (16.0, 19.0) and _mf_floors["margin reached"] == (None, None),
    f"{_mf_floors} against {_mf_solved}",
)

R.section("The writers: an unavailable target, a release read back off, a write that keeps failing (#4400, #4412, #4499)")
# D16-k3-2 (#4400): Home Assistant's entity services skip an unavailable entity
# (``write_record.delivers_to``), so a restore or a release sent while its target reads
# unavailable changes nothing. Neither may count as landed: the key stays armed,
# latched, and the next cycle sends it. A target that is no entity (the ECL110
# MQTT topic) has no state to read and lands on its own answer, as before.
from heatpump_optimizer import heat_curve as _ud_hc  # noqa: E402
from heatpump_optimizer import off_restore as _ud_or  # noqa: E402

_UD_SENT: list = []


async def _ud_send(_hass, entity_id, value):
    _UD_SENT.append((entity_id, value))


_ud_or.register_consumer("t4400_base", lambda _c: _ud_or.Restorer(
    "number.ud_base", _ud_send, baseline_of=lambda h, e: float(h.states.get(e).state)))
_ud_or.register_consumer("t4400_neutral", lambda _c: _ud_or.Restorer("switch.ud_neutral", _ud_send, neutral=1.0))


async def _ud_restore(dropout: bool, keys=("t4400_base", "t4400_neutral")):
    """Arm each key, the targets unavailable for one restore where ``dropout``, then back for a second."""
    _UD_SENT.clear()
    hass = FakeHass({"number.ud_base": FakeState("70"), "switch.ud_neutral": FakeState("on")})
    entry = FakeEntry(entry_id=f"ud_{dropout}_{len(keys)}")
    for key in keys:
        await _ud_or.async_arm(hass, entry, {}, key)
    hass.states.set("number.ud_base", FakeState("unavailable" if dropout else "45"))
    hass.states.set("switch.ud_neutral", FakeState("unavailable" if dropout else "off"))
    first = await _ud_or.async_restore(hass, entry, {}, "mode_off")
    armed_between, sent_between = _ud_or.diagnostics(entry)["armed"], list(_UD_SENT)
    hass.states.set("number.ud_base", FakeState("45"))
    hass.states.set("switch.ud_neutral", FakeState("off"))
    second = await _ud_or.async_restore(hass, entry, {}, "mode_off")
    return first, armed_between, sent_between, second, _ud_or.diagnostics(entry)["armed"], list(_UD_SENT)


_ud_drop = _asyncio.run(_ud_restore(True))
_ud_null = _asyncio.run(_ud_restore(False))
R.check(
    "a restore to an unavailable entity is not landed: both keys stay armed and the next cycle sends "
    "the baseline and the neutral (D16-k3-2); null: available, both land at once",
    _ud_drop[0] == 0 and _ud_drop[1] == ["t4400_base", "t4400_neutral"] and _ud_drop[2] == []
    and _ud_drop[3] == 2 and _ud_drop[4] == [] and sorted(_ud_drop[5]) == [("number.ud_base", 70.0),
                                                                           ("switch.ud_neutral", 1.0)]
    and _ud_null[0] == 2 and _ud_null[1] == [],
    f"dropout={_ud_drop} null={_ud_null}",
)


async def _ud_topic():
    """The ECL110 topic consumer, no entity behind its id: its neutral lands on the publish's answer."""
    hass = FakeHass({})
    entry = FakeEntry(entry_id="ud_topic")
    cfg = {"ecl110_displace_set_topic": "ecl110/displace/set"}
    await _ud_or.async_arm(hass, entry, cfg, _ud_hc.MQTT_CONSUMER)
    landed = await _ud_or.async_restore(hass, entry, cfg, "mode_off")
    return landed, _ud_or.diagnostics(entry)["armed"], [d.get("topic") for _dm, _s, d in hass.services.calls]


_ud_t = _asyncio.run(_ud_topic())
R.check("the ECL110 topic restore, no entity to read, lands on its publish as before",
        _ud_t == (1, [], ["ecl110/displace/set"]), str(_ud_t))


async def _ud_release(state: str):
    """The hot-water set-point's hold, given back to a target reading ``state``; the step's write alike."""
    coord = _PaCoord(_PA_TUYA)
    inp, now = coord.arbiter_inputs(), _PA_T0
    await _ca_pa._write(coord, inp, "dhw_setpoint", 48.0, now)
    coord.hass.states.set("number.dhw_set", FakeState(state, attributes={"min": 40, "max": 63}))
    released = await _ud_or.async_restore(coord.hass, coord.entry, coord._config, "mode_off")
    stepped = await _ca_pa._write(coord, inp, "dhw_setpoint", 52.0, now)
    return released, stepped


_ud_rel = {s: _asyncio.run(_ud_release(s)) for s in ("unavailable", "48")}
R.check(
    "a set-point whose entity is unavailable stays owed when given back; the step's own write to it is skipped as "
    "before (True); null: available, it lands",
    _ud_rel["unavailable"] == (0, True) and _ud_rel["48"] == (1, True), str(_ud_rel),
)

# D16-k3-5 (#4412): a disinfection switch release whose turn_off read back off
# updates _readings and removes the switch from owned immediately, so a second
# release before observe() sends no duplicate turn_off.
import logging as _da_logging  # noqa: E402
from datetime import datetime as _da_dt, timedelta as _da_td  # noqa: E402
from heatpump_optimizer import disinfection as _da_dis  # noqa: E402
from heatpump_optimizer.const import DHW_DISINFECTION_LOST_MINUTES as _DA_LOST_M  # noqa: E402


def _da_log_capture(fn):
    """Run ``fn``; return (result, [(levelno, text), ...]) for heatpump_optimizer."""
    recs = []

    class _Cap(_da_logging.Handler):
        def emit(self, record):
            recs.append((record.levelno, record.getMessage()))

    log = _da_logging.getLogger("heatpump_optimizer")
    cap, prev = _Cap(_da_logging.INFO), log.level
    log.addHandler(cap)
    log.setLevel(_da_logging.INFO)
    try:
        out = fn()
    finally:
        log.removeHandler(cap)
        log.setLevel(prev)
    return out, recs


class _DaFakeSvc:
    def __init__(self, state="off"):
        self.state, self.calls, self.fail, self.stick = state, [], None, False

    def read_state(self, _entity_id):
        return self.state

    async def __call__(self, domain, service, data=None, **_kw):
        self.calls.append((domain, service, data.get("entity_id")))
        if self.fail is not None:
            raise self.fail
        if not self.stick:
            self.state = "on" if service == "turn_on" else "off"


_da_t0 = _da_dt(2026, 12, 1, 12, 0, tzinfo=UTC)
_da_svc = _DaFakeSvc("off")
_da_sw = _da_dis.DisinfectionSwitch(
    {"dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control"},
    _da_svc, _da_svc.read_state,
)
_asyncio.run(_da_sw.turn_on(dhw_blocked=False))
_da_sw._readings["switch.dis"] = (True, None)
_asyncio.run(_da_sw.release(_da_t0))
_da_owned_after = list(_da_sw.owned)
_da_readings_after = _da_sw._readings.get("switch.dis")
_asyncio.run(_da_sw.release(_da_t0 + _da_td(minutes=1)))
_da_offs = [c for c in _da_svc.calls if c[1] == "turn_off"]
_da_null_svc = _DaFakeSvc("off")
_da_null_sw = _da_dis.DisinfectionSwitch(
    {"dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control"},
    _da_null_svc, _da_null_svc.read_state,
)
_asyncio.run(_da_null_sw.release(_da_t0))
R.check(
    "disinfection release reading back off updates _readings and drops owned immediately (no double turn_off); "
    "null: unowned switch sends 0 writes (#4412)",
    len(_da_offs) == 1 and _da_owned_after == [] and _da_readings_after == (False, None)
    and _da_null_svc.calls == [],
    f"offs={_da_offs} owned={_da_owned_after} readings={_da_readings_after} null={_da_null_svc.calls}",
)


# D1-k3-5 (#4499): actuator write errors log once per transition via log_held
# and clear on success (plus dr-4 ERROR severity and dr-5 lost drop clear).
async def _lf_mode_seq():
    hass = FakeHass({"select.hp_mode": FakeState("DHW", attributes={"options": ["DHW", "Heating"]})})
    real, state = hass.services.async_call, {"fail": True}

    async def call(domain, service, data=None, **kw):
        if state["fail"]:
            raise RuntimeError("mode timeout")
        return await real(domain, service, data, **kw)

    hass.services.async_call = call
    for _ in range(6):
        await _ca_pm.write_mode(hass, "select.hp_mode", "heat")
    state["fail"] = False
    ok = await _ca_pm.write_mode(hass, "select.hp_mode", "heat")
    state["fail"] = True
    await _ca_pm.write_mode(hass, "select.hp_mode", "heat")
    return ok


_, _lf_mode_recs = _da_log_capture(lambda: _asyncio.run(_lf_mode_seq()))
_lf_mode_warns = [t for lvl, t in _lf_mode_recs if lvl >= _da_logging.WARNING and "Writing" in t]
_, _lf_mode_null = _da_log_capture(lambda: _asyncio.run(_ca_pm.write_mode(
    FakeHass({"select.hp_mode": FakeState("DHW", attributes={"options": ["DHW", "Heating"]})}),
    "select.hp_mode", "heat",
)))
R.check(
    "pump_mode.write_mode logs once across 6 failures, clears on success, and warns again on recurrence; "
    "null: accepting write logs 0 (#4499)",
    len(_lf_mode_warns) == 2 and not [t for lvl, t in _lf_mode_null if lvl >= _da_logging.WARNING],
    f"warns={_lf_mode_warns} null={_lf_mode_null}",
)


async def _lf_supply_seq():
    hass = FakeHass({"switch.hp": FakeState("on")})
    entry = FakeEntry(entry_id="lf_supply")
    real, state = hass.services.async_call, {"fail": True}

    async def call(domain, service, data=None, **kw):
        if state["fail"]:
            raise RuntimeError("supply down")
        return await real(domain, service, data, **kw)

    hass.services.async_call = call
    for _ in range(6):
        await _ca_pa.switch_supply(hass, entry, {}, "switch.hp", True, "step")
    state["fail"] = False
    await _ca_pa.switch_supply(hass, entry, {}, "switch.hp", True, "step")
    state["fail"] = True
    await _ca_pa.switch_supply(hass, entry, {}, "switch.hp", True, "step")


_, _lf_sup_recs = _da_log_capture(lambda: _asyncio.run(_lf_supply_seq()))
_lf_sup_errs = [t for lvl, t in _lf_sup_recs if lvl == _da_logging.ERROR and "toggling heat pump switch" in t]
_, _lf_sup_null = _da_log_capture(lambda: _asyncio.run(
    _ca_pa.switch_supply(FakeHass({"switch.hp": FakeState("on")}), FakeEntry(entry_id="lf_sup_ok"),
                         {}, "switch.hp", True, "step")
))
R.check(
    "pump_arbiter.switch_supply logs ERROR once across 6 failures, clears on success, re-logs on recurrence (dr-4); "
    "null: accepting write logs 0 (#4499)",
    len(_lf_sup_errs) == 2 and not [t for lvl, t in _lf_sup_null if lvl >= _da_logging.WARNING],
    f"errs={_lf_sup_errs} recs={_lf_sup_recs} null={_lf_sup_null}",
)


async def _lf_write_seq():
    coord = _PaCoord(_PA_TUYA)
    coord.hass.states.set("number.dhw_set", FakeState("50", attributes={"min": 40, "max": 63}))
    real, state = coord.hass.services.async_call, {"fail": True}

    async def call(domain, service, data=None, **kw):
        if state["fail"]:
            raise RuntimeError("dhw refused")
        return await real(domain, service, data, **kw)

    coord.hass.services.async_call = call
    inp = coord.arbiter_inputs()
    for _ in range(6):
        await _ca_pa._write(coord, inp, "dhw_setpoint", 48.0, _PA_T0)
    state["fail"] = False
    await _ca_pa._write(coord, inp, "dhw_setpoint", 48.0, _PA_T0)
    state["fail"] = True
    await _ca_pa._write(coord, inp, "dhw_setpoint", 49.0, _PA_T0)


_, _lf_wr_recs = _da_log_capture(lambda: _asyncio.run(_lf_write_seq()))
_lf_wr_warns = [t for lvl, t in _lf_wr_recs if lvl >= _da_logging.WARNING and "Pump duty: writing" in t]
R.check(
    "pump_arbiter._write logs once across 6 failures, clears on success, re-warns on recurrence (#4499)",
    len(_lf_wr_warns) == 2,
    f"warns={_lf_wr_warns}",
)


async def _lf_mqtt_seq():
    hass = FakeHass({})
    real, state = hass.services.async_call, {"fail": True}

    async def call(domain, service, data=None, **kw):
        if state["fail"]:
            raise RuntimeError("broker down")
        return await real(domain, service, data, **kw)

    hass.services.async_call = call
    for _ in range(6):
        await _ud_hc.publish_ecl110_topics(hass, "ecl/set", "ecl/cmd", 0, False, 1, {})
    state["fail"] = False
    await _ud_hc.publish_ecl110_topics(hass, "ecl/set", "ecl/cmd", 0, False, 1, {})
    state["fail"] = True
    await _ud_hc.publish_ecl110_topics(hass, "ecl/set", "ecl/cmd", 0, False, 1, {})


_, _lf_mq_recs = _da_log_capture(lambda: _asyncio.run(_lf_mqtt_seq()))
_lf_mq_errs = [t for lvl, t in _lf_mq_recs if lvl == _da_logging.ERROR and "ECL110" in t]
_, _lf_mq_null = _da_log_capture(lambda: _asyncio.run(
    _ud_hc.publish_ecl110_topics(FakeHass({}), "ecl/set", "ecl/cmd", 0, False, 1, {})
))
R.check(
    "heat_curve.publish_ecl110_topics logs ERROR once per topic across 6 failures, clears on success, re-logs "
    "on recurrence; null: accepting publish logs 0 (#4499)",
    len(_lf_mq_errs) == 4 and not [t for lvl, t in _lf_mq_null if lvl >= _da_logging.WARNING],
    f"errs={_lf_mq_errs} null={_lf_mq_null}",
)


async def _lf_dis_seq():
    svc = _DaFakeSvc("off")
    sw = _da_dis.DisinfectionSwitch(
        {"dhw_disinfection_switch_entity": "switch.dl", "dhw_disinfection_mode": "control"},
        svc, svc.read_state,
    )
    svc.fail = RuntimeError("switch offline")
    for _ in range(6):
        await sw._write("switch.dl", "turn_on")
    svc.fail, svc.stick = None, True
    for _ in range(6):
        await sw._write("switch.dl", "turn_on")
    svc.stick = False
    await sw._write("switch.dl", "turn_on")
    svc.fail = RuntimeError("switch offline")
    await sw._write("switch.dl", "turn_off")
    # dr-5: moving owned switch to lost clears its latch so a returning switch warns again.
    sw.owned = ["switch.dl"]
    sw._readings["switch.dl"] = (None, "missing_entity")
    await sw.release(_da_t0)
    await sw.release(_da_t0 + _da_td(minutes=_DA_LOST_M))
    lost_ok = sw.lost == ["switch.dl"]
    svc.state = "on"
    await sw._write("switch.dl", "turn_off")
    return lost_ok


_lf_dis_lost, _lf_dis_recs = _da_log_capture(lambda: _asyncio.run(_lf_dis_seq()))
_lf_dis_warns = [t for lvl, t in _lf_dis_recs if lvl >= _da_logging.WARNING and ("Could not" in t or "did not read back" in t)]
R.check(
    "DisinfectionSwitch._write logs once per transition (raise -> read-back -> success -> raise -> lost -> raise, dr-5) "
    "(#4499)",
    _lf_dis_lost and len(_lf_dis_warns) == 4,
    f"lost={_lf_dis_lost} warns={_lf_dis_warns}",
)

R.section("R12-SEAM-actuation-release: displace hand-back, step-tail retry, unconfigured displace (#4399, #4409, #4589)")
import asyncio as _rb_asyncio  # noqa: E402
from harness import FakeEntry as _rb_entry, FakeHass as _rb_hass  # noqa: E402
from heatpump_optimizer import boost as boost_mod, pump_arbiter as _rb_pa, sensor as _sa_sensor  # noqa: E402
from heatpump_optimizer.const import CONF_ECL110_DISPLACE_SET_TOPIC as _rb_set_key  # noqa: E402
from plants import _rb_coord  # noqa: E402
from heatpump_optimizer.freq_control import FREQ_MIN_SAMPLES as _r4409_samples  # noqa: E402

# D16-k1-3 / D16-k3-4 (#4399): both heat-curve consumers hand back on stale plans.
from heatpump_optimizer import climate as _hc_climate  # noqa: E402
from heatpump_optimizer import heat_curve as _hc_mod  # noqa: E402
from heatpump_optimizer import off_restore as _hc_or  # noqa: E402


async def _r4399_run(stale: bool):
    ent = "number.hc4399"
    hass = _rb_hass({ent: FakeState("0", unit="K", attributes={"step": 0.5, "min": -20.0, "max": 20.0})})
    entry = _rb_entry(data={"tibber_token": "x", "weather_entity": "weather.home",
                            "heat_curve_displace_entity": ent, _rb_set_key: "ecl110/4399/set"},
                      entry_id=f"r4399_{stale}")
    c = Coord(hass, entry)
    await c.async_publish_ecl110_command(2.0, True)
    hass.services.calls.clear()
    await _hc_or.async_cycle(hass, entry, c.effective_config, False, stale)
    return (
        [d["value"] for _dom, s, d in hass.services.calls if s == "set_value"],
        [d["payload"] for dom, s, d in hass.services.calls if (dom, s) == ("mqtt", "publish")],
    )


_r4399_stale = _rb_asyncio.run(_r4399_run(True))
_r4399_fresh = _rb_asyncio.run(_r4399_run(False))
R.check(
    "stale plan hands back both heat-curve entity and MQTT topic to 0; null: fresh plan writes nothing (#4399)",
    _hc_mod.CONSUMER in _hc_or._FACTORIES and _hc_mod.MQTT_CONSUMER in _hc_or._FACTORIES
    and _r4399_stale == ([0.0], ["0"]) and _r4399_fresh == ([], []),
    f"stale={_r4399_stale} fresh={_r4399_fresh} set={sorted(_hc_or._FACTORIES)}",
)


# D6-s6-02 (#4399): the stored kind goes back to the baseline it captured, not to 0.
async def _r4399_stored(stale: bool):
    ent = "number.hc4399_stored"
    attrs = {"step": 0.5, "min": 5.0, "max": 35.0}
    hass = _rb_hass({ent: FakeState("20.0", unit="°C", attributes=attrs)})
    entry = _rb_entry(data={"tibber_token": "x", "weather_entity": "weather.home",
                            "heat_curve_displace_entity": ent, "heat_curve_target_kind": "persistent"},
                      entry_id=f"r4399_stored_{stale}")
    c = Coord(hass, entry)
    await c.async_publish_ecl110_command(3.0, True)
    hass.states.set(ent, FakeState("23.0", unit="°C", attributes=attrs))
    await _hc_or.async_cycle(hass, entry, c.effective_config, False, stale)
    return [float(d["value"]) for _dom, s, d in hass.services.calls if s == "set_value"]


_r4399_kept = {stale: _rb_asyncio.run(_r4399_stored(stale)) for stale in (True, False)}
R.check(
    "a stored heat-curve entity displaced from 20 to 23 is written back to 20 on a stale plan; null: a fresh "
    "plan leaves it at 23 (#4399, D6-s6-02)",
    _r4399_kept == {True: [23.0, 20.0], False: [23.0]},
    f"{_r4399_kept!r}",
)


# D16-k2-5 / D16-k2-6 (#4409, plus #4499 dr-4 freq ERROR latch): step-tail retries
# failed frequency and valve writes without leaving step_pending stuck on healthy steps.
import logging as _r4409_log  # noqa: E402


async def _r4409_freq():
    c = _rb_coord({"number.freq": FakeState("45", attributes={"min": 20.0, "max": 120.0})},
                  compressor_freq_entity="number.freq", freq_control_mode="control")
    c._measured_power = 2.0
    c._current_action = {"power": 1.5, "dhw_power": 0.5}
    for _ in range(_r4409_samples + 1):
        learners_of(c).freq_map.observe(45.0, 2.0, 20.0, 120.0)
    c._freq_last_write = None
    boost_mod.adopt_plan(c, {"power": 1.5, "dhw_power": 0.5})
    real, state = c.hass.services.async_call, {"fail": True}
    recs = []

    class _Cap(_r4409_log.Handler):
        def emit(self, record):
            recs.append((record.levelno, record.getMessage()))

    log = _r4409_log.getLogger("heatpump_optimizer")
    cap, prev = _Cap(_r4409_log.INFO), log.level
    log.addHandler(cap)
    log.setLevel(_r4409_log.INFO)
    try:
        async def call(domain, service, data=None, **kw):
            if state["fail"] and service == "set_value":
                raise RuntimeError("freq offline")
            return await real(domain, service, data, **kw)

        c.hass.services.async_call = call
        r_fail = [await c._command_frequency() for _ in range(6)]
        await c._actuate_plan()
        pend_fail = _rb_pa.state_for(c).step_pending
        state["fail"] = False
        pend_ok = await c._async_step_tail()
        state["fail"] = True
        c._freq_last_write = None
        c._freq_watchdog.commanded = None
        r_again = await c._command_frequency()
    finally:
        log.removeHandler(cap)
        log.setLevel(prev)
    errs = [t for lvl, t in recs if lvl == _r4409_log.ERROR and "compressor frequency" in t]
    return r_fail, pend_fail, pend_ok, r_again, len(errs)


_r4409_f = _rb_asyncio.run(_r4409_freq())
R.check(
    "_command_frequency raise returns True, _actuate_plan keeps step_pending=True until landed, "
    "and ERROR logs once per episode (#4409, #4499 dr-4)",
    _r4409_f[0] == [True] * 6 and _r4409_f[1] is True and _r4409_f[2] is False
    and _r4409_f[3] is True and _r4409_f[4] == 2,
    repr(_r4409_f),
)


async def _r4409_valve():
    c = _rb_coord(
        {"number.v": FakeState("22", unit="°C", attributes={"min": 15.0, "max": 35.0})},
        mixing_valve_mode="smart_write", mixing_valve_write_entity="number.v", mixing_valve_target=24.0,
    )
    c._current_action = {"mode": "heat", "valve_target": 24.0}
    real, state = c.hass.services.async_call, {"fail": True}

    async def call(domain, service, data=None, **kw):
        if state["fail"] and service == "set_value":
            raise RuntimeError("valve offline")
        return await real(domain, service, data, **kw)

    c.hass.services.async_call = call
    fail_tail = await c._async_step_tail()
    state["fail"] = False
    ok_tail = await c._async_step_tail()
    return fail_tail, ok_tail


_r4409_v = _rb_asyncio.run(_r4409_valve())
R.check(
    "_command_valve_target failure sets step_tail pending=True; null: healthy write returns False (#4409)",
    _r4409_v == (True, False),
    repr(_r4409_v),
)


async def _r4409_unavailable(start):
    """(step_pending, valve writes) after a cycle's actuation, then after each of two tails with the valve back."""
    c = _rb_coord(
        {"number.v": FakeState(start, unit="°C", attributes={"min": 15.0, "max": 35.0})},
        mixing_valve_mode="smart_write", mixing_valve_write_entity="number.v", mixing_valve_target=24.0,
    )
    held = _rb_pa.state_for(c)
    held.step_pending = True
    boost_mod.adopt_plan(c, {"mode": "heat", "valve_target": 24.0})
    out = []
    for run in (c._actuate_plan, lambda: held.run_tail(c._async_step_tail), lambda: held.run_tail(c._async_step_tail)):
        await run()
        out.append((held.step_pending, sum(s == "set_value" for _, s, _d in c.hass.services.calls)))
        c.hass.states.set("number.v", FakeState("22", unit="°C", attributes={"min": 15.0, "max": 35.0}))
    return out


_r4409_u = {start: _rb_asyncio.run(_r4409_unavailable(start)) for start in ("unavailable", "22")}
R.check(
    "a cycle that meets an unavailable valve books no write and owes it (D16-s2-02): step_pending is the tail's own answer, and the next tail "
    "sends the target once; null: an available valve is written by the cycle and not again (class P11, #3800)",
    _r4409_u == {"unavailable": [(True, 0), (False, 1), (False, 1)], "22": [(False, 1), (False, 1), (False, 1)]},
    f"{_r4409_u!r}",
)


async def _r4409_gate(**extra):
    """(answer, valve writes) of one ``_command_valve_target`` on a valve that takes writes."""
    c = _rb_coord(
        {"number.v": FakeState("22", unit="°C", attributes={"min": 15.0, "max": 35.0})},
        **{"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.v",
           "mixing_valve_target": 24.0, **extra},
    )
    c._current_action = {"mode": "heat", "valve_target": 24.0}
    find = c.hass.states.get

    def get(entity_id):
        return find(entity_id.lower())  # Home Assistant's own first step, which refuses a missing id

    c.hass.states.get = get
    answer = await c._command_valve_target()
    return answer, sum(s == "set_value" for _, s, _d in c.hass.services.calls)


_r4409_gates = {name: _rb_asyncio.run(_r4409_gate(**extra)) for name, extra in {
    "written by hand": {"mixing_valve_mode": "manual"},
    "one zone, flow target": {"mixing_valve_write_target_kind": "flow"},
    "no entity": {"mixing_valve_write_entity": None},
    "smart_write": {},
}.items()}
R.check(
    "a valve outside smart_write, a flow target in a one-zone home, or no valve entity, is neither written nor owed a retry; "
    "null control: the same valve in smart_write is written once (#4409)",
    _r4409_gates == {"written by hand": (False, 0), "one zone, flow target": (False, 0),
                     "no entity": (False, 0), "smart_write": (False, 1)},
    f"{_r4409_gates!r}",
)


# D12-k2-2 / D12-k3-3 (#4589): unconfigured or state-topic-only installs publish
# no displace, keep ecl110_* attribute keys as None, and gate ECL110DisplaceSensor.
async def _r4589_check(**extra):
    c = Coord(
        _rb_hass({}), _rb_entry(data={"tibber_token": "x", "weather_entity": "weather.home", **extra},
                                entry_id=f"r4589_{'_'.join(sorted(extra)) or 'min'}")
    )
    c._current_action = {"mode": "heat", "displace_value": 2.0, "heat_pump_on": True}
    c._optimization_result = None
    c.data = c._build_data_dict()
    pub = await _hc_mod.publish(c.hass, c.entry, c.effective_config, 2, {"command": {"displace": 2}})
    armed = _hc_or.diagnostics(c.entry)["armed"]
    clim = _hc_climate.HeatPumpOptimizerClimate(c, c.entry)
    act = _sa_sensor.HeatPumpActionSensor(c, c.entry)
    disp = _sa_sensor.ECL110DisplaceSensor(c, c.entry)
    eff = _sa_sensor.ECL110EffectiveDisplaceSensor(c, c.entry)
    return (
        pub, armed,
        clim.extra_state_attributes["ecl110_displace"],
        clim.extra_state_attributes["ecl110_effective_displace"],
        act.extra_state_attributes["ecl110_displace"],
        disp.available, eff.available,
        "ecl110_displace" in clim.extra_state_attributes,
        "ecl110_effective_displace" in clim.extra_state_attributes,
        "ecl110_displace" in act.extra_state_attributes,
    )


_r4589_min = _rb_asyncio.run(_r4589_check())
_r4589_state_only = _rb_asyncio.run(_r4589_check(ecl110_state_topic="ecl/state"))
_r4589_cfg = _rb_asyncio.run(_r4589_check(**{_rb_set_key: "ecl/set"}))
_r4589_off_cfg = _rb_coord(heat_curve_displace_entity="number.hc").effective_config
_r4589_off_ent = _rb_asyncio.run(_hc_mod.publish(
    _rb_hass({}), _rb_entry(entry_id="r4589_off"), _r4589_off_cfg, 0, {}, mode_off=True,
))
R.check(
    "unconfigured and state-topic-only installs send and owe nothing from publish, keep the commanded displace None, and "
    "keep ECL110DisplaceSensor unavailable; the read-back shows on both its entities; null: configured returns values (#4589, #5129)",
    _r4589_min == (False, [], None, None, None, False, False, True, True, True)
    and _r4589_state_only == (False, [], None, 0.0, None, False, True, True, True, True)
    and bool(_r4589_cfg[0]) and _r4589_cfg[2] == 2.0 and _r4589_cfg[4] == 2.0 and _r4589_cfg[5] is True
    and _r4589_off_ent == 0,
    f"min={_r4589_min} st={_r4589_state_only} cfg={_r4589_cfg} off_ent={_r4589_off_ent}",
)

# Also verify _update_current_state skips update_ecl110_displace_state when not commanded (#4589).
async def _r4589_update_guard(**extra):
    c = Coord(
        _rb_hass({"sensor.in": FakeState("21"), "sensor.out": FakeState("5")}),
        _rb_entry(data={"tibber_token": "x", "weather_entity": "weather.home",
                        "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out", **extra},
                  entry_id=f"r4589u_{'_'.join(sorted(extra)) or 'none'}"),
    )
    c._current_action = {"mode": "heat", "displace_value": 3.0}
    await c._update_current_state()
    return c._ctx._current_state.ecl110_displace_command


_r4589_ug_off = _rb_asyncio.run(_r4589_update_guard(ecl110_state_topic="ecl/state"))
_r4589_ug_on = _rb_asyncio.run(_r4589_update_guard(**{_rb_set_key: "ecl/set"}))
R.check(
    "_update_current_state skips update_ecl110_displace_state on state-topic-only; null: configured updates (#4589)",
    _r4589_ug_off == 0.0 and _r4589_ug_on == 3.0,
    f"off={_r4589_ug_off} on={_r4589_ug_on}",
)

R.section("R12-SEAM-actuation-step: each step's writes belong to that step")
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from plants import _r11ar_cycle, _r11ar_plan, _R11AR_T0, _R11AR_TUYA  # noqa: E402

_pa = _ca_pa
_AS_MODBUS = ["Off", "Cool + DHW", "Heat + DHW"]


def _as(coro_fn, *args, **kw):
    """The run's answer, or its exception: a check on a missing symbol fails by name, not by crash."""
    try:
        return _asyncio.run(coro_fn(*args, **kw))
    except Exception as err:  # noqa: BLE001
        return err
    finally:
        _ca_dt.freeze(None)


async def _as_pass(select, options, duty="-", dis="off", blocks=(), **config):
    """One cycle of the round-11 arbiter plant on an all-``duty`` plan. The switch has been on three minutes, so a
    minimum run holds it. The tank reads 40 with a 5 K start hysteresis, its set-point a partial step's gate (30)."""
    hass = _r11ar_hass()
    for ent, st in {"select.pump_mode": FakeState(select, attributes={"options": list(options)}),
                    "number.dhw_set": FakeState("30", attributes={"min": 10, "max": 63, "step": 1}),
                    "number.water_set": FakeState("20", attributes={"min": 5, "max": 63, "step": 1}),
                    "switch.hp": FakeState("on", last_updated=_R11AR_T0 - timedelta(minutes=3)),
                    "switch.dis": FakeState(dis)}.items():
        hass.states.set(ent, st)
    entry = FakeEntry(data={**_r11ar_config(), **config}, entry_id=f"as_{next(_R11AR_IDS)}")
    c = _r11ar_coord(hass, entry)
    c._mode, c._optimization_result = _PA_AUTO, _r11ar_plan(duty * 8)
    c._legionella.disinfect.memo = dis == "on"  # the hold the integration's own switch-on records
    c._current_state.dhw_temperature, c._current_state.dhw_start_hysteresis_k = 40.0, 5.0
    for channel in blocks:
        _ca_boost.held_for(c).set(channel, True, _R11AR_T0, block=True)
    await _r11ar_cycle(c, 1)
    _r11ar_settle(hass)
    return (hass.states.get("select.pump_mode").state, float(hass.states.get("number.dhw_set").state),
            float(hass.states.get("number.water_set").state))


_as_idle = {
    "modbus": _as(_as_pass, "Heat + DHW", _AS_MODBUS),
    "tuya heating": _as(_as_pass, "Heating", _R11AR_TUYA),
    "unrecognised mode": _as(_as_pass, "Mystery", ["Mystery"]),
    "no power switch": _as(_as_pass, "Heat + DHW", _AS_MODBUS, heat_pump_switch_entity=""),
    "disinfection hold": _as(_as_pass, "Heat + DHW", _AS_MODBUS, dis="on"),
}
_as_tank = {k: v[1] if isinstance(v, tuple) else v for k, v in _as_idle.items()}
R.check(
    "D16-k2-11: an idle step on a running pump whose select reads Heat + DHW writes the tank gate (30, below "
    "tank 40 + hysteresis 5), not the configured 50; null: a select reading Heating keeps 50",
    _as_tank["modbus"] == _ca_pa.DHW_GATE_C and _as_tank["tuya heating"] == 50.0,
    f"{_as_idle!r}",
)
R.check(
    "D16-k2-11 domain: an unrecognised mode or no power switch keeps the configured 50, and a disinfection "
    "hold keeps its cycle target through the idle step",
    _as_tank["unrecognised mode"] == 50.0 and _as_tank["no power switch"] == 50.0
    and isinstance(_as_tank["disinfection hold"], float) and _as_tank["disinfection hold"] > 50.0,
    f"{_as_idle!r}",
)

# D17-k3-8 (#4458). An indoor space set-point, so the gate it is left at (5) is legible.
_as_blk = {
    name: _as(_as_pass, *args, space_setpoint_unit="indoor", **kw)
    for name, args, kw in (
        ("tuya", ("Heating", _R11AR_TUYA, "s", "off", ("space",)), {}),
        ("modbus", ("Heat + DHW", _AS_MODBUS, "s", "off", ("space",)), {}),
        ("no tank", ("Heating", _R11AR_TUYA, "s", "off", ("space",)), {"dhw_enabled": False}),
        ("both blocked", ("Heating", _R11AR_TUYA, "b", "off", ("space", "dhw")), {}),
        ("hot water blocked", ("DHW (Hot Water)", _R11AR_TUYA, "d", "off", ("dhw",)), {}),
        ("null", ("Heating", _R11AR_TUYA, "s"), {}),
    )
}
R.check(
    "D17-k3-8: Block Space Heating on a space step leaves no pump in Heating: a hot-water mode with the tank and "
    "the room gated (Tuya), both set-points gated where no single duty is offered (Modbus)",
    _as_blk["tuya"] == ("DHW (Hot Water)", 30.0, 5.0) and _as_blk["modbus"] == ("Heat + DHW", 30.0, 5.0),
    f"{_as_blk!r}",
)
R.check(
    "D17-k3-8 matrix: with no tank, or both duties blocked, no mode is written and the room set-point is gated; a "
    "blocked hot-water step gates the tank in the hot-water mode it leaves; null: unblocked, Heating at the plan's 21",
    isinstance(_as_blk["no tank"], tuple) and (_as_blk["no tank"][0], _as_blk["no tank"][2]) == ("Heating", 5.0)
    and _as_blk["both blocked"] == ("Heating", 30.0, 5.0)
    and _as_blk["hot water blocked"][:2] == ("DHW (Hot Water)", 30.0)
    and _as_blk["null"] == ("Heating", 50.0, 21.0),
    f"{_as_blk!r}",
)

# The lease counts the duty a pass serves (#4436). A both step whose hot-water
# share takes the whole step is served as hot water only (a heating remainder
# under 5 minutes goes to hot water). It runs on the same lease as a "d" step:
# Heating + DHW at minute 91 (31 below the cold rail) with the room under
# the plan, nothing with it at the plan.
def _pa_both_dhw(room, outdoor=2.0, until=91, off=(), space_kw=0.5, duty="control", ledger=None, optimizer_off=(), frost=()):
    coord = _PaCoord(_PA_TUYA, duties="b" * 16, duty=duty)
    coord._optimization_result.power_schedule = [space_kw] * 16  # 3.0 / 3.5 of 15 min: 2.1 min of heating
    coord._optimization_result.dhw_power_schedule = [3.0] * 16
    coord._current_state.room_temperature = room
    coord._current_state.outdoor_temperature = outdoor
    if off:
        coord._config = EntryConfig.from_mapping({**coord._config, "heat_pump_switch_entity": "switch.hp"})
    modes = []
    for m in range(until + 1):
        coord.hass.states.set("switch.hp", FakeState("off" if m in off else "on"))
        coord._mode = _PA_OFF if m in optimizer_off else _PA_AUTO
        _pa.state_for(coord).frost_holding = m in frost
        _pa_run(coord, m)
        if ledger is not None:
            ledger.append(_pa.state_for(coord).last_duty)
        for _d, _sv, data in coord.hass.services.calls:
            coord.device(data["entity_id"], str(data.get("option", data.get("value"))))
            if "option" in data:
                modes.append((m, data["option"]))
        coord.hass.services.calls.clear()
    return modes


_pa_both_mild, _pa_both_cold = _pa_both_dhw(20.0), _pa_both_dhw(20.0, outdoor=-15.0, until=31)
_pa_both_warm = _pa_both_dhw(21.0)
R.check(
    "a both step served as hot water only runs on the hot-water lease: Heating + DHW past 90 minutes, "
    "past 30 below the cold rail, none with the room at the plan",
    _pa_both_mild == [(0, "DHW (Hot Water)"), (91, "Heating + DHW")]
    and _pa_both_cold == [(0, "DHW (Hot Water)"), (31, "Heating + DHW")]
    and _pa_both_warm == [(0, "DHW (Hot Water)")],
    f"{_pa_both_mild} / {_pa_both_cold} / {_pa_both_warm}",
)
# A pump switched off serves no hot water, so the stretch after it gets its own
# lease. Hot-water-only steps, off from minute 30 to 99 with the select still
# reading hot water: the lease ends at 191, not at the first pass on.
_pa_both_off = _pa_both_dhw(20.0, until=191, off=range(30, 100), space_kw=0.0)
R.check(
    "a switched-off pump ends the hot-water-only stretch: the next one gets its own 90 minutes",
    _pa_both_off == [(0, "DHW (Hot Water)"), (191, "Heating + DHW")],
    f"{_pa_both_off}",
)
# The ledger plans a hot-water-only step past its lease as the baseline (None)
# the pass writes, hot water before it; under Observe no pass serves, so no
# lease runs and the step stays hot water. Letting go of the pump (the
# optimizer off at minute 30) drops the lease with the records: minute 31
# writes hot water again and its lease ends at 122, not at 91.
_pa_both_ledger, _pa_obs_ledger = [], []
_pa_dhw_mild = _pa_both_dhw(20.0, space_kw=0.0, ledger=_pa_both_ledger)
_pa_dhw_obs = _pa_both_dhw(20.0, space_kw=0.0, duty="observe", ledger=_pa_obs_ledger)
_pa_dhw_let_go = _pa_both_dhw(20.0, until=122, space_kw=0.0, optimizer_off=(30,))
R.check(
    "the ledger plans a lapsed hot-water step as the baseline; under Observe no lease runs; "
    "letting go of the pump ends the hot-water-only stretch",
    _pa_dhw_mild == [(0, "DHW (Hot Water)"), (91, "Heating + DHW")]
    and _pa_both_ledger[89] == "dhw" and _pa_both_ledger[91] is None
    and _pa_dhw_obs == [] and _pa_obs_ledger[91] == "dhw"
    and _pa_dhw_let_go == [(0, "DHW (Hot Water)"), (31, "DHW (Hot Water)"), (122, "Heating + DHW")],
    f"{_pa_dhw_mild} / {_pa_both_ledger[89:]} / {_pa_dhw_obs} / {_pa_obs_ledger[89:]} / {_pa_dhw_let_go}",
)
# One lease on the duty served, whatever path served it (R12-SIMPLIFY-P04): a frost hold serves heating.
_pa_led_both, _pa_led_warm = [], []
_pa_both_dhw(20.0, ledger=_pa_led_both), _pa_both_dhw(21.0, ledger=_pa_led_warm)
_pa_frosts = [_pa_both_dhw(20.0, until=135, space_kw=0.0, frost=range(30, 40), optimizer_off=off) for off in ((), (40,), (35,))]
R.check(
    "a frost hold ends the hot-water-only stretch: hot water at 40 lapses at 131; an Off after the hold or inside it leaves "
    "one new stretch as well, from the first pass that serves hot water",
    [f[-2:] for f in _pa_frosts] == [[(at, "DHW (Hot Water)"), (at + 91, "Heating + DHW")] for at in (40, 41, 40)],
    f"{_pa_frosts}",
)
R.check(
    "the ledger books a both step past its lease as the baseline; null: with the room at the plan nothing lapses",
    _pa_led_both[90:] == ["both", None] and _pa_led_warm[90:] == ["both", "both"], f"{_pa_led_both[88:]} {_pa_led_warm[88:]}",
)


# The mode written ahead of a switch-on is the row's: the hot-water mode under a space block, Heating with none.
async def _as_lead(blocked):
    hass = _r11ar_hass()
    hass.states.set("switch.hp", FakeState("off"))
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"as_{next(_R11AR_IDS)}"))
    c._mode, c._optimization_result = _PA_AUTO, _r11ar_plan("ssssssss")
    _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=1))
    c._last_optimization = _ca_dt.now()
    if blocked:
        _ca_boost.held_for(c).set("space", True, _ca_dt.now(), block=True)
    await _pa._lead_mode(c, True)
    return [d["option"] for _dom, s, d in hass.services.calls if s == "select_option"]


_as_leads = _as(_as_lead, True), _as(_as_lead, False)
R.check(
    "D17-k3-8: a switch-on under Block Space Heating is led by the hot-water mode; null: by Heating with no block",
    _as_leads == (["DHW (Hot Water)"], ["Heating"]), f"{_as_leads!r}",
)

# D16-k2-10 (#4411): the switch-on starts a pass, so the row lands with it and not at the next tick.
def _as_listened(**extra):
    coord, seen = _PaCoord(_PA_TUYA, duties="s" * 16), []
    coord._config = EntryConfig.from_mapping({**coord._config, **extra})
    real, _pa.async_track_state_change_event = (
        _pa.async_track_state_change_event, lambda _hass, ids, action: seen.append((list(ids), action)) or (lambda: None))
    spawned = []
    coord.tasks.spawn = lambda coro, **_k: spawned.append(coro)
    try:
        coord.hass.states.set("switch.hp", FakeState("off"))
        _pa_run(coord, 1)
        off_writes = coord.writes()
        coord.hass.states.set("switch.hp", FakeState("on"))
        ids, action = seen[0]
        if "switch.hp" in ids:
            action(None)
            _ca_dt.freeze(_PA_T0 + timedelta(minutes=1, seconds=1))
            _asyncio.run(spawned.pop())
        return ids.count("switch.hp"), off_writes, len(coord.writes())
    finally:
        _pa.async_track_state_change_event = real
        _ca_dt.freeze(None)


_as_sw, _as_nosw = _as_listened(heat_pump_switch_entity="switch.hp"), _as_listened()
R.check(
    "D16-k2-10: the supply switch is listened to, so the pass its switch-on starts writes the step's row, and "
    "nothing before it; null: an install with no switch listens to none",
    _as_sw[0] == 1 and _as_sw[1] == [] and _as_sw[2] >= 2 and _as_nosw[0] == 0,
    f"{_as_sw} {_as_nosw}",
)


# D16-k2-7 (#4410): a cycle that solved in step k-1 and writes in step k.
async def _as_late(write_at, stale=False):
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=_r11ar_config(), entry_id=f"as_{next(_R11AR_IDS)}"))
    c._mode, c._optimization_result = _PA_AUTO, _r11ar_plan("sd------")
    _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=14, seconds=40))
    c._last_optimization = _ca_dt.now() - timedelta(hours=9 if stale else 0)
    c._cut_action()
    before = c._current_action["power"]
    _ca_dt.freeze(_R11AR_T0 + write_at)
    await c._actuate_plan()
    written, held = c._current_action["power"], _pa.state_for(c)
    _ca_dt.freeze(_ca_dt.now() + timedelta(minutes=1))
    if not stale:  # a stale plan commands no supply, so nothing armed the tick
        await _step_pass.supply_tick(held, held.wiring)
    return before, written, c._current_action["power"]


_as_cut = (_as(_as_late, timedelta(minutes=15, seconds=10)), _as(_as_late, timedelta(minutes=14, seconds=50)),
           _as(_as_late, timedelta(minutes=15, seconds=10), stale=True))
R.check(
    "D16-k2-7: a cycle that writes after a step boundary keeps its cut, and the next minute's tick cuts the running step "
    "(1.5 kW space, then 0), as after a cycle inside its step; null: on a stale plan the cut stands",
    _as_cut == ((1.5, 1.5, 0.0), (1.5, 1.5, 0.0), (1.5, 1.5, 1.5)),
    f"{_as_cut!r}",
)


# D3-k1-8 (#4719): the window's own ends are values the integration's clip commands.
def _as_window(value):
    c = _rb_coord(**{_rb_set_key: "ecl/set"})
    c._async_handle_ecl110_state_message(SimpleNamespace(
        payload='{"displace": %s, "effective_displace": %s}' % (value, value)))
    return c._ecl110_current_displace, c._ctx._current_state.ecl110_effective_displace


_as_edges = [_as_window(v) for v in (-20, 20, -20.5, 20.5)]
R.check(
    "D3-k1-8: an ECL110 status at exactly -20 or +20 is taken; null: half a degree outside is refused",
    _as_edges == [(-20.0, -20.0), (20.0, 20.0), (0.0, 0.0), (0.0, 0.0)],
    f"{_as_edges}",
)


# D16-s1-04: a displace a fault hold keeps back is not the one in force.
async def _as_unsent(sent):
    c = _rb_coord(**{_rb_set_key: "ecl/set"})
    real, _hc_mod.publish = _hc_mod.publish, _as_answer(sent)
    try:
        await c.async_publish_ecl110_command(5.0, True)
    finally:
        _hc_mod.publish = real
    return c._ecl110_current_displace, bool(c._ecl110_last_payload)


def _as_answer(value):
    async def _publish(*_a, **_k):
        return value
    return _publish


_as_noted = _as(_as_unsent, False), _as(_as_unsent, True)
R.check(
    "D16-s1-04: a displace that was not sent is not noted; null: a sent one is",
    _as_noted == ((0.0, False), (5.0, True)), f"{_as_noted!r}",
)


# D6-s1-82: the modelled lag advances by the time since the last cycle, not by a plan step.
async def _as_lag(minutes, interval):
    c = Coord(_rb_hass({"sensor.in": FakeState("21"), "sensor.out": FakeState("5")}), _rb_entry(data={
        "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in",
        "outdoor_temp_entity": "sensor.out", "optimization_interval": interval,
        "ecl110_pid_time_constant_hours": 2.0, _rb_set_key: "ecl/set"}, entry_id=f"lag_{minutes}_{interval}"))
    reads = []
    for at in (0, minutes):
        _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=at))
        c._current_action = {"displace_value": 10.0} if at or minutes < 0 else {}
        await c._update_current_state()
        reads.append(c._ctx._current_state.ecl110_effective_displace)
    return round(reads[-1], 4)


_as_lags = [_as(_as_lag, m, 30) for m in (15, 30, 60, 1)]
_as_back = _as(_as_lag, -5, 30)
R.check(
    "D6-s1-82: over a 2 h time constant and a command of 10, 30 min moves 2.5 and 60 min 5; null: 15 min, the plan "
    "step, moves 1.25; an extra refresh a minute later moves a minute's worth",
    _as_lags == [1.25, 2.5, 5.0, 0.0833], f"{_as_lags}",
)
R.check(
    "D6-s1-82 domain: with no earlier cycle, or a clock that ran back, the lag advances one configured interval",
    _as_back == round(10 - 10 * 0.75 ** 2, 4), f"{_as_back!r}",
)


# D16-s1-02: the valve target is compared as the value the entity takes.
async def _as_valve(targets, state="21"):
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=_r11ar_config(), entry_id=f"as_{next(_R11AR_IDS)}"))
    c.hass.states.set("number.valve", FakeState(state, attributes={"min": 10, "max": 30, "step": 1}))
    c._mode, c._optimization_result = _PA_AUTO, _r11ar_plan("ssssssss")
    c._last_optimization = _ca_dt.now()
    for target in targets:
        c._current_action = {"heat_pump_on": True, "valve_target": target}
        await c._command_valve_target()
    return [d["value"] for _dom, _s, d in c.hass.services.calls if d.get("entity_id") == "number.valve"]


_as_vlv = _as(_as_valve, (20.9, 21.05)), _as(_as_valve, (20.1, 20.5, 20.9)), _as(_as_valve, (20.0, 22.0)), _as(_as_valve, (35.0,))
R.check(
    "D16-s1-02: a target crossing a whole degree by 0.15 is written, one moving 0.8 inside a degree is not sent "
    "again; null: a 2 degree move is; a target over the entity's 30 is written as 30",
    _as_vlv == ([20, 21], [20], [20, 22], [30]), f"{_as_vlv!r}",
)


# D16-s1-03: an entity that states no range is held to the configured one after its step's rounding.
async def _as_freq(hz, lo, hi, step, **attrs):
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data={
        **_r11ar_config(), "compressor_freq_min_hz": lo, "compressor_freq_max_hz": hi}, entry_id=f"as_{next(_R11AR_IDS)}"))
    c.hass.states.set("number.freq", FakeState("50", attributes={"step": step, **attrs}))
    c._mode, c._current_action = _PA_AUTO, {"heat_pump_on": True, "power": 1.0}
    c._optimization_result, c._last_optimization = _r11ar_plan("ssssssss"), _ca_dt.now()
    learners_of(c).freq_map.recommend = lambda *_a, **_k: hz
    await c._command_frequency()
    return [d["value"] for _dom, _s, d in c.hass.services.calls if d.get("entity_id") == "number.freq"]


_as_hz = (_as(_as_freq, 99.0, 22.0, 96.0, 10), _as(_as_freq, 5.0, 22.0, 96.0, 10), _as(_as_freq, 45.0, 22.0, 96.0, 10),
          _as(_as_freq, 45.0, 41.0, 49.0, 20), _as(_as_freq, 99.0, 22.0, 96.0, 10, min=20, max=100))
R.check(
    "D16-s1-03: with no stated range, 96 on a step of 10 is written as 90 and 22 as 30; a range no step lies in "
    "writes nothing; null: a middle target is on its step, and a stated range still governs",
    _as_hz[0] == [90.0] and _as_hz[1] == [30.0] and _as_hz[2] in ([40.0], [50.0]) and _as_hz[3] == [] and _as_hz[4] == [100.0],
    f"{_as_hz!r}",
)


# D1-s3-80: the expired-mode notice is noted closed once it is deleted.
def _as_notice(failures):
    from homeassistant.helpers import issue_registry as ir
    _hass, coord = _ca_coord("Heating")
    coord._pump_mode_expired_notice, tries, real = True, [], ir.async_delete_issue

    def delete(*_a):
        tries.append(1)
        if len(tries) <= failures:
            raise RuntimeError("registry not ready")
    ir.async_delete_issue = delete
    try:
        for _ in range(3):
            coord._check_pump_mode_expired()
    finally:
        ir.async_delete_issue = real
    return len(tries), coord._pump_mode_expired_notice


_as_notices = _as_notice(1), _as_notice(0), _as_notice(9)
R.check(
    "D1-s3-80: a notice whose delete failed once is deleted on the next cycle and then left; null: a delete that "
    "lands is made once; one that keeps failing stays noted open",
    _as_notices == ((2, False), (1, False), (3, True)), f"{_as_notices}",
)


# D1-s2-75: a failed room-source save is due again, not an hour later.
async def _as_room_saves(fail_first):
    c, tries = _rb_coord(), []

    class _Store:
        async def async_save(self, _data):
            tries.append(1)
            if fail_first and len(tries) == 1:
                raise OSError("disk full")
    keep = _ca_boost.room_source_store, _ca_boost.room_source.configured, _ca_boost.room_source.dump
    _ca_boost.room_source_store = lambda _c: _Store()
    _ca_boost.room_source.configured, _ca_boost.room_source.dump = (lambda _cfg: True), (lambda *_a: {"a": 1})
    try:
        for minute in (0, 15):
            _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
            await _ca_boost.persist_room_source(c, {})
    finally:
        _ca_boost.room_source_store, _ca_boost.room_source.configured, _ca_boost.room_source.dump = keep
    return len(tries)


_as_saves = _as(_as_room_saves, True), _as(_as_room_saves, False)
R.check(
    "D1-s2-75: a room-source save that failed is tried again 15 min later; null: one that landed is not",
    _as_saves == (2, 1), f"{_as_saves!r}",
)

# #4857's carry: the tank minimum is the tap's, so a combi store is cold below what the tap needs.
from heatpump_optimizer import supply_hold as _as_sh  # noqa: E402
from heatpump_optimizer.dhw_schedule import parse_windows as _as_windows  # noqa: E402
from heatpump_optimizer.thermal_model import DhwStore as _AsStore  # noqa: E402


def _as_cold(temp, combi):
    params = SimpleNamespace(
        dhw_enabled=True, dhw_min_temp=45.0, dhw_demand_windows=_as_windows("00:00-23:59"), dhw_schedule_enabled=True,
        dhw_store=_AsStore(volume_l=200.0, ua_kw_per_c=0.002, capacity_kwh_per_c=0.23, charge_max_temp=60.0,
                           rating_max_temp=60.0, effectiveness=0.8 if combi else 1.0, inlet_c=10.0))
    snap = SimpleNamespace(disinfecting=False, params=params, state=SimpleNamespace(dhw_temperature=temp), plan=None)
    host = SimpleNamespace(_outage_dhw_until=_R11AR_T0 + timedelta(hours=1), _thermal_params=params, _current_state=snap.state)
    return (_as_sh.tank_reason(snap) is not None, _ca_boost._dhw_floor(SimpleNamespace(), snap, _R11AR_T0) is not None,
            not Coord._outage_dhw_hold(host, _R11AR_T0))


_as_stores = {(t, combi): _as_cold(t, combi) for t in (40.0, 47.0, 60.0) for combi in (True, False)}
R.check(
    "a combi store at 47 is cold to the supply hold, the block's floor and the outage hold (a 45 tap needs 53.75); "
    "null: 40 is cold and 60 warm on either store, and a separate tank at 47 is warm",
    _as_stores == {(40.0, True): (True,) * 3, (47.0, True): (True,) * 3, (60.0, True): (False,) * 3,
                   (40.0, False): (True,) * 3, (47.0, False): (False,) * 3, (60.0, False): (False,) * 3},
    f"{_as_stores}",
)


# #3783: a night register is written, and recorded, on its entity's step.
async def _as_night(step, value):
    coord = _PaCoord(_PA_TUYA)
    coord._config = EntryConfig.from_mapping({
        **coord._config, "heat_pump_capacity_limited_entity": "binary_sensor.hp_night_mode_frequency_reduction_active"})
    inp = coord.arbiter_inputs()
    entity = _pa._slot_entity(inp.config, "night_start_minute")
    coord.hass.states.set(entity, FakeState("0", attributes={"min": 0, "max": 59, "step": step}))
    keep, _pa._held_back = _pa._held_back, _as_answer(False)
    try:
        for minute in (0, 1):
            await _pa._write(coord, inp, "night_start_minute", value, _PA_T0 + timedelta(minutes=minute))
    finally:
        _pa._held_back = keep
    return [d["value"] for _d, _s, d in coord.hass.services.calls], _pa.state_for(coord).written["night_start_minute"][0]


_as_nights = _as(_as_night, 15, 20), _as(_as_night, 1, 20)
R.check(
    "#3783: minute 20 on a register stepping 15 is written once, as 15, and recorded as 15; null: a step of 1 takes 20",
    _as_nights == (([15], 15), ([20], 20)), f"{_as_nights!r}",
)



# The ends of this group's own rules, driven directly.
from dataclasses import replace as _as_replace  # noqa: E402
from heatpump_optimizer import pump_signals as _as_sig  # noqa: E402


def _as_lease(served, since, minutes, outdoor=2.0):
    coord = _PaCoord(_PA_TUYA, duties="d" * 16)
    coord._current_state.room_temperature, coord._current_state.outdoor_temperature = 18.0, outdoor
    held = _pa.state_for(coord)
    held.dhw_since = _PA_T0 if since else None
    return _pa._leased(coord.arbiter_inputs(), held, served, _PA_T0 + timedelta(minutes=minutes)), held.dhw_since is None


_as_leases = [_as_lease(*a) for a in (("space", True, 200), ("idle", False, 0), ("idle", True, 91), ("dhw", True, 60, -10.0),
                                      ("dhw", True, 60, -10.1))]
R.check(
    "the lease's domain: a heating duty ends the stretch, an idle one starts none and keeps counting one; the cold "
    "rail begins under -10, not at it",
    _as_leases == [("space", True), ("idle", True), (None, False), ("dhw", False), (None, False)], f"{_as_leases}",
)


def _as_frost(frost):
    coord = _PaCoord(_PA_TUYA, duties="s" * 16)
    _ca_boost.held_for(coord).set("space", True, _PA_T0, block=True)
    _pa.state_for(coord).frost_holding = frost
    return _pa._served(coord, coord.arbiter_inputs(), "space", _PA_T0 + timedelta(minutes=1))


_as_bare = _PaCoord(_PA_TUYA)
_ca_boost.held_for(_as_bare).set("space", True, _PA_T0, block=True)
_as_bare_inp = _as_replace(_as_bare.arbiter_inputs(), params=SimpleNamespace())
_as_rows = (_as_frost(True), _as_frost(False), _pa._row_mode(_as_bare, _as_bare_inp, "idle", _PA_T0))
R.check(
    "a frost hold is served as space past a space block; null: with no frost the block leaves idle. An "
    "install that names no tank takes no hot-water mode",
    _as_rows == ("space", "idle", None), f"{_as_rows}",
)

_as_offs = {}
for _as_mode in (_PA_OFF, _PA_AUTO):
    _as_bare._mode = _as_mode
    _as_offs[_as_mode] = _pa._planned_duty(_as_bare, _as_bare.arbiter_inputs(), _PA_T0)
R.check("an optimizer that is off has no planned duty, whatever plan it still holds; null: in Auto the plan's step is it",
        _as_offs == {_PA_OFF: None, _PA_AUTO: "dhw"}, f"{_as_offs}")


class _AsEntry:
    pass


_as_e = _AsEntry()
_as_hours = [_hc_mod.lag_hours(_as_e, _PA_T0 + timedelta(minutes=m), 30) for m in (0, 0, 45)]
R.check(
    "the lag's first call is one interval, a second at the same instant 0 h, one 45 min later 0.75 h",
    _as_hours == [0.5, 0.0, 0.75], f"{_as_hours}",
)

_as_edge = _as_cold(45.0, False), _as_cold(45.5, False)
_as_one_step = _as(_as_freq, 45.0, 40.0, 40.0, 20)
R.check(
    "a tank exactly at its minimum is not cold to the supply or the outage hold but releases the block; half a "
    "degree over releases nothing; a range holding one step writes that step",
    _as_edge == ((False, True, False), (False, False, False)) and _as_one_step == [40.0], f"{_as_edge} {_as_one_step!r}",
)


def _as_expired():
    hass, coord = _ca_coord("Heating")
    coord._pump_signals = _as_replace(coord._pump_signals, mode_source=_as_sig.MODE_SOURCE_EXPIRED)
    coord._check_pump_mode_expired()
    first = coord._pump_mode_expired_notice
    hass.issues.clear()
    coord._check_pump_mode_expired()
    return first, len(hass.issues)


_as_exp = _as_expired()
R.check("an expired pump mode is noted open, so the next cycle raises nothing again", _as_exp == (True, 0), f"{_as_exp}")


async def _as_schedule(start, end):
    coord, sent = _PaCoord(_PA_TUYA), {}
    coord._config = EntryConfig.from_mapping({**coord._config, "quiet_silent_windows": "22:00-06:00"})

    async def _record(_coord, _inp, slot, value, _now):
        sent[slot] = value
    keep = _pa._write, _pa.quiet_windows.gchv_schedule_ready, _pa.quiet_windows.next_gchv_window
    _pa._write, _pa.quiet_windows.gchv_schedule_ready = _record, lambda *_a: True
    _pa.quiet_windows.next_gchv_window = lambda *_a: (start, end)
    try:
        await _pa._write_night_schedule(coord, coord.arbiter_inputs(), _PA_T0)
    finally:
        _pa._write, _pa.quiet_windows.gchv_schedule_ready, _pa.quiet_windows.next_gchv_window = keep
    return sent


_as_t22, _as_t06 = 22 + 10 / 60, 6 + 5 / 60
_as_sched = _as(_as_schedule, _as_t22, _as_t06), _as(_as_schedule, _as_t22, _as_t22)
R.check(
    "the night registers take the window's start hour and minute, then its end's; a window with equal ends writes none",
    _as_sched == ({"night_start_hour": 22, "night_start_minute": 10, "night_end_hour": 6, "night_end_minute": 5}, {})
    and __import__("heatpump_optimizer.pump_slots", fromlist=["service"]).service("night_start_hour", None, 22) is None,
    f"{_as_sched!r}",
)


def _as_ran(share):
    """What the ledger is told of a draw at ``share`` of the running line."""
    coord, told = _PaCoord(_PA_TUYA), []
    inp = coord.arbiter_inputs()
    inp = _as_replace(inp, measured_power_kw=_pa.ran_kw(inp) * share)
    keep, _pa.duty_ledger.observe = _pa.duty_ledger.observe, lambda *_a, **kw: told.append(kw["ran"])
    try:
        _pa._observe(_pa.state_for(coord), inp, "space", _PA_T0)
    finally:
        _pa.duty_ledger.observe = keep
    return told


_as_rans = _as_ran(1.0), _as_ran(0.99)
R.check("a draw exactly at the running line counts as a run; null: one under it does not", _as_rans == ([True], [False]), f"{_as_rans}")


# The pass the switch-on starts reads a pump that may still show the number it reports while off (25). The
# entity leaves it ``lag`` seconds after the switch-on: for the early write where the pump took it, else for
# the pump's own 45. Passes run at the switch-on, at each change of the entity and at each minute tick.
def _as_wake(lag=3.0, armed=None, takes=True, restart=False, on="on", off="25", flow=True, own="45", switch=True, awake=None, edit=None):
    coord = _PaCoord(_PA_TUYA, duties="s" * 16, flow=flow)
    if switch:
        coord._config = EntryConfig.from_mapping({**coord._config, "heat_pump_switch_entity": "switch.hp"})
    if not flow:
        coord.hass.states.set("number.water_set", FakeState(own, attributes={"min": 5, "max": 63}))
    water, calls, sent = "number.water_set", coord.hass.services.calls, []

    def passed(at, takes_it):
        _pa_run(coord, at)
        for _d, _s, data in calls:
            value = str(data.get("option", data.get("value")))
            if data["entity_id"] != water:
                coord.device(data["entity_id"], value)
            else:
                sent.append(float(value))
                if takes_it:
                    coord.device(water, value)
        calls.clear()

    if armed is not None:  # an earlier run: the user's ``armed`` captured, the plan's value written
        coord.device(water, armed)
        if switch:
            coord.hass.states.set("switch.hp", FakeState("on", last_updated=_PA_T0 - timedelta(hours=1)))
        passed(0, True)
        sent.clear()
    t_on = _PA_T0 + timedelta(minutes=10)
    if switch and not restart:
        coord.hass.states.set("switch.hp", FakeState("off", last_updated=_PA_T0 + timedelta(minutes=5)))
        coord.device(water, off)
        passed(9, False)
    if restart:  # Home Assistant restarts while the pump is off: a new coordinator reads the stored record
        old, coord = coord, _PaCoord(_PA_TUYA, duties="s" * 16, flow=flow)
        coord._config, coord.entry = old._config, FakeEntry(entry_id=old.entry.entry_id)
        coord.hass.data = old.hass.data
        calls = coord.hass.services.calls
        if not flow:
            coord.hass.states.set(water, FakeState(own, attributes={"min": 5, "max": 63}))
    coord.device(water, off if awake is None else awake)
    if switch:
        coord.hass.states.set("switch.hp", FakeState(on, last_updated=t_on))
    passed(10, False)
    early, seen = (sent[-1] if sent else None), len(sent)
    coord.device(water, str(early) if takes and early is not None else own)
    passed(10 + lag / 60, True)
    for minute in (11, 12, 13):
        passed(minute, True)
    if edit is not None:  # a person's set-point five minutes on, seen by its own pass and the tick after
        coord.device(water, edit)
        passed(15, True)
        passed(16, True)
    kept = _asyncio.run(_hc_or.async_armed_entry(coord.hass, coord.entry, _pa.CONSUMER))
    held = _pa.state_for(coord)
    return (kept and float(kept.before), float(coord.hass.states.get(water).state), seen, bool(held.retry))


_as_plan_c = _as_wake(armed="40")[1]
_as_woken = {
    "first arm, taken": [_as_wake(lag=v) for v in (3.0, 25.0)],
    "first arm, dropped": [_as_wake(lag=v, takes=False) for v in (3.0, 25.0)],
    "armed, dropped": [_as_wake(lag=v, armed="40", takes=False) for v in (3.0, 25.0)],
    "armed, taken": [_as_wake(lag=v, armed="40") for v in (3.0, 25.0)],
    "restart, nothing stored": [_as_wake(lag=v, restart=True) for v in (3.0, 25.0)],
    "restart, stored, dropped": [_as_wake(lag=v, restart=True, armed="40", takes=False) for v in (3.0, 25.0)],
}
R.check(
    "#4411: with nothing armed, the number a pump shows as it wakes is never the baseline: the user's 45 is captured, "
    "also across a restart, and the plan's value is written once it is",
    all(v == [(45.0, _as_plan_c, 0, False)] * 2 for k, v in _as_woken.items() if "first" in k or "nothing" in k),
    f"{_as_woken}",
)
R.check(
    "#4411: with 40 armed, a set-point the pump reset while off is written again within the minute ticks, not at the "
    "switch-on, with no refused-write warning, the baseline still 40, also across a restart",
    all(v == [(40.0, _as_plan_c, 0, False)] * 2 for k, v in _as_woken.items() if k.startswith(("armed", "restart, stored"))),
    f"{_as_woken}",
)
_as_dead = {
    "unreadable switch": [_as_wake(on=state) for state in ("unavailable", "unknown")],
    "unreadable set-point": [_as_wake(off=state, lag=25.0) for state in ("unavailable", "unknown")],
    "indoor": _as_wake(flow=False, off="16", own="21"),
    "no switch": _as_wake(switch=False),
    "awake already": [_as_wake(awake="45"), _as_wake(awake="21", flow=False, off="16", own="21")],
    "same number off and on": _as_wake(off="45"),
}
R.check(
    "#4411 domain: a switch that is unavailable or unknown captures no baseline and counts no miss; a set-point unread "
    "at the switch-on is not captured; an indoor 21 is kept against 16; an entity that shows its own number at the switch-on is captured and written "
    "at once, one that shows the same number off and on by the next tick; null: with no switch configured the first "
    "reading is the baseline, as before",
    all(v[0] is None and v[2:] == (0, False) for v in _as_dead["unreadable switch"])
    and all(v[0] == 45.0 for v in _as_dead["unreadable set-point"])
    and [v[0::2] for v in _as_dead["awake already"]] == [(45.0, 1), (21.0, 1)]
    and _as_dead["same number off and on"][0::2] == (45.0, 0) and _as_dead["same number off and on"][1] == _as_plan_c
    and _as_dead["indoor"][0] == 21.0 and _as_dead["no switch"][0] == 25.0 and _as_dead["no switch"][2] == 1,
    f"{_as_dead}",
)


_as_edits = {
    "armed": [_as_wake(lag=v, armed="40", edit="47") for v in (0.0, 3.0, 25.0)],
    "just captured": [_as_wake(lag=v, edit="47") for v in (0.0, 3.0, 25.0)],
    "awake already": [_as_wake(awake="45", edit="47")],
    "unread while off": [_as_wake(off="unavailable", armed="40", edit="47")],
    "indoor": [_as_wake(flow=False, off="16", own="21", edit="22")],
    "dropped, then taken": [_as_wake(armed="40", takes=False, edit="47")],
}
R.check(
    "a person's set-point five minutes after a switch-on becomes the baseline Off restores: with 40 armed, with 45 just "
    "captured, with the entity unread while off, on an indoor set-point, and after a dropped first write",
    [v[0] for k in _as_edits for v in _as_edits[k]] == [47.0] * 8 + [22.0, 47.0], f"{_as_edits}",
)


def _as_restarted():
    """A restart on a running pump whose entity shows the stored write; then a reading of 47, which nothing adopts."""
    coord = _PaCoord(_PA_TUYA, duties="s" * 16)
    coord._config = EntryConfig.from_mapping({**coord._config, "heat_pump_switch_entity": "switch.hp"})
    coord.device("number.water_set", "40")
    coord.hass.states.set("switch.hp", FakeState("on", last_updated=_PA_T0 - timedelta(hours=1)))
    _pa_settled(coord, 0)
    shown = coord.hass.states.get("number.water_set").state
    again = _PaCoord(_PA_TUYA, duties="s" * 16)
    again._config, again.entry, again.hass.data = coord._config, FakeEntry(entry_id=coord.entry.entry_id), coord.hass.data
    again.device("number.water_set", shown)
    again.hass.states.set("switch.hp", FakeState("on", last_updated=_PA_T0 + timedelta(minutes=10)))
    for minute in (10, 11, 12):
        _pa_settled(again, minute)
    again.device("number.water_set", "47")
    _pa_settled(again, 15)
    return _asyncio.run(_hc_or.async_armed_entry(again.hass, again.entry, _pa.CONSUMER)).before


_as_rest = _as_restarted(), _as_wake(armed="40", takes=False)[0]
R.check(
    "null: after a restart nothing is adopted until a write goes out, and a dropped switch-on write is no edit",
    _as_rest == (40.0, 40.0), f"{_as_rest}",
)


# B1 (R12-SIMPLIFY-P04): a set-point armed at the user's number, then a power cut whose switch never reads off
# (unavailable, unknown, or unseen), waking on the pump's own number. Nothing may adopt the wake number as an edit.
def _as_cut(gap, own="45", user="40", flow=True, early=True, dead_water="unavailable", edit=None):
    coord = _PaCoord(_PA_TUYA, duties="s" * 16, flow=flow)
    coord._config = EntryConfig.from_mapping({**coord._config, "heat_pump_switch_entity": "switch.hp"})
    water = "number.water_set"
    lims = {"min": 25, "max": 63} if flow else {"min": 5, "max": 63}
    calls, t_on = coord.hass.services.calls, _PA_T0 + timedelta(minutes=10)

    def put(v):
        coord.hass.states.set(water, FakeState(v, attributes=lims))

    def go(sec):
        _pa_run(coord, 10 + sec / 60)
        for _d, _s, data in list(calls):
            v = str(data.get("option", data.get("value")))
            put(v) if data["entity_id"] == water else coord.device(data["entity_id"], v)
        calls.clear()

    put(user)
    coord.hass.states.set("switch.hp", FakeState("on", last_updated=_PA_T0 - timedelta(hours=1)))
    for s in (-600, -540, -480):
        go(s)
    calls.clear()
    if gap != "none":
        if gap != "unseen":
            coord.hass.states.set("switch.hp", FakeState(gap, last_updated=_PA_T0 + timedelta(minutes=5)))
            put("25" if gap == "off" else dead_water)
            for s in (-300, -240, -180, -120, -60):
                go(s)
        coord.hass.states.set("switch.hp", FakeState("on", last_updated=t_on))
        if early:
            go(0)
            put(own)
            for s in (3, 20):
                go(s)
        else:
            put(own)
    for s in (60, 80, 120, 180, 240, 300):
        go(s)
    if edit is not None:
        put(edit)
        go(360)
    kept = _asyncio.run(_hc_or.async_armed_entry(coord.hass, coord.entry, _pa.CONSUMER))
    return kept and float(kept.before)


_as_cuts = {
    (flow, own, user, gap): _as_cut(gap, own, user, flow=flow)
    for flow, own, user in ((True, "45", "40"), (True, "30", "40"), (False, "28", "21"))
    for gap in ("none", "off", "unavailable", "unknown", "unseen")
}
_as_cuts_readable = {
    (flow, own, user, gap): _as_cut(gap, own, user, flow=flow, dead_water=own)
    for flow, own, user in ((True, "45", "40"), (False, "28", "21"))
    for gap in ("unavailable", "unknown")
}
_as_cuts_late = {
    (flow, own, user): _as_cut(gap="unseen", own=own, user=user, flow=flow, early=False)
    for flow, own, user in ((True, "45", "40"), (False, "28", "21"))
}
R.check(
    "B1: with a set-point armed, a pump waking on its own number after off, unavailable, unknown or unseen never "
    "replaces the user's baseline, for water (above and below) or indoor; null: no cut keeps it, a steady edit moves it",
    all(v == float(k[2]) for k, v in _as_cuts.items())
    and all(v == float(k[2]) for k, v in _as_cuts_readable.items())
    and _as_cut("none", edit="47") == 47.0,
    f"cuts={_as_cuts} readable={_as_cuts_readable}",
)
R.check(
    "B1: even when no pass runs until the pump has settled (60 s after switch-on), the wake number is never adopted",
    all(v == float(k[2]) for k, v in _as_cuts_late.items()),
    f"{_as_cuts_late}",
)


def _as_adopt_edges():
    """Isolate _adopt's two clear conditions and their boundaries: unreadable switch with no stamp,
    a future-stamped switch (unknowable age), and a write stamped at the exact switch-on instant."""
    def setup(last_changed, write_at, switch_state="on"):
        coord = _PaCoord(_PA_TUYA, duties="s" * 16)
        coord._config = EntryConfig.from_mapping({**coord._config, "heat_pump_switch_entity": "switch.hp"})
        coord.hass.states.set("number.water_set", FakeState("40", attributes={"min": 25, "max": 63}))
        coord.hass.states.set("switch.hp", FakeState("on", last_updated=_PA_T0 - timedelta(hours=1)))
        _pa_run(coord, 0)
        held = _pa.state_for(coord)
        coord.hass.states.set("switch.hp", FakeState(switch_state, last_updated=last_changed))
        held.written["space_setpoint"] = (held.written["space_setpoint"][0], write_at)
        return coord, held

    # Unreadable switch with no last_changed: age is None, unsettled still clears space_before.
    c_unstamped, h_unstamped = setup(None, _PA_T0, switch_state="unavailable")
    _asyncio.run(_pa._adopt(c_unstamped.arbiter_inputs(), c_unstamped.entry, h_unstamped, _PA_T0 + timedelta(minutes=1)))
    # Future-stamped switch: age is unknowable (#775), so a real user edit is still adopted.
    c_future, h_future = setup(_PA_T0 + timedelta(hours=1), _PA_T0)
    c_future.hass.states.set("number.water_set", FakeState("47", attributes={"min": 25, "max": 63}))
    _asyncio.run(_pa._adopt(c_future.arbiter_inputs(), c_future.entry, h_future, _PA_T0 + timedelta(minutes=2)))
    # Write sent at the exact switch-on instant (elapsed == age): a later user edit is still adopted.
    t_eq = _PA_T0 + timedelta(minutes=1)
    c_eq, h_eq = setup(t_eq, t_eq)
    c_eq.hass.states.set("number.water_set", FakeState("47", attributes={"min": 25, "max": 63}))
    _asyncio.run(_pa._adopt(c_eq.arbiter_inputs(), c_eq.entry, h_eq, t_eq + timedelta(minutes=2)))
    kept = lambda c: float(_asyncio.run(_hc_or.async_armed_entry(c.hass, c.entry, _pa.CONSUMER)).before)
    return h_unstamped.space_before, kept(c_future), kept(c_eq)


_as_edges = _as_adopt_edges()
R.check(
    "B1 edges: an unreadable switch with no stamp clears space_before; a future stamp (unknowable age) and a "
    "write at the exact switch-on instant still adopt a user's edit",
    _as_edges == (None, 47.0, 47.0),
    f"{_as_edges}",
)


# The settle rule's own ends, and what the first pass does with a record.
def _as_age(seconds, on=True):
    from heatpump_optimizer.runs import supply_settled
    since = None if seconds is None else _PA_T0 - timedelta(seconds=seconds)
    return supply_settled(SimpleNamespace(last_changed=since), on, _PA_T0)


def _as_first_pass(after_s):
    """The space record after a hold ``after_s`` past the switch-on, the entity reading 25 and the record saying 38."""
    coord = _PaCoord(_PA_TUYA)
    coord._config = EntryConfig.from_mapping({**coord._config, "heat_pump_switch_entity": "switch.hp"})
    coord.hass.states.set("switch.hp", FakeState("on", last_updated=_PA_T0))
    coord.device("number.water_set", "25")
    held = _pa.state_for(coord)
    held.written["space_setpoint"] = (38.0, _PA_T0 - timedelta(minutes=1))
    _pa.hold(coord, _PA_T0 + timedelta(seconds=after_s))
    return "space_setpoint" in held.written, held.dropped.get("space_setpoint"), held.misses.get("space_setpoint")


_as_ages = [_as_age(v) for v in (0, 44, 45, None, -5)] + [_as_age(600, on) for on in (False, None)]
_as_first = _as_first_pass(30), _as_first_pass(60)
R.check(
    "a switch on for 45 s is settled, for 44 s it is not; an unknowable age is, a switch not reading on is not. A record "
    "from before the switch-on is kept until the pump has settled, and a difference that still stands then is a miss",
    _as_ages == [False, False, True, True, True, False, False] and _as_first == ((True, None, None), (False, None, 1)),
    f"{_as_ages} {_as_first}",
)


def _as_grace(age_s):
    """The space record and its misses after a hold ``age_s`` past the write, the entity reading otherwise."""
    coord = _PaCoord(_PA_TUYA)
    coord.device("number.water_set", "25")
    held = _pa.state_for(coord)
    held.written["space_setpoint"] = (38.0, _PA_T0)
    _pa.hold(coord, _PA_T0 + timedelta(seconds=age_s))
    return "space_setpoint" in held.written, held.misses.get("space_setpoint")


_as_graces = _as_grace(20), _as_grace(19)
R.check(
    "a differing reading 20 s after a write is a miss and drops the record; null: at 19 s it proves nothing",
    _as_graces == ((False, 1), (True, None)), f"{_as_graces}",
)


from unittest.mock import patch as _cb_patch  # noqa: E402


def _cb_allow(*minutes):
    """allow_on at each clock reading, minutes after one cut, on a plant where nothing exempts the pump."""
    from heatpump_optimizer import early_cutoff as ec
    held = ec.CutoffState(cut_at=_PA_T0, wiring=SimpleNamespace(inputs=lambda: None, boosts=None))
    with _cb_patch.object(ec, "_exempt", lambda *a: None):
        return [ec.allow_on(held, True, _PA_T0 + timedelta(minutes=m)) for m in minutes]


_cb_cut = _cb_allow(-60, -51, -50), _cb_allow(0, 9, 10)
R.check(
    "a clock set back 60 minutes after a cut keeps the pump off for MIN_OFF from then, not for 70 minutes (D1-s2-10's "
    "sibling); null: on a steady clock it is refused at 0 and 9 minutes and allowed at 10",
    _cb_cut == ([False, False, True],) * 2, f"{_cb_cut}",
)


def _cb_probe(run_days, now_days=0.0, sampled_days=None):
    """The ceiling probe's wait for a run and a stored sample ``*_days`` from T0, asked at ``now_days``."""
    at = lambda d: _SW_T0 + timedelta(days=d)
    probe = SimpleNamespace(learned_max_kw=lambda now_s: None,
                            probe_since=lambda: None if sampled_days is None else at(sampled_days).timestamp())
    return _sw_sid._probe_waits(probe, None if run_days is None else at(run_days), at(now_days))


def _cb_fit(run_days):
    return _sw_sid._fit_waits(_sw_cfg(), _SW_T0, _SW_T0 + timedelta(days=run_days), 0)


try:
    _cb_old = _sw_sid._probe_waits(SimpleNamespace(learned_max_kw=lambda now_s: None, probe_since=lambda: -1e14), None, _SW_T0)
except (ValueError, OverflowError) as err:
    _cb_old = err
R.check("a stored probe stamp before every calendar is an old run, so the probe may arm", _cb_old is None, f"{_cb_old!r}")
_cb_ahead = _cb_probe(1), _cb_probe(None, 0.0, 1), _cb_fit(1)
_cb_after = _cb_probe(-1 / 24, 0.0, 1), _cb_probe(0), _cb_fit(0)
R.check(
    "an experiment stamped a day ahead of the clock is no run, so the probe and the fit may arm; null: a run under the "
    "new clock, an hour ago or now, waits although the store still holds the stamp ahead",
    _cb_ahead == (None, None, None) and all(w is not None for w in _cb_after), f"{_cb_ahead} {_cb_after}",
)
_cb_days = [_cb_probe(-d) is None for d in (1, 6.9, 7)], [_cb_fit(-d) is None for d in (1, 29.9, 30)]
R.check(
    "null: on a steady clock the probe waits at 1 and 6.9 days and arms at 7, the fit at its minimum of 30",
    _cb_days == ([False, False, True],) * 2, f"{_cb_days}",
)

R.section("D1-k1-1: an off write armed before an unload lands before that key's restore")
# The early cut-off's switch-off (``early_cutoff`` spawns ``pump_arbiter.switch_supply``)
# arms the supply restore and suspends in that arm's store save, as a real Store save
# awaits its write; the unload's restore runs inside that window. The switch is
# read where the service handlers leave it: on, the restore's write the last to land.
from heatpump_optimizer import off_restore as _ik_or  # noqa: E402


async def _ik_race(save_s, null=False):
    """Switch state and SUPPLY armed after an off write raced a final unload's restore."""
    hass = FakeHass({"switch.hp": FakeState("on")})
    entry = FakeEntry(data={"heat_pump_switch_entity": "switch.hp"}, entry_id=f"ik_{save_s}_{null}")
    cfg = entry.data

    def _svc(state):
        async def _h(call):
            await _asyncio.sleep(0.005)  # a switch answers after its own latency
            hass.states.set(call.data["entity_id"], FakeState(state))
        return _h
    hass.services.async_register("switch", "turn_on", _svc("on"))
    hass.services.async_register("switch", "turn_off", _svc("off"))
    await _ik_or.async_armed_entry(hass, entry, _ca_pa.SUPPLY)  # the record loaded, nothing armed
    store = _ik_or._RECORDS[entry].store
    saved = store.async_save

    async def _slow_save(data):
        await _asyncio.sleep(save_s)
        return await saved(data)
    if save_s is not None:  # None: the stub's save, which suspends on nothing
        store.async_save = _slow_save
    cut = None
    if not null:
        cut = _asyncio.ensure_future(_ca_pa.switch_supply(hass, entry, cfg, "switch.hp", False, "early_cutoff"))
        for _ in range(50):  # until the cut's arm is armed and suspended in its save
            if _ca_pa.SUPPLY in _ik_or.diagnostics(entry)["armed"]:
                break
            await _asyncio.sleep(0)
    await _ik_or.async_unload(hass, entry, cfg, final=True)
    if cut is not None:
        await cut
    return hass.states.get("switch.hp").state, _ca_pa.SUPPLY in _ik_or.diagnostics(entry)["armed"], \
        [s for d, s, _ in hass.services.calls if d == "switch"]


_ik_got = {k: _asyncio.run(_ik_race(*k)) for k in ((0.01, False), (None, False), (0.01, True))}
R.check("an off write raced by the unload's restore: the switch is handed back on, nothing left armed",
        _ik_got[(0.01, False)][:2] == ("on", False) and _ik_got[(0.01, False)][2] == ["turn_off", "turn_on"],
        str(_ik_got[(0.01, False)]))
R.check("controls: a save that suspends on nothing, and no cut, both leave the switch on and nothing armed",
        _ik_got[(None, False)][:2] == ("on", False) and _ik_got[(0.01, True)] == ("on", False, []),
        str(_ik_got))


# The class, not the instance. The rule is an AST walk of every module for each
# ``off_restore.async_arm`` call. Each must run inside an ``off_restore.writing`` block
# or ``off_restore.in_flight`` call naming its key. That holds lexically, or through
# every same-module caller of the function holding the call.
import ast as _ik_ast  # noqa: E402
from pathlib import Path as _IkPath  # noqa: E402


def _ik_is(node, name):
    f = getattr(node, "func", None)
    return isinstance(f, _ik_ast.Attribute) and f.attr == name and _ik_ast.unparse(f.value) == "off_restore"


def _ik_census():
    """(arm sites found, sites whose write is not held in flight for its key)."""
    sites, open_ = [], []
    for path in sorted(_IkPath(_ik_or.__file__).parent.glob("*.py")):
        if path.name == "off_restore.py":
            continue
        tree = _ik_ast.parse(path.read_text())
        parent = {c: n for n in _ik_ast.walk(tree) for c in _ik_ast.iter_child_nodes(n)}
        funcs = {n.name: n for n in _ik_ast.walk(tree) if isinstance(n, (_ik_ast.FunctionDef, _ik_ast.AsyncFunctionDef))}

        def names(key, node):  # the space set-point's own key is one of the table's the slots are written under
            text = _ik_ast.unparse(node)
            return key in text or key == "CONSUMER" and _ca_pa.CONSUMER in _ca_pa.HOLD_KEYS.values() and text == "HOLD_KEYS[slot]"

        def held(node, key, depth=0):
            while node in parent:
                node = parent[node]
                if _ik_is(node, "in_flight") and names(key, node.args[2]):
                    return True
                if isinstance(node, _ik_ast.AsyncWith) and any(
                        _ik_is(i.context_expr, "writing") and names(key, i.context_expr.args[2])
                        for i in node.items):
                    return True
                if isinstance(node, (_ik_ast.FunctionDef, _ik_ast.AsyncFunctionDef)) and node.name in funcs:
                    if depth > 3:
                        return False
                    callers = [c for c in _ik_ast.walk(tree) if isinstance(c, _ik_ast.Call)
                               and _ik_ast.unparse(c.func).split(".")[-1] == node.name]
                    return bool(callers) and all(held(c, key, depth + 1) for c in callers)
            return False
        for call in (n for n in _ik_ast.walk(tree) if isinstance(n, _ik_ast.Call) and _ik_is(n, "async_arm")):
            key = _ik_ast.unparse(call.args[3])
            sites.append(f"{path.name}:{call.lineno}")
            if not held(call, key):
                open_.append(f"{path.name}:{call.lineno} ({key})")
    return sites, open_


_ik_sites, _ik_open = _ik_census()
R.check(f"every off-restore arm is sent inside its key's in-flight block ({len(_ik_sites)} arm sites)",
        len(_ik_sites) >= 9 and _ik_open == [], f"sites={_ik_sites} open={_ik_open}")

R.section("D10-k1-4: an unloaded entry's coordinator is not held by the arbiter's supply wiring (#4462)")
# ``arbiter_record.STATES`` is weak-keyed by the coordinator; ``note_supply``
# stores a ``SupplyWiring`` of the coordinator's bound methods on its value
# every applied cycle. Unless ``pump_arbiter.release`` drops it, the value
# reaches its own key and every reload keeps one coordinator graph alive.
# Each arm drives the real setup, one cycle, unload and the unload grace's
# expiry (tests/harness.py's manager halves). It then counts the set-up
# coordinators the garbage collector can still reach. That count is a census
# over every weak-keyed side table the cycle writes, not only the arbiter's.


async def _rr_cycle(applied):
    import weakref
    hass = _r11ar_hass()
    _rb_prices(hass)
    entry = FakeEntry(data=_rb_cfg(), entry_id=f"rr_{next(_R11AR_IDS)}")
    await _rb_setup(_rb_integ, hass, entry)
    c = entry.runtime_data
    held = _ca_pa.state_for(c)
    if applied:
        await _rb_pass(c, "ssssssss", "plan")
    wired = held.wiring is not None
    _r11ar_settle(hass)
    await _rb_unload(_rb_integ, hass, entry)
    _r11ar_settle(hass)
    for _delay, action in list(hass.timers):
        await action(_R11AR_T0)
    _ca_dt.freeze(None)
    return wired, held.wiring is None, weakref.ref(c)


def _rr_alive(applied, n=2):
    import gc
    out = [_asyncio.run(_rr_cycle(applied)) for _ in range(n)]
    gc.collect()
    return [w for w, _d, _r in out], [d for _w, d, _r in out], sum(r() is not None for _w, _d, r in out)


_rr_wired, _rr_dropped, _rr_live = _rr_alive(True)
R.check(
    "after an applied cycle, unload drops the arbiter's supply wiring and frees each reload's coordinator",
    all(_rr_wired) and all(_rr_dropped) and _rr_live == 0,
    f"wired {_rr_wired}, dropped {_rr_dropped}, coordinators alive {_rr_live}",
)
_rr_nwired, _rr_ndropped, _rr_nlive = _rr_alive(False)
R.check(
    "control: with no applied cycle the wiring is never set and the coordinators are freed alike",
    not any(_rr_nwired) and all(_rr_ndropped) and _rr_nlive == 0,
    f"wired {_rr_nwired}, coordinators alive {_rr_nlive}",
)

R.section("R12-SEAM-cycle-lifecycle: every write in flight lands, then the unload ends the rest and restores")
# The real setup and unload on a hass that runs its tasks. A switch's call lands from an
# executor thread, which a cancel does not stop, so the last landed call is what the pump is left on.
import time as _lc_time  # noqa: E402
from heatpump_optimizer import entry_tasks as _lc_et  # noqa: E402
from heatpump_optimizer import circulation as _lc_circ, scenario_offer as _lc_so  # noqa: E402
from heatpump_optimizer import coordinator as _lc_cm, supply_hold as _lc_sh  # noqa: E402

from heatpump_optimizer import heat_curve as _lc_hc, number_restore as _lc_nr  # noqa: E402

_LC_SLOW_S = 0.15


async def _lc_setup(**extra):
    """A set-up entry whose hass runs tasks and lands each on/off, select and MQTT call from a thread."""
    hass = _r11ar_hass()
    _rb_prices(hass)
    hass.states.set("switch.hp", FakeState("on"))
    hass.states.set("switch.boost", FakeState("off"))
    entry = FakeEntry(entry_id=f"lc_{next(_R11AR_IDS)}", data={
        **_rb_cfg(), "heat_pump_switch_entity": "switch.hp", "dhw_disinfection_switch_entity": "switch.boost",
        "dhw_disinfection_mode": "control", **extra})
    await _rb_setup(_rb_integ, hass, entry)
    _r11ar_settle(hass)
    loop, landed, hass.lc_slow = _asyncio.get_running_loop(), [], {("switch.boost", "on")}
    hass.async_create_task = lambda coro, name=None, eager_start=True: loop.create_task(coro)
    hass.async_create_background_task = lambda coro, name, eager_start=True: loop.create_task(coro)

    def _svc(value_of):
        async def _h(call):
            target, value = call.data.get("entity_id") or call.data.get("topic"), value_of(call)
            target = target[0] if isinstance(target, list) else target
            slow = _LC_SLOW_S if value in ("off", "Heating") or (target, value) in hass.lc_slow else 0.0

            def _job():
                _lc_time.sleep(slow)
                landed.append((target, value))
            await loop.run_in_executor(None, _job)
            if call.data.get("entity_id"):
                hass.states.set(target, FakeState(value, attributes=getattr(hass.states.get(target), "attributes", None)))
        return _h
    for _dom in ("switch", "homeassistant"):
        hass.services.async_register(_dom, "turn_on", _svc(lambda c: "on"))
        hass.services.async_register(_dom, "turn_off", _svc(lambda c: "off"))
    hass.services.async_register("select", "select_option", _svc(lambda c: c.data["option"]))
    hass.services.async_register("mqtt", "publish", _svc(lambda c: str(c.data["payload"])))
    return hass, entry, entry.runtime_data, landed


async def _lc_unload(hass, entry, *, final=True):
    entry.disabled_by = "user" if final else None
    await _rb_unload(_rb_integ, hass, entry)


def _lc_of(landed, target):
    return [v for t, v in landed if t == target]


def _lc_run(coro):
    try:
        return _asyncio.run(_asyncio.wait_for(coro, 60))
    finally:
        _ca_dt.freeze(None)


async def _lc_boost_on(hass, entry, coord):
    coord._legionella._dhw_blocked = lambda: False
    await coord._legionella._drive_switch(True)


async def _lc_cut(hass, entry, coord, on=False):
    await _ca_pa.switch_supply(hass, entry, coord.effective_config, "switch.hp", on, "early_cutoff")


async def _lc_in_flight(write, target, wait):
    """The calls ``target`` got when an unload came ``wait`` s after ``write`` began."""
    hass, entry, coord, landed = await _lc_setup()
    coord.tasks.spawn(write(hass, entry, coord), stop=True)
    await _asyncio.sleep(wait)
    await _lc_unload(hass, entry)
    await _asyncio.sleep(_LC_SLOW_S + 0.1)
    return _lc_of(landed, target)


for _lc_name, _lc_write, _lc_target, _lc_want in (
        ("the early cut-off's switch-off", _lc_cut, "switch.hp", ["off", "on"]),
        ("the disinfection switch's turn-on", _lc_boost_on, "switch.boost", ["on", "off"])):
    _lc_got = {w: _lc_run(_lc_in_flight(_lc_write, _lc_target, w)) for w in (0.03, _LC_SLOW_S + 0.1)}
    R.check(f"{_lc_name}, out when the unload begins, lands before the hand-back; control: it ended first",
            all(v == _lc_want for v in _lc_got.values()), str(_lc_got))


_LC_MODE = _ca_pa.HOLD_KEYS["mode"]


async def _lc_late():
    """Calls sent by handlers that reach their write only after a reload's unload; and the deferred row."""
    hass, entry, coord, landed = await _lc_setup(ecl110_displace_set_topic="lc/set")
    cfg = coord.effective_config
    await _rb_or.async_arm(hass, entry, cfg, _LC_MODE)
    await _lc_unload(hass, entry, final=False)
    entry.runtime_data = coord  # what the handler still holds
    held, before = _rb_or._RECORDS[entry], len(landed)
    row = (_LC_MODE in held.armed, held.later is not None)
    await _lc_boost_on(hass, entry, coord)
    await _lc_cut(hass, entry, coord, on=True)
    await _lc_cut(hass, entry, coord)
    from heatpump_optimizer import heat_curve
    published = await heat_curve.publish(hass, entry, EntryConfig.from_mapping(cfg), 3, {})
    sent = len(landed) - before
    restored = await _rb_or.async_restore(hass, entry, cfg, "mode_off")
    kept = (_LC_MODE in held.armed, held.later is not None)
    held.closing = False  # the next setup: the same calls are taken again
    await _lc_cut(hass, entry, coord, on=True)
    return row, sent, published, restored, kept, len(landed) - before


_lc_got = _lc_run(_lc_late())
R.check("after a reload's unload a late handler sends no switch or MQTT write; control: it does once set up again",
        _lc_got[1] == 0 and not _lc_got[2] and _lc_got[5] == 1, str(_lc_got))
R.check("a late mode-off restore leaves the deferred row to the timer or the next setup",
        _lc_got[0] == (True, True) == _lc_got[4] and _lc_got[3] == 0, str(_lc_got))


async def _lc_arm_during_close():
    """An arm asked while the unload still waits for a write in flight, and one asked before it."""
    hass, entry, coord, _landed = await _lc_setup()
    cfg = coord.effective_config
    before = await _rb_or.async_arm(hass, entry, cfg, _ca_pa.CONSUMER, before=21.0)
    coord.tasks.spawn(_lc_cut(hass, entry, coord), stop=True)
    await _asyncio.sleep(0.03)
    unload = _asyncio.ensure_future(_lc_unload(hass, entry))
    await _asyncio.sleep(0.03)
    during = not unload.done() and await _rb_or.async_arm(hass, entry, cfg, _ca_pa.CONSUMER, before=21.0)
    await unload
    return before, during


_lc_got = _lc_run(_lc_arm_during_close())
R.check("nothing arms between the unload's first step and its restore; control: the same arm lands before it",
        _lc_got == (True, False), str(_lc_got))


async def _lc_mode_off():
    """The mode return is out when the optimizer is set Off, with no unload: what the slot's restore finds landed."""
    hass, entry, coord, landed = await _lc_setup(no_cooling_circuit=True)
    slot = coord.effective_config["heat_pump_mode_entity"]
    hass.states.set(slot, FakeState("Cooling", attributes={"options": ["Cooling", "Heating", "heat_dhw"]}))
    await _rb_or.async_arm(hass, entry, coord.effective_config, _LC_MODE)
    back = _asyncio.ensure_future(_lc_sh.return_heating(entry, _ca_pa.state_for(coord), coord.arbiter_inputs()))
    await _asyncio.sleep(0.03)
    early = _lc_of(landed, slot)
    await _rb_or.async_restore(hass, entry, coord.effective_config, "mode_off")
    return early, await back, _lc_of(landed, slot)


_lc_got = _lc_run(_lc_mode_off())
R.check("a mode return in flight lands before Off's restore of the row, which writes the same slot",
        _lc_got == ([], True, ["Heating", "heat_dhw"]), str(_lc_got))


async def _lc_restoring():
    """A cycle's restore is out when a reload's unload begins: what has landed as the unload returns, and later."""
    hass, entry, coord, landed = await _lc_setup()
    hass.lc_slow.add(("switch.hp", "on"))
    await _rb_or.async_arm(hass, entry, coord.effective_config, _ca_pa.SUPPLY)
    coord.tasks.spawn(_rb_or.async_restore(hass, entry, coord.effective_config, "mode_off"), stop=True)
    await _asyncio.sleep(0.03)
    await _lc_unload(hass, entry, final=False)
    over = _lc_of(landed, "switch.hp")
    await _asyncio.sleep(_LC_SLOW_S + 0.1)
    return over, _lc_of(landed, "switch.hp")


_lc_got = _lc_run(_lc_restoring())
R.check("a restore begun before the unload has landed when the unload returns, and is not sent twice",
        _lc_got == (["on"], ["on"]), str(_lc_got))


async def _lc_registry():
    """What the end does with store work, stop work and work begun after it."""
    log, entry = [], FakeEntry(entry_id="lc_reg")
    hass = FakeHass()
    hass.async_create_task = lambda coro, **_k: _asyncio.get_running_loop().create_task(coro)
    tasks = _lc_et.EntryTasks(hass, entry)

    async def _work(name, secs):
        try:
            await _asyncio.sleep(secs)
            log.append(name)
        except _asyncio.CancelledError:
            log.append(f"{name} cancelled")
            raise

    async def _landed():
        await _asyncio.sleep(0.05)
        log.append("landed")
        tasks.spawn(_work("save", 0.02))  # a save begun meanwhile is still taken
        log.append(f"stop taken {tasks.spawn(_work('late stop', 0.0), stop=True) is not None}")
    tasks.spawn(_work("load", 0.1))
    tasks.spawn(_work("search", 30.0), stop=True)
    ticked = _asyncio.ensure_future(tasks.run(_work("tick", 30.0)))
    refresh = _asyncio.ensure_future(_work("refresh", 30.0))
    await _asyncio.sleep(0)
    began = _lc_time.monotonic()
    await tasks.end(_landed(), refresh)
    over, prompt = list(log), _lc_time.monotonic() - began < 2.0
    await tasks.run(_work("late tick", 0.0))
    return over, tasks.spawn(_work("late save", 0.0)), ticked.done() and refresh.done() and prompt, log[len(over):]


_lc_got = _lc_run(_lc_registry())
R.check("an unload waits at most 5 s for work that will not end", _lc_et.END_WAIT_S == 5.0)
R.check("the end waits for the write, then cancels stop work, ticks and the refresh, and lets loads and saves finish, promptly",
        _lc_got[0][:2] == ["landed", "stop taken False"] and _lc_got[0][-2:] == ["save", "load"]
        and set(_lc_got[0][2:-2]) == {"search cancelled", "tick cancelled", "refresh cancelled"}
        and _lc_got[1:] == (None, True, []), str(_lc_got))


async def _lc_wedged(failed_setup):
    """Work that swallows every cancel: the unload and the next setup go on, and it can command nothing."""
    hass, entry, coord, landed = await _lc_setup()
    cfg, go, out = coord.effective_config, _asyncio.Event(), []

    async def _wedge():
        while not go.is_set():
            try:
                await go.wait()
            except _asyncio.CancelledError:
                pass
        out.append(await _rb_or.async_arm(hass, entry, cfg, _ca_pa.SUPPLY))
        await _lc_cut(hass, entry, coord, on=True)
    task = coord.tasks.spawn(_wedge(), stop=True)
    await _asyncio.sleep(0)
    if failed_setup:
        coord._release_failed_setup()
    else:
        await _lc_unload(hass, entry)
    await _lc_et.settled(entry)
    await _rb_or.async_setup(hass, entry, cfg)
    before = len(landed)
    armed = await _rb_or.async_arm(hass, entry, cfg, _ca_pa.SUPPLY)  # the new run's own
    go.set()
    await task
    return armed, out, len(landed) - before


from unittest import mock as _lc_mock  # noqa: E402
with _lc_mock.patch.object(_lc_et, "END_WAIT_S", 0.05):
    _lc_got = [_lc_run(_lc_wedged(f)) for f in (False, True)]
R.check("work a setup stopped waiting for arms and sends nothing, after an unload or a failed setup; control: the new run arms",
        _lc_got == [(True, [False], 0)] * 2, str(_lc_got))


async def _lc_past_bound():
    """A save past the bound, a named background start, and a failed setup's write in flight at the next setup."""
    hass, entry, coord, landed = await _lc_setup()
    names, make = [], hass.async_create_background_task
    hass.async_create_background_task = lambda coro, name, eager_start=True: names.append(name) or make(coro, name)
    coord.tasks.spawn(_asyncio.sleep(0), stop=True, background="lc")
    save = coord.tasks.spawn(_asyncio.sleep(30))
    await _asyncio.sleep(0)
    await _lc_unload(hass, entry)
    ended = save.done()
    hass, entry, coord, landed = await _lc_setup()
    coord.tasks.spawn(_lc_cut(hass, entry, coord), stop=True)
    await _asyncio.sleep(0.03)
    coord._release_failed_setup()
    early = _lc_of(landed, "switch.hp")
    with _lc_mock.patch.object(_lc_et, "END_WAIT_S", 5.0):
        await _lc_et.settled(entry)
    return names, ended, early, _lc_of(landed, "switch.hp")


with _lc_mock.patch.object(_lc_et, "END_WAIT_S", 0.05):
    _lc_got = _lc_run(_lc_past_bound())
R.check("a save still running at the bound has ended when the unload returns; background work starts under its name",
        _lc_got[:2] == (["lc"], True), str(_lc_got))
R.check("the retry of a failed setup waits for the write that setup left in flight",
        _lc_got[2:] == ([], ["off"]), str(_lc_got))


async def _lc_waiting():
    """The warnings of an unload that waits for a switch-off, and what that switch was left on."""
    hass, entry, coord, landed = await _lc_setup()
    coord.tasks.spawn(_lc_cut(hass, entry, coord), stop=True)
    await _asyncio.sleep(0.03)
    said = []
    with _lc_mock.patch.object(_rb_or._LOGGER, "warning", lambda text, *a: said.append(text % a)):
        await _lc_unload(hass, entry)
        await _asyncio.sleep(0.1)
    return said, _lc_of(landed, "switch.hp")


_lc_quiet = _lc_run(_lc_waiting())
with _lc_mock.patch.object(_lc_et, "END_WAIT_S", 0.03):
    _lc_got = _lc_run(_lc_waiting())
R.check("an unload past its bound says once what it waits for, and goes on waiting; control: a prompt answer says nothing",
        len(_lc_got[0]) == 1 and "the heat pump's power switch" in _lc_got[0][0] and _lc_got[1] == ["off", "on"]
        and _lc_quiet == ([], ["off", "on"]), str((_lc_got, _lc_quiet)))
_lc_keys = {k for k in _rb_or._FACTORIES if not k.startswith("t4400_")} | {"disinfection"}  # less an earlier section's own
_lc_named = {k: _rb_or._names([k]) for k in _lc_keys}
R.check("every writer an unload can wait for has a plain name", len(_lc_keys) == 16 and all("_" not in name for name in _lc_named.values()), str(_lc_named))


async def _lc_ended_twice():
    """What an unload callback after a whole unload starts, and what a second end cancels."""
    hass, entry, coord, _landed = await _lc_setup()
    await _lc_unload(hass, entry)
    started, late = [], _asyncio.ensure_future(_asyncio.sleep(0.05))
    make = hass.async_create_task
    hass.async_create_task = lambda coro, **_k: started.append(1) or make(coro)
    coord._release_failed_setup()
    await coord.tasks.end(_asyncio.sleep(0), late)
    await _asyncio.wait({late})
    return len(started), late.cancelled(), entry in _lc_et._LEFT


R.check("once an unload has ended the entry's work, its unload callbacks start and cancel nothing more",
        _lc_run(_lc_ended_twice()) == (0, False, False), str(_lc_run(_lc_ended_twice())))


async def _lc_failing():
    """What each held write answers and records when its call raises, or its arm is refused."""
    from heatpump_optimizer import disinfection
    hass, entry, coord, landed = await _lc_setup()
    out = {}

    async def _raise(_call):
        raise RuntimeError("no answer")
    cfg = EntryConfig.from_mapping({"heat_curve_displace_entity": "number.curve"})
    hass.states.set("number.curve", FakeState("0", attributes={"min": -9, "max": 9, "step": 1}))
    hass.services.async_register("number", "set_value", _raise)
    out["offset"] = await _lc_hc.write_displace(hass, entry, cfg, 3), _lc_hc.state_for(entry).written
    sends = len(hass.services.calls)
    out["persistent"] = await _lc_hc._write_persistent_target(hass, entry, cfg, {}, 0.0, 3.0, "ours")
    out["persistent sent"] = len(hass.services.calls) - sends
    with _lc_mock.patch.object(_rb_or, "async_arm", lambda *a, **k: _asyncio.sleep(0, False)):
        state, sends = {}, len(hass.services.calls)
        out["refused"] = await _lc_hc._write_persistent_target(hass, entry, cfg, state, 0.0, 3.0, "ours"), state
        out["offset refused"] = await _lc_hc.write_displace(hass, entry, cfg, 4)
        out["refused sent"] = len(hass.services.calls) - sends
    hass.services.async_register("select", "select_option", _raise)
    held, inp = _ca_pa.state_for(coord), coord.arbiter_inputs()
    held.written.pop("mode", None)
    out["mode"] = await _ca_pa._write(coord, inp, "mode", "heat", _ca_dt.now()), "mode" in held.written

    async def _boost(service, reads):
        switch = disinfection.DisinfectionSwitch(coord.effective_config, service, lambda _e: reads.pop(0))
        return await switch.turn_on(dhw_blocked=False), switch.owned
    out["boost fails"] = await _boost(lambda *a, **k: _raise(None), ["off", "off"])
    out["boost lands"] = await _boost(lambda *a, **k: _asyncio.sleep(0), ["off", "off", "on"])
    noted = []
    with _lc_mock.patch.object(_ca_pa.duty_ledger, "note_write", lambda *a, **k: noted.append(a[2:5])):
        await _lc_cut(hass, entry, coord)
    out["noted"] = noted
    return out


_lc_got = _lc_run(_lc_failing())
R.check("a held heat-curve write that raises answers False and records nothing written; a refused one sends nothing",
        _lc_got["offset"] == (False, None) and _lc_got["persistent"] is False and _lc_got["persistent sent"] == 1
        and _lc_got["refused"] == (False, {}) and _lc_got["offset refused"] is False
        and _lc_got["refused sent"] == 0, str(_lc_got))
R.check("a row write that raises is still owed, and a supply write that lands is noted once",
        _lc_got["mode"] == (False, False) and _lc_got["noted"] == [("supply", "switch.hp", False)], str(_lc_got))
R.check("a disinfection turn-on that raises answers False and keeps its record, as it may have arrived; control: one that lands keeps it too",
        _lc_got["boost fails"] == (False, ["switch.boost"]) and _lc_got["boost lands"] == (True, ["switch.boost"]), str(_lc_got))


async def _lc_rerun():
    """The solves run for a request made during one, the refresh left to follow, and whether a store start hands its task back."""
    _hass, _entry, coord, _landed = await _lc_setup()
    solves, going, go = [], _asyncio.Event(), _asyncio.Event()

    async def _solve(*_a):
        solves.append(1)
        going.set()
        await go.wait()
        raise RuntimeError("no plan")
    with _lc_mock.patch.object(_lc_cm, "_await_optimize", _solve):
        first = _asyncio.ensure_future(coord.async_run_optimization())
        await _asyncio.wait_for(going.wait(), 20)
        await coord.async_run_optimization()
        go.set()
        await first
    save = coord._spawn(_asyncio.sleep(0))
    await save
    return len(solves), _lc_cm.solve_gate.take_trailing(_lc_cm.solve_gate.gate_for(coord)), save.done()


_lc_got = _lc_run(_lc_rerun())
R.check("a request during a solve leaves one refresh to follow it, and a store start hands back its task", _lc_got == (1, True, True), str(_lc_got))


async def _lc_circulation():
    hass = FakeHass({"switch.circ": FakeState("on")})
    entry = FakeEntry(data={"space_circulation_pump_entity": "switch.circ"}, entry_id="lc_circ")
    await _lc_circ.command(hass, entry, entry.data, _lc_circ.SPACE, False, "probe")
    return list(zip([s for _d, s, _x in hass.services.calls], [b for b, _r in hass.services.call_flags]))


R.check("the circulation pump's write returns only once the call has landed",
        _lc_run(_lc_circulation()) == [("turn_off", True)], str(_lc_run(_lc_circulation())))


async def _lc_released():
    """An unload during a solve, a ledger read and two offer searches, then what each did after it."""
    hass, entry, coord, _landed = await _lc_setup()
    gate, heard, backfills, solving = _asyncio.Event(), [], [], _asyncio.Event()

    async def _slow_installed(_hass):
        await gate.wait()

    async def _solve(*_a):
        solving.set()
        try:
            await _asyncio.sleep(30)
        finally:
            await _asyncio.sleep(0.02)  # an executor job's unwinding

    async def _load(*_a, **_k):
        await gate.wait()
        return None
    async def _broken(*_a):
        raise RuntimeError("no plan")
    coord.async_add_listener(lambda: heard.append(coord._entry_released))
    with _lc_mock.patch.object(_lc_cm, "_await_optimize", _broken):
        await coord.async_run_optimization()
    loud = list(heard)
    await coord._async_load_ledger(lambda *_a: loud.append("backfill"))  # the constructor injects the backfill
    with _lc_mock.patch.object(_lc_so, "_external_installed", _slow_installed), \
            _lc_mock.patch.object(_lc_cm, "_await_optimize", _solve), \
            _lc_mock.patch.object(_lc_cm, "load_mapping", _load):
        before = set(coord.tasks._stop)
        _lc_so.schedule_offer_discovery(hass, entry, coord.tasks.spawn)
        hass.is_running = False
        _lc_so.schedule_offer_discovery(hass, entry, coord.tasks.spawn)
        for started in hass.bus.listeners_for("homeassistant_started"):
            started(None)
        searches = coord.tasks._stop - before
        refresh = _asyncio.ensure_future(coord.async_refresh())
        await _asyncio.wait_for(solving.wait(), 20)
        ledger = _asyncio.ensure_future(coord._async_load_ledger(lambda *_a: backfills.append(1)))
        await _asyncio.sleep(0)
        heard.clear()
        await _lc_unload(hass, entry)
        state = (len(searches), sum(not t.done() for t in searches), refresh.done(), sum(heard))
        gate.set()
        await ledger
    return state, backfills, loud


_lc_got = _lc_run(_lc_released())
R.check("an unload ends both offer searches and the running refresh, and no listener hears of the released entry; "
        "control: a loaded entry's listener hears a solve begin and end",
        _lc_got[0] == (2, 0, True, 0) and _lc_got[2][:2] == [False, False], str(_lc_got))
R.check("a ledger read that lands after the unload starts no backfill; control: a loaded entry's does",
        _lc_got[1] == [] and _lc_got[2][2:] == ["backfill"], str(_lc_got))


from collections import Counter  # noqa: E402
import json as _json  # noqa: E402
# D16-s2-01: the write half itself crosses a quarter. Step 0, 1 and 2 differ in displace, valve and frequency.
from dataclasses import replace as _wh_replace  # noqa: E402
from heatpump_optimizer import heat_curve as _wh_hc, off_restore as _wh_or  # noqa: E402
from heatpump_optimizer.const import MODE_COMFORT as _WH_COMFORT  # noqa: E402
from plants import _r11ar_key  # noqa: E402

_WH_D, _WH_V, _WH_F = [2.0, 9.0, 5.0, 5.0], [20.0, 18.0, 19.0, 19.0], {2.0: 40.0, 9.0: 60.0, 5.0: 50.0}
_WH_TAIL = ("mqtt:ecl110/displace/set", "mqtt:ecl110/command", "number.offset", "number.freq", "number.valve")


def _wh_want(step):
    return dict(zip(_WH_TAIL, (_WH_D[step],) * 3 + (_WH_F[_WH_D[step]], _WH_V[step])))


def _wh_value(service, data):
    v = (data or {}).get("value", (data or {}).get("payload"))
    if isinstance(v, str) and v.startswith("{"):
        v = _json.loads(v)["command"]["displace"]
    return {"turn_on": 1.0, "turn_off": 0.0}.get(service, None if v is None else float(v))


async def _wh_run(at=None, arm=None, *, minute=15, jumps=None, release=None, unload=False, off=False, case=None,
                  returns=False, ticks=0, start=(14, 50), **config):
    """One write half from minute 14:50 of step 0, then the minute tick to ``ticks``.

    The clock passes the quarter while the device takes the cycle's ``at``-th call, or while the ``arm``-th
    restore is saved; ``jumps`` maps a call to the minute it lasts to, the tick running beside it. ``returns``
    plans step 0's values again from step 2, the pump off in step 1. Returns
    ([minute, output, value] per send, the sends of the cycle, the outputs sent after the release).
    """
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data={**_r11ar_config(), **config}, entry_id=f"wh_{next(_R11AR_IDS)}"))
    c._mode, held = _PA_AUTO, _ca_pa.state_for(c)
    on = [True, not (off or returns)] + [not off] * 2
    d, v = (s[:2] + s[:1] * 2 if returns else s for s in (_WH_D, _WH_V))
    plan = _wh_replace(_r11ar_plan("ssss"), displace_schedule=d, valve_target_schedule=v,
                       heat_pump_on_schedule=on, power_schedule=[1.5 if o else 0.0 for o in on])
    learners_of(c).freq_map.recommend = lambda *_a, **_k: _WH_F.get((c._current_action or {}).get("displace_value"), 40.0)
    sent, after, down, n, inner, real_arm = [], [], [], Counter(), hass.services.async_call, _wh_or.async_arm

    def _minute():
        return (_ca_dt.now() - _R11AR_T0).total_seconds() / 60

    async def _tick():
        if held.wiring is not None and not c._entry_released:
            await _step_pass.supply_tick(held, held.wiring)

    async def _call(domain, service, data=None, **kw):
        n["call"] += 1
        i, row = n["call"], len(sent)
        sent.append((_minute(), _r11ar_key(data), _wh_value(service, data)))
        if c._entry_released and _asyncio.current_task() not in down:
            after.append(_r11ar_key(data))
        if i == at:
            _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=minute, seconds=1))
        while _minute() < (jumps or {}).get(i, 0):
            _ca_dt.freeze((_ca_dt.now() + timedelta(minutes=1)).replace(second=1, microsecond=0))
            await _tick()
        if i == release and unload:
            down.append(_asyncio.create_task(c.async_shutdown()))
            for _ in range(50):
                await _asyncio.sleep(0)
        elif i == release:
            c._entry_released = True
        out = await inner(domain, service, data, **kw)
        if jumps:  # an output stands from the instant its call returned
            sent[row] = (_minute(), *sent[row][1:])
            _r11ar_settle(hass)
        return out

    async def _arm(*args, **kw):
        n["arm"] += 1
        if n["arm"] == arm:
            _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=15, seconds=1))
        return await real_arm(*args, **kw)

    hass.services.async_call, _wh_or.async_arm = _call, _arm
    try:
        _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=14, seconds=50))
        c._optimization_result = plan
        c._last_optimization = _ca_dt.now() - timedelta(hours=9 if case == "stale" else 0)
        c._cut_action()
        if case == "experiment":
            _ca_boost.adopt_plan(c, {**c._current_action, "mode": "system_identification"})
        elif case == "comfort":
            c._mode = _WH_COMFORT
        held.supply = (_R11AR_T0, True)
        _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=start[0], seconds=start[1]))
        await c._actuate_plan()
        cycle = list(sent)
        if down:
            await _asyncio.wait_for(down[0], 10)
        _r11ar_settle(hass)
        while (m := int(_minute()) + 1) < ticks:
            _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=m, seconds=1))
            c._last_optimization = _ca_dt.now()
            await _tick()
            _r11ar_settle(hass)
    finally:
        _wh_or.async_arm = real_arm
    return sent, cycle, after


def _wh_stale(cycle):
    """The outputs sent in step 1 with step 0's value."""
    return [k for m, k, v in cycle if m >= 15 and k in _WH_TAIL and v == _wh_want(0)[k]]


def _wh_first(sent, key, value):
    return next((round(m) for m, k, v in sent if (k, v) == (key, value)), None)


_wh_never, _wh_before = _as(_wh_run, ticks=30), _as(_wh_run, start=(15, 1), ticks=30)
_wh_calls = [(k, v) for _m, k, v in _wh_never[1]]
R.check(
    "D16-s2-01 null: with no quarter during the write half the cycle sends its ten calls once, each output on the one "
    "step's value; a quarter before it leaves the step's outputs to the tick, which sends them once within the minute",
    [(k, v) for _m, k, v in _wh_never[1] if k in _WH_TAIL] == [*_wh_want(0).items()] and len(_wh_never[1]) == 10
    and [k for _m, k, _v in _wh_before[1] if k in _WH_TAIL] == []
    and [(round(m), k, v) for m, k, v in _wh_before[0] if k in _WH_TAIL and m < 17]
    == [(16, k, 3.0 if k == "number.offset" else v) for k, v in _wh_want(1).items()],
    f"{_wh_never[1]} {_wh_before[1]}",
)
R.check("null: the tick that retries the frequency each minute repeats no topic: one send in each step",
        Counter(k for _m, k, _v in _wh_never[0])["mqtt:ecl110/displace/set"] == 2, f"{_wh_never[0]}")
_wh_one = _as(_wh_run, 1, ticks=30)
R.check("D16-s2-01: a quarter that begins during the cycle's first call leaves no output on the ended step's value",
        _wh_stale(_wh_one[1]) == [], f"{_wh_one[1]}")
R.check("D16-s2-01: ... and the frequency of the new step goes out within the minute, not five minutes behind a stale one",
        _wh_first(_wh_one[0], "number.freq", 60.0) == 16, f"{_wh_one[0]}")
_wh_each = {(w, i): _wh_stale(_as(_wh_run, **{w: i})[1]) for w, count in (("at", 10), ("arm", 8)) for i in range(1, count + 1)}
R.check("D16-s2-01: the same in each of the cycle's ten calls, and while any of its restores is saved",
        not any(_wh_each.values()), str({k: v for k, v in _wh_each.items() if v}))
_wh_twice = {i: _as(_wh_run, i, ticks=30) for i in range(1, 11)}
_wh_sets = {i: [(round(m), v) for m, k, v in r[0] if k == "mqtt:ecl110/displace/set"] for i, r in _wh_twice.items()}
R.check("D16-s2-01: the tick corrects the writers ahead of the boundary within the minute, once; a writer past it sends nothing",
        [_wh_sets[i] for i in range(1, 11)] == [[(16, 9.0)]] * 4 + [[(15, 2.0), (16, 9.0)]] * 6,
        str(_wh_sets))
_wh_off = _as(_wh_run, 4, off=True, ticks=30)
R.check("an off of the step that begins during the supply switch's own call is sent in that step (found in design)",
        _wh_first(_wh_off[0], "switch.hp", 0.0) == 16, f"{_wh_off[0]}")

#: Two quarters begin inside one write half, in call i and in call j. Each cell counts output-minutes 16 to 44 with a
#: topic, the frequency or the valve on another step's value, before run_writers. The offset is slewed, so not counted.
_WH_CELLS = {
    5: {6: 22, 7: 36, 8: 32, 9: 46, 10: 60, 11: 64},
    6: {7: 36, 8: 32, 9: 46, 10: 60, 11: 64, 12: 50},
    7: {8: 32, 9: 46, 10: 60, 11: 64, 12: 50, 13: 36},
    8: {9: 46, 10: 60, 11: 64, 12: 50, 13: 36},
    9: {10: 60, 11: 64, 12: 50, 13: 36, 14: 32},
    10: {11: 64, 12: 50, 13: 36, 14: 32},
}


def _wh_wrong(i, j):
    sent = _as(_wh_run, jumps={i: 15, j: 30}, ticks=60)[0]
    total = 0
    for key in set(_WH_TAIL) - {"number.offset"}:
        for m in range(16, 45):
            stood = [v for at, k, v in sent if k == key and round(at, 1) <= m]
            total += bool(stood) and stood[-1] != _wh_want(m // 15)[key]
    return total


_wh_two = {(i, j): (_wh_wrong(i, j), was) for i, row in _WH_CELLS.items() for j, was in row.items()}
R.check("D16-s2-01: with a boundary in each pass no pair of calls leaves an output wrong for longer than before",
        len(_wh_two) == 32 and all(now <= was for now, was in _wh_two.values()),
        str({k: v for k, v in _wh_two.items() if v[0] > v[1]}))
R.check("D16-s2-01: ... and over the 32 pairs the wrong output-minutes fall below the 1516 they were",
        sum(now for now, _was in _wh_two.values()) < 1516 == sum(was for _now, was in _wh_two.values()),
        str(sum(now for now, _was in _wh_two.values())))

_WH_ALL = {**_wh_want(0), "switch.hp": 1.0}


def _wh_back(call, **setup):
    """Outputs not on step 0's value at the end of step 2, which plans it again, where ``call`` of the run lasts to minute 30."""
    stood = {k: v for _m, k, v in _as(_wh_run, returns=True, jumps={call: 30}, ticks=45, **setup)[0]}
    return {k: stood[k] for k, v in _WH_ALL.items() if k in stood and stood[k] != v}


_WH_ARMS = {"both topics": {}, "set topic": {"ecl110_command_topic": ""}, "JSON topic": {"ecl110_displace_set_topic": ""},
            "topics, no entity": {"heat_curve_displace_entity": None}}
_wh_backs = {(name, i): _wh_back(i, **setup) for name, setup in _WH_ARMS.items()
             for i in (99, *range(10, 13 if setup else 21))}
R.check("a value that returns: a call that lasts through the step between leaves no output on that step's value, whichever "
        "of the tick's calls it is and whichever arms are configured; null: no slow call",
        not any(_wh_backs.values()), str({k: v for k, v in _wh_backs.items() if v}))


async def _wh_refused(landed):
    """Displaces 2, 9, 2, 2 at boundaries where the 9 reaches the first topic only, or both: what the first topic took."""
    hass = FakeHass({})
    c, real = _rb_coord(ecl110_displace_set_topic="ecl/set", ecl110_command_topic="ecl/cmd"), hass.services.async_call

    async def _call(domain, service, data=None, **kw):
        if data["topic"] == "ecl/cmd" and '"displace": 9' in data["payload"] and not landed:
            raise RuntimeError("broker")
        return await real(domain, service, data, **kw)
    c.hass, hass.services.async_call = hass, _call
    for value in (2.0, 9.0, 2.0, 2.0):
        await c.async_publish_ecl110_command(value, True, boundary=True)
    return [d["payload"] for _d, _s, d in hass.services.calls if d["topic"] == "ecl/set"]


R.check("a displace one topic refused is not in force on the other: the value before it is sent again when it returns, "
        "and once; null: the same where both took it",
        [_as(_wh_refused, landed) for landed in (False, True)] == [["2", "9", "2"]] * 2,
        str([_as(_wh_refused, landed) for landed in (False, True)]))

_wh_rel = {(i, at): _as(_wh_run, at, release=i)[2] for i in range(1, 11) for at in (i, None)}
R.check("a release in any call, at a boundary or not, is followed by no send of the tail",
        not any(set(v) & {*_WH_TAIL, "switch.vvc"} for v in _wh_rel.values()), str(_wh_rel))
_wh_down = {(i, at): _as(_wh_run, at, release=i, unload=True)[2] for i in range(1, 11) for at in (i, None)}
R.check("an unload begun in any call, at a boundary or not, is followed by no send at all but its own hand-back",
        not any(_wh_down.values()), str(_wh_down))

_wh_gate = {case: [[(k, v) for _m, k, v in _as(_wh_run, at, case=case)[1]] for at in (None, *range(1, 11))]
            for case in ("experiment", "comfort", "stale")}
R.check("null: during an experiment, in a mode with no plan and on a stale plan a boundary re-cuts nothing: the calls "
        "are those of a cycle inside one step",
        all(runs[0] and all(r == runs[0] for r in runs) for runs in _wh_gate.values()), str(_wh_gate))

#: D12: the re-cut asks the plan, not the plant, and an output not configured is sent nothing in either pass.
_WH_SETUPS = {
    "two zones": {"two_zone_enabled": True}, "one zone": {"two_zone_enabled": False},
    "no hot water": {"dhw_enabled": False}, "no heat meter": {"heat_meter_power_entity": None},
    "observe": {"freq_control_mode": "observe"}, "no switch": {"heat_pump_switch_entity": None},
    "no frequency": {"compressor_freq_entity": None}, "no valve": {"mixing_valve_mode": "none"},
    "no curve entity": {"heat_curve_displace_entity": None}, "no topics": {"ecl110_displace_set_topic": "", "ecl110_command_topic": ""},
}
_wh_setups = {}
for _wh_name, _wh_cfg in _WH_SETUPS.items():
    _wh_null = [k for _m, k, _v in _as(_wh_run, **_wh_cfg)[1]]
    _wh_got = [_as(_wh_run, at, **_wh_cfg)[1] for at in range(1, len(_wh_null) + 1)]
    _wh_setups[_wh_name] = (sum(len(_wh_stale(r)) for r in _wh_got), {k for r in _wh_got for _m, k, _v in r} - set(_wh_null))
R.check("D16-s2-01 over the setups: no stale send in any call, and none to an output the setup does not have",
        all(v == (0, set()) for v in _wh_setups.values()), str(_wh_setups))


async def _wh_answers():
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=_r11ar_config(), entry_id=f"wh_{next(_R11AR_IDS)}"))
    c._mode, c._optimization_result = _PA_AUTO, _r11ar_plan("ssss")
    _ca_dt.freeze(_R11AR_T0)
    c._last_optimization = _ca_dt.now()
    c._cut_action()
    answers = [await c._legionella.follower.async_follow(), await c.async_publish_current_action()]
    sent = len(c.hass.services.calls)
    return [*answers, await c._async_drive_pumps()], sent


R.check("where every write lands the follower, the topics and the pumps owe the tick nothing",
        not any(_as(_wh_answers)[0]), str(_as(_wh_answers)))
R.check("a publish outside the tail (a mode change, the peak guard) asks no step and is sent on both topics",
        _as(_wh_answers)[1] == 2, str(_as(_wh_answers)))


async def _wh_held():
    data = {**_r11ar_config(), "compressor_freq_entity": None}  # with one the plan writes the power itself
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=data, entry_id=f"wh_{next(_R11AR_IDS)}"))
    c._mode, c._optimization_result = _PA_AUTO, _r11ar_plan("ssss")
    _ca_dt.freeze(_R11AR_T0)
    c._last_optimization = _ca_dt.now()
    before = _ca_pa.flow_command(c)
    c._cut_action()
    await c._actuate_plan()
    sent = [d["value"] for _d, _s, d in c.hass.services.calls if _r11ar_key(d) == "number.water_set"]
    return before, sent, getattr(_ca_pa.flow_command(c), "written_c", None)


R.check("the held flow set-point is the one the cycle sent; null: before a write there is none",
        (lambda before, sent, held: before is None and sent == [held])(*_as(_wh_held)), str(_as(_wh_held)))


async def _wh_ahead(ends):
    """The persistent arm: the step ends while its record, written ahead, is saved, or does not."""
    hass, running, stored = _r11ar_hass(), [True], []
    entry = FakeEntry(data={**_r11ar_config(), "heat_curve_target_kind": "persistent"}, entry_id=f"wh_{next(_R11AR_IDS)}")
    real = _wh_or.async_save_state

    async def _save(*args):
        running[0] = not ends
        await real(*args)
        stored[:] = sorted(_wh_or.consumer_state(entry, _wh_hc.CONSUMER))
    with _lc_mock.patch.object(_wh_or, "async_save_state", _save):
        out = await _wh_hc.write_persistent(hass, entry, EntryConfig.from_mapping(entry.data), 2, lambda: running[0])
    return out, len(hass.services.calls), sorted(set(stored) - {"day", "misses", "previous", "written_at"}), _wh_hc.state_for(entry).send_failed


R.check("a persistent curve write whose step ends while its record is saved sends nothing, stores the record before it "
        "again and stays owed; null: with the step running it is sent and recorded",
        (_as(_wh_ahead, True), _as(_wh_ahead, False))
        == ((False, 0, ["entity_id"], True), (True, 1, ["count", "entity_id", "written"], False)),
        f"{_as(_wh_ahead, True)} {_as(_wh_ahead, False)}")


async def _wh_raised(prior):
    """The record after a call that never reached the entity, and how often it was saved."""
    hass, saves = _r11ar_hass(), []
    entry = FakeEntry(data={**_r11ar_config(), "heat_curve_target_kind": "persistent"}, entry_id=f"wh_{next(_R11AR_IDS)}")
    state = await _wh_or.async_consumer_state(hass, entry, _wh_hc.CONSUMER)
    state.update(prior, entity_id="number.offset")

    async def _save(*_a):
        saves.append(state["misses"])

    async def _send(*_a):
        return False
    with _lc_mock.patch.object(_wh_or, "async_save_state", _save), _lc_mock.patch.object(_wh_hc, "_send", _send):
        return await _wh_hc.write_persistent(hass, entry, EntryConfig.from_mapping(entry.data), 2), saves


R.check("a persistent write that never reached the entity is no miss: the count before it is saved again",
        [_as(_wh_raised, prior) for prior in ({"misses": 1}, {})] == [(False, [0, 1]), (False, [0, 0])],
        str([_as(_wh_raised, prior) for prior in ({"misses": 1}, {})]))


async def _wh_topics(asks):
    """Both topics where the step runs for the first ``asks`` questions."""
    hass, left = FakeHass({}), iter([True] * asks)
    out = await _wh_hc.publish_ecl110_topics(hass, "ecl/set", "ecl/cmd", 0, False, 1, {}, lambda: next(left, False))
    return out, [data["topic"] for _d, _s, data in hass.services.calls]


R.check("a displace whose step ends between its two topics is not taken as sent; null: inside the step it is, on both",
        [_as(_wh_topics, n) for n in (0, 1, 2)] == [(False, []), (False, ["ecl/set"]), (True, ["ecl/set", "ecl/cmd"])],
        str([_as(_wh_topics, n) for n in (0, 1, 2)]))


async def _wh_loop(answers, lasts=()):
    """``run_writers`` over writers that answer ``answers``; the n-th write lasts to minute ``lasts[n]``."""
    held, ran = _ca_pa.ArbiterState(), []
    inp = SimpleNamespace(entry_released=False, mode=_PA_AUTO, plan_stale=False, plan=_r11ar_plan("ssssssss"), action={})

    def _writer(answer):
        async def _write():
            if len(ran) < len(lasts):
                _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=lasts[len(ran)]))
            ran.append(answer)
            return answer
        return _write
    _ca_dt.freeze(_R11AR_T0)
    _ca_pa.stamp_step(held, _ca_dt.now())
    return await _step_pass.run_writers(held, lambda: inp, [_writer(a) for a in answers]), len(ran)


_wh_loops = [_as(_wh_loop, *args) for args in (
    ((None, None),), ((True, None),), ((None, True),), ((None, None), (1, 14)), ((None, None), (16,)), ((None, None), (1, 16)))]
R.check("run_writers: the writers run once; a write owed is answered whichever writer owes it, and so is a step any write "
        "outlasts, which the tick then cuts; null: writes that end inside the step owe nothing",
        _wh_loops == [(False, 2), (True, 2), (True, 2), (False, 2), (True, 2), (True, 2)], str(_wh_loops))


async def _lc_steady():
    """The steady what-if's answer to a timeout and to a failure in its reference days."""
    _hass, _entry, coord, _landed = await _lc_setup()
    coord._optimization_result, out = _r11ar_plan("ssssssss"), []

    async def _optimize(*_a):
        return SimpleNamespace()
    for err in (_lc_cm.ProcessWorkerTimeout("late"), RuntimeError("broken")):
        async def _off_loop(_h, fn, *_a, err=err):
            raise err
        with _lc_mock.patch.object(_lc_cm, "_await_optimize", _optimize), \
                _lc_mock.patch.object(_lc_cm, "_await_off_loop", _off_loop):
            out.append((await coord.async_simulate({"max_power_kw": 3.0}, limited=False, steady=True)).get("error"))
    return out


R.check("a steady what-if whose reference days time out or fail answers with the error",
        _lc_run(_lc_steady()) == ["late", "broken"], str(_lc_run(_lc_steady())))

# R12-NZONE-CYCLE-SURFACE part 1: the comfort rails and the early cut-off hold every zone group to its own floor.
from dataclasses import replace as _zr_replace  # noqa: E402
from unittest import mock as _zr_mock  # noqa: E402

from heatpump_optimizer import coordinator as _zr_cm  # noqa: E402
from heatpump_optimizer import early_cutoff as _zr_ec  # noqa: E402
from heatpump_optimizer import zone_groups as _zr_zg  # noqa: E402
from heatpump_optimizer.away import AwayState as _ZrAway  # noqa: E402

_ZR_NOW = datetime(2026, 1, 15, 12, 5, tzinfo=UTC)  # a Thursday
_ZR_WARM = (21.5, 21.5, 14.5)
_ZR_MARGIN = _zr_cm.pump_schedule.SPACE_PUMP_FLOOR_MARGIN_C
#: A floor-heated group on the house's figures, a radiator group with a lower band, and a store.
_ZR_THREE = (
    _zr_zg.ZoneGroupSpec("a", "Ground floor", emitter_share=0.6, emitter_kind="slab", slab_mass_kwh_per_k=6.0, slab_transfer_kw_per_k=1.0),
    _zr_zg.ZoneGroupSpec("b", "Bedrooms", emitter_share=0.4, comfort_day_c=19.0, comfort_night_c=18.0, comfort_min_c=17.0, comfort_max_c=22.0),
    _zr_zg.ZoneGroupSpec("c", "Store", emitter_share=0.0, comfort_day_c=14.0, comfort_night_c=14.0, comfort_min_c=5.0, comfort_max_c=20.0))


def _zr_coord(groups, zones=None, room=21.5, **more):
    """A cycle's coordinator at noon with ``groups`` at the temperatures ``zones``; the pump on for an hour."""
    data = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "target_temperature": 21.0,
            "min_temperature": 19.0, "dhw_enabled": False, "heat_pump_switch_entity": "switch.hp", "room_temperature_entities": ["sensor.r"],
            "house_heat_loss_coefficient": 0.2, **({"zone_groups": _zr_zg.serialize_zone_groups(groups)} if groups else {}), **more}
    coord = _zr_cm.HeatPumpOptimizerCoordinator(FakeHass({
        "switch.hp": FakeState("on", last_updated=_ZR_NOW - timedelta(hours=1))}), FakeEntry(entry_id=f"zr{next(_R11AR_IDS)}", data=data))
    state = coord._ctx._current_state
    state.room_temperature, state.outdoor_temperature, state.zone_temperatures = room, 5.0, zones
    return coord


def _zr_pump(coord):
    """Whether an idle plan's rails keep the space pump on."""
    seen = []

    async def _command(_hass, _entry, _config, channel, on, _reason):
        seen.append(on)
    coord._current_action = {"heat_pump_on": False}
    with _zr_mock.patch.object(_zr_cm, "_space_pump_to_drive", lambda _c: "switch.space"), \
            _zr_mock.patch.object(_zr_cm.circulation, "command", _command), \
            _zr_mock.patch.object(_zr_cm.pump_schedule, "plan_commands_heat", lambda *_a: (False, False)):
        _asyncio.run(coord._async_drive_pumps())
    return seen == [True]


def _zr_pin(coord):
    """Whether safety releases a pin that holds space heating off in comfort mode."""
    out = []
    coord._mode, judged = "comfort", SimpleNamespace(judge_now=lambda *a: out.append(_ZrPlan.judge_now(held, *a)))
    held = SimpleNamespace(channel_pins=lambda channel, _starts, _step: [False] if channel == "space" else None)
    coord._manual_override = judged
    with _zr_mock.patch.object(_zr_cm, "apply_fixed_pin", lambda row, *_a: row), \
            _zr_mock.patch.object(coord, "_get_current_price", lambda: 1.0):
        coord._fixed_mode_action()
    return bool(held.released_space)


def _zr_planned(coord, plan=21.0):
    """``coord`` on a plan that heats and expects ``plan``: the first group's figure where there are groups."""
    t0, steps = _ZR_NOW - timedelta(minutes=5), range(8)
    coord._optimization_result = SimpleNamespace(
        timestamps=[t0 + timedelta(minutes=15 * i) for i in steps], power_schedule=[1.5 for _ in steps], dhw_power_schedule=[0.0 for _ in steps],
        room_temp_trajectory=[25.0 if coord._ctx._thermal_params.zone_groups else plan] * 9, sensor_trajectory=lambda _two: [plan] * 9)
    return coord


def _zr_cut(coord, room, plan=21.0):
    """What one reading of the indoor thermometer does: ``cut``, or the reason the pump is held on."""
    _zr_planned(coord, plan)
    held = _zr_ec.CutoffState(cycle_end=_ZR_NOW + timedelta(minutes=25))
    with _zr_mock.patch.object(_zr_ec, "_exempt", lambda *_a: None):
        _zr_ec.on_room_event(held, _zr_ec.CutoffInputs(
            coord.arbiter_inputs, _ca_boost.held_for(coord), coord.entry, lambda coro, **_k: coro.close()),
            SimpleNamespace(data={"new_state": FakeState(str(room), unit="°C")}))
    return "cut" if held.cut_this_cycle else held.last_held


from heatpump_optimizer.manual_plan import ManualOverride as _ZrPlan  # noqa: E402
def _zr_named(call):
    """What ``call`` returns, or the name of what it raises."""
    try:
        return call()
    except Exception as err:  # noqa: BLE001 - the name is the result
        return type(err).__name__


_ca_dt.freeze(_ZR_NOW)
_zr_figures = [[_zr_named(call) for call in (
    lambda: [floor for _air, floor in c._floor_rails(_ZR_NOW)], lambda: round(c._space_demand_kw(), 6),
    lambda: _zr_ec.threshold(c.arbiter_inputs(), _ZR_NOW))] for c in (_zr_planned(_zr_coord(())), _zr_planned(_zr_coord(_ZR_THREE, _ZR_WARM)))]
_zr_figures.append(_zr_named(lambda: _zr_ec._planned_room(None, _ZR_NOW, True)))
R.check("a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold",
        _zr_figures == [[[19.0], 3.3, 21.5], [[19.0, 17.0], 3.3, 21.5], []], str(_zr_figures))
_zr_rails = {name: (coord._guard_floor_hold(), _zr_pump(coord), _zr_pin(coord)) for name, coord in (
    (name, _zr_coord(groups, zones)) for name, groups, zones in (
        ("all warm", _ZR_THREE, _ZR_WARM), ("the second under its own floor", _ZR_THREE, (21.5, 16.5, 14.5)),
        ("the second over its own floor, under the house's", _ZR_THREE, (21.5, 18.0, 14.5)),
        ("the second at its own floor", _ZR_THREE, (21.5, 17.0, 14.5)), ("the second 0.3 over it", _ZR_THREE, (21.5, 17.0 + _ZR_MARGIN, 14.5)),
        ("the store at 3", _ZR_THREE, (21.5, 21.5, 3.0)), ("the first under the house's floor", _ZR_THREE, (18.5, 21.5, 14.5))))}
R.check("with three groups the power guard, the space pump and a comfort pin each see the group under its own floor; "
        "a cold store no emitter heats asks for nothing",
        _zr_rails == {"all warm": (False,) * 3, "the second under its own floor": (True,) * 3,
                      "the second over its own floor, under the house's": (False,) * 3, "the store at 3": (False,) * 3,
                      "the second at its own floor": (False, True, False), "the second 0.3 over it": (False,) * 3, "the first under the house's floor": (True,) * 3}, str(_zr_rails))
_ZR_HALL, _ZR_BATH = _bf_za.ZoneAnswer("Hall", day_c=18.0, night_c=17.0), _bf_za.ZoneAnswer("Bath", day_c=23.0)


def _zr_form(hall, bath):
    """(power guard, space pump, comfort pin) of a house whose two zones the options form stored, floors 16.5 and 22.5."""
    coord = _zr_coord((), (hall, bath), room=hall, zone_groups=_bf_form(_ZR_HALL, _ZR_BATH))
    return coord._guard_floor_hold(), _zr_pump(coord), _zr_pin(coord)


_zr_formed = {name: _zr_form(*temps) for name, temps in {
    "both over their own floors, the hall under the house's": (17.0, 23.0), "the hall at its own floor": (16.5, 23.0),
    "the hall under its own floor": (16.4, 23.0), "the bath under its own floor, over the house's": (17.0, 22.4),
    "the bath 0.2 over it": (17.0, 22.7), "the bath 0.3 over it": (17.0, 22.5 + _ZR_MARGIN)}.items()}
R.check("zones from the options form: the power guard, the space pump and a comfort pin hold each to the floor the plan gives it, "
        "not to the house's",
        _zr_formed == {"both over their own floors, the hall under the house's": (False,) * 3, "the hall at its own floor": (False, True, False),
                       "the hall under its own floor": (True,) * 3, "the bath under its own floor, over the house's": (True,) * 3,
                       "the bath 0.2 over it": (False, True, False), "the bath 0.3 over it": (False,) * 3}, str(_zr_formed))
_zr_solved = _zr_coord((), (17.0, 14.0, 21.0), zone_groups=_bf_form(
    _ZR_HALL, _bf_za.ZoneAnswer("Store", emitter="none", day_c=12.0), _bf_za.ZoneAnswer("Living")))
_zr_plan_floors = tuple(own.min_temp for own in _zr_ec.zone_configs(_zr_solved._solve_hubs(96)[0]))
R.check("the floors in force are the plan's own, zone by zone, an unheated one's included",
        _zr_solved.comfort_floors_c(_ZR_NOW) == _zr_plan_floors == (16.5, 11.5, 19.0),
        str((_zr_solved.comfort_floors_c(_ZR_NOW), _zr_plan_floors)))
_zr_roomed = tuple(_zr_replace(g, rooms=(f"sensor.{g.group_id}1", f"sensor.{g.group_id}2")) for g in _ZR_THREE)


def _zr_room(**temps):
    """(space pump, power guard) with every group warm and the listed rooms at ``temps``, None unread."""
    coord = _zr_coord(_zr_roomed, _ZR_WARM)
    _zr_cm.rooms.record(coord, [_zr_cm.rooms.RoomReading(f"sensor.{name}", c, problem=None if c else "stale") for name, c in temps.items()])
    return _zr_pump(coord), coord._guard_floor_hold()


_zr_listed = {name: _zr_room(**temps) for name, temps in (
    ("under its group's floor", {"b1": 16.5, "b2": 21.0}), ("over its group's floor, under the house's", {"b1": 18.0}),
    ("a store's room", {"c1": 3.0}), ("in no group", {"x": 10.0}), ("unread", {"b1": None}), ("under the house's, in the first group", {"a2": 18.0}))}
R.check("a listed room is held to its own group's floor by the space pump alone; one in no group, or in a store, to none",
        _zr_listed == {"under its group's floor": (True, False), "over its group's floor, under the house's": (False, False), "a store's room": (False, False),
                       "in no group": (False, False), "unread": (False, False), "under the house's, in the first group": (True, False)}, str(_zr_listed))
_zr_one = _zr_zg.ZoneGroupSpec("a", "House")
_zr_same = {room: [(c._guard_floor_hold(), _zr_pump(c), _zr_pin(c), _zr_cut(c, 21.6), _zr_cut(c, 21.4)) for c in (
    _zr_coord((), room=room), _zr_coord((_zr_one,), (room,), room=room))] for room in (18.9, 19.0, 19.2, 21.5)}
R.check("null control: one group on the house's figures is the house without groups, for the rails and the cut",
        all(none == one for none, one in _zr_same.values()) and [v[0][0] for v in _zr_same.values()] == [True, False, False, False]
        and [v[0][3:] for v in _zr_same.values()] == [("cut", None)] * 4, str(_zr_same))
_zr_two = {(room, low): (c._guard_floor_hold(), _zr_cut(c, 22.0)) for room, low in ((21.5, 21.5), (21.5, 18.5), (18.5, 21.5), (21.5, 20.0))
           for c in [_zr_coord((), room=room, two_zone_mode="on")]
           for _set in [setattr(c._ctx._current_state, "upper_floor_temperature", room), setattr(c._ctx._current_state, "lower_floor_temperature", low)][:1]}
R.check("null control: two floors without groups keep the house's one floor and the lower floor's own hold",
        _zr_two == {(21.5, 21.5): (False, "cut"), (21.5, 18.5): (True, "zone_cold"), (18.5, 21.5): (True, "cut"),
                    (21.5, 20.0): (False, "zone_cold")}, str(_zr_two))

_zr_away = _zr_coord(_ZR_THREE, _ZR_WARM)
_zr_floors = []
for _zr_state in (_ZrAway(), _ZrAway(active=True, hours_until_return=48.0, target_temperature=16.0, setback_temperature=16.0)):
    _zr_away._away_state = _zr_state
    _zr_floors.append([floor for _air, floor in _zr_away._floor_rails(_ZR_NOW)])
R.check("each heated group's rail is its own floor, and away lowers it to the away target, never raises it",
        _zr_floors == [[19.0, 17.0], [16.0, 16.0]], str(_zr_floors))

_zr_first_cold = tuple(_zr_replace(g, emitter_share=e) for g, e in zip(_ZR_THREE, (0.0, 0.5, 0.5)))
_zr_cuts = {name: _zr_cut(_zr_coord(groups, zones), room) for name, groups, zones, room in (
    ("all warm", _ZR_THREE, _ZR_WARM, 21.6), ("not past the first group's target", _ZR_THREE, _ZR_WARM, 21.4),
    ("the second under its own target", _ZR_THREE, (21.5, 18.9, 14.5), 21.6), ("the second at its own target", _ZR_THREE, (21.5, 19.0, 14.5), 21.6),
    ("the store under its target", _ZR_THREE, (21.5, 21.5, 3.0), 21.6),
    ("the first without emitter, the second cold", _zr_first_cold, (21.5, 18.0, 14.5), 21.6),
    ("the first itself cold", _ZR_THREE, (18.0, 21.5, 14.5), 21.6),
    ("the first on its own target", (_zr_replace(_ZR_THREE[1], group_id="a"), *_ZR_THREE[2:]), (19.5, 14.5), 21.1))}
R.check("the cut listens to the first group's target; any other heated group under its own target holds it, a store does not",
        _zr_cuts == {"all warm": "cut", "not past the first group's target": None, "the second under its own target": "zone_cold",
                     "the second at its own target": "cut", "the store under its target": "cut",
                     "the first without emitter, the second cold": "zone_cold", "the first itself cold": "cut",
                     "the first on its own target": None}
        and _zr_cut(_zr_coord((_zr_replace(_ZR_THREE[1], group_id="a"),), (19.5,)), 19.6, plan=19.0) == "cut"
        and _zr_ec._planned_room(None, _ZR_NOW, True) == [], str(_zr_cuts))
_ZR_CELLAR = (_zr_replace(_ZR_THREE[1], group_id="a", label="Cellar", comfort_day_c=16.0, comfort_night_c=16.0, comfort_min_c=12.0, sensor_entity="sensor.cellar"),
              _zr_replace(_ZR_THREE[0], group_id="b", label="Living room"))


def _zr_heard(coord, *readings, then=()):
    """The thermometers a cycle's cut-off listens to, and what each of ``readings``, ``(entity, room)``, does on a record of
    its own; with ``then``, what it listens to once these are the groups."""
    out = []
    for entity, room in readings or (("none", 0.0),):
        held, coord.hass.state_listeners = _zr_ec.CutoffState(), []
        _zr_planned(coord, 15.0)
        for groups in ((), then) if then else ((),):
            if groups:
                coord._ctx._thermal_params.zone_groups = groups
            _asyncio.run(_zr_ec.arm(held, coord.arbiter_inputs, _ca_boost.held_for(coord), lambda _f: None, _ZR_NOW, entry=coord.entry, spawn=lambda coro, **_k: coro.close()))
        with _zr_mock.patch.object(_zr_ec, "_exempt", lambda *_a: None):
            for ids, action in list(coord.hass.state_listeners):
                if entity in ids:
                    action(SimpleNamespace(data={"new_state": FakeState(str(room), unit="°C") if entity.startswith("sensor.") else FakeState(
                        "heat", attributes={"current_temperature": room, "temperature": 21.0})}))
        out.append("cut" if held.cut_this_cycle else held.last_held)
    return [ids for ids, _action in coord.hass.state_listeners], out


_zr_bare, _zr_lone = (_zr_replace(_ZR_CELLAR[0], sensor_entity=None), _ZR_CELLAR[1]), {"indoor_temp_entity": None}
_zr_ears = [
    _zr_heard(_zr_coord(_ZR_CELLAR, (15.9, 21.5)), ("sensor.cellar", 16.6), ("sensor.cellar", 13.0), ("sensor.indoor", 21.2)),
    _zr_heard(_zr_coord(_zr_bare, (15.9, 21.5)), ("sensor.indoor", 16.6)),
    _zr_heard(_zr_coord(_ZR_CELLAR, (15.9, 21.5), **_zr_lone), ("sensor.cellar", 16.6)),
    _zr_heard(_zr_coord(_zr_bare, (15.9, 21.5), **_zr_lone)), _zr_heard(_zr_coord(()), ("sensor.indoor", 21.6))]
R.check("the cut-off listens to the first group's own thermometer, with or without an indoor one, and to the indoor one where that group has none or there are no groups",
        _zr_ears == [([["sensor.cellar"]], ["cut", None, None]), ([["sensor.indoor"]], ["cut"]), ([["sensor.cellar"]], ["cut"]), ([], [None]),
                     ([["sensor.indoor"]], ["cut"])], str(_zr_ears))
_zr_stats = [_zr_coord((_zr_replace(_ZR_CELLAR[0], sensor_entity="climate.cellar"), _ZR_CELLAR[1]), (15.9, 21.5)) for _ in range(2)]
_zr_stats[1].hass.config = SimpleNamespace(units=SimpleNamespace(temperature_unit="°F"))
_zr_stat = [_zr_heard(c, *(("climate.cellar", at) for at in temps)) for c, temps in zip(_zr_stats, ((16.6, 13.0, None, 99.0), (61.9, 55.4)))]
R.check("a first group on a thermostat is cut by the thermostat's own temperature as by a sensor's, in the instance's unit, and not without one",
        _zr_stat == [([["climate.cellar"]], ["cut", None, None, None]), ([["climate.cellar"]], ["cut", None])], str(_zr_stat))
_zr_moved = _zr_heard(_zr_coord(_ZR_CELLAR, (15.9, 21.5)), ("sensor.cellar", 16.6), then=(_zr_replace(_ZR_CELLAR[0], sensor_entity="sensor.cellar2"), _ZR_CELLAR[1]))
R.check("a first group on another thermometer drops the old one at the next cycle", _zr_moved == ([["sensor.cellar2"]], [None]), str(_zr_moved))
_zr_far = {"room_temp_trajectory": [20.0], "upper_temp_trajectory": [20.5], "lower_temp_trajectory": [19.5]}  # with groups, the first two
_zr_low = []
for _zr_groups, _zr_temps in ((_ZR_THREE, {"a": [20.5], "b": [18.2, 18.4], "c": [3.0]}), (_ZR_THREE, {"a": [20.5], "b": [20.2], "c": [3.0]}), (_ZR_THREE[::2], {"a": [20.5], "c": [19.5]}), ((), {})):
    _zr_far["zone_temps"], _zr_params = _zr_temps, _zr_coord(_zr_groups)._ctx._thermal_params
    _zr_low.append(_zr_cm._sim_coldest(SimpleNamespace(**_zr_far), *[_zr_params][:_zr_cm._sim_coldest.__code__.co_argcount - 1]))
R.check("a what-if's coldest figure is the coldest of the heated groups, never the unheated store, and without groups of both floors and the room",
        _zr_low == [18.2, 20.2, 20.5, 19.5], str(_zr_low))
_zr_floor_cfg = {"two_zone_mode": "on", "upper_floor_heat_loss": 0.12, "lower_floor_heat_loss": 0.18}
_zr_house = [_zr_coord(groups, zones, **more) for groups, zones, more in (
    ((), None, {}), ((_zr_one,), (21.5,), {}), ((), None, _zr_floor_cfg), (_ZR_THREE, _ZR_WARM, _zr_floor_cfg))]
_zr_kw = [round(c._space_demand_kw(), 6) for c in _zr_house]
R.check("the standing loss is the whole house's: its one figure, its two floors' or its groups', which take the floors' sum",
        _zr_kw == [3.3, 3.3, 4.95, 4.95], str(_zr_kw))


def _zr_flow(coord):
    """(refused a flow target for the valve, the supply's fold past its valve gate) of ``coord``."""
    held, past = {}, []
    learned = coord._learned
    with _zr_mock.patch.object(_zr_cm, "log_held", lambda _c, key, on, *_a: held.setdefault(key, on) or True), \
            _zr_mock.patch.object(_zr_cm, "_space_let_go", lambda _c: False), _zr_mock.patch.object(_zr_cm, "_cop_fold_blocked", lambda _c: False), \
            _zr_mock.patch.object(coord._learned, "_store_admitted", lambda *_a: False), _zr_mock.patch.object(coord._learned, "space_evidence", lambda *_a, **_k: None), \
            _zr_mock.patch.object(_zr_cm.heat_energy, "meter_of", lambda _c: SimpleNamespace(attribution=lambda _s: SimpleNamespace(space=1.0, dhw=0.0))), \
            _zr_mock.patch.object(coord, "_learning_frozen", lambda *_a, **_k: past.append(True) or "held"):
        _asyncio.run(coord._command_valve_target())
        coord._learned.flow_bias.last_supply_c = 35.0
        coord._learned.fold_flow_lift((2.0, 0.0))
    return held.get("valve_flow_needs_two_zone"), past == [True]


_ZR_VALVE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "flow"}
_zr_flows = [_zr_flow(_zr_coord(groups, zones, **{**_ZR_VALVE, **more})) for groups, zones, more in (
    ((), None, {}), ((_zr_one,), (21.5,), {}), ((), None, _zr_floor_cfg), (_ZR_THREE[:2], (21.5, 21.5), {}),
    ((), None, {"mixing_valve_write_target_kind": "indoor"}), ((), None, {"mixing_valve_mode": "none"}))]
R.check("a valve takes a flow target, and its supply teaches the curve, from two zones on: two floors or two groups, not one group",
        _zr_flows == [(True, False), (True, False), (False, True), (False, True), (False, False), (None, True)], str(_zr_flows))
_zr_kinds = [(p.two_floors, p.several_zones, p.nzone_active) for p in (_zr_coord(g, **m)._ctx._thermal_params for g, m in (
    ((), {}), ((), _zr_floor_cfg), ((_zr_one,), {}), ((_zr_one,), _zr_floor_cfg), (_ZR_THREE, _zr_floor_cfg)))]
R.check("a house runs its two floors only while it stores no groups",
        _zr_kinds == [(False, False, False), (True, True, False), (False, False, True), (False, False, True), (False, True, True)], str(_zr_kinds))


async def _zr_reset(coord):
    """The settings a factory reset would write for ``coord``."""
    kept = []

    async def _rewrite(_coord, _voided, settings):
        kept.append(settings)
        return False
    with _zr_mock.patch.object(_zr_cm, "_async_rewrite_entry", _rewrite):
        await _zr_cm.async_factory_reset(coord, _zr_cm.FACTORY_RESET_SCOPES[0])
    return kept[0]


_zr_modes = [{**d, **o}.get("two_zone_mode") for d, o in (_asyncio.run(_zr_reset(c)) for c in _zr_house)]
R.check("a factory reset of a house of groups keeps its two floors, from which the groups' losses are taken",
        _zr_modes == ["off", "off", "on", "on"], str(_zr_modes))
_ca_dt.freeze(None)


async def _zr_solved(_hass, _optimizer, inputs):
    """A plan that heats from its first step, in place of the solve."""
    return _r11ar_plan("ssssssss", inputs.start_time)


async def _zr_calls(groups):
    """Every entity a call reached through a cycle, a cut, a reload's unload and the end of its grace; the groups that ran."""
    with _zr_mock.patch.object(_zr_cm, "_await_optimize", _zr_solved):
        hass, entry, coord, _landed = await _lc_setup(zone_groups=_zr_zg.serialize_zone_groups(groups))
        await coord._async_update_data()
    await _rb_or.async_arm(hass, entry, coord.effective_config, _LC_MODE)
    await _lc_cut(hass, entry, coord)
    await _lc_unload(hass, entry, final=False)
    for _delay, action in list(hass.timers):
        await action(_R11AR_T0)
    named = [(call[2] or {}).get("entity_id") for call in hass.services.calls]
    return {e for one in named for e in (one if isinstance(one, list) else [one])}, coord._ctx._thermal_params.zone_groups


_zr_slots = tuple(_zr_replace(g, actuation_slot=_zr_zg.ZoneActuationSlot((f"climate.{g.group_id}",), (f"valve.{g.group_id}",), "climate"))
                  for g in _ZR_THREE)
(_zr_reached, _zr_stored), (_zr_plain, _) = _lc_run(_zr_calls(_zr_slots)), _lc_run(_zr_calls(_ZR_THREE))
R.check("a house whose groups store thermostats and valves writes to the heat pump alone, through a cycle, a cut, an unload and its grace",
        _zr_stored == _zr_slots and "switch.hp" in _zr_reached and not {e for e in _zr_reached if e and e.startswith(("climate.", "valve."))}
        and _zr_reached == _zr_plain, str(_zr_reached))


R.section("R12-SEAM-actuation-release-F: what a let-go writes, and what it does not")

import json as _rf_json  # noqa: E402
import pathlib as _rf_pathlib  # noqa: E402
import re as _rf_re  # noqa: E402

from heatpump_optimizer import circulation as _rf_circ  # noqa: E402
from heatpump_optimizer import off_restore as _rf_or  # noqa: E402
from heatpump_optimizer import pump_arbiter as _rf_pa  # noqa: E402
from heatpump_optimizer import rooms as _rf_rooms  # noqa: E402
from heatpump_optimizer.arbiter_record import ArbiterState  # noqa: E402
from homeassistant.helpers import storage as _rf_storage  # noqa: E402
from plants import _R11AR_TUYA, _r11ar_n  # noqa: E402

_RF_PUMPS = {_rf_circ.SPACE: "space_circulation_pump_entity", _rf_circ.DHW: "vvc_pump_entity"}


def _rf_key(entry):
    return f"heatpump_optimizer_{entry.entry_id}_off_restore"


def _rf_sent(hass, since=0):
    return [(svc, (data or {}).get("entity_id")) for _d, svc, data in hass.services.calls[since:]]


async def _rf_stored(stored, state="off"):
    """A pump whose stored entry is ``stored``: what Off sends, and what stays armed."""
    hass = FakeHass({"switch.p": FakeState(state)})
    cfg = {"space_circulation_pump_entity": "switch.p"}
    entry = FakeEntry(data=cfg, entry_id=f"rf_stored_{abs(hash(repr(stored)))}")
    _rf_storage._DISK[_rf_key(entry)] = _rf_json.dumps({"armed": {_rf_circ.SPACE: stored}})
    await _rf_or.async_restore(hass, entry, cfg, "mode_off")
    return _rf_sent(hass)


# D1-s2-08: the input domain of one stored entry. Unusable: nothing is sent.
_RF_BAD = [{"entity_id": "switch.p", "value": v} for v in ("abc", None, [], {}, float("nan"), float("inf"), "")] + [
    {"entity_id": "switch.p"}, {"value": 0.0}, {"entity_id": 7, "value": 0.0}, {}, "abc", [], float("nan")]
_rf_bad = {repr(v): _ca_run(_rf_stored(v)) for v in _RF_BAD}
R.check("D1-s2-08: a stored baseline that is not a number sends nothing: a pump that was off stays off",
        len(_rf_bad) == 14 and not any(_rf_bad.values()), f"{ {k: v for k, v in _rf_bad.items() if v} }")
import logging as _rf_logging  # noqa: E402

_rf_said = []
_rf_tap = _rf_logging.Handler()
_rf_tap.emit = lambda rec: _rf_said.append(rec.getMessage()) if "is unusable" in rec.getMessage() else None
_rf_logging.getLogger().addHandler(_rf_tap)
_rf_logging.getLogger("heatpump_optimizer").addHandler(_rf_tap)
_ca_run(_rf_stored({"entity_id": "switch.p", "value": "seen"}))
_rf_logged = len(set(_rf_said))
_ca_run(_rf_stored({"entity_id": "switch.p", "value": 0}))
_rf_logging.getLogger().removeHandler(_rf_tap)
_rf_logging.getLogger("heatpump_optimizer").removeHandler(_rf_tap)
R.check("D1-s2-08: the dropped entry is named in the log, and a usable one is not",
        _rf_logged == 1 and len(set(_rf_said)) == 1 and "circulation_space" in _rf_said[0], f"{_rf_said}")
_rf_good = [_ca_run(_rf_stored(v)) for v in ({"entity_id": "switch.p", "value": 0.0}, {"entity_id": "switch.p", "value": 1.0}, None)]
R.check("D1-s2-08 control: a usable baseline and an earlier release's record with none restore as before",
        _rf_good == [[("turn_off", "switch.p")], [("turn_on", "switch.p")], [("turn_on", "switch.p")]], f"{_rf_good}")


async def _rf_cleared(pump):
    """The pump commanded, its entity cleared from the settings, then a let-go; then configured and commanded again."""
    hass = FakeHass({"switch.p": FakeState("off")})
    cfg = {_RF_PUMPS[pump]: "switch.p"}
    entry = FakeEntry(data=cfg, entry_id=f"rf_cleared_{pump}")
    await _rf_circ.command(hass, entry, cfg, pump, True, "test")
    n0 = len(hass.services.calls)
    await _rf_or.async_restore(hass, entry, {}, "unload")
    back = _rf_sent(hass, n0)
    n1 = len(hass.services.calls)
    await _rf_circ.command(hass, entry, cfg, pump, True, "test")
    return back, _rf_sent(hass, n1)


_rf_clr = {p: _ca_run(_rf_cleared(p)) for p in _RF_PUMPS}
R.check("D16-s3-03: a circulation pump whose entity was cleared from the settings is returned to its prior state, "
        "and commanded afresh once configured again",
        all(v == ([("turn_off", "switch.p")], [("turn_on", "switch.p")]) for v in _rf_clr.values()) and len(_rf_clr) == 2,
        f"{_rf_clr}")


async def _rf_moved(new_state):
    """Control moves from switch.a to switch.b; then a restart and Off."""
    hass = FakeHass({"switch.a": FakeState("off"), "switch.b": FakeState(new_state)})
    a, b = ({"space_circulation_pump_entity": e} for e in ("switch.a", "switch.b"))
    entry = FakeEntry(data=a, entry_id=f"rf_moved_{new_state}")
    await _rf_circ.command(hass, entry, a, _rf_circ.SPACE, True, "test")
    n0 = len(hass.services.calls)
    await _rf_circ.command(hass, entry, b, _rf_circ.SPACE, True, "test")
    moved = _rf_sent(hass, n0)
    n1 = len(hass.services.calls)
    after = FakeEntry(data=b, entry_id=entry.entry_id)  # the restart: a new entry object, the same store
    await _rf_or.async_restore(hass, after, b, "mode_off")
    return moved, _rf_sent(hass, n1)


_rf_mv = {s: _ca_run(_rf_moved(s)) for s in ("unknown", "off")}
R.check("D16-s3-04: control moved to an entity that cannot be read restores the old one once, not again after a restart",
        _rf_mv["unknown"] == ([("turn_off", "switch.a")], []), f"{_rf_mv['unknown']}")


async def _rf_moved_owner():
    """The same move at the restore owner, by a consumer that takes no write without a baseline (the space set-point's kind)."""
    sent = []

    async def write(_hass, entity_id, value):
        sent.append((entity_id, value))
    _rf_or.register_consumer("_rf_move", lambda cfg: _rf_or.Restorer(
        cfg["e"], write, baseline_of=lambda h, e: {"5": 5.0}.get(h.states.get(e).state)))
    hass = FakeHass({"number.a": FakeState("5"), "number.b": FakeState("unknown")})
    entry = FakeEntry(data={}, entry_id="rf_move_owner")
    try:
        await _rf_or.async_arm(hass, entry, {"e": "number.a"}, "_rf_move")
        refused = await _rf_or.async_arm(hass, entry, {"e": "number.b"}, "_rf_move")
        await _rf_or.async_restore(hass, FakeEntry(data={}, entry_id="rf_move_owner"), {"e": "number.b"}, "mode_off")
    finally:
        _rf_or._FACTORIES.pop("_rf_move", None)
    return refused, sent


_rf_mo = _ca_run(_rf_moved_owner())
R.check("D16-s3-04: the restore owner saves the move, so a restart sends the old entity no second restore",
        _rf_mo == (False, [("number.a", 5.0)]), f"{_rf_mo}")
R.check("D16-s3-04 control: a readable new entity is captured, commanded and restored",
        _rf_mv["off"] == ([("turn_off", "switch.a"), ("turn_on", "switch.b")], [("turn_off", "switch.b")]), f"{_rf_mv['off']}")


async def _rf_unread(pump):
    """A pump reading unknown: commanded and let go; then it reads off, and the same again."""
    hass = FakeHass({"switch.p": FakeState("unknown")})
    cfg = {_RF_PUMPS[pump]: "switch.p"}
    entry = FakeEntry(data=cfg, entry_id=f"rf_unread_{pump}")
    await _rf_circ.command(hass, entry, cfg, pump, False, "test")
    await _rf_or.async_restore(hass, entry, cfg, "mode_off")
    unread = _rf_sent(hass)
    hass.states.set("switch.p", FakeState("off"))
    await _rf_circ.command(hass, entry, cfg, pump, True, "test")
    await _rf_or.async_restore(hass, entry, cfg, "mode_off")
    return unread, _rf_sent(hass)


_rf_unr = {p: _ca_run(_rf_unread(p)) for p in _RF_PUMPS}
R.check("D6-s6-14: a circulation pump that cannot be read is neither commanded nor switched on by the restore, "
        "and is controlled from the first cycle it reads",
        all(v == ([], [("turn_on", "switch.p"), ("turn_off", "switch.p")]) for v in _rf_unr.values()), f"{_rf_unr}")
_rf_leg_hass = FakeHass({"switch.p": FakeState("off")})
_rf_leg_cfg = {"space_circulation_pump_entity": "switch.p"}
_rf_leg_entry = FakeEntry(data=_rf_leg_cfg, entry_id="rf_legacy_kept")
_rf_storage._DISK[_rf_key(_rf_leg_entry)] = '{"armed": {"circulation_space": null}}'
_ca_run(_rf_circ.command(_rf_leg_hass, _rf_leg_entry, _rf_leg_cfg, _rf_circ.SPACE, True, "test"))
R.check("D6-s6-14 control: an earlier release's record with no state goes back to on, its own write never read as the baseline",
        _rf_sent(_rf_leg_hass) == [("turn_on", "switch.p")]
        and _rf_or._RECORDS[_rf_leg_entry].armed[_rf_circ.SPACE].before == 1.0, f"{_rf_or._RECORDS[_rf_leg_entry].armed}")


# D6-s6-13: the coordinator's own pump pass, over the room list and the zone model. The house reads 24.5 C.
def _rf_rooms_on(temps, zones=1, problem=None, floor=20.0):
    """Whether the idle warm step holds the space pump on with rooms at ``temps``."""
    hass, coord = _cw_coord("Heating", zones=zones)
    coord._current_action = {"heat_pump_on": False, "displace_value": 0.0}

    async def drive():
        _ca_dt.freeze(_CW_T0)
        try:
            await coord._update_current_state()
            _rf_rooms.record(coord, [_rf_rooms.RoomReading(f"sensor.r{i}", t, problem=problem) for i, t in enumerate(temps)])
            coord._floor_rails = lambda _now, listed=(): _zr_cm.pump_schedule.floor_rails(
                coord._ctx._thermal_params, coord._ctx._current_state, (floor,), listed)
            await coord._async_drive_pumps()
        finally:
            _ca_dt.freeze(None)
    _ca_run(drive())
    sent = _rf_sent(hass)
    return sent == [("turn_on", "switch.circ")] if len(sent) == 1 else sent


_rf_rm = {(z, name): _rf_rooms_on(temps, z, problem) for z in (1, 2) for name, temps, problem in (
    ("cold", (24.0, 20.2), None), ("at the margin", (24.0, 20.3), None), ("warm", (24.0, 23.0), None),
    ("unreadable", (24.0, None), "unavailable"), ("cold but stale", (24.0, 18.0), "stale"), ("no list", (), None))}
R.check("D6-s6-13: a listed room within the margin of its floor holds the circulation pump on, in a one- and a two-zone "
        "house; null control: warm, unusable or unlisted rooms leave an idle warm step off",
        _rf_rm == {(z, n): n == "cold" for z in (1, 2) for n in (
            "cold", "at the margin", "warm", "unreadable", "cold but stale", "no list")}, f"{_rf_rm}")

# D16-s3-05: the pump's night-mode switch, inside a silent window, over every way the optimizer lets go.
_RF_SW = "switch.pump_night_mode"


async def _rf_silent(kind, prior="off", window=True, cooling=False, legacy=False):
    """(the switch while held, after ``kind``, the calls it got after a hand-back while on)."""
    hass = _r11ar_hass()
    hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
    hass.states.set("sensor.duty", FakeState("hot water"))
    hass.states.set(_RF_SW, FakeState(prior))
    entry = FakeEntry(data={**_rb_cfg(), "heat_pump_capacity_limited_entity": _RF_SW}, entry_id=f"rf_s_{next(_R11AR_IDS)}")
    if window:
        entry.data["quiet_silent_windows"] = "05:00-08:00"
    c = _r11ar_coord(hass, entry)
    await _r11ar_drive(c, duties="ssssssss", idle=False)
    _rb_prices(hass)
    held = hass.states.get(_RF_SW).state
    if cooling:
        hass.states.get("select.pump_mode").attributes["options"] = [*_R11AR_TUYA, "Cool"]
        hass.states.get("select.pump_mode").state = "Cool"
    if kind == "off":
        await _rb_or.async_mode_change(hass, entry, entry.runtime_data.effective_config, "auto", _RB_OFF)
    elif kind == "off-retry":  # unavailable at the mode change, back a cycle later
        hass.states.get(_RF_SW).state = "unavailable"
        await _rb_or.async_mode_change(hass, entry, entry.runtime_data.effective_config, "auto", _RB_OFF)
        _r11ar_settle(hass)
        hass.states.get(_RF_SW).state = held
        await _rb_or.async_cycle(hass, entry, entry.runtime_data.effective_config, True, False)
    else:
        if kind == "disable":
            entry.disabled_by = "user"
        if kind != "restart":
            await _rb_unload(_rb_integ, hass, entry)
        _r11ar_settle(hass)
    if kind == "remove":
        await _rb_integ.async_remove_entry(hass, entry)
    elif kind == "expire":
        for delay, action in list(getattr(hass, "timers", [])):
            if delay == _rb_or.UNLOAD_GRACE_S:
                await action(_R11AR_T0)
    elif kind in ("duty", "window-cleared", "reload", "restart"):
        if kind == "duty":
            entry.data["pump_duty_mode"] = "observe"
        elif kind == "window-cleared":
            entry.data["quiet_silent_windows"] = ""
        elif kind == "restart":
            if legacy:  # an earlier release's record: the write, and no own value
                _rb_storage._DISK[_rf_key(entry)] = '{"armed": {"pump_arbiter_row": null}}'
            entry = FakeEntry(data=dict(entry.data), entry_id=entry.entry_id)
        await _rb_setup(_rb_integ, hass, entry)
        _r11ar_settle(hass)
        if kind != "duty":
            await _rb_pass(entry.runtime_data, "ssssssss", "plan")
            _r11ar_settle(hass)
        if kind == "restart":
            await _rb_or.async_mode_change(hass, entry, entry.runtime_data.effective_config, "auto", _RB_OFF)
    _r11ar_settle(hass)
    after, extra = hass.states.get(_RF_SW).state, None
    if kind == "window-cleared":  # the user's switch again: a change made by hand stands
        if "pump_arbiter_silent" in _rb_storage._DISK[_rf_key(entry)]:
            return held, after, "the spent own value is still stored"
        hass.states.get(_RF_SW).state = "on"
        await _rb_pass(entry.runtime_data, "ssssssss", "plan")
        extra = _r11ar_n(_r11ar_settle(hass), _RF_SW)
    return held, after, extra


def _rf_silent_run(*a, **k):
    try:
        return _asyncio.run(_rf_silent(*a, **k))
    except Exception as err:  # noqa: BLE001 - a scenario that breaks fails its check by name
        return repr(err)
    finally:
        _ca_dt.freeze(None)


_RF_KINDS = ("off", "off-retry", "expire", "remove", "disable", "duty", "window-cleared", "restart")
_rf_sil = {(k, p): _rf_silent_run(k, p) for k in _RF_KINDS for p in ("off", "on")}
R.check("D16-s3-05: every let-go inside a silent window returns the night-mode switch to what it read before the first "
        "write: off, a retried off, unload, removal, disable, a change of pump duty, a cleared window, a restart",
        len(_rf_sil) == 16 and all(v[:2] == ("on", p) for (_k, p), v in _rf_sil.items())
        and {v[2] for (k, _p), v in _rf_sil.items() if k == "window-cleared"} == {0},
        f"{ {k: v for k, v in _rf_sil.items() if v[:2] != ('on', k[1]) or v[2]} }")
_rf_sil_null = {
    "a reload keeps the window's hold": _rf_silent_run("reload")[:2] == ("on", "on"),
    "no window: never written": all(_rf_silent_run("off", p, window=False)[:2] == (p, p) for p in ("off", "on")),
    "cooling": _rf_silent_run("off", cooling=True)[:2] == ("on", "off"),
    "an unread switch goes back not silent": _rf_silent_run("off", "unknown")[:2] == ("on", "off"),
    "an earlier release's record goes back not silent": _rf_silent_run("restart", legacy=True)[:2] == ("on", "off"),
}
R.check("D16-s3-05 controls: a reload keeps the hold, an install with no window is never written, and the rest hand back",
        all(_rf_sil_null.values()), f"{[k for k, v in _rf_sil_null.items() if not v]}")


# The record behind it: what is kept, once, and what goes when the value is back.
def _rf_try(call):
    """``call()``, or its error as text: a check on a missing symbol fails by name."""
    try:
        return call()
    except Exception as err:  # noqa: BLE001
        return repr(err)


async def _rf_keeps(slot, readings, held=None):
    """What a slot's hold goes back to after writes that found ``readings``; ``held`` was stored before."""
    entity = {"silent": _RF_SW, "mode": "select.pump_mode"}.get(slot, "number.hp_night_mode_start_hour")
    cfg = {**_rb_cfg(), "heat_pump_capacity_limited_entity": "binary_sensor.hp_night_mode_frequency_reduction_active"
           if slot.startswith("night") else _RF_SW, "quiet_silent_windows": "05:00-08:00"}
    hass, entry = _r11ar_hass(), FakeEntry(data=cfg, entry_id=f"rf_k_{next(_R11AR_IDS)}")
    key = _rf_pa.HOLD_KEYS[slot]
    if held is not None:
        _rf_storage._DISK[_rf_key(entry)] = _rf_json.dumps({"armed": {key: {"entity_id": entity, "value": held}}})
    for reading in readings:
        hass.states.set(entity, FakeState(reading, attributes={"options": ["Heating", "DHW (Hot Water)"]}))
        await _rf_or.async_arm(hass, entry, cfg, key)
    return (await _rf_or.async_armed_entry(hass, entry, key)).before


_rf_keep = _rf_try(lambda: [_ca_run(_rf_keeps(*case)) for case in (
    ("silent", ("off", "on")), ("silent", ("unknown", "on")), ("night_start_hour", ("21", "22")),
    ("night_start_hour", ("unknown", "22")), ("silent", ("on",), 0.0), ("mode", ("Heating", "DHW (Hot Water)")))])
R.check("D16-s3-05: a slot goes back to the reading before the first write, never to one over the optimizer's own standing "
        "write; an unread switch to off, an unread register to nothing, and a select with no Heating + DHW to what it read",
        _rf_keep == [0.0, 0.0, 21, None, 0.0, "heat"], f"{_rf_keep}")
_rf_own = [ArbiterState(written={"space_setpoint": (40.0, None)}, dropped={"space_setpoint": 38.0}),
           ArbiterState(dropped={"space_setpoint": 38.0}), ArbiterState(written={"mode": ("heat", None)})]
_rf_own_got = []
for _rf_h in _rf_own:
    _rf_was = _rf_try(_rf_h.own_space_write) if hasattr(_rf_h, "own_space_write") else "absent"
    _rf_try(lambda h=_rf_h: h.forget())
    _rf_own_got.append((_rf_was, _rf_h.written, _rf_h.dropped))
R.check("the arbiter's own last space write is its record, else the one a loop move dropped, and letting go keeps only it",
        _rf_own_got == [(40.0, {}, {"space_setpoint": 40.0}), (38.0, {}, {"space_setpoint": 38.0}), (None, {}, {})],
        f"{_rf_own_got}")


async def _rf_busy(busy):
    """(whether the switch's write is held back while the row's restore is, or is not, in flight; what was kept)."""
    hass = _r11ar_hass()
    hass.states.set(_RF_SW, FakeState("off"))
    entry = FakeEntry(data={**_rb_cfg(), "heat_pump_capacity_limited_entity": _RF_SW}, entry_id=f"rf_y_{next(_R11AR_IDS)}")
    c = _r11ar_coord(hass, entry)
    if busy:
        (await _rf_or._armed_record(hass, entry)).busy.add(_rf_pa.HOLD_KEYS["silent"])
    back = await _rf_pa._held_back(c.arbiter_inputs(), entry, _rf_pa.state_for(c), "silent", _RF_SW, _R11AR_T0)
    return back, _rf_or.diagnostics(entry)["armed"]


_rf_by = [_ca_run(_rf_busy(b)) for b in (True, False)]
R.check("D16-s3-05: no write, and no reading kept, while the switch's own restore is in flight; null: with none in flight both",
        _rf_by == [(True, []), (False, ["pump_arbiter_silent"])], f"{_rf_by}")
from harness import ha_stop_event  # noqa: E402

# D6-s1-84: a Home Assistant stop writes only the power switch; the first Off after the next start restores the
# rest; the docs say both.
async def _rf_ha_stop():
    """(entities moved, the stop's calls, those not back after it, those wrong after Off next start), all features."""
    hass = _r11ar_hass()
    hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
    hass.states.set("sensor.duty", FakeState("hot water"))
    entry = FakeEntry(data=_rb_cfg(), entry_id=f"rf_stop_{next(_R11AR_IDS)}")
    _rb_prices(hass)
    await _rb_setup(_rb_integ, hass, entry)  # the real setup registers the stop hooks
    _r11ar_settle(hass)
    c = _r11ar_coord(hass, entry)
    names = ("number.water_set", "number.freq", "number.valve", "switch.vvc", "number.offset", "switch.hp")
    before = {e: hass.states.get(e).state for e in names}
    await _r11ar_drive(c, duties="ssssssss")
    _rb_prices(hass)
    await c._write_supply(False)  # the optimizer holds the power switch off as the stop comes
    _r11ar_settle(hass)
    moved = {e for e in names if hass.states.get(e).state != before[e]}
    await ha_stop_event(hass)
    at_stop = [(d.get("entity_id"), s) for _do, s, d in _r11ar_settle(hass)]
    missing = {e for e in moved if hass.states.get(e).state != before[e]}
    after = FakeEntry(data=dict(entry.data), entry_id=entry.entry_id)
    await _rb_setup(_rb_integ, hass, after)
    _r11ar_settle(hass)
    await _rb_or.async_mode_change(hass, after, after.runtime_data.effective_config, "auto", _RB_OFF)
    _r11ar_settle(hass)
    return moved, at_stop, missing, {e: hass.states.get(e).state for e in moved if _rf_norm(hass.states.get(e).state) != _rf_norm(before[e])}


def _rf_norm(v):
    try:
        return float(v)
    except ValueError:
        return v


try:
    _rf_hs = _asyncio.run(_rf_ha_stop())
finally:
    _ca_dt.freeze(None)
_RF_DOCS = _rf_pathlib.Path(__file__).resolve().parents[1] / "docs"
_rf_text = {n: " ".join((_RF_DOCS / n).read_text(encoding="utf-8").split()) for n in ("configuration.md", "heat-curve.md")}
#: A passage naming a stop as a time of write back: in the list of what an unload is, or the 0 attempted at a stop.
_rf_promise = {n: len(_rf_re.findall(r"unload[^.;:()]*\([^)]*Home Assistant stopping|When Home Assistant is stopping,", t))
               for n, t in _rf_text.items()}
_RF_SAYS = {"configuration.md": "Home Assistant stopping or restarting leaves the pump with the last values",
            "heat-curve.md": "Home Assistant stopping or restarting writes nothing"}
_rf_says = {n: t.count(_RF_SAYS[n]) for n, t in _rf_text.items()}
R.check("D6-s1-84: a Home Assistant stop writes back the power switch and no other moved actuator, and the "
        "three passages say so",
        len(_rf_hs[0]) >= 5 and _rf_hs[1] == [("switch.hp", "turn_on")] and _rf_hs[2] == _rf_hs[0] - {"switch.hp"}
        and _rf_promise == {"configuration.md": 0, "heat-curve.md": 0}
        and _rf_says == {"configuration.md": 1, "heat-curve.md": 2},
        f"moved={sorted(_rf_hs[0])} at_stop={_rf_hs[1]} not back={len(_rf_hs[2])} promises={_rf_promise} says={_rf_says}")
R.check("D6-s1-84: Off after the next start on the same store writes back the values from before the first write",
        _rf_hs[3] == {}, f"{_rf_hs[3]}")

R.section("R12-OWNER-POWER-SWITCH-ON-STOP: a Home Assistant stop turns the power switch back on")
# Each row drives the real setup, unload and removal, so off_restore registers its own stop hooks.
# The device follows a switch.hp write at once, as the on write reads its own result back.
from homeassistant.core import Context as _ps_Context  # noqa: E402

_PS_KEY = "pump_arbiter_supply"
#: Every domain the power switch's slot accepts -> how one of its entities reads on.
_PS_DOMAINS = {"switch.hp": "on", "input_boolean.hp": "on", "climate.hp": "heat"}


class _ps_Log(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.left_off = []

    def emit(self, record):
        if "without switching" in record.getMessage():
            self.left_off.append(record.getMessage())


async def _ps_up(on=True, entry_id=None, ent="switch.hp", **cfg):
    """(hass, entry, the power switch's services called) after a real setup; ``hass.fault`` makes the switch fail."""
    hass = _r11ar_hass()
    hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
    hass.ps_ent, hass.ps_put = ent, lambda value: hass.states.set(ent, FakeState(value))
    hass.ps_put(_PS_DOMAINS[ent] if on else "off")
    _rb_prices(hass)
    real, calls = hass.services.async_call, []
    hass.fault = None

    async def device(domain, service, data=None, **kw):
        if (data or {}).get("entity_id") != ent:
            return await real(domain, service, data, **kw)
        if hass.fault is not None:
            await hass.fault(service)
        calls.append(service)
        out = await real(domain, service, data, **kw)
        hass.ps_put(_PS_DOMAINS[ent] if service == "turn_on" else "off")
        return out

    hass.services.async_call = device
    data = {k: v for k, v in {**_rb_cfg(), "heat_pump_switch_entity": ent, **cfg}.items() if v is not None}
    entry = FakeEntry(data=data, entry_id=entry_id or f"ps_{next(_R11AR_IDS)}")
    await _rb_setup(_rb_integ, hass, entry)
    _r11ar_settle(hass)
    return hass, entry, calls


async def _ps_held(**kw):
    """:func:`_ps_up`, then the optimizer's own off write; ``calls`` emptied after it."""
    hass, entry, calls = await _ps_up(**kw)
    await entry.runtime_data._write_supply(False)
    calls.clear()
    return hass, entry, calls


def _ps_end(hass, entry, calls):
    return list(calls), hass.states.get(hass.ps_ent).state, _PS_KEY in _rb_or.diagnostics(entry)["armed"]


async def _ps_stop(prepare=None, **kw):
    hass, entry, calls = await _ps_held(**kw)
    if prepare is not None:
        prepare(hass)
    await ha_stop_event(hass)
    return _ps_end(hass, entry, calls)


def _ps_run(coro):
    try:
        return _asyncio.run(coro)
    except Exception as err:  # noqa: BLE001 - a missing seam fails its row, never the script
        return err
    finally:
        _ca_dt.freeze(None)


def _ps_check(name, coro, want):
    _ca_dt.freeze(_R11AR_T0)
    got = _ps_run(coro)
    R.check(f"R12 power switch: {name}", got == want, f"{got!r}")


_PS_ON = (["turn_on"], "on", False)


async def _ps_never_held():
    hass, entry, calls = await _ps_up()
    await ha_stop_event(hass)
    return await _ps_stop(), _ps_end(hass, entry, calls)


_ps_check("a stop turns a held switch on once; null: one never held off is not written",
          _ps_never_held(), (_PS_ON, ([], "on", False)))


async def _ps_fails_first(times):
    """The stop's end where the switch refuses the first ``times`` calls, and how often it was asked."""
    hass, entry, calls = await _ps_held()
    asked = []

    async def fault(service):
        asked.append(service)
        if len(asked) <= times:
            raise RuntimeError("no answer")

    hass.fault = fault
    await ha_stop_event(hass)
    return len(asked), _ps_end(hass, entry, calls)


_ps_check("a switch that refuses the stop's first call is asked once more", _ps_fails_first(1), (2, _PS_ON))
_ps_check("null: one that answers is asked once", _ps_fails_first(0), (1, _PS_ON))
_ps_check("null: one that refuses both is not asked again", _ps_fails_first(2), (2, ([], "off", True)))


async def _ps_job():
    hass, entry, calls = await _ps_held()
    await _asyncio.gather(*(j.target(*a) for j, a in list(getattr(hass, "shutdown_jobs", []))))
    job = _ps_end(hass, entry, calls)
    await ha_stop_event(hass, jobs=False)
    return job, _ps_end(hass, entry, calls)


_ps_check("the shutdown job turns it on before any stop listener runs, and the event adds no write",
          _ps_job(), (_PS_ON, _PS_ON))


async def _ps_unset():
    hass, entry, calls = await _ps_up(heat_pump_switch_entity=None)
    await ha_stop_event(hass)
    return _ps_end(hass, entry, calls), await _ps_stop()


_ps_check("no switch configured: the stop writes none and does not raise; null: configured, one turn_on",
          _ps_unset(), (([], "on", False), _PS_ON))


async def _ps_person(arm, leave):
    hass, entry, calls = await _ps_up(on=arm != "before")
    write = entry.runtime_data._write_supply
    await write(False)
    if arm == "after-on":
        await write(True)
        hass.states.set("switch.hp", FakeState("off"))
    elif arm in ("wall", "echo"):  # somebody else turns it on, then off; null: an echo of the off write alone
        hass.async_create_task = lambda coro, name=None, eager_start=True: _asyncio.ensure_future(coro)
        for old, new in (("off", "on"), ("on", "off")) if arm == "wall" else (("on", "off"),):
            event = SimpleNamespace(data={"entity_id": "switch.hp", "old_state": FakeState(old),
                                          "new_state": FakeState(new)})
            for _ids, action in [x for x in hass.state_listeners if x[0] == ["switch.hp"]]:
                action(event)
            await _ps_spin()
    calls.clear()
    return await _ps_leave(leave, hass, entry, calls)


async def _ps_spin():
    for _ in range(20):
        await _asyncio.sleep(0)


async def _ps_leave(leave, hass, entry, calls):
    await (ha_stop_event(hass) if leave == "stop" else _rb_unload(_rb_integ, hass, entry))
    return _ps_end(hass, entry, calls)


for _ps_way in ("stop", "unload"):
    for _ps_arm, _ps_what in (("after-on", "after the optimizer turned it on again"),
                              ("before", "before the optimizer's first off write"),
                              ("wall", "at the wall, having turned it on during the hold")):
        _ps_check(f"a switch a person turned off {_ps_what} stays off at the {_ps_way}",
                  _ps_person(_ps_arm, _ps_way), ([], "off", False))
    _ps_check(f"null: the optimizer's own off, its echo heard, is turned on at the {_ps_way}",
              _ps_person("echo", _ps_way), _PS_ON)


async def _ps_cut(leave):
    hass, entry, calls = await _ps_up()
    await _pa.switch_supply(hass, entry, entry.runtime_data._config, "switch.hp", False, "early_cutoff")
    held = hass.states.get("switch.hp").state
    calls.clear()
    return held, await _ps_leave(leave, hass, entry, calls)


for _ps_way in ("stop", "unload"):
    _ps_check(f"an early cut-off is turned on again at the {_ps_way}", _ps_cut(_ps_way), ("off", _PS_ON))


async def _ps_shared(dis):
    """(held by a plan serving hot water and space: the stop's end; the switch after an unload on the same plant)."""
    out = []
    for leave in ("stop", "unload"):
        hass, entry, calls = await _ps_up(**(
            {"dhw_disinfection_switch_entity": "switch.hp", "dhw_disinfection_mode": "control"} if dis else {}))
        c = entry.runtime_data
        c._optimization_result = _r11ar_plan("bbbbbbbb")
        if dis:
            await c._legionella.disinfect.turn_on(dhw_blocked=False)
        await c._write_supply(False)
        calls.clear()
        if leave == "stop":
            await ha_stop_event(hass)
        else:
            await _rb_unload(_rb_integ, hass, entry)
        out.append((list(calls), hass.states.get("switch.hp").state))
    return out


_ps_check("shared with hot water: one turn_on at the stop, one at the unload",
          _ps_shared(False), [(["turn_on"], "on")] * 2)
_ps_check("with the disinfection switch on the same entity, the stop and the unload both leave it on",
          _ps_shared(True), [(["turn_on"], "on")] * 2)


async def _ps_off(how):
    hass, entry, calls = await _ps_up(pump_duty_mode="off" if how == "duty" else "control")
    await entry.runtime_data._write_supply(False)
    calls.clear()
    if how == "mode":
        await entry.runtime_data.async_set_mode(_RB_OFF)
    before = list(calls)
    await ha_stop_event(hass)
    return before, _ps_end(hass, entry, calls)


_ps_check("pump duty control off still holds, and the stop restores the switch", _ps_off("duty"), ([], _PS_ON))
_ps_check("mode Off restores it at the change, and the stop adds no write", _ps_off("mode"), (["turn_on"], _PS_ON))


async def _ps_mode_overlap(answer_s):
    """Off, then Auto while the switch still answers Off's restore: the mode in force, the switch calls, the stored mode."""
    hass, entry, calls = await _ps_up()
    coord = entry.runtime_data
    await coord._write_supply(False)
    calls.clear()
    device = hass.services.async_call

    async def slow(domain, service, *args, **kwargs):
        if service == "turn_on":
            await asyncio.sleep(answer_s)
        return await device(domain, service, *args, **kwargs)
    hass.services.async_call = slow
    off = asyncio.ensure_future(coord.async_set_mode(_RB_OFF, refresh=False))
    await asyncio.sleep(0.02)  # Off's restore is in flight, or, answered at once, over
    await asyncio.gather(off, coord.async_set_mode("auto", refresh=False))
    return coord._mode, list(calls)


for _ps_how, _ps_s in (("while the switch still answers", 0.1), ("after the switch answered (null)", 0.0)):
    _ps_check(f"Auto chosen {_ps_how} an Off's restore stays the mode (#4751)", _ps_mode_overlap(_ps_s), ("auto", ["turn_on"]))


async def _ps_experiment(on):
    hass, entry, calls = await _ps_up()
    c = entry.runtime_data
    c._current_action = {"mode": "system_identification", "heat_pump_on": on, "power": 2.0, "kind": "power_sweep"}
    await c._write_supply(on)
    held = hass.states.get("switch.hp").state
    calls.clear()
    await ha_stop_event(hass)
    return held, _ps_end(hass, entry, calls)


_ps_check("a switch a running experiment holds off is turned on once", _ps_experiment(False), ("off", _PS_ON))
_ps_check("null: an experiment holding it on leaves the stop nothing to write",
          _ps_experiment(True), ("on", ([], "on", False)))


async def _ps_fails(how):
    hass, entry, calls = await _ps_held()

    async def fault(_service):
        if how == "raises":
            raise RuntimeError("no answer")
        await _asyncio.Event().wait()

    if how == "unavailable":
        hass.states.set("switch.hp", FakeState("unavailable"))
    else:
        hass.fault = fault
    wait = getattr(_rb_or, "STOP_WAIT_S", None)
    _rb_or.STOP_WAIT_S = 0.05
    try:
        async with _asyncio.timeout(1):
            await ha_stop_event(hass)
    finally:
        _rb_or.STOP_WAIT_S = wait
    stored = _PS_KEY in _rb_storage._DISK.get(f"heatpump_optimizer_{entry.entry_id}_off_restore", "")
    stopped = (list(calls), _PS_KEY in _rb_or.diagnostics(entry)["armed"], stored)
    hass.fault = None
    hass.states.set("switch.hp", FakeState("off"))
    await _rb_unload(_rb_integ, hass, entry)
    return stopped, _ps_end(hass, entry, calls)


for _ps_how in ("raises", "hangs", "unavailable"):
    _ps_check(f"a switch that {'is ' if _ps_how == 'unavailable' else ''}{_ps_how}: the stop returns within 1 s, still armed on disk, and a later unload retries",
              _ps_fails(_ps_how), (([], True, True), _PS_ON))
_ps_check("null: an answering switch disarms", _ps_stop(), _PS_ON)


async def _ps_no_more():
    hass, entry, calls = await _ps_up()
    write = entry.runtime_data._write_supply
    await write(False)
    before = list(calls)
    await ha_stop_event(hass)
    calls.clear()
    await write(False)
    return before, _ps_end(hass, entry, calls)


_ps_check("no off write after the stop's restore; null: the same write before it turns the switch off",
          _ps_no_more(), (["turn_off"], ([], "on", False)))


async def _ps_in_flight(leave):
    hass, entry, calls = await _ps_up()
    gate = _asyncio.Event()

    async def fault(service):
        if service == "turn_off":
            await gate.wait()

    hass.fault = fault
    write = _asyncio.create_task(entry.runtime_data._write_supply(False))
    await _ps_spin()
    stop = _asyncio.create_task(_ps_leave(leave, hass, entry, calls))
    await _ps_spin()
    early = list(calls)
    gate.set()
    await _asyncio.wait_for(_asyncio.gather(write, stop), 1)
    return early, _ps_end(hass, entry, calls)


for _ps_way in ("stop", "unload"):
    _ps_check(f"an off write in flight at the {_ps_way} lands before the turn_on",
              _ps_in_flight(_ps_way), ([], (["turn_off", "turn_on"], "on", False)))


async def _ps_restart(failed):
    hass, entry, calls = await _ps_held()
    if failed:
        hass.states.set("switch.hp", FakeState("unavailable"))
    await ha_stop_event(hass)
    log = _ps_Log()
    logging.getLogger("heatpump_optimizer").addHandler(log)
    try:
        hass, entry, calls = await _ps_up(on=not failed, entry_id=entry.entry_id)
    finally:
        logging.getLogger("heatpump_optimizer").removeHandler(log)
    return list(calls), _PS_KEY in _rb_or.diagnostics(entry)["armed"], len(log.left_off)


_ps_check("restart after a stop: nothing armed, no write and no warning", _ps_restart(False), ([], False, 0))
_ps_check("restart after a failed stop: still armed, one warning, no write at setup",
          _ps_restart(True), ([], True, 1))


async def _ps_reload():
    from homeassistant.const import EVENT_HOMEASSISTANT_STOP
    hass, entry, calls = await _ps_held()
    hooks = lambda: (len(getattr(hass, "shutdown_jobs", [])), len(hass.bus.listeners_for(EVENT_HOMEASSISTANT_STOP)))
    first = hooks()
    await _rb_unload(_rb_integ, hass, entry)
    unloaded, gone = list(calls), hooks()
    await _rb_setup(_rb_integ, hass, entry)
    return first[0], unloaded, gone, hooks() == first


_ps_check("a reload turns it on once at the unload and does not stack stop hooks",
          _ps_reload(), (1, ["turn_on"], (0, 0), True))


async def _ps_removed(failed):
    hass, entry, calls = await _ps_held()
    if failed:
        hass.states.set("switch.hp", FakeState("unavailable"))
    await _rb_unload(_rb_integ, hass, entry)
    unloaded = list(calls)
    calls.clear()
    if failed:
        hass.states.set("switch.hp", FakeState("off"))
    await _rb_integ.async_remove_entry(hass, entry)
    return unloaded, list(calls), hass.states.get("switch.hp").state


_ps_check("removal turns on a switch the unload could not", _ps_removed(True), ([], ["turn_on"], "on"))
_ps_check("null: a removal after a good unload writes nothing", _ps_removed(False), (["turn_on"], [], "on"))

async def _ps_still_on():
    hass, entry, calls = await _ps_held()
    hass.async_create_task = lambda coro, name=None, eager_start=True: _asyncio.ensure_future(coro)
    event = SimpleNamespace(data={"entity_id": "switch.hp", "old_state": FakeState("on"), "new_state": FakeState("on")})
    for _ids, action in [x for x in hass.state_listeners if x[0] == ["switch.hp"]]:
        action(event)
    await _ps_spin()
    await ha_stop_event(hass)
    return _ps_end(hass, entry, calls)


_ps_check("a slow device still reading on after the off write does not end the hold", _ps_still_on(), _PS_ON)


async def _ps_echo_in_restore():
    hass, entry, calls = await _ps_held()
    hass.async_create_task = lambda coro, name=None, eager_start=True: _asyncio.ensure_future(coro)

    async def fault(_service):
        event = SimpleNamespace(data={"entity_id": "switch.hp", "old_state": FakeState("off"), "new_state": FakeState("on")})
        for _ids, action in [x for x in hass.state_listeners if x[0] == ["switch.hp"]]:
            action(event)
        await _ps_spin()

    hass.fault = fault
    # Called directly: the stop driver keeps an exception to itself, as Home Assistant does.
    await _rb_or.async_let_go(hass, entry, entry.runtime_data._config, "stop")
    return _ps_end(hass, entry, calls)


_ps_check("the restore's own echo arriving before the call returns ends the hold without an error",
          _ps_echo_in_restore(), _PS_ON)


async def _ps_one_give_up():
    hass, entry, calls = await _ps_held()

    async def fault(_service):
        await _asyncio.Event().wait()

    hass.fault = fault
    gave = []
    log = logging.Handler(logging.WARNING)
    log.emit = lambda r: gave.append(r) if "Gave up" in r.getMessage() else None
    logging.getLogger("heatpump_optimizer").addHandler(log)
    wait, _rb_or.STOP_WAIT_S = _rb_or.STOP_WAIT_S, 0.05
    try:
        async with _asyncio.timeout(1):
            await ha_stop_event(hass)
    finally:
        _rb_or.STOP_WAIT_S = wait
        logging.getLogger("heatpump_optimizer").removeHandler(log)
    return len(gave)


_ps_check("a stop whose first try used the whole wait does not try again", _ps_one_give_up(), 1)


async def _ps_closed_off():
    hass, entry, calls = await _ps_held()
    hass.states.set("switch.hp", FakeState("unavailable"))
    await ha_stop_event(hass)
    hass.states.set("switch.hp", FakeState("off"))
    sent = await _rb_or.async_restore(hass, entry, entry.runtime_data._config, "mode_off")
    return sent, list(calls)


_ps_check("after the stop an off cycle restores nothing", _ps_closed_off(), (0, []))


async def _ps_disarm_saved():
    hass, entry, calls = await _ps_held()
    await entry.runtime_data._write_supply(True)
    return _PS_KEY in _rb_storage._DISK.get(f"heatpump_optimizer_{entry.entry_id}_off_restore", "")


_ps_check("the hold ended by the on write is gone from disk too", _ps_disarm_saved(), False)


async def _ps_already_off():
    hass, entry, calls = await _ps_up(on=False)
    await entry.runtime_data._write_supply(False)
    return list(calls)


_ps_check("an already-off switch is still written off", _ps_already_off(), ["turn_off"])


async def _ps_remove_unloaded():
    hass, entry, calls = await _ps_held()
    hass.states.set("switch.hp", FakeState("unavailable"))
    await ha_stop_event(hass)
    hass.states.set("switch.hp", FakeState("off"))
    calls.clear()
    await _rb_integ.async_remove_entry(hass, FakeEntry(data=entry.data, entry_id=entry.entry_id))
    return list(calls)


_ps_check("removing an entry that was never loaded turns on a switch left off", _ps_remove_unloaded(), ["turn_on"])


async def _ps_defaults():
    hass, entry, calls = await _ps_up()
    return (_rb_or.STOP_WAIT_S, _rb_or.Restorer("number.x", None, neutral=0.0).switch,
            "plan_stale" in _rb_or.HOLDS[_PS_KEY].exits, "plan_stale" in _rb_or.HOLDS[_pa.CONSUMER].exits, _pa._supply_restorer(entry.runtime_data._config).neutral,
            _pa.supply_on(SimpleNamespace(hass=hass, config=entry.runtime_data._config)))


_ps_check("registrations and defaults", _ps_defaults(), (10.0, False, True, False, 1.0, True))


async def _ps_rearm():
    hass, entry, calls = await _ps_held()
    await _rb_unload(_rb_integ, hass, entry)
    await _rb_setup(_rb_integ, hass, entry)
    calls.clear()
    await entry.runtime_data._write_supply(False)
    return list(calls)


_ps_check("a reloaded entry arms and writes again", _ps_rearm(), ["turn_off"])


def _ps_live(hass):
    """The switch's states written as Home Assistant writes them, each change told to the listeners.

    ``put(value, context, **attributes)``: the context is the writer's, attribute writes included;
    ``last_changed`` moves with the value alone; an identical write is no event.
    """
    hass.async_create_task = lambda coro, name=None, eager_start=True: _asyncio.ensure_future(coro)
    clock = [_R11AR_T0]

    def put(value, context=None, **attributes):
        old, clock[0] = hass.states.get(hass.ps_ent), clock[0] + timedelta(seconds=1)
        new = FakeState(value, last_updated=clock[0], attributes={**old.attributes, **attributes})
        if (new.state, new.attributes) == (old.state, old.attributes):
            return
        new.context = context or _ps_Context()
        if new.state == old.state:
            new.last_changed = old.last_changed
        hass.states.set(hass.ps_ent, new)
        event = SimpleNamespace(data={"entity_id": hass.ps_ent, "old_state": old, "new_state": new})
        for _ids, action in [x for x in getattr(hass, "state_listeners", []) if x[0] == [hass.ps_ent]]:
            action(event)

    hass.ps_put = put
    return put


def _ps_user():
    return _ps_Context(user_id="u")


async def _ps_story(ent, steps, leave):
    """The switch's end after ``steps`` and ``leave``; a step is ``write(on)``, a state write or a refusal."""
    hass, entry, calls = await _ps_up(ent=ent)
    put, on = _ps_live(hass), _PS_DOMAINS[ent]

    async def refuse(_service):
        raise RuntimeError("no answer")

    for step in steps:
        what, who = step if isinstance(step, tuple) else (step, None)
        if what in ("write off", "write on"):
            await entry.runtime_data._write_supply(what == "write on")
        elif what == "refused off":  # armed, the device still on
            hass.fault = refuse
            await entry.runtime_data._write_supply(False)
            hass.fault = None
        elif what == "attribute":
            put(hass.states.get(ent).state, who, temperature=23.0)
        else:
            put(on if what == "on" else what, who)
        await _ps_spin()
    calls.clear()
    if leave == "mode Off":
        await entry.runtime_data.async_set_mode(_RB_OFF)
        return _ps_end(hass, entry, calls)
    return await _ps_leave(leave, hass, entry, calls)


_ps_P = _ps_user()
#: What happened to the switch -> whether the way out turns it on: only the optimizer's own off is undone.
_PS_STORIES = {
    "held off": (["write off"], True),
    "held off, then an attribute changed by nobody named": (["write off", "attribute"], True),
    "held off, then an attribute (a set-point) changed by a person": (["write off", ("attribute", _ps_user())], True),
    "a person's set-point, then the optimizer's off": ([("attribute", _ps_user()), "write off"], True),
    "a person's set-point under an off that lands late": (["refused off", ("attribute", _ps_P), ("off", _ps_P)], True),
    "a person turned it on, then off": (["write off", ("on", _ps_user()), ("off", _ps_user())], False),
    "a person's on and off, then a set-point by nobody named":
        (["write off", ("on", _ps_user()), ("off", _ps_user()), "attribute"], False),
    "a person's off after the device refused the optimizer's": (["refused off", ("off", _ps_user())], False),
    "that off, then an attribute changed by nobody named": (["refused off", ("off", _ps_user()), "attribute"], False),
    "the optimizer's off landing late": (["refused off", "off"], True),
    "a dropout during the hold": (["write off", "unavailable", "off"], True),
    "a dropout during the hold, back with a person's context":
        (["write off", "unavailable", ("off", _ps_user())], True),
    "a dropout, back on, then off at the wall": (["write off", "unavailable", "on", "off"], False),
    "unknown, back on, then off at the wall": (["write off", "unknown", "on", "off"], False),
    "a dropout before the off landed": (["refused off", "unavailable", "on", "off"], True),
    "a dropout and back on, then the optimizer's off": (["write off", "unavailable", "on", "write off"], True),
}
for _ps_ent, _ps_on in _PS_DOMAINS.items():
    for _ps_way in ("stop", "unload", "mode Off"):
        for _ps_what, (_ps_steps, _ps_back) in _PS_STORIES.items():
            _ps_check(f"{_ps_ent.split('.')[0]}, {_ps_way}: {_ps_what}: {'turned on' if _ps_back else 'left off'}",
                      _ps_story(_ps_ent, _ps_steps, _ps_way), (["turn_on"], _ps_on, False) if _ps_back else ([], "off", False))


async def _ps_unloaded(steps, leave):
    """A failed unload, ``steps`` on the switch with no entry loaded, then the next step of the entry."""
    hass, entry, calls = await _ps_up()
    put = _ps_live(hass)
    await entry.runtime_data._write_supply(False)
    put("unavailable")
    await _rb_unload(_rb_integ, hass, entry)
    for value, who, *power in steps:
        put(value, who, **({"power": power[0]} if power else {}))
        await _ps_spin()
    calls.clear()
    if leave == "removal":
        await _rb_integ.async_remove_entry(hass, entry)
        return list(calls), hass.states.get("switch.hp").state
    log = _ps_Log()
    logging.getLogger("heatpump_optimizer").addHandler(log)
    try:
        if leave == "restart":
            hass, entry, _calls = await _ps_up(on=False, entry_id=entry.entry_id)
        else:
            await _rb_setup(_rb_integ, hass, entry)
    finally:
        logging.getLogger("heatpump_optimizer").removeHandler(log)
    return _PS_KEY in _rb_or.diagnostics(entry)["armed"], len(log.left_off)


#: What happened to the switch with no entry loaded -> whether it is still the optimizer's to turn on.
_PS_UNLOADED = {
    "back and still off": ([("off", None)], True),
    "back and still off, an attribute changed by a person since": ([("off", None), ("off", _ps_user(), 1.0)], True),
    "a person's on and off": ([("on", _ps_user()), ("off", _ps_user())], False),
    "an on and off naming nobody": ([("on", None), ("off", None)], False),
    "a person's on and off, an attribute changed since":
        ([("on", _ps_user()), ("off", _ps_user()), ("off", None, 1.0)], False),
}
for _ps_what, (_ps_steps, _ps_back) in _PS_UNLOADED.items():
    _ps_check(f"no entry loaded, {_ps_what}, then a removal: {'turned on' if _ps_back else 'left off'}",
              _ps_unloaded(_ps_steps, "removal"), (["turn_on"], "on") if _ps_back else ([], "off"))
    for _ps_way in ("setup", "restart"):
        _ps_check(f"no entry loaded, {_ps_what}, then a {_ps_way}: {'owed, one warning' if _ps_back else 'nothing owed'}",
                  _ps_unloaded(_ps_steps, _ps_way), (_ps_back, int(_ps_back)))


async def _ps_before_setup(steps, leave):
    """A stop the switch did not answer, ``steps`` in the next process before the entry is set up or removed."""
    hass, entry, calls = await _ps_held()
    put = _ps_live(hass)
    put("unavailable")
    await ha_stop_event(hass)
    for value, who, *power in steps:
        put(value, who, **({"power": power[0]} if power else {}))
    entry = FakeEntry(data=entry.data, entry_id=entry.entry_id)  # a new entry: nothing of the last process is known
    calls.clear()
    if leave == "removal":
        await _rb_integ.async_remove_entry(hass, entry)
        return list(calls), hass.states.get("switch.hp").state
    await _rb_setup(_rb_integ, hass, entry)
    return _PS_KEY in _rb_or.diagnostics(entry)["armed"]


for _ps_what, _ps_steps, _ps_back in (
        ("nobody touched the switch", [("off", None)], True),
        ("a person turned it on and off", [("on", _ps_user()), ("off", _ps_user())], False),
        ("a person changed only an attribute", [("off", None), ("off", _ps_user(), 1.0)], True)):
    _ps_check(f"after a restart, before the setup, {_ps_what}: {'still owed' if _ps_back else 'nothing owed'}",
              _ps_before_setup(_ps_steps, "setup"), _ps_back)
    _ps_check(f"after a restart, never set up, {_ps_what}: a removal {'turns it on' if _ps_back else 'leaves it off'}",
              _ps_before_setup(_ps_steps, "removal"), (["turn_on"], "on") if _ps_back else ([], "off"))


async def _ps_after_restart(steps):
    """A stop the switch did not answer, the next start with the switch off, ``steps``, then a stop."""
    hass, entry, calls = await _ps_held()
    hass.states.set("switch.hp", FakeState("unavailable"))
    await ha_stop_event(hass)
    hass, entry, calls = await _ps_up(on=False, entry_id=entry.entry_id)
    put = _ps_live(hass)
    for value in steps:
        put(value)
        await _ps_spin()
    calls.clear()
    return await _ps_leave("stop", hass, entry, calls)


_ps_check("after a restart: a dropout, back on, then off at the wall: left off",
          _ps_after_restart(["unavailable", "on", "off"]), ([], "off", False))
_ps_check("null, after a restart: a dropout alone: turned on", _ps_after_restart(["unavailable", "off"]), _PS_ON)


async def _ps_unread_at_setup():
    """Whether a failed unload's hold outlives a setup that finds the switch unavailable in a person's context."""
    hass, entry, calls = await _ps_held()
    _ps_live(hass)("unavailable", _ps_user())
    await _rb_unload(_rb_integ, hass, entry)
    await _rb_setup(_rb_integ, hass, entry)
    return _PS_KEY in _rb_or.diagnostics(entry)["armed"]


_ps_check("setup: an unavailable switch is no person's off", _ps_unread_at_setup(), True)


async def _ps_listeners(held):
    """How many listeners of the switch a setup, an unload, the next setup and a removal leave."""
    hass, entry, calls = await _ps_up()
    counts = []

    def count():
        counts.append(len([x for x in hass.state_listeners if "switch.hp" in x[0]]))

    count()
    if held:  # the unload cannot restore it
        await entry.runtime_data._write_supply(False)
        hass.states.set("switch.hp", FakeState("unavailable"))
    await _rb_unload(_rb_integ, hass, entry)
    count()
    await _rb_setup(_rb_integ, hass, entry)
    count()
    await _rb_unload(_rb_integ, hass, entry)
    await _rb_integ.async_remove_entry(hass, entry)
    count()
    return [n - counts[-1] for n in counts[:-1]], counts[-1]


_ps_check("an unload ends the switch's listener", _ps_listeners(False), ([1, 0, 1], 0))
_ps_check("one that leaves the switch held keeps it, the next setup does not stack it, a removal ends it",
          _ps_listeners(True), ([1, 1, 1], 0))


async def _ps_other_stop_key():
    """The switches watched, a key given back at the stop whose target is no switch registered beside the pump's."""
    hass, entry, calls = await _ps_up()
    _rb_or.register_consumer("ps_probe", lambda _config: _rb_or.Restorer("number.probe", None, neutral=0.0))
    _rb_or.HOLDS["ps_probe"] = _rb_or.Kind("a probe", frozenset(("stop",)))
    try:
        return sorted(_rb_or._stop_switches(entry.runtime_data._config))
    finally:
        del _rb_or.HOLDS["ps_probe"], _rb_or._FACTORIES["ps_probe"]


_ps_check("only an on/off target is watched for who turned it off", _ps_other_stop_key(), [_PS_KEY])


async def _ps_fresh_process(ent, armed):
    """A removal where nothing of the integration but its package was ever imported, the record on disk."""
    hass, entry, calls = await _ps_held(ent=ent)
    hass.ps_put("unavailable" if armed else "off")
    await ha_stop_event(hass)
    hass.ps_put("off")
    calls.clear()
    name = _rb_integ.__name__
    mine = {k: sys.modules.pop(k) for k in list(sys.modules) if k == name or k.startswith(name + ".")}
    try:
        fresh = importlib.import_module(name)
        early = [m for m in ("pump_arbiter", "off_restore") if f"{name}.{m}" in sys.modules]
        await fresh.async_remove_entry(hass, FakeEntry(data=entry.data, entry_id=entry.entry_id))
    finally:
        for k in [k for k in sys.modules if k == name or k.startswith(name + ".")]:
            del sys.modules[k]
        sys.modules.update(mine)
    return early, list(calls), f"heatpump_optimizer_{entry.entry_id}_off_restore" in _rb_storage._DISK


for _ps_ent in _PS_DOMAINS:
    _ps_check(f"{_ps_ent.split('.')[0]}: a removal in a process that never loaded the entry turns on a switch left off",
              _ps_fresh_process(_ps_ent, True), ([], ["turn_on"], False))
_ps_check("null: with nothing owed on disk that removal writes nothing",
          _ps_fresh_process("switch.hp", False), ([], [], False))

R.section("R12-SEAM-actuation-feedback part 1: the hot-water run the pump cannot start (#4404)")
# Every case drives the arbiter's own functions on ``_FbCoord``.
from heatpump_optimizer import duty_switch as _al_ds  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _AlConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _AlState  # noqa: E402


def _al_cfg(coord, **extra):
    coord._config = _AlConfig.from_mapping({**dict(coord._config), **extra})
    return coord


# --- a planned hot-water run on a tank the pump would not start on (#4404) ---
_AL_SEL, _AL_TANK, _AL_CLIMATE, _AL_DUTY = "select.al_mode", "sensor.al_tank", "climate.al_dhw", "sensor.al_duty"
_AL_OPTIONS = ["Heating", "DHW (Hot Water)", "Heating + DHW"]


def _al_dhw(tank=45.0, *, space=(0.0, 1.5, 1.5, 0.0), dhw=(0.0, 2.0, 2.0, 0.0), mode="Heating", cls=None,
            assumed=False, climate=None, duty=None, hyst=5.0, **cfg):
    """A Control install with a mode select and a tank probe (``tank`` None: none), its class settled ``cls``."""
    coord = _FbCoord(plan_kw=list(space) + [0.0] * (24 - len(space)))
    coord._optimization_result.dhw_power_schedule = list(dhw) + [0.0] * (24 - len(dhw))
    attrs = {"options": list(_AL_OPTIONS), **({"assumed_state": True} if assumed else {})}
    coord.hass.states.set(_AL_SEL, FakeState(mode, attributes=attrs))
    extra = {"heat_pump_mode_entity": _AL_SEL, "space_setpoint_power_feedback": False, **cfg}
    if tank is not None:
        coord.hass.states.set(_AL_TANK, FakeState(str(tank), unit="°C"))
        extra["dhw_temp_entity"] = _AL_TANK
    if climate is not None:
        coord.hass.states.set(_AL_CLIMATE, FakeState("heat", attributes={
            "hvac_action": climate, "min_temp": 30, "max_temp": 60, "temperature": 48, "current_temperature": tank}))
        extra["dhw_setpoint_entity"] = _AL_CLIMATE
    if duty is not None:
        coord.hass.states.set(_AL_DUTY, FakeState(duty))
        extra["heat_pump_duty_entity"] = _AL_DUTY
    _al_cfg(coord, **extra)
    coord._thermal_params.dhw_cycle_temp, coord._thermal_params.dhw_enabled = None, True
    coord._thermal_params.dhw_store = SimpleNamespace(store_temp_for_tap=lambda tap_c: tap_c)
    coord._thermal_params.dhw_min_temp = 38.0
    coord._current_state = SimpleNamespace(
        outdoor_temperature=4.0, room_temperature=21.0, dhw_temperature=55.0 if tank is None else tank, dhw_start_hysteresis_k=hyst)
    rec = _al_ds.record_for(coord)
    rec.signal.tracker.settled = cls
    return coord, rec


def _al_step(coord, step, minute=1):
    """The hot water ``_effective`` serves at plan step ``step``, kW."""
    now = _FB_T0 + timedelta(minutes=15 * step + minute)
    return _ca_pa._effective(_al_ds.record_for(coord), _ca_boost.held_for(coord), coord.arbiter_inputs(), now).plan.dhw_power_schedule[step]


def _al_open(**kw):
    """Whether the run opening at step 1 is served."""
    return _al_step(_al_dhw(**kw)[0], 1) == 2.0


_BOTH_AL, _DHW_AL = "Heating + DHW", "DHW (Hot Water)"
_al_rule = {
    "warm, unsettled": _al_open(), "warm, stopped": _al_open(cls=False), "warm, running, heating": _al_open(cls=True),
    "warm, left in hot water, unsettled": _al_open(mode=_DHW_AL), "warm, running in a combined mode": _al_open(mode=_BOTH_AL, cls=True),
    "at the start temperature": _al_open(tank=43.0),
    "just under it": _al_open(tank=42.9), "no probe": _al_open(tank=None), "hysteresis unread": _al_open(hyst=None),
    "running in hot water": _al_open(mode=_DHW_AL, cls=True),
    "the climate heats": _al_open(climate="heating"), "the duty role reads hot water": _al_open(duty="dhw"),
    "running in hot water, assumed": _al_open(mode=_DHW_AL, cls=True, assumed=True),
    "the climate idles, running in hot water": _al_open(mode=_DHW_AL, cls=True, climate="idle"),
}
_al_served = {"just under it", "no probe", "hysteresis unread", "running in hot water", "the climate heats", "the duty role reads hot water"}
R.check(
    "a planned hot-water run opens on a tank under its start temperature, on either of those unread, or on a charge "
    "the pump, its climate or its class with a read-back hot-water mode reports; never on the plan, the mode left "
    "standing or an assumed state (#4404)",
    {k for k, v in _al_rule.items() if v} == _al_served,
    f"{_al_rule}",
)


def _al_walk(tanks, cls=None, steps=None, **kw):
    """Steps served as the tank reads ``tanks`` in turn, one pass a step."""
    coord, rec = _al_dhw(tank=tanks[0], dhw=[2.0] * 12, space=[0.0] * 12, cls=cls, **kw)
    out = []
    for i, tank in zip(steps or range(len(tanks)), tanks):
        coord.hass.states.get(_AL_TANK).state = str(tank)
        out.append(_al_step(coord, i) > 0.0)
    return out


R.check(
    "a run open on one step stays open on the next as the tank warms; one judged closed opens once the tank is under its start temperature",
    _al_walk((42.0, 45.0, 47.0)) == [True] * 3 and _al_walk((45.0, 44.0, 42.0)) == [False, False, True],
    f"{_al_walk((42.0, 45.0, 47.0))} {_al_walk((45.0, 44.0, 42.0))}",
)
_al_gaps = [_al_walk((42.0, 45.0), steps=(4, 4 + n), cls=False)[1] for n in (1, 2, 7)]
R.check("an open run stays open to its end, also over steps no pass read", _al_gaps == [True] * 3, f"{_al_gaps}")


def _al_charge(reads, **kw):
    """``rec.charge`` after each tank reading of one step."""
    coord, rec = _al_dhw(tank=reads[0], **kw)
    out = []
    for tank in reads:
        if tank is not None:
            coord.hass.states.get(_AL_TANK).state = str(tank)
        _al_step(coord, 1)
        out.append(rec.charge)
    return out


_al_tank = {
    "to the set-point": _al_charge((42.0, 45.0, 47.9, 48.0, 47.9), mode=_DHW_AL), "a tap": _al_charge((42.0, 46.0, 45.1, 46.1), mode=_BOTH_AL),
    "a fall": _al_charge((42.0, 46.0, 45.0, 45.9), mode=_BOTH_AL), "a fall from the first reading": _al_charge((42.9, 41.0, 42.9, 43.0), mode=_BOTH_AL),
    "never under the start": _al_charge((43.0, 47.0), mode=_DHW_AL), "a stopped class": _al_charge((42.0, 45.0), cls=False, mode=_DHW_AL),
    "a mode without hot water, running": _al_charge((42.0,), cls=True), "switched off": None,
    "no probe": _al_charge((None,), mode=_BOTH_AL), "no probe, stopped": _al_charge((None,), cls=False, mode=_BOTH_AL),
    "hysteresis unread": _al_charge((47.0,), hyst=None, mode=_BOTH_AL), "no probe, none planned": _al_charge((None,), dhw=(0.0,) * 4, mode=_BOTH_AL),
}
_al_off = _al_dhw(tank=42.0, mode=_DHW_AL, heat_pump_switch_entity="switch.al")[0]
_al_off.hass.states.set("switch.al", FakeState("off"))
_al_step(_al_off, 1)
_al_tank["switched off"] = _al_ds.record_for(_al_off).charge
R.check(
    "the tank is evidence of a charge from under its start temperature to the set-point or to 1 K under its highest reading, which "
    "a tap in the charge stays inside, and past either not until under the start again; "
    "a stopped or switched-off pump and a mode without hot water say no; an unread tank or start takes the plan's run for one",
    _al_tank == {"to the set-point": [True, True, True, False, False], "a tap": [True] * 4,
                 "a fall": [True, True, False, False], "a fall from the first reading": [True] * 4,
                 "never under the start": [False, False], "a stopped class": [False, False],
                 "a mode without hot water, running": [False], "switched off": False, "no probe": [True], "no probe, stopped": [False],
                 "hysteresis unread": [True], "no probe, none planned": [False]},
    f"{_al_tank}",
)

_al_missed = _al_dhw(tank=42.0, dhw=(2.0, 2.0, 0.0, 0.0, 2.0, 2.0), space=(1.5,) * 6, mode=_BOTH_AL)
_al_miss = []
for _al_i, _al_t in enumerate((42.0, 47.8, 47.2, 46.8, 44.5, 42.9)):
    _al_missed[0].hass.states.get(_AL_TANK).state = str(_al_t)
    _al_step(_al_missed[0], _al_i)
    _al_miss.append((_al_missed[1].charge, _al_missed[1].run_open))
R.check(
    "a charge whose probe never shows the set-point ends as the tank falls: the next planned run finds none and stays closed "
    "until the tank is under its start temperature, on an install with no report from the pump",
    _al_miss == [(True, True), (True, True), (True, None), (False, None), (False, False), (True, True)],
    f"{_al_miss}",
)

_al_gone = _al_dhw(tank=42.0, dhw=(2.0, 2.0, 0.0, 0.0, 2.0, 2.0), space=(1.5,) * 6, mode=_BOTH_AL)
for _al_i, _al_t in enumerate((42.0, 47.8, 47.2, 46.8, 44.5)):
    _al_gone[0].hass.states.get(_AL_TANK).state = str(_al_t)
    _al_step(_al_gone[0], _al_i)
_al_gone_before = (_al_gone[1].charge, _al_gone[1].run_open)
_al_gone[0].hass.states.get(_AL_TANK).state = "unavailable"
_al_step(_al_gone[0], 4)
R.check(
    "a probe that goes unread inside a step whose run was judged closed makes no charge of the plan's run",
    _al_gone_before == (False, False) == (_al_gone[1].charge, _al_gone[1].run_open),
    f"{_al_gone_before} {(_al_gone[1].charge, _al_gone[1].run_open)}",
)
_al_next = []
for _al_i in (5, 5):
    _al_step(_al_gone[0], _al_i)
    _al_next.append((_al_gone[1].charge, _al_gone[1].run_open))
R.check(
    "a new planned step with the probe still unread is a charge from its first pass, whatever the step before was judged",
    _al_next == [(True, True)] * 2, f"{_al_next}",
)


def _al_unasked(setpoint, reads=(40.0, 45.0)):
    """``rec.charge`` after each tank reading with no hot water planned, the pump's own set-point reading ``setpoint``."""
    coord, rec = _al_dhw(tank=reads[0], dhw=(0.0,) * 4, mode=_BOTH_AL, dhw_setpoint_entity="number.al_dhw")
    coord.hass.states.set("number.al_dhw", FakeState(setpoint, unit="°C"))
    out = []
    for tank in reads:
        coord.hass.states.get(_AL_TANK).state = str(tank)
        _al_step(coord, 1)
        out.append((rec.charge, rec.run_open))
    return out


_al_own = {s: _al_unasked(s) for s in ("48", "40", "unknown")}
R.check(
    "with no hot water planned the tank is judged on the set-point the pump holds: a charge it began runs on at 48 °C and none "
    "does at the 40 °C Control parks it on; one unread is the step's target",
    _al_own == {"48": [(True, None)] * 2, "40": [(False, None)] * 2, "unknown": [(True, None)] * 2},
    f"{_al_own}",
)


def _al_arbitrated(tank, **kw):
    """The mode and hot-water writes of one Control pass at the step's start."""
    coord, _rec = _al_dhw(tank=tank, **kw)
    _ca_pa.state_for(coord).loaded = True
    _asyncio.run(_ca_pa._arbitrate(coord, _ca_pa.state_for(coord), coord.arbiter_inputs(), "control", _FB_T0 + timedelta(minutes=16)))
    return [d.get("option") for _d, _s, d in coord.hass.services.calls if d.get("entity_id") == _AL_SEL]


_al_wrote = {
    "both, tank 45": _al_arbitrated(45.0, mode=_BOTH_AL), "both, tank 40": _al_arbitrated(40.0),
    "hot water only, tank 45": _al_arbitrated(45.0, space=(0.0,)), "hot water only, tank 40": _al_arbitrated(40.0, space=(0.0,)),
}
R.check(
    "a both step whose run the pump would not start serves heating, and a hot-water step writes no mode; null "
    "control: a tank under its start temperature gets the hot-water mode on each",
    _al_wrote == {"both, tank 45": ["Heating"], "both, tank 40": [_DHW_AL], "hot water only, tank 45": [], "hot water only, tank 40": [_DHW_AL]},
    f"{_al_wrote}",
)


def _al_booked(tank):
    """The duty the ledger is handed on a both step, and the reason its row closes with."""
    coord, _rec = _al_dhw(tank=tank)
    held, seen, real = _ca_pa.state_for(coord), [], _ca_pa._observe
    held.loaded = True
    _ca_pa._observe = lambda *a, **kw: seen.append((a[2], a[1].plan.dhw_power_schedule[1])) or real(*a, **kw)
    try:
        _asyncio.run(_ca_pa._arbitrate(coord, held, coord.arbiter_inputs(), "control", _FB_T0 + timedelta(minutes=16)))
    finally:
        _ca_pa._observe = real
    return seen


R.check("the ledger books the plan's own duty and hot water on a dropped run, as on a served one",
        _al_booked(45.0) == _al_booked(40.0) == [("both", 2.0)], f"{_al_booked(45.0)} {_al_booked(40.0)}")


def _al_lapsed(tank, room=15.0):
    """The duty the ledger freezes for a hot-water step 100 min into a hot-water-only stretch."""
    coord, _rec = _al_dhw(tank=tank, space=(0.0, 0.0, 0.0, 0.0))
    coord._current_state.room_temperature = room
    coord._optimization_result.optimal_setpoints = [21.0] * 24
    held, now = _ca_pa.state_for(coord), _FB_T0 + timedelta(minutes=16)
    held.loaded, held.dhw_since = True, now - timedelta(minutes=100)
    _asyncio.run(_ca_pa._arbitrate(coord, held, coord.arbiter_inputs(), "control", now))
    return held.step["planned"]


_al_lapses = _al_lapsed(45.0), _al_lapsed(40.0), _al_lapsed(40.0, 23.0)
R.check("a dropped hot-water step stays the booked one in the ledger past the lease; null: one the pump serves is "
        "the baseline there, and the booked one in a house at the plan's temperature",
        _al_lapses == ("dhw", None, "dhw"), f"{_al_lapses}")
_al_pending = []
for _al_cls in (False, True):
    _al_c, _al_r = _al_dhw(mode=_DHW_AL, cls=not _al_cls)
    _al_r.signal.tracker.pending = (_al_cls, _FB_T0)
    _al_pending.append(_al_step(_al_c, 1) > 0.0)
R.check("a pending class is the newest reading: a stop not yet settled ends the evidence of a charge, a start gives it",
        _al_pending == [False, True], f"{_al_pending}")
_al_combi = []
for _al_is in (True, False):
    _al_c, _al_r = _al_dhw(tank=None, mode=_BOTH_AL, buffer_tank_temp_entity="sensor.al_buffer")
    _al_c.hass.states.set("sensor.al_buffer", FakeState("45.0", unit="°C"))
    if _al_is:
        _al_c._thermal_params.one_store = True
    _al_combi.append((_al_step(_al_c, 1), _al_r.charge))
R.check("a combi tank with no hot-water probe is judged on its buffer probe; null control: another plant's buffer is no tank reading",
        _al_combi == [(0.0, False), (2.0, True)], f"{_al_combi}")
_al_combi_rl = []
for _al_one, _al_rl, _al_has_top in (
    (True, False, False),   # uniform / tank_in_tank, buffer only -> sole probe stands for store
    (True, True, False),    # layered, buffer only -> sole probe stands for store
    (True, False, True),    # uniform / tank_in_tank, both probes, top unavailable -> lower probe refused
    (True, True, True),     # layered, both probes, top unavailable (null control) -> falls back to lower
    (False, True, False),   # separate, buffer only (null control) -> buffer is no DHW reading
):
    _al_extra = {"buffer_tank_temp_entity": "sensor.al_buffer"}
    if _al_has_top:
        _al_extra["dhw_temp_entity"] = _AL_TANK
    _al_c, _al_r = _al_dhw(tank=None, mode=_BOTH_AL, **_al_extra)
    if _al_has_top:
        _al_c.hass.states.set(_AL_TANK, FakeState("unavailable"))
    _al_c.hass.states.set("sensor.al_buffer", FakeState("45.0", unit="°C"))
    _al_c._thermal_params.one_store = _al_one
    _al_c._thermal_params.combi_read_lower_probe = _al_rl
    _al_combi_rl.append((_al_step(_al_c, 1), _al_r.charge))
R.check("a combi store's note_charge asks the probe owner: sole buffer probe is read for every combi kind, lower probe is refused when read_lower=False and a top probe is configured, and separate tanks never cross",
        _al_combi_rl == [(0.0, False), (0.0, False), (2.0, True), (0.0, False), (2.0, True)], f"{_al_combi_rl}")


_al_lc, _al_lr = _al_dhw(tank=45.0, dhw=(0.0, 0.5, 0.5, 0.0))
_al_latch = [_al_step(_al_lc, 1)]
_al_lc.hass.states.get(_AL_TANK).state = "42.0"
_al_latch += [_al_step(_al_lc, 1, minute=9), _al_step(_al_lc, 2)]
_al_idle = _ca_pa._effective(_al_lr, _ca_boost.held_for(_al_lc), _al_lc.arbiter_inputs(), _FB_T0 + timedelta(minutes=46))
R.check(
    "a run judged closed stays closed for its step and is judged again on the next, at any hot-water level; a step with no hot "
    "water forgets it",
    _al_latch == [0.0, 0.0, 0.5] and _al_lr.run_open is None and _al_idle.plan is _al_lc._optimization_result,
    f"{_al_latch} {_al_lr.run_open}",
)
_al_bc, _al_br = _al_dhw(tank=45.0)
_al_bh = SimpleNamespace(active=lambda channel, _now: _al_bh.on and channel == _ca_boost.CHANNEL_DHW, on=False)
_al_ends = []
for _al_bh.on in (False, True, False):
    _al_ends.append(_ca_pa._effective(_al_br, _al_bh, _al_bc.arbiter_inputs(), _FB_T0 + timedelta(minutes=16)).plan.dhw_power_schedule[1])
R.check("a hot-water boost serves a run judged closed, and once it ends inside the step the run is judged again",
        _al_ends == [0.0, 2.0, 0.0], f"{_al_ends}")
_al_short = _al_dhw(tank=45.0)[0]
_al_short._optimization_result.dhw_power_schedule = [0.0]
try:
    _al_past = _ca_pa._effective(_al_ds.record_for(_al_short), _ca_boost.held_for(_al_short), _al_short.arbiter_inputs(),
                                 _FB_T0 + timedelta(minutes=16)).plan is _al_short._optimization_result
except IndexError as _al_err:
    _al_past = repr(_al_err)
R.check("a hot-water plan shorter than the space plan has no run to judge past its end", _al_past is True, str(_al_past))


def _al_applied(mode):
    """What a full pass under duty ``mode`` leaves of a run latched under Control."""
    coord, rec = _al_dhw(pump_duty_mode=mode)
    _ca_pa.state_for(coord).loaded = True
    rec.run_open = rec.charge = True
    _asyncio.run(_ca_pa.apply(coord, _FB_T0 + timedelta(minutes=1)))
    return rec.run_open, rec.charge


R.check("a pass with duty Off or Observe forgets a run latched under Control",
        _al_applied("off") == _al_applied("observe") == (None, None), f"{_al_applied('off')} {_al_applied('observe')}")


def _al_freq(tank, signals=None, action=None, **plant):
    """The kW the frequency write, its published view and its watchdog read at a both step on a tank at ``tank``."""
    coord, _rec = _al_dhw(tank=tank, compressor_freq_entity="number.al_hz", **plant)
    coord.hass.states.set("number.al_hz", FakeState("50", attributes={"min": 20, "max": 120}))
    asked, struck = [], []
    coord._current_action = action or {"power": 1.5, "dhw_power": 2.0}
    coord._commanded_split = lambda: Coord._commanded_split(coord)
    coord._freq_mode = lambda: "control"
    coord._plan_is_stale = lambda: False
    coord._freq_entity_reading = lambda: (20.0, 20.0, 120.0, None)
    coord._freq_fallback, coord._measured_power, coord._pump_signals = False, None, _ca_pa.pump_signals.PumpSignals(**(signals or {}))
    learners_of(coord).freq_map = SimpleNamespace(recommend=lambda kw, lo, hi: asked.append(kw), summary=lambda lo, hi: {},
                                      evidence_exhausted=lambda kw, lo, hi: asked.append(kw))
    coord._freq_watchdog = SimpleNamespace(commanded=50.0, strikes=0, note_report=lambda hz, active: struck.append(active), due=lambda shown, step, kw, limit, recommend, now: recommend(kw))
    _ca_dt.freeze(_FB_T0 + timedelta(minutes=16))
    try:
        _asyncio.run(Coord._command_frequency(coord))
        Coord._freq_view(coord)
        Coord._observe_frequency(coord)
        if tank == 45.0:
            coord._current_action = {"power": 0.0, "dhw_power": 2.0}
            Coord._observe_frequency(coord)
    finally:
        _ca_dt.freeze(None)
    return asked, struck


_al_freqs = {tank: _al_freq(tank) for tank in (45.0, 40.0)}
R.check(
    "the frequency write, the published recommendation and the watchdog read the power served: a dropped run asks "
    "nothing of the compressor and is no strike; null control: a served run counts whole",
    _al_freqs == {45.0: ([1.5, 1.5, 1.5], [True, False]), 40.0: ([3.5, 3.5, 3.5], [True])},
    f"{_al_freqs}",
)


def _al_turn(key, owned, space, dhw):
    """The kW the frequency write, its view and its watchdog read, and the learners' split, with the mode read ``key``.

    The plan step books ``space`` and ``dhw``. A mode of the optimizer's own has moved on by now, and the select shows the
    step's. One that is not is read on Observe, and still shown."""
    signals = {"mode": _ca_pa.pump_mode.MODES[key], "mode_observed": True, "mode_owned": owned}
    action = {"power": space, "dhw_power": dhw}
    asked, struck = _al_freq(40.0, signals, action, space=(0.0, space), dhw=(0.0, dhw), pump_duty_mode="control" if owned else "observe",
                             mode="Heating" if (space if owned else key == "heat") else _DHW_AL)
    read = _ca_pa.pump_signals.PumpSignals(**signals)
    return asked, struck, Coord._commanded_split(SimpleNamespace(_current_action=action, _pump_signals=read))


_al_turns = {
    "charge, still in the heating it wrote": _al_turn("heat", True, 0.0, 2.0),
    "heat, still in the hot water it wrote": _al_turn("DHW", True, 1.5, 0.0),
    "both, still in the heating it wrote": _al_turn("heat", True, 1.5, 2.0),
    "charge, in a heating nobody here wrote": _al_turn("heat", False, 0.0, 2.0),
    "heat, in a hot water nobody here wrote": _al_turn("DHW", False, 1.5, 0.0),
    "both, in a heating nobody here wrote": _al_turn("heat", False, 1.5, 2.0),
}
R.check(
    "#5209: a step that changes duty asks the compressor for the power the plan books, whatever mode of its own the optimizer "
    "last read; a mode it did not write still asks for nothing it cannot serve, and the learners keep the mode read",
    _al_turns == {
        "charge, still in the heating it wrote": ([2.0] * 3, [True], (0.0, 0.0)),
        "heat, still in the hot water it wrote": ([1.5] * 3, [True], (0.0, 0.0)),
        "both, still in the heating it wrote": ([3.5] * 3, [True], (1.5, 0.0)),
        "charge, in a heating nobody here wrote": ([0.0] * 3, [False], (0.0, 0.0)),
        "heat, in a hot water nobody here wrote": ([0.0] * 3, [False], (0.0, 0.0)),
        "both, in a heating nobody here wrote": ([1.5] * 3, [True], (1.5, 0.0)),
    },
    f"{_al_turns}",
)


def _fk_day(duties, new=None, *, at=8, minutes=31, every=30, cycle=(), boost=None, options=("Heating", _DHW_AL, _BOTH_AL),
            deaf=(), fails=False, calls=None, turns=None, swept=(), stale=999, room=(), off=(), **cfg):
    """The production coordinator minute by minute on ``duties`` at 20 Hz per kW, ``new`` the plan of a cycle at minute ``at``.

    (minute, Hz, mode of the pump) of each frequency write, and (minute, Hz) of each change of the published one. The step tick
    runs ahead of the arbiter's pass, a disinfection holds through the ``cycle`` minutes, and the clock moves at every reading.
    The pump takes a mode as it is written; in the ``deaf`` minutes the call changes nothing, or ``fails``. ``calls``: their minutes.
    ``turns``: the modes the pump goes over to by itself, by minute. "S" in ``duties`` heats with 3 kW,
    as does the power sweep a cycle in the ``swept`` minutes starts. The plan is too old from the minute ``stale``. ``room``: the
    plan's limit of each step, kW. The optimizer is set to Off at the first minute of ``off`` and back at the second."""
    hass, data = _r11ar_hass(options=options), {**_r11ar_config(), "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0, **cfg}
    entry = FakeEntry(data={k: v for k, v in data.items() if v is not None}, entry_id=f"fk_{next(_R11AR_IDS)}")
    shows, take, asks = data.get("heat_pump_mode_entity") or "select.pump_mode", hass.services.async_call, [] if calls is None else calls
    if hass.states.get(shows) is None:
        hass.states.set(shows, FakeState("Heating", attributes={"options": list(options)}))
    coord, tick, sent, shown = _r11ar_coord(hass, entry), _cs_itertools.count(), [], []
    coord._mode, coord._optimization_result = _PA_AUTO, _r11ar_plan(duties.lower())
    coord._optimization_result.power_schedule = [3.0 if c == "S" else kw for c, kw in zip(duties, coord._optimization_result.power_schedule)]
    coord._optimization_result.dhw_room_kw = list(room)
    learners_of(coord).freq_map.recommend = lambda kw, lo, hi: min(max(20.0 * kw, lo), hi) if kw > 0.0 else None
    held, inputs, real, clock = _ca_pa.state_for(coord), coord.arbiter_inputs, (_ca_dt.now, _ca_dt.utcnow), [0]
    if cycle:
        coord.arbiter_inputs = lambda: _ml_replace(inputs(), cycle_duty="dhw", disinfecting=True) if clock[0] in cycle else inputs()
    if boost is not None:
        _ca_boost.held_for(coord).until[boost] = _R11AR_T0 + timedelta(hours=2)

    def overlaid(*a, real=coord._overlay_boost):
        real(*a)
        if clock[0] in swept:
            coord._current_action = {**coord._current_action, "mode": "system_identification", "kind": "power_sweep", "power": 3.0, "dhw_power": 0.0}
    coord._overlay_boost = overlaid

    async def device(domain, service, call=None, **kw):
        if service == "select_option":
            asks.append(clock[0])
            if clock[0] in deaf and fails:
                raise RuntimeError("the pump's cloud does not answer")
            if clock[0] in deaf:
                return None
            hass.states.get(call["entity_id"]).state = call["option"]
        return await take(domain, service, call, **kw)
    hass.services.async_call = device

    async def day():
        for clock[0] in range(minutes):
            m = clock[0]
            _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=m))
            hass.states.get(shows).state = (turns or {}).get(m, hass.states.get(shows).state)
            if m in off:
                await coord.async_set_mode(_PA_OFF if m == off[0] else _PA_AUTO, refresh=False)
            turned = new is not None and m == at
            if turned:
                coord._optimization_result = _r11ar_plan(new)
            if turned or m % every == 0:
                coord._last_optimization = _ca_dt.now()
                coord._cut_action()
                await coord._actuate_plan()
            if m == stale:
                coord._last_optimization = _R11AR_T0 - timedelta(days=1)
            calls = _r11ar_settle(hass)
            if held.wiring is not None:
                await _step_pass.supply_tick(held, held.wiring)
            calls += _r11ar_settle(hass)
            if held.wiring is None:  # the row's own ticker, until a cycle arms the minute pass
                await _ca_pa.apply(coord)
            calls += _r11ar_settle(hass)
            sent.extend((m, float(d["value"]), hass.states.get(shows).state)
                        for _dom, _svc, d in calls if (d or {}).get("entity_id") == "number.freq")
            asked = coord._freq_view()["recommended_hz"]
            if not shown or shown[-1][1] != asked:
                shown.append((m, asked))
    _ca_dt.now = lambda *a: real[0](*a) + timedelta(milliseconds=next(tick))
    _ca_dt.utcnow = lambda: real[1]() + timedelta(milliseconds=next(tick))
    try:
        _asyncio.run(day())
    finally:
        _ca_dt.now, _ca_dt.utcnow = real
        _ca_dt.freeze(None)
    return sent, shown


_fk_kept = {
    "a charge kept over a heating step": _r11ar_try(_fk_day, "ssss", "dsss"),
    "the same, kept to the step's last minute": _r11ar_try(lambda: _fk_day("ssss", "dsss", at=14, mode_leg_dhw_min_minutes=15)),
    "heating kept over a hot-water step": _r11ar_try(lambda: _fk_day("dsss", "dddd", at=20)),
    "a charge kept through what is left of a heating step": _r11ar_try(_fk_day, "dddd", "sddd"),
    "a disinfection held over a heating step": _r11ar_try(lambda: _fk_day("dsss", cycle=range(30))),
    "one that begins with a harder heating step": _r11ar_try(lambda: _fk_day("sSSS", cycle=range(15, 40))),
}
R.check(
    "#5209: while the pump is kept in the other duty than the step's, by a minimum leg or a held disinfection, no frequency is sent or "
    "shown for the step's own; it is sent in the minute the step's duty begins",
    _fk_kept == {
        "a charge kept over a heating step": (
            [(0, 30.0, "Heating"), (8, 40.0, _DHW_AL), (18, 30.0, "Heating")], [(0, 30.0), (8, 40.0), (15, None), (18, 30.0)]),
        "the same, kept to the step's last minute": (
            [(0, 30.0, "Heating"), (14, 40.0, _DHW_AL), (29, 30.0, "Heating")], [(0, 30.0), (14, 40.0), (15, None), (29, 30.0)]),
        "heating kept over a hot-water step": (
            [(0, 40.0, _DHW_AL), (15, 30.0, "Heating"), (25, 40.0, _DHW_AL)],
            [(0, 40.0), (15, 30.0), (20, None), (25, 40.0)]),
        "a charge kept through what is left of a heating step": ([(0, 40.0, _DHW_AL)], [(0, 40.0), (8, None), (15, 40.0)]),
        "a disinfection held over a heating step": (
            [(0, 40.0, _DHW_AL), (30, 30.0, "Heating")], [(0, 40.0), (15, None), (30, 30.0)]),
        "one that begins with a harder heating step": ([(0, 30.0, "Heating")], [(0, 30.0), (15, None)]),
    },
    f"{_fk_kept}",
)

_fk_calls = []
_fk_shown = {
    "the mode call changes nothing for five minutes": _r11ar_try(lambda: _fk_day("sd", deaf=range(15, 20))),
    "the same from hot water": _r11ar_try(lambda: _fk_day("ds", deaf=range(15, 20))),
    "the mode call fails for five minutes": _r11ar_try(lambda: _fk_day("sd", deaf=range(15, 20), fails=True, calls=_fk_calls, minutes=30)),
    "the mode is never taken": _r11ar_try(lambda: _fk_day("sd", deaf=range(15, 31))),
    "a read-only sensor shows heating throughout": _r11ar_try(lambda: _fk_day("sd", heat_pump_mode_entity="sensor.pump_mode")),
}
R.check(
    "#5209: a pump that does not take its mode, or whose mode is a read-only sensor, is sent and shown no frequency of the duty it is not "
    "in; it is sent once the pump shows the step's mode, and a mode call that fails is made once a minute",
    _fk_shown == {
        "the mode call changes nothing for five minutes": ([(0, 30.0, "Heating"), (22, 40.0, _DHW_AL)], [(0, 30.0), (15, None), (22, 40.0)]),
        "the same from hot water": ([(0, 40.0, _DHW_AL), (22, 30.0, "Heating")], [(0, 40.0), (15, None), (22, 30.0)]),
        "the mode call fails for five minutes": ([(0, 30.0, "Heating"), (20, 40.0, _DHW_AL)], [(0, 30.0), (15, None), (20, 40.0)]),
        "the mode is never taken": ([(0, 30.0, "Heating")], [(0, 30.0), (15, None)]),
        "a read-only sensor shows heating throughout": ([(0, 30.0, "Heating")], [(0, 30.0), (15, None)]),
    } and _fk_calls == [0, 15, 16, 17, 18, 19, 20],
    f"{_fk_shown} {_fk_calls}",
)

_fk_sensor = {"heat_pump_mode_entity": "sensor.pump_mode"}
_fk_turns = {
    "over to hot water and back in a heating step": _r11ar_try(
        lambda: _fk_day("sdss", minutes=46, turns={15: _DHW_AL, 30: "Heating", 36: _DHW_AL, 42: "Heating"}, **_fk_sensor)),
    "the same, a hot-water step known but never served": _r11ar_try(lambda: _fk_day("sds", minutes=41, turns={36: _DHW_AL}, **_fk_sensor)),
    "over to a duty no step has booked yet": _r11ar_try(lambda: _fk_day("ss", turns={8: _DHW_AL}, **_fk_sensor)),
    "over within five minutes of a write": _r11ar_try(lambda: _fk_day("dss", turns={0: _DHW_AL, 15: "Heating", 17: _DHW_AL}, **_fk_sensor)),
    "back the minute after the correction": _r11ar_try(
        lambda: _fk_day("sd", turns={15: _DHW_AL, 17: "Heating", 21: _DHW_AL}, **_fk_sensor)),
    "back two minutes after it": _r11ar_try(lambda: _fk_day("sd", turns={15: _DHW_AL, 17: "Heating", 22: _DHW_AL}, **_fk_sensor)),
    "over and back in a power sweep": _r11ar_try(lambda: _fk_day(
        "ddsd", every=20, minutes=38, swept=(20,), turns={0: _DHW_AL, 20: "Heating", 24: _DHW_AL, 33: "Heating"}, **_fk_sensor)),
    "over once the plan is too old": _r11ar_try(lambda: _fk_day("sd", minutes=29, stale=16, turns={15: _DHW_AL, 22: "Heating"}, **_fk_sensor)),
    "told hot water, still in the heating the step books": _r11ar_try(lambda: _fk_day("ssss", "dsss", deaf=range(8, 31))),
}
R.check(
    "#5209: a pump that goes over to the other duty by itself is sent the frequency last due for that duty, in the same minute or five "
    "minutes after the last write, none where none was due yet; one still in the step's duty keeps the step's",
    _fk_turns == {
        "over to hot water and back in a heating step": (
            [(0, 30.0, "Heating"), (15, 40.0, _DHW_AL), (30, 30.0, "Heating"), (36, 40.0, _DHW_AL), (42, 30.0, "Heating")],
            [(0, 30.0), (15, 40.0), (30, 30.0), (36, None), (42, 30.0)]),
        "the same, a hot-water step known but never served": (
            [(0, 30.0, "Heating"), (36, 40.0, _DHW_AL)], [(0, 30.0), (15, None), (30, 30.0), (36, None)]),
        "over to a duty no step has booked yet": ([(0, 30.0, "Heating")], [(0, 30.0), (8, None)]),
        "over within five minutes of a write": (
            [(0, 40.0, _DHW_AL), (15, 30.0, "Heating"), (20, 40.0, _DHW_AL)], [(0, 40.0), (15, 30.0), (17, None)]),
        "back the minute after the correction": (
            [(0, 30.0, "Heating"), (15, 40.0, _DHW_AL), (20, 30.0, "Heating"), (25, 40.0, _DHW_AL)], [(0, 30.0), (15, 40.0), (17, None), (21, 40.0)]),
        "back two minutes after it": (
            [(0, 30.0, "Heating"), (15, 40.0, _DHW_AL), (20, 30.0, "Heating"), (25, 40.0, _DHW_AL)], [(0, 30.0), (15, 40.0), (17, None), (22, 40.0)]),
        "over and back in a power sweep": (
            [(0, 40.0, _DHW_AL), (20, 60.0, "Heating"), (25, 40.0, _DHW_AL), (33, 60.0, "Heating")],
            [(0, 40.0), (20, 60.0), (24, None), (33, 60.0)]),
        "over once the plan is too old": ([(0, 30.0, "Heating"), (15, 40.0, _DHW_AL)], [(0, 30.0), (15, 40.0), (22, None)]),
        "told hot water, still in the heating the step books": ([(0, 30.0, "Heating")], [(0, 30.0), (8, None), (15, 30.0)]),
    },
    f"{_fk_turns}",
)


_fk_back = {0: _DHW_AL, 15: "Heating"}
_fk_limits = {
    "over to hot water by itself, the step limited to 1.6 kW": _r11ar_try(
        lambda: _fk_day("dsss", minutes=29, turns={**_fk_back, 21: _DHW_AL}, room=(4.0, 1.6, 1.6, 1.6), **_fk_sensor)),
    "the same with no limit": _r11ar_try(
        lambda: _fk_day("dsss", minutes=29, turns={**_fk_back, 21: _DHW_AL}, room=(4.0,) * 4, **_fk_sensor)),
    "still in heating in a hot-water step limited to 2.2 kW": _r11ar_try(
        lambda: _fk_day("Sd", minutes=29, room=(4.0, 2.2), **_fk_sensor)),
    "still in hot water 45 minutes on, in a step limited to 1.6 kW": _r11ar_try(
        lambda: _fk_day("dsss", minutes=59, turns={0: _DHW_AL}, room=(4.0, 4.0, 4.0, 1.6), **_fk_sensor)),
    "still in hot water where the plan allows none": _r11ar_try(
        lambda: _fk_day("ds", minutes=29, turns={0: _DHW_AL}, room=(4.0, 0.0), **_fk_sensor)),
    "over in the last minute of the second step after the one that booked it": _r11ar_try(
        lambda: _fk_day("dsss", minutes=56, turns={**_fk_back, 44: _DHW_AL}, **_fk_sensor)),
    "over a minute later": _r11ar_try(lambda: _fk_day("dsss", minutes=56, turns={**_fk_back, 45: _DHW_AL}, **_fk_sensor)),
    "over after Off and on again": _r11ar_try(
        lambda: _fk_day("dsss", minutes=29, every=7, off=(17, 19), turns={**_fk_back, 27: _DHW_AL}, **_fk_sensor)),
    "over in an idle step, which a new plan then books for heating": _r11ar_try(
        lambda: _fk_day("ds-", "dss", at=37, minutes=40, turns={**_fk_back, 30: _DHW_AL}, **_fk_sensor)),
    "in hot water from the start, none sent yet": _r11ar_try(lambda: _fk_day("ss", turns={0: _DHW_AL, 7: "Heating"}, **_fk_sensor)),
}
R.check(
    "#5209: a pump in the other duty is held to the limit of the running step, whatever frequency stands, and is sent its own duty's "
    "last frequency no later than two steps after the one that booked it, and none from before Off",
    {k: v[0] if isinstance(v, tuple) else v for k, v in _fk_limits.items()} == {
        "over to hot water by itself, the step limited to 1.6 kW": [(0, 40.0, _DHW_AL), (15, 30.0, "Heating"), (21, 32.0, _DHW_AL)],
        "the same with no limit": [(0, 40.0, _DHW_AL), (15, 30.0, "Heating"), (21, 40.0, _DHW_AL)],
        "still in heating in a hot-water step limited to 2.2 kW": [(0, 60.0, "Heating"), (15, 44.0, "Heating")],
        "still in hot water 45 minutes on, in a step limited to 1.6 kW": [(0, 40.0, _DHW_AL), (45, 32.0, _DHW_AL)],
        "still in hot water where the plan allows none": [(0, 40.0, _DHW_AL), (15, 30.0, _DHW_AL)],
        "over in the last minute of the second step after the one that booked it": [
            (0, 40.0, _DHW_AL), (15, 30.0, "Heating"), (44, 40.0, _DHW_AL)],
        "over a minute later": [(0, 40.0, _DHW_AL), (15, 30.0, "Heating")],
        "over after Off and on again": [
            (0, 40.0, _DHW_AL), (15, 30.0, "Heating"), (17, 70.0, "Heating"), (21, 30.0, "Heating")],  # 70: handed back at Off
        "over in an idle step, which a new plan then books for heating": [(0, 40.0, _DHW_AL), (15, 30.0, "Heating"), (37, 40.0, _DHW_AL)],
        "in hot water from the start, none sent yet": [(7, 30.0, "Heating")],
    },
    f"{_fk_limits}",
)


def _fk_quiet(duties, **kw):
    """The arbiter's passes in a day of ``duties``, and whether each tail still owed a write."""
    real, passes, owed = (_ca_pa.apply, _step_pass.run_writers), [], []

    async def counted(coord, *a):
        passes.append(coord)
        return await real[0](coord, *a)

    async def told(*a):
        owed.append(await real[1](*a))
        return owed[-1]
    _ca_pa.apply, _step_pass.run_writers = counted, told
    try:
        _fk_day(duties, **kw)
    finally:
        _ca_pa.apply, _step_pass.run_writers = real
    return len(passes), owed


_fk_passes = _r11ar_try(_fk_quiet, "s-")
_fk_watched = [_r11ar_try(lambda: _fk_quiet("ss", turns={8: _DHW_AL}, freq_control_mode=mode, **_fk_sensor))[1] for mode in ("observe", "control")]
_fk_watched.append(_r11ar_try(lambda: _fk_quiet("ss", swept=(0,)))[1])
R.check("null control: a pump in the other duty has the step's writers run each minute under frequency control only, and a step that "
        "begins in a power sweep starts none for a pump in its own duty",
        _fk_watched == [[False] * 3, [False] + [True] * 23, [False] * 2], f"{_fk_watched}")
R.check("null control: an idle step after heating starts no pass but the 31 minutes' and the two cycles', and owes no frequency",
        _fk_passes == (33, [False] * 3), f"{_fk_passes}")

_fk_cool = [_r11ar_try(lambda word=word: _fk_day("sdss", turns={10: word}, every=60, minutes=46, options=_R11AR_TUYA)[0]) for word in ("Cooling", "Heating")]
R.check("#5209: a person's Cool between two cycles has no later step's frequency sent, before any cycle has read it; null control: the mode the optimizer wrote, shown again, has",
        [[m for m, *_ in day if m >= 10] for day in _fk_cool if isinstance(day, list)][0] == [] != [m for m, *_ in _fk_cool[1] if m >= 10], f"{_fk_cool}")

_fk_turned = [(0, 30.0), (8, 40.0), (15, 30.0)]
_fk_plain = {
    "steps long enough for every leg": _r11ar_try(lambda: _fk_day("sdsd", minutes=46)),
    "a shared step, in each of its legs": _r11ar_try(lambda: _fk_day("sbs", minutes=31)),
    "a pump switched on for the other duty": _r11ar_try(lambda: _fk_day("s--d", minutes=47)),
    "a heating boost over a hot-water step": _r11ar_try(lambda: _fk_day("sdd", boost=_ca_boost.CHANNEL_SPACE)),
    "minimum legs of 0": _r11ar_try(lambda: _fk_day("ssss", "dsss", mode_leg_dhw_min_minutes=0, mode_leg_heat_min_minutes=0)),
    "pump duty Observe": _r11ar_try(lambda: _fk_day("ssss", "dsss", pump_duty_mode="observe")),
    "no mode entity": _r11ar_try(lambda: _fk_day("ssss", "dsss", heat_pump_mode_entity=None)),
    "a select with the combined mode only": _r11ar_try(lambda: _fk_day("ssss", "dsss", options=("Off", _BOTH_AL))),
    "no frequency entity": _r11ar_try(lambda: _fk_day("ssss", "dsss", compressor_freq_entity=None)),
}
R.check(
    "null control: a step whose duty the pump serves, a shared step at its one level, a boost's own draw, and a pump whose mode no "
    "minimum leg holds are sent the plan's frequency in the step's first minute, ahead of the arbiter's pass",
    _fk_plain == {
        "steps long enough for every leg": (
            [(0, 30.0, "Heating"), (15, 40.0, _DHW_AL), (30, 30.0, "Heating"), (45, 40.0, _DHW_AL)], [(0, 30.0), (15, 40.0), (30, 30.0), (45, 40.0)]),
        "a shared step, in each of its legs": ([(0, 30.0, "Heating"), (15, 70.0, _DHW_AL), (30, 30.0, "Heating")], [(0, 30.0), (15, 70.0), (30, 30.0)]),
        "a pump switched on for the other duty": ([(0, 30.0, "Heating"), (45, 40.0, _DHW_AL)], [(0, 30.0), (15, None), (45, 40.0)]),
        "a heating boost over a hot-water step": ([(0, 80.0, "Heating"), (15, 90.0, _BOTH_AL)], [(0, 80.0), (15, 90.0)]),
        "minimum legs of 0": ([(0, 30.0, "Heating"), (8, 40.0, _DHW_AL), (15, 30.0, "Heating")], _fk_turned),
        "pump duty Observe": ([(m, hz, _BOTH_AL) for m, hz in _fk_turned], _fk_turned),
        "no mode entity": ([(m, hz, _BOTH_AL) for m, hz in _fk_turned], _fk_turned),
        "a select with the combined mode only": ([(m, hz, _BOTH_AL) for m, hz in _fk_turned], _fk_turned),
        "no frequency entity": ([], [(0, None)]),
    },
    f"{_fk_plain}",
)


def _fk_barred(split, leg=None, *, minute=16, tank=40.0, space=(0.0, 1.5), dhw=(2.0, 0.0), change=None, mode=_BOTH_AL, signals=None, **cfg):
    """``barred`` of ``split`` on a pump that shows ``mode``, whose leg ``leg`` (mode, the mode before it) began at minute 8, and whether it left
    the latches alone."""
    coord, rec = _al_dhw(tank=tank, space=space, dhw=dhw, mode=mode, **cfg)
    held, rec.loaded = _ca_pa.state_for(coord), True
    rec.leg = None if leg is None else (leg[0], _FB_T0 + timedelta(minutes=8), leg[1])
    if change is not None:
        change(coord, held)

    def latched():
        return rec.order, rec.charge_kw, rec.kept_at, rec.observed_keep, held.dhw_since
    before = latched()
    _ca_dt.freeze(_FB_T0 + timedelta(minutes=minute))
    try:
        return _ca_pa.barred(coord, split, signals), latched() == before
    finally:
        _ca_dt.freeze(None)


def _fk_sweep(coord, _held):
    coord._current_action.update(mode="system_identification", kind="power_sweep", power=3.0, dhw_power=0.0)


def _fk_cycle(lapsed):
    def change(coord, held):
        inputs = coord.arbiter_inputs
        coord.arbiter_inputs = lambda: _ml_replace(inputs(), cycle_duty="dhw", disinfecting=True)
        coord._current_state.room_temperature = 15.0
        held.dhw_since = _FB_T0 - timedelta(hours=3) if lapsed else None
    return change


def _fk_last(key, state="unavailable"):
    """``_fk_barred`` of a heating step where the mode entity lists no options and reads ``state``; the last cycle read the mode ``key``."""
    return _fk_barred((1.5, 0.0), signals=_ca_pa.pump_signals.PumpSignals(mode=_ca_pa.pump_mode.MODES[key], mode_observed=True),
                      change=lambda coord, _h: coord.hass.states.set(_AL_SEL, FakeState(state)))


_fk_charge, _fk_heat = ("DHW", "heat"), ("heat", "DHW")
_fk_step0, _fk_step1 = _FB_T0, _FB_T0 + timedelta(minutes=15)
_fk_tank = {"space": (1.5, 0.0), "dhw": (0.0, 2.0)}
_fk_edges = {
    "heating, the charge 8 minutes old": _r11ar_try(_fk_barred, (1.5, 0.0), _fk_charge),
    "heating, the charge 10 minutes old": _r11ar_try(lambda: _fk_barred((1.5, 0.0), _fk_charge, minute=18)),
    "both booked, the charge kept": _r11ar_try(_fk_barred, (1.5, 2.0), _fk_charge),
    "nothing booked, the charge kept": _r11ar_try(_fk_barred, (0.0, 0.0), _fk_charge),
    "hot water, the heating kept": _r11ar_try(lambda: _fk_barred((0.0, 2.0), _fk_heat, **_fk_tank)),
    "a run the pump cannot start, the heating kept": _r11ar_try(lambda: _fk_barred((0.0, 2.0), _fk_heat, tank=45.0, **_fk_tank)),
    "both booked, a run the pump cannot start, the charge kept": _r11ar_try(
        lambda: _fk_barred((1.5, 2.0), _fk_charge, tank=45.0, dhw=(0.0, 2.0))),
    "hot water and heating under the plan's floor, the heating kept": _r11ar_try(
        lambda: _fk_barred((0.3, 2.0), _fk_heat, space=(1.5, 0.3), dhw=(0.0, 2.0),
                           change=lambda c, _h: setattr(c._optimization_result, "duty_floor_kw", 1.0))),
    "a shared step in its hot water": _r11ar_try(lambda: _fk_barred((1.5, 2.0), space=(0.0, 1.5), dhw=(0.0, 2.0))),
    "a sweep on a cold tank in a shared step": _r11ar_try(lambda: _fk_barred((3.0, 0.0), space=(0.0, 1.5), dhw=(0.0, 2.0), change=_fk_sweep)),
    "the action of the step before": _r11ar_try(lambda: _fk_barred((1.5, 0.0), _fk_charge, change=lambda _c, h: setattr(h, "step_cut", _fk_step0))),
    "the action of this step": _r11ar_try(lambda: _fk_barred((1.5, 0.0), _fk_charge, change=lambda _c, h: setattr(h, "step_cut", _fk_step1))),
    "hot water as a frost hold ends": _r11ar_try(lambda: _fk_barred((0.0, 2.0), change=lambda _c, h: setattr(h, "frost_holding", True), **_fk_tank)),
    "a sweep on a cold tank": _r11ar_try(lambda: _fk_barred((3.0, 0.0), change=_fk_sweep)),
    "a sweep on a warm tank": _r11ar_try(lambda: _fk_barred((3.0, 0.0), tank=45.0, change=_fk_sweep)),
    "a disinfection in its lease": _r11ar_try(lambda: _fk_barred((1.5, 0.0), change=_fk_cycle(False))),
    "a disinfection past its lease": _r11ar_try(lambda: _fk_barred((1.5, 0.0), change=_fk_cycle(True))),
    "duty Observe": _r11ar_try(lambda: _fk_barred((1.5, 0.0), _fk_charge, pump_duty_mode="observe", mode=_DHW_AL)),
    "heating, the pump still in hot water": _r11ar_try(lambda: _fk_barred((1.5, 0.0), mode=_DHW_AL)),
    "hot water, the pump still in heating": _r11ar_try(lambda: _fk_barred((0.0, 2.0), mode="Heating", **_fk_tank)),
    "both booked, the pump in hot water": _r11ar_try(lambda: _fk_barred((1.5, 2.0), mode=_DHW_AL)),
    "hot water as a frost hold ends, the pump still in heating": _r11ar_try(
        lambda: _fk_barred((0.0, 2.0), mode="Heating", change=lambda _c, h: setattr(h, "frost_holding", True), **_fk_tank)),
    "heating, no mode read, hot water the last": _r11ar_try(lambda: _fk_last("DHW")),
    "heating, no mode read, heating the last": _r11ar_try(lambda: _fk_last("heat")),
    "heating, a status sensor that says hot water": _r11ar_try(lambda: _fk_last("heat", "DHW")),
}
_fk_held = {
    "heating, the pump still in hot water", "hot water, the pump still in heating", "hot water as a frost hold ends, the pump still in heating",
    "heating, no mode read, hot water the last",
    "heating, the charge 8 minutes old", "hot water, the heating kept", "both booked, a run the pump cannot start, the charge kept",
    "hot water and heating under the plan's floor, the heating kept", "the action of this step", "a sweep on a cold tank",
    "a sweep on a cold tank in a shared step", "a disinfection in its lease"}
R.check(
    "#5209: the step's draw is withheld only where the mode served or shown is the other duty's alone: not once the leg is old enough, in a shared or an "
    "idle step, for a run dropped, for the step before, at a frost hold's end, or on the baseline; and reading it latches nothing",
    _fk_edges == {k: (k in _fk_held, True) for k in _fk_edges},
    f"{_fk_edges}",
)


def _al_lead(tank):
    coord, _rec = _al_dhw(tank=tank, mode=_BOTH_AL, heat_pump_switch_entity="switch.al")
    coord.hass.states.set("switch.al", FakeState("off"))
    _ca_pa.state_for(coord).loaded = True
    _ca_dt.freeze(_FB_T0 + timedelta(minutes=16))
    try:
        _asyncio.run(_ca_pa._lead_mode(coord, True))
    finally:
        _ca_dt.freeze(None)
    return [d.get("option") for _d, _s, d in coord.hass.services.calls if d.get("entity_id") == _AL_SEL]


R.check("the mode written ahead of a switch-on is the served duty's too",
        (_al_lead(45.0), _al_lead(40.0)) == (["Heating"], [_DHW_AL]), f"{_al_lead(45.0)} {_al_lead(40.0)}")


def _al_kw(tank=45.0, change=None):
    """``served_kw`` of 1.5 kW of space and 2.0 of hot water at step 1, after ``change`` on the install."""
    coord, _rec = _al_dhw(tank=tank)
    _ca_dt.freeze(_FB_T0 + timedelta(minutes=16))
    try:
        if change is not None:
            change(coord)
        return _ca_pa.served_kw(coord, (1.5, 2.0), None)
    finally:
        _ca_dt.freeze(None)


def _al_duty_off(coord):
    _ca_pa.served_kw(coord, (1.5, 2.0), None)  # a closed run latched under Control
    _al_cfg(coord, pump_duty_mode="off")


_al_kws = {
    "closed run": _al_kw(), "tank under its start": _al_kw(40.0), "duty off after Control": _al_kw(change=_al_duty_off),
    "experiment": _al_kw(change=lambda c: c._current_action.update(mode="system_identification")),
    "disinfection": _al_kw(change=lambda c: c._current_action.update(dhw_reason=_ca_pa.REASON_LEGIONELLA)),
    "hot-water boost": _al_kw(change=lambda c: _ca_boost.held_for(c).until.update({_ca_boost.CHANNEL_DHW: _FB_T0 + timedelta(hours=2)})),
    "space boost": _al_kw(change=lambda c: _ca_boost.held_for(c).until.update({_ca_boost.CHANNEL_SPACE: _FB_T0 + timedelta(hours=2)})),
}
R.check(
    "the frequency target and its watchdog read the served power: 1.5 kW on a run Control does not serve, the whole 3.5 everywhere else",
    _al_kws == {k: 1.5 if k == "closed run" else 3.5 for k in _al_kws},
    f"{_al_kws}",
)


def _al_flag(charge, cls=None, mode=_DHW_AL, observed=None):
    """The solve's charge flag with ``charge`` the arbiter's own reading, on a step planning hot water."""
    _coord, rec = _al_dhw(cls=cls)
    rec.charge, rec.run_open = charge, True
    cap = _ca_pa.pump_mode.capability(mode)
    got = _al_ds.solve_fields(rec, _AlState(), SimpleNamespace(mode=cap, mode_observed=cap.known), {"power": 1.5, "dhw_power": 2.0}, observed)
    return got["state"].dhw_charge_under_way, rec.solved_charge


_al_flags = {(charge, cls, mode): _al_flag(charge, cls, mode)
             for charge in (True, False) for cls in (None, False, True) for mode in _AL_OPTIONS}
R.check(
    "under Control the solve's charge flag is the arbiter's one reading, whatever class, mode or planned draw it is solved on, "
    "so the plan never holds the run open by itself (design review, dr-12)",
    all(v == (k[0], k[0]) for k, v in _al_flags.items()) and _al_flag(False, observed=("dhw", None)) == (False, False),
    f"{_al_flags}",
)
_al_outside = {"planned draw": _al_flag(None), "stopped": _al_flag(None, False), "the duty role": _al_flag(None, False, observed=("dhw", None))}
R.check("outside Control no pass reads a charge: the duty role, else the newest class or planned draw, decides",
        _al_outside == {"planned draw": (True, True), "stopped": (False, False), "the duty role": (True, True)}, f"{_al_outside}")


def _al_count(tank, boosted=None):
    """The solve's ``compressor_running`` with the class unsettled on a hot-water-only step, ``boosted`` a channel boosted on it."""
    coord, rec = _al_dhw(tank=tank, space=(0.0,))
    _al_step(coord, 1)
    if boosted:
        _ca_boost.held_for(coord).until[boosted] = _FB_T0 + timedelta(hours=2)
        _al_step(coord, 1, minute=3)
    signals = SimpleNamespace(mode=_ca_pa.pump_mode.capability("Heating"), mode_observed=True)
    return _al_ds.solve_fields(rec, _AlState(), signals, {"power": 0.0, "dhw_power": 2.0})["compressor_running"]


R.check("a run the arbiter does not serve draws nothing in the solve's start count; one it serves does",
        (_al_count(45.0), _al_count(40.0)) == (False, True), f"{_al_count(45.0)} {_al_count(40.0)}")
_al_boosts = {(tank, ch): _al_count(tank, ch) for tank in (45.0, 40.0) for ch in (_ca_boost.CHANNEL_DHW, _ca_boost.CHANNEL_SPACE)}
R.check("a run judged closed before a boost is served by it, so its draw counts in the solve's start count", all(_al_boosts.values()), f"{_al_boosts}")


def _al_boosted(tank):
    """The run and the charge after a pass, then after one a hot-water boost holds."""
    coord, rec = _al_dhw(tank=tank, mode=_BOTH_AL)
    _al_step(coord, 1)
    before = rec.run_open, rec.charge
    _ca_boost.held_for(coord).until[_ca_boost.CHANNEL_DHW] = _FB_T0 + timedelta(hours=2)
    _al_step(coord, 1, minute=3)
    return before, (rec.run_open, rec.charge)


_al_over = {tank: _al_boosted(tank) for tank in (None, 40.0, 45.0)}
R.check("a boost keeps an open run and its charge, probe or none, and drops only the judgement of a closed one",
        _al_over == {None: ((True, True),) * 2, 40.0: ((True, True),) * 2, 45.0: ((False, False), (None, False))}, f"{_al_over}")
_al_left = _al_dhw()[1]
_al_step(_al_dhw()[0], 1)
_al_left.run_open, _al_left.charge, _al_left.charge_peak_c = True, True, 47.0
_al_ds.drop_run(_al_left, True)
_al_stays = (_al_left.run_open, _al_left.charge, _al_left.charge_peak_c)
_al_ds.drop_run(_al_left, False)
R.check("a pass outside Control forgets the run and the charge; one under it does not",
        _al_stays == (True, True, 47.0) and (_al_left.run_open, _al_left.charge, _al_left.charge_peak_c) == (None, None, None),
        f"{_al_stays}")




R.section("The learners' freeze over a held supply write")
# A sample is frozen where a held write overlaps it, from the first held attempt
# until the write lands or dies, however many cycles the sample spans.
_SH_FREEZE = _ca_sh.FREEZE_HELD


def _sh_day(cycles, attempts, gone=None):
    """Freeze reason at each cycle minute of a sample opened at the cycle before; ``attempts`` are the OFF writes tried."""
    held, inputs = _ca_pa.ArbiterState(), _sh_inputs(0, state="on")
    inputs().hass.states.set("switch.hp", FakeState("on", last_updated=_SA_T0 + timedelta(minutes=10)))
    got, opened = [], _SA_T0
    with _ShClock() as clock:
        for minute in range(0, max(cycles) + 1):
            clock.to(minute)
            if minute in cycles:
                got.append(departed(((_SH_FREEZE, held.departed()),), opened))
                opened = clock.at
            if minute in attempts:
                _ca_sh.hold_supply(held, inputs, _sh_none, False, clock.at)
            if minute == gone:
                held.end_hold()
    return tuple(got)


# Minute 17 is 14:17: the switch ran from 14:10, so the OFF is held to 14:25.
_SH_CYCLES = (17, 47, 77)
for _ms_name, _ms_got, _ms_want in (
    ("held 14:17, landed 14:25: the 14:47 replan is frozen, the 15:17 one not",
     _sh_day(_SH_CYCLES, range(17, 26)), (None, _SH_FREEZE, None)),
    ("a switch that never follows the landed write freezes no later interval",
     _sh_day((17, 47, 77, 107), range(17, 26)), (None, _SH_FREEZE, None, None)),
    ("null control: no held write, every interval folds", _sh_day(_SH_CYCLES, ()), (None, None, None)),
    ("a write that dies with its command: its interval only",
     _sh_day(_SH_CYCLES, range(17, 20), gone=20), (None, _SH_FREEZE, None)),
    ("still held at a replan: that interval and the one the write lands in",
     _sh_day((12, 20, 50, 80), (*range(17, 20), 25)), (None, _SH_FREEZE, _SH_FREEZE, None)),
    ("still held, with no retry since: every replan", _sh_day((12, 20, 50, 80), (17,)), (None, _SH_FREEZE, _SH_FREEZE, _SH_FREEZE)),
    ("held to the last tick before a replan and dead after it: both",
     _sh_day((12, 20, 50, 80), range(17, 20), gone=22), (None, _SH_FREEZE, _SH_FREEZE, None)),
):
    R.check(f"held write: {_ms_name}", _ms_got == _ms_want, f"{_ms_got!r}")

# The dead command and the restore end a hold through the same record.
for _sh_name, _sh_on in (("a restore ends it", True), ("null control: nothing was held", False)):
    _sh_entry = FakeEntry(data={})
    _sh_entry.runtime_data = _sh_host = _t2_coord()
    _sh_rec = _ca_pa.state_for(_sh_host)
    with _ShClock() as _sh_clock:
        _sh_rec.supply_held = _sh_on
        _sh_clock.to(5)
        _ca_pa._supply_restored(_sh_entry, "switch.hp", 1.0)
        _sh_want = _sh_clock.at if _sh_on else None
    R.check(f"held write: {_sh_name}", (_sh_rec.supply_held, _sh_rec.held_at) == (False, _sh_want), f"{_sh_rec.held_at}")

_sh_bare = []
for _sh_data in (None, _t2_coord()):
    _sh_entry = FakeEntry(data={})
    _sh_entry.runtime_data = _sh_data
    _ca_pa._STATES.pop(_sh_data, None) if _sh_data is not None else None
    _sh_bare.append(_ca_pa._supply_restored(_sh_entry, "switch.hp", 1.0))
R.check("a restore with no coordinator, or one the arbiter keeps no record for, ends nothing", _sh_bare == [None, None], f"{_sh_bare}")

# The step tick drops a held write whose command is gone: the hold lasted until then.
_sh_rec = _ca_pa.ArbiterState(supply=(_SA_T0, False), supply_held=True)
with _ShClock() as _sh_clock:
    _sh_clock.to(9)
    _sh_gone = replace(_sh_inputs(0, state="on")(), entry_released=True)
    _asyncio.run(_step_pass._supply_half(_sh_rec, SimpleNamespace(inputs=lambda: _sh_gone, boosts=_sh_none), _SA_T0, _sh_clock.at))
R.check("held write: the step tick drops one whose command is gone, held until then",
        (_sh_rec.supply_held, _sh_rec.held_at) == (False, _SA_T0 + timedelta(minutes=9)), f"{_sh_rec.held_at}")


R.section("R12-SURVIVORS-B1: away boundary, migration, recovery and holiday checks")

from datetime import date as _s1a_date  # noqa: E402
from heatpump_optimizer import away as _s1a_away  # noqa: E402
from heatpump_optimizer.const import CONF_AWAY_PRESENCE_ENTITY as _S1A_PRESENCE  # noqa: E402

_S1A_NOW = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)


async def _s1a_rec1(_target):
    return 1.0


# RECOVERY_MARGIN_HOURS = 1.0 (7356eb30), CMP_BOUND a4138d66, BOOLOP/GUARD_OFF 11cbb614
_s1a_at = _asyncio.run(_s1a_away.resolve(
    _s1a_away.AwayConfig(), now=_S1A_NOW, presence_raw=None, presence_attributes=None,
    return_raw=None, comfort_temp=21.0, estimate_recovery=_s1a_rec1,
    override_active=True, override_return_time=_S1A_NOW + timedelta(hours=2.0)))
_s1a_past = _asyncio.run(_s1a_away.resolve(
    _s1a_away.AwayConfig(), now=_S1A_NOW, presence_raw=None, presence_attributes=None,
    return_raw=None, comfort_temp=21.0, estimate_recovery=_s1a_rec1,
    override_active=True, override_return_time=_S1A_NOW + timedelta(hours=2.5)))
_s1a_tz2 = _s1a_away.datetime(2026, 1, 10, 16, 0, tzinfo=UTC)
_s1a_tz2 = _s1a_tz2.replace(tzinfo=_s1a_away.datetime.fromisoformat("2026-01-10T16:00:00+02:00").tzinfo)
_s1a_aware = _asyncio.run(_s1a_away.resolve(
    _s1a_away.AwayConfig(), now=_S1A_NOW, presence_raw=None, presence_attributes=None,
    return_raw=None, comfort_temp=21.0, estimate_recovery=_s1a_rec1,
    override_active=True, override_return_time=_s1a_tz2))
_s1a_naive = _asyncio.run(_s1a_away.resolve(
    _s1a_away.AwayConfig(), now=_S1A_NOW, presence_raw=None, presence_attributes=None,
    return_raw=None, comfort_temp=21.0, estimate_recovery=_s1a_rec1,
    override_active=True, override_return_time=datetime(2026, 1, 10, 16, 0)))
R.check(
    "away recovery starts at exact recovery+margin, not 0.5 h earlier, and preserves aware vs naive return zones",
    _s1a_at.recovery_active is True and _s1a_past.recovery_active is False
    and _s1a_aware.return_time.utcoffset() == timedelta(hours=2) and _s1a_aware.hours_until_return == 2.0
    and _s1a_naive.return_time.tzinfo == UTC and _s1a_naive.hours_until_return == 4.0,
    f"at={_s1a_at.recovery_active} past={_s1a_past.recovery_active} aw={_s1a_aware.hours_until_return} nv={_s1a_naive.return_time}",
)

# MAX_RECOVERY_HOURS = 24.0 (b7423065), CLAMP_DROP ec18fd28 (both), CMP_BOUND 0f2ad31a, CMP_BOUND/GUARD_OFF 2a14280f
from dataclasses import dataclass as _s1a_dc  # noqa: E402

@_s1a_dc
class _S1aRoom:
    room_temperature: float


class _S1aStubModel:
    params = SimpleNamespace(max_electrical_power=1.0)

    def __init__(self, deltas):
        self._deltas = deltas
        self.calls = 0

    def simulate_step(self, st, *_a, **_kw):
        if self.calls >= len(self._deltas):
            raise RuntimeError("unexpected simulate_step")
        d = self._deltas[self.calls]
        self.calls += 1
        return _S1aRoom(st.room_temperature + d)


_s1a_cap_h = _s1a_away.estimate_recovery_hours(
    SimpleNamespace(params=SimpleNamespace(max_electrical_power=0.0), simulate_step=lambda st, *_a, **_kw: st),
    _S1aRoom(10.0), 22.0, -5.0, step_hours=1.0)
_s1a_two = _s1a_away.estimate_recovery_hours(_S1aStubModel([1.0, 1.0]), _S1aRoom(18.0), 20.0, 0.0, step_hours=0.5)
_s1a_zstep = _s1a_away.estimate_recovery_hours(
    SimpleNamespace(params=SimpleNamespace(max_electrical_power=1.0), simulate_step=lambda st, *_a, **_kw: st),
    _S1aRoom(18.0), 20.0, 0.0, step_hours=0.0)
_s1a_m05 = _S1aStubModel([])
_s1a_tiny = _s1a_away.estimate_recovery_hours(_s1a_m05, _S1aRoom(0.0), 0.05, 0.0, step_hours=0.5)
_s1a_eq1 = _s1a_away.estimate_recovery_hours(_S1aStubModel([2.0]), _S1aRoom(18.0), 20.0, 0.0, step_hours=0.5)
R.check(
    "estimate_recovery_hours caps at 24 h, guards step_hours=0, returns 0 at exact 0.05 K gap, and stops at exact target",
    _s1a_cap_h == 24.0 and _s1a_two == 1.0 and _s1a_zstep == 24.0
    and _s1a_tiny == 0.0 and _s1a_m05.calls == 0 and _s1a_eq1 == 0.5,
    f"cap={_s1a_cap_h} two={_s1a_two} z={_s1a_zstep} tiny={_s1a_tiny} calls={_s1a_m05.calls} eq1={_s1a_eq1}",
)

# expire_override (1144eb54), holiday_dates (bb12be10, d21d8d20), _holiday_span (db3d0dd6 both)
_s1a_exp = _s1a_away.expire_override(True, _S1A_NOW, _S1A_NOW)
_s1a_hol_calls = []
_s1a_fhass = SimpleNamespace(states=SimpleNamespace(
    get=lambda eid: (_s1a_hol_calls.append(eid), SimpleNamespace(state="on", attributes={"start": "2026-01-10T00:00:00+00:00", "end": "2026-01-11T00:00:00+00:00"}))[1]))
_s1a_hnone = _s1a_away.holiday_dates(_s1a_fhass, None, _S1A_NOW)
_s1a_hnos = _s1a_away.holiday_dates(SimpleNamespace(states=None), "calendar.h", _S1A_NOW)
_s1a_sp_noon = _s1a_away._holiday_span({"start": "2026-01-10T10:00:00+00:00", "end": "2026-01-12T12:00:00+00:00"}, _S1A_NOW)
_s1a_sp_tie = _s1a_away._holiday_span({"start": "2026-01-10T23:00:00-01:00", "end": "2026-01-11T00:00:00+00:00"}, _S1A_NOW)
R.check(
    "expire_override ends at exact return, holiday_dates skips empty/missing states, _holiday_span respects noon and tz-tied midnight",
    _s1a_exp == (False, None) and _s1a_hnone == frozenset() and _s1a_hol_calls == []
    and _s1a_hnos == frozenset()
    and _s1a_sp_noon == (_s1a_date(2026, 1, 10), _s1a_date(2026, 1, 12))
    and _s1a_sp_tie == (_s1a_date(2026, 1, 10), _s1a_date(2026, 1, 11)),
    f"exp={_s1a_exp} hnone={_s1a_hnone} calls={_s1a_hol_calls} noon={_s1a_sp_noon} tie={_s1a_sp_tie}",
)

# _migrate_helpers (0d336c3f both), interpret_presence (0411bb29, acb761e5), resolve (a98a7246, 874a6461)
def _s1a_mig(opts, presence_ent):
    calls = []
    entry = SimpleNamespace(options=dict(opts))
    hass = SimpleNamespace(config_entries=SimpleNamespace(async_update_entry=lambda e, options: calls.append(options)))
    cfg = {_S1A_PRESENCE: presence_ent} if presence_ent else {}
    _asyncio.run(_s1a_away._migrate_helpers(SimpleNamespace(entry=entry, hass=hass), cfg, lambda _e: ("off", {}), _s1a_away.empty_override()))
    return calls


_s1a_m_noop = _s1a_mig({}, "input_boolean.away")
_s1a_m_drop = _s1a_mig({_S1A_PRESENCE: "input_boolean.away", "x": 1}, "input_boolean.away")
_s1a_fb_t = _S1A_NOW + timedelta(hours=5)
_s1a_res_fb = _asyncio.run(_s1a_away.resolve(
    _s1a_away.AwayConfig(presence_entity="person.a"), now=_S1A_NOW, presence_raw="not_home",
    presence_attributes=None, return_raw=None, comfort_temp=21.0,
    estimate_recovery=_s1a_rec1, override_return_time=_s1a_fb_t))
_s1a_res_ov = _asyncio.run(_s1a_away.resolve(
    _s1a_away.AwayConfig(presence_entity="person.a"), now=_S1A_NOW, presence_raw="not_home",
    presence_attributes=None, return_raw=None, comfort_temp=21.0,
    estimate_recovery=_s1a_rec1, override_active=True))
R.check(
    "away migration updates only when dropping a present helper; presence handles sensor home and calendar busy; resolve keeps fallback and override",
    _s1a_m_noop == [] and _s1a_m_drop == [{"x": 1}]
    and _s1a_away.interpret_presence("home", "sensor.p") is False
    and _s1a_away.interpret_presence("busy", "calendar.h") is False
    and _s1a_res_fb.return_time == _s1a_fb_t and _s1a_res_ov.source == "service",
    f"noop={_s1a_m_noop} drop={_s1a_m_drop} fb={_s1a_res_fb.return_time} ov={_s1a_res_ov.source}",
)

R.section("R12 survivor checks: actuation seam (pump_schedule)")
from heatpump_optimizer import pump_schedule as _r12a_ps  # noqa: E402
from heatpump_optimizer.const import SPACE_PUMP_FLOOR_MARGIN_C as _R12A_MARGIN  # noqa: E402

R.check(
    "plan_commands_heat clamps step_index to [0, n - 1] and reads the requested step",
    _r12a_ps.plan_commands_heat([False, True, False], 1) == (True, False)
    and _r12a_ps.plan_commands_heat([False, True], 5) == (True, True)
    and _r12a_ps.plan_commands_heat([False, True], -1) == (False, True),
)
R.check(
    "space_pump_should_run stays off at exactly 0.0 C outside and at exactly floor + margin inside",
    _r12a_ps.space_pump_should_run(
        plan_heat_now=False, plan_heat_next=False, curve_driven=False,
        rails=[(19.0 + _R12A_MARGIN, 19.0)], outdoor_temp=0.0,
    )[0] is False,
)
R.check(
    "vvc_should_run pre-heats when the next window opens at exactly the lead boundary",
    _r12a_ps.vvc_should_run(datetime(2026, 6, 10, 16, 30), [(17.0, 18.0)], 30)[0] is True,
)

R.section("Each learner's look-back is its own sample's start")
from heatpump_optimizer import boost as _lb_boost  # noqa: E402
from heatpump_optimizer import coordinator as _lb_cm  # noqa: E402
from heatpump_optimizer import early_cutoff as _lb_ec  # noqa: E402
from heatpump_optimizer import frost_hold as _lb_fh  # noqa: E402
from heatpump_optimizer import learning_freeze as _lb_lf  # noqa: E402
from heatpump_optimizer import pump_arbiter as _lb_pa  # noqa: E402
from heatpump_optimizer import supply_hold as _lb_sh  # noqa: E402
from heatpump_optimizer import sysid as _lb_sysid  # noqa: E402
from plants import _SA_T0, _ShClock  # noqa: E402
from heatpump_optimizer.const import LEAD_BUCKETS as _LB_LEADS  # noqa: E402



def _lb_coord(clock, **config):
    """A real coordinator whose switch turned on two minutes before minute 0."""
    coord = _t2_coord(**{"heat_pump_switch_entity": "switch.hp", **config})
    coord.hass.states.set("switch.hp", FakeState("on", last_updated=_SA_T0 - timedelta(minutes=2)))
    coord._current_action = {"power": 0.0}
    return coord


def _lb_hold(coord, clock, start):
    """The OFF tried each minute from ``start`` until the switch's minimum run lets it land, eight minutes at most."""
    held = _lb_pa.state_for(coord)
    on_at = _SA_T0 + timedelta(minutes=start - 2)
    coord.hass.states.set("switch.hp", FakeState("on", last_updated=on_at))
    for minute in range(start, start + 30):
        clock.to(minute)
        if _lb_sh.hold_supply(held, coord.arbiter_inputs, _lb_boost.held_for(coord), False) is False:
            coord.hass.states.set("switch.hp", FakeState("off", last_updated=clock.at))
            return minute
    raise AssertionError("the held write never landed")


async def _lb_store(learner, missed, hold):
    """Samples folded by minute 60 from readings at 0, 30 (unless ``missed``) and 60."""
    with _ShClock() as clock:
        if learner == "tank":
            coord = _lb_coord(clock, dhw_enabled=True, dhw_temp_entity="sensor.dhw")
            learn, count = coord._dhw_learner.async_learn_dynamics, lambda: coord._dhw_learner.standby.samples
            temps = {0: 50.0, 30: 49.9, 60: 49.8}
        else:
            coord = _lb_coord(clock, buffer_tank_temp_entity="sensor.buffer")
            learn, count = learners_of(coord).async_learn_buffer, lambda: learners_of(coord).buffer_cooling_samples
            temps = {0: 40.0, 30: 39.85, 60: 39.7}
        await learn(temps[0])
        if hold:
            _lb_hold(coord, clock, 0)
        for minute in (30, 60):
            clock.to(minute)
            if not (missed and minute == 30):
                await learn(temps[minute])
        return count()


for _lb_name in ("tank", "buffer"):
    for _lb_missed, _lb_held, _lb_want in ((True, True, 0), (True, False, 1), (False, True, 1), (False, False, 2)):
        _lb_got = _asyncio.run(_lb_store(_lb_name, _lb_missed, _lb_held))
        R.check(f"{_lb_name} sensor {'unreadable for one cycle' if _lb_missed else 'read every cycle'}, "
                f"{'a write held in the first interval' if _lb_held else 'null: no hold'}: {_lb_want} folded",
                _lb_got == _lb_want, f"{_lb_got}")


def _lb_daily(hold, tank=False):
    """Longest-lead predictions scored over three days of 30 min cycles; ``hold``: one held write a day."""
    with _ShClock() as clock:
        coord = _lb_coord(clock, dhw_enabled=True, dhw_temp_entity="sensor.dhw", indoor_temp_entity="sensor.in")
        coord._dhw_temperature = 50.0
        tracker = coord._dhw_accuracy if tank else coord._accuracy
        lead = _LB_LEADS[-1]
        for minute in range(0, 3 * 24 * 60, 30):
            clock.to(minute)
            learners_of(coord)._close_interval()
            coord._pending_prediction = {"when": clock.at - timedelta(minutes=30)}
            coord._record_accuracy()
            tracker.note_lead_prediction(clock.at + timedelta(hours=lead), lead, 21.0)
            if hold and minute % (24 * 60) == 300:
                _lb_hold(coord, clock, minute)
        return tracker.lead_counts.get(lead, 0)


# Lead sigma records how far the house lands from what the plan promised, recurring holds included: no hold freezes it.
for _lb_name, _lb_tank_side in (("room", False), ("tank", True)):
    _lb_got, _lb_want = _lb_daily(True, _lb_tank_side), _lb_daily(False, _lb_tank_side)
    R.check(f"one held write a day leaves the {_lb_name}'s 24 h lead bucket what it is with none",
            _lb_want > 0 and _lb_got == _lb_want, f"held {_lb_got}, null {_lb_want}")


def _lb_pair(hold):
    """Accuracy rows at minute 60 of a prediction from minute 0 that a failed solve at 30 left standing."""
    with _ShClock() as clock:
        coord = _lb_coord(clock, indoor_temp_entity="sensor.in")
        coord._pending_prediction = {"when": clock.at, "power": 1.0, "split": (1.0, 0.0), "predicted_temp": 21.0}
        if hold:
            _lb_hold(coord, clock, 0)
        clock.to(30)
        learners_of(coord)._close_interval()
        clock.to(60)
        learners_of(coord)._close_interval()
        coord._record_accuracy()
        return len(coord._accuracy.samples)


for _lb_held, _lb_want in ((True, 0), (False, 1)):
    R.check(f"a prediction standing through a failed solve, {'a hold in it' if _lb_held else 'null: no hold'}: {_lb_want} paired",
            (_lb_got := _lb_pair(_lb_held)) == _lb_want, f"{_lb_got}")


def _lb_step(hold):
    """Why a running experiment stood down at minute 90, its last step at 0 and the solves between failed."""
    with _ShClock() as clock:
        coord = _lb_coord(clock, indoor_temp_entity="sensor.in", outdoor_temp_entity="sensor.out")
        run = coord._sysid
        run.phase, run.phase_started = _lb_sysid.PHASE_SETTLING, clock.at
        run.samples = [_lb_sysid.SysIdSample(clock.at, 21.0, 0.0, 0.0, run.phase)]
        why = []
        run.stand_down = why.append
        if hold:
            _lb_hold(coord, clock, 5)
        for minute in (30, 60, 90):
            clock.to(minute)
            learners_of(coord)._close_interval()
        _asyncio.run(coord._run_system_identification([1.0] * 48))
        return why


for _lb_held, _lb_want in ((True, [_lb_sh.FREEZE_HELD]), (False, [])):
    R.check(f"an experiment's step after failed solves, {'a hold since its last sample' if _lb_held else 'null: no hold'}: stood down for {_lb_want}",
            (_lb_got := _lb_step(_lb_held)) == _lb_want, f"{_lb_got}")


def _lb_default(last_cycle):
    """The reason an ask with no baseline of its own gets after closes at 0, 30 and, unless the cycle failed, 60; a hold at 31."""
    with _ShClock() as clock:
        coord = _lb_coord(clock)
        for minute in (0, 30, *last_cycle):
            clock.to(minute)
            learners_of(coord)._close_interval()
            if minute == 30:
                _lb_hold(coord, clock, 31)
        return coord._learning_frozen()


for _lb_name, _lb_got, _lb_want in (
    ("the interval the hold is in", _lb_default((60,)), _lb_sh.FREEZE_HELD),
    ("the next one", _lb_default((60, 90)) == _lb_sh.FREEZE_HELD, False),
    ("an interval that a failed cycle made longer", _lb_default((90,)), _lb_sh.FREEZE_HELD),
):
    R.check(f"an ask with no baseline of its own is judged from the closed interval's opening: {_lb_name}", _lb_got == _lb_want, f"{_lb_got!r}")

# One comparison serves the three ways the pump runs other than commanded; each is asked on both sides of its last instant.
with _ShClock() as _lb_clock:
    for _lb_why in (_lb_ec.FREEZE_CUT, _lb_sh.FREEZE_HELD, _lb_fh.FREEZE_FROST):
        _lb_c = _lb_coord(_lb_clock)
        _lb_last = _SA_T0 + timedelta(minutes=10)
        if _lb_why == _lb_ec.FREEZE_CUT:
            _lb_ec.state_for(_lb_c).cut_end = _lb_last
        elif _lb_why == _lb_sh.FREEZE_HELD:
            _lb_pa.state_for(_lb_c).held_at = _lb_last
        else:
            _lb_pa.state_for(_lb_c).frost = _lb_fh.FrostRecord(ran_at=_lb_last)
        _lb_got = tuple(_lb_cm._tail_freeze(_lb_c, m and _lb_last + timedelta(minutes=m[0])) == _lb_why for m in ((-120,), (0,), None, (1,)))
        R.check(f"{_lb_why}: a sample opened two hours before or at its last instant, or at an unknown time, is frozen, one a minute after not",
                _lb_got == (True, True, True, False), f"{_lb_got}")

def _lb_asks(run):
    """The start each ask states, by sample kind, while ``run(coord, clock)`` runs; the answers are the real ones."""
    with _ShClock() as clock:
        coord = _lb_coord(clock, dhw_enabled=True, dhw_temp_entity="sensor.dhw", indoor_temp_entity="sensor.in",
                          buffer_tank_temp_entity="sensor.buffer", power_entity="sensor.power", curve_learning_enabled=True)
        asked, real = {}, coord._learning_frozen

        def ask(*keys, sample=_lb_lf.Sample.ROOM_AIR, since=None, **kw):
            asked.setdefault(sample.value, set()).add(since)
            return real(*keys, sample=sample, since=since, **kw)
        coord._learning_frozen = coord._dhw_learner._frozen = ask
        run(coord, clock)
        return asked


def _lb_settle(coord, clock):
    """The accuracy pass at minute 60 on a prediction from minute 0, a space interval drawing power."""
    coord._pending_prediction = {"when": clock.at, "power": 2.0, "split": (2.0, 0.0), "predicted_temp": 21.0}
    learners_of(coord).flow_bias.last_supply_c, coord._measured_power = 35.0, 2.0
    clock.to(60)
    coord._observe_frequency = lambda *_a: None  # a point reading, on the default
    coord._dhw_probe_temperature = lambda: None
    coord._record_accuracy()


def _lb_tank(coord, clock):
    """A tank read at 0 and, after an unread cycle, at 60."""
    learner = coord._dhw_learner
    learner.last_temp_sample, learner.last_sample_time = 50.0, clock.at
    clock.to(60)
    _asyncio.run(learner.async_learn_dynamics(49.0))


def _lb_curve(coord, clock):
    """The curve learner's reading at 60, the room last read at 30."""
    clock.to(30)
    learners_of(coord)._close_interval()
    clock.to(60)
    real, _lb_cm.heat_curve.commanded = _lb_cm.heat_curve.commanded, lambda _cfg: True
    try:
        learners_of(coord).track_comfort(clock.at)
    finally:
        _lb_cm.heat_curve.commanded = real


for _lb_name, _lb_run, _lb_kinds, _lb_min in (
    ("the accuracy pass", _lb_settle, {"room_air", "space_heat", "ceiling", "store"}, {0}),
    ("the tank learner's draws", _lb_tank, {"tank_draw"}, {0}),
    ("the curve learner", _lb_curve, {"comfort"}, {30}),
):
    _lb_got = _lb_asks(_lb_run)
    _lb_want = {None if m is None else _SA_T0 + timedelta(minutes=m) for m in _lb_min}
    R.check(f"{_lb_name} asks from its own sample's start, in every kind it asks",
            _lb_kinds <= set(_lb_got) and all(_lb_got[k] == _lb_want for k in _lb_kinds),
            f"{ {k: sorted(map(str, v)) for k, v in _lb_got.items()} }")

# A cut lasts until the next cycle's write, and longer where the off time refuses that write.
with _ShClock() as _lb_clock:
    _lb_c = _lb_coord(_lb_clock)
    _lb_c._current_action = {"power": 1.0, "heat_pump_on": True}
    _lb_cut, _lb_ends = _lb_ec.state_for(_lb_c), []
    _lb_cut.cut_this_cycle, _lb_cut.cut_at = True, _lb_clock.at
    _lb_clock.to(3)
    _lb_ends.append(_lb_cut.departed() == _lb_clock.at)
    _asyncio.run(_lb_ec.arm(_lb_cut, _lb_c.arbiter_inputs, _lb_boost.held_for(_lb_c), lambda _unsub: None, entry=_lb_c.entry, spawn=lambda *a, **k: None))
    _lb_ends.append(_lb_cut.departed() == _lb_clock.at)
    _lb_clock.to(4)
    _lb_real, _lb_ec._exempt = _lb_ec._exempt, lambda *_a: None
    try:
        _lb_ends.append(_lb_ec.allow_on(_lb_cut, True) is False and _lb_cut.departed() == _lb_clock.at)
        _lb_clock.to(40)
        _lb_ends.append(_lb_ec.allow_on(_lb_cut, True) is True and _lb_cut.departed() == _SA_T0 + timedelta(minutes=4))
    finally:
        _lb_ec._exempt = _lb_real
    R.check("a cut's last instant: now while it holds, the next cycle, a refused resume, and no later", _lb_ends == [True] * 4, f"{_lb_ends}")

R.section("R12-OWNER-CIRCULATION-PLANNING: behind a proven tank the space pump stands while the rooms are warm")

import math as _ts_math  # noqa: E402
import heatpump_optimizer as _ts_integ  # noqa: E402
from heatpump_optimizer import rooms as _ts_rm  # noqa: E402
from plants import _br_slab as _ts_group  # noqa: E402
from datetime import date as _ts_date  # noqa: E402
from harness import ha_setup_entry as _ts_setup  # noqa: E402
from dataclasses import replace as _ts_replace  # noqa: E402
from heatpump_optimizer import away as _ts_away  # noqa: E402
from heatpump_optimizer import circulation as _ts_circ  # noqa: E402
from heatpump_optimizer import coordinator as _ts_cm  # noqa: E402
from dataclasses import replace as _ts_replace  # noqa: E402
from heatpump_optimizer import off_restore as _ts_or  # noqa: E402
from heatpump_optimizer import pump_schedule as _ts_ps  # noqa: E402
from heatpump_optimizer.inputs import InputHealth as _TS_Health, InputReading as _TS_Reading  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _TS_Cfg  # noqa: E402
from heatpump_optimizer.rooms import RoomReading as _TS_Room  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _TS_Params, ThermalState as _TS_State  # noqa: E402
from homeassistant.const import EVENT_HOMEASSISTANT_STOP as _TS_STOP  # noqa: E402

_TS_T0 = datetime(2026, 3, 10, 12, 0, tzinfo=UTC)
_ts_warm = _ts_ps.TankHouse(True, [(24.0, 20.0), (22.0, 20.0)], 24.0, 21.5, 5.0, -_ts_math.inf, 70.0)
_ts_none = _ts_ps.TankStop()


def _ts_safe(fn):
    """``fn`` whose raise is a wrong answer its check names, not the end of the script."""
    def call(*args, **kw):
        try:
            return fn(*args, **kw)
        except Exception as err:  # noqa: BLE001 - the check shows it
            return repr(err)
    return call


@_ts_safe
def _ts_after(minutes, holds, exercising=False, **changed):
    was = _ts_ps.TankStop(holds, _TS_T0 - timedelta(minutes=minutes), exercising)
    now = _ts_ps.tank_stop(_ts_replace(_ts_warm, **changed), was, _TS_T0)
    return (now.holds, now.exercising, "kept" if now is was else "changed" if now.since == _TS_T0 else "?")


_ts_begin = {
    "at the top": {}, "0.1 K under it": {"rails": [(23.9, 20.0), (22.0, 20.0)]},
    "a zone at the day's target": {"rails": [(24.0, 20.0), (21.5, 20.0)]}, "just over it": {"rails": [(24.0, 20.0), (21.51, 20.0)]}}
_ts_begun = {k: _ts_ps.tank_stop(_ts_replace(_ts_warm, **v), _ts_none, _TS_T0) or _ts_ps.TankStop(None) for k, v in _ts_begin.items()}
R.check("the tank stop begins with the warmest zone at the top of the band and every zone over the day's highest target",
        {k: v.holds for k, v in _ts_begun.items()} == {
            "at the top": True, "0.1 K under it": False, "a zone at the day's target": False, "just over it": True}
        and _ts_begun["at the top"].since == _TS_T0 and _ts_begun["0.1 K under it"] is _ts_none, f"{_ts_begun}")
_ts_mild = {"rails": [(22.0, 20.0), (21.6, 20.0)]}
_ts_cool = {"rails": [(24.5, 20.0), (21.5, 20.0)]}
_ts_wait = (_ts_after(60, True, **_ts_mild), _ts_after(60, True, **_ts_cool), _ts_after(29.9, True, **_ts_cool),
            _ts_after(30, True, **_ts_cool), _ts_after(29.9, False), _ts_after(30, False))
R.check("it holds until the coldest zone is back at that target, and its own changes wait 30 minutes",
        _ts_wait == ((True, False, "kept"), (False, False, "changed"), (True, False, "kept"),
                     (False, False, "changed"), (False, False, "kept"), (True, False, "changed")), f"{_ts_wait}")
_TS_ENDS = {
    "no proven tank, or the plan overridden": {"allowed": False}, "no zone read": {"rails": []}, "outdoor unread": {"outdoor_c": None},
    "freezing": {"outdoor_c": -0.1}, "a zone near its floor": {"rails": [(24.0, 20.0), (22.0, 21.71)]},
    "the fired store unread": {"fired_c": None}, "the fired store over the line": {"fired_c": 67.01}}
_TS_STAYS = {"0 C outside": {"outdoor_c": 0.0}, "a zone at its margin": {"rails": [(24.0, 20.0), (22.0, 21.7)]},
             "the fired store at the line": {"fired_c": 67.0}, "a lower ceiling's own line": {"fired_c": 57.0, "ceiling_c": 60.0}}
_ts_ends = {k: (_ts_after(1, True, **v), _ts_after(1, False, True, **v), _ts_after(99, False, **v)) for k, v in _TS_ENDS.items()}
_ts_stays = {k: _ts_after(1, True, **v) for k, v in _TS_STAYS.items()}
R.check("each reason of the rail line ends a stand and an exercise at once and lets none begin; null control: at each limit it holds",
        set(_ts_ends.values()) == {((False, False, "changed"), (False, False, "changed"), (False, False, "kept"))}
        and set(_ts_stays.values()) == {(True, False, "kept")}, f"{_ts_ends} {_ts_stays}")
_ts_day = (_ts_after(24 * 60 - 1, True), _ts_after(24 * 60, True), _ts_after(9.9, False, True), _ts_after(10, False, True),
           _ts_after(9.9, False, True, **_ts_mild), _ts_after(10, False, True, **_ts_mild), _ts_after(5, False, True, **_ts_cool),
           _ts_after(24 * 60, True, **_ts_cool))
R.check("a stand of 24 h is broken for 10 minutes and goes on while the rooms stay warm",
        _ts_day == ((True, False, "kept"), (False, True, "changed"), (False, True, "kept"), (True, False, "changed"),
                    (False, True, "kept"), (True, False, "changed"), (False, False, "changed"), (False, False, "changed")), f"{_ts_day}")
R.check("a clock set back leaves the age unknowable: no wait is counted from it",
        (_ts_after(-60, False), _ts_after(-60, True, **_ts_cool)) == ((True, False, "changed"), (False, False, "changed"))
        and _ts_after(0, False) == (False, False, "kept"), f"{_ts_after(-60, False)}")

_ts_p = _TS_Params(mixing_valve_mode="manual", buffer_tank_volume=500.0)
_ts_entered = {"buffer_tank_volume": 500.0}
_ts_combi = _ts_replace(_ts_p, one_store=True, dhw_enabled=True)
_ts_tank = {
    "valve and tank": _ts_ps.tank_between(_ts_p, _ts_entered), "volume not entered": _ts_ps.tank_between(_ts_p, {}),
    "no valve": _ts_ps.tank_between(_ts_replace(_ts_p, mixing_valve_mode="none"), _ts_entered),
    "95 L": _ts_ps.tank_between(_ts_replace(_ts_p, buffer_tank_volume=95.0), {"buffer_tank_volume": 95.0}),
    "100 L": _ts_ps.tank_between(_ts_replace(_ts_p, buffer_tank_volume=100.0), {"buffer_tank_volume": 100.0}),
    "combi store": _ts_ps.tank_between(_ts_combi, _ts_entered), "zone groups": _ts_ps.tank_between(_ts_replace(_ts_p, zone_groups=(_ts_group,)), _ts_entered),
    "wood tank in the plan": _ts_ps.tank_between(_ts_replace(_ts_p, two_zone_enabled=True, wood_tank_configured=True), _ts_entered),
    "wood tank the plan lacks": _ts_ps.tank_between(_ts_replace(_ts_p, wood_tank_configured=True), _ts_entered)}
R.check("a tank is proven by a throttling valve and an entered volume of 100 L or more, never a combi store, zone groups or a wood tank the plan does not model",
        _ts_combi.one_store and _ts_tank == {k: k in ("valve and tank", "100 L", "wood tank in the plan") for k in _ts_tank}, f"{_ts_tank}")


def _ts_health(**read):
    return _TS_Health({k: _TS_Reading(k, f"sensor.{k}", v, problem=None if v is not None else "unavailable") for k, v in read.items()})


_ts_live = _ts_health(wood_tank_top_entity=71.0, buffer_tank_temp_entity=55.0)
_ts_wood = _ts_replace(_ts_p, wood_tank_configured=True)
_ts_fired = {
    "no fire": _ts_ps.fired_store_c(_ts_p, {}, _ts_live, False), "fire into the buffer": _ts_ps.fired_store_c(_ts_p, {"wood_furnace_enabled": True}, _ts_live, False),
    "fire into its tank": _ts_ps.fired_store_c(_ts_wood, {"wood_furnace_enabled": True}, _ts_live, False),
    "outside source": _ts_ps.fired_store_c(_ts_p, {"wood_furnace_enabled": False, "external_heat_entity": "sensor.flue"}, _ts_live, False),
    "detected": _ts_ps.fired_store_c(_ts_p, {"wood_furnace_enabled": False}, _ts_live, True),
    "unread": _ts_ps.fired_store_c(_ts_wood, {"wood_furnace_enabled": True}, _ts_health(wood_tank_top_entity=None), False)}
R.check("the tank line reads the store that a fire or an outside source warms: the wood tank's top, else the buffer; with neither, none",
        _ts_fired == {"no fire": -_ts_math.inf, "fire into the buffer": 55.0, "fire into its tank": 71.0, "outside source": 55.0,
                      "detected": 55.0, "unread": None}, f"{_ts_fired}")
_ts_state = _TS_State(room_temperature=21.0, upper_floor_temperature=22.0, lower_floor_temperature=23.0)
_ts_two = _ts_replace(_ts_p, two_zone_enabled=True)


def _ts_zones(*read, params=_ts_two, listed=()):
    seen = _ts_ps.read_zones(_ts_state, _ts_health(**dict.fromkeys(read, 1.0)), listed, params.two_floors)
    return [air for air, _floor in _ts_ps.floor_rails(params, seen, (0.0,), listed)]


_ts_rooms = [_TS_Room("sensor.a", 24.0), _TS_Room("sensor.b", 24.5, problem="stale")]
_ts_seen = (_ts_zones("indoor_temp_entity", "lower_floor_temp_entity"), _ts_zones("indoor_temp_entity"), _ts_zones("lower_floor_temp_entity"), _ts_zones(),
            _ts_zones(params=_ts_p, listed=_ts_rooms), _ts_zones(listed=_ts_rooms))
R.check("the stop judges the zones a thermometer reads this cycle, and leaves the others out",
        _ts_seen == ([21.0, 22.0, 23.0], [21.0, 22.0], [23.0], [], [21.0, 24.0], [24.0]), f"{_ts_seen}")
_ts_asks = [_TS_Room("climate.a", 22.0, target_c=22.5, hvac_mode="heat"), _TS_Room("climate.b", 22.0, target_c=30.0, hvac_mode="off"),
            _TS_Room("climate.c", 22.0, target_c=29.0, hvac_mode="heat", problem="stale"), _TS_Room("sensor.d", 22.0)]
R.check("a listed room's own heating target counts, up to the top of the band; one that is off, stale or has none does not",
        (_ts_rm.highest_target_c(_ts_asks, 24.0), _ts_rm.highest_target_c(_ts_asks, 22.0), _ts_rm.highest_target_c((), 24.0)) == (22.5, 22.0, -_ts_math.inf),
        f"{_ts_rm.highest_target_c(_ts_asks, 24.0)}")

_ts_cfg = _TS_Cfg(target_temp=21.0, min_temp=20.0, max_temp=24.0, comfort_temp_day=22.0, comfort_temp_night=20.5)


@_ts_safe
def _ts_band(back=None, active=True, now=_TS_T0, holidays=frozenset(), **fields):
    state = _ts_away.AwayState(active=active, target_temperature=16.0, return_time=None if back is None else now + timedelta(hours=back), hours_until_return=back)
    return _ts_away.delivered_band(_ts_replace(_ts_cfg, **fields), state, now, holidays)


_ts_bands = {"home": _ts_band(active=False), "away": _ts_band(), "back in 10 h": _ts_band(10.0), "back in 90 h": _ts_band(90.0),
             "night only ahead": _ts_band(active=False, now=_TS_T0.replace(hour=13), day_start_hour=12, day_end_hour=13),
             "holiday": _ts_band(active=False, holidays=frozenset({_TS_T0.date(), _TS_T0.date() + timedelta(days=1)}), holiday_comfort_day=23.0, holiday_comfort_night=23.5)}
R.check("the band is the solve's own over the next 24 h: its highest target, set back while away, and the configured one once a return is inside the plan",
        _ts_bands == {"home": (24.0, 22.0), "away": (24.0, 16.0), "back in 10 h": (24.0, 22.0), "back in 90 h": (24.0, 16.0),
                      "night only ahead": (24.0, 22.0), "holiday": (24.0, 23.5)}, f"{_ts_bands}")
_ts_edge = [_ts_band(active=False, now=datetime(2026, 3, 10, 0, m, tzinfo=UTC), holidays=frozenset({_ts_date(2026, 3, 11)}), holiday_comfort_day=23.0, holiday_comfort_night=23.0)[-1] for m in (0, 15)]
R.check("the 24 h end before the same instant of the next day", _ts_edge == [22.0, 23.0], f"{_ts_edge}")


def _ts_coord(name, states=None, plan=1.0, **extra):
    hass = FakeHass({"sensor.indoor": FakeState("24.0", unit="°C"), "sensor.outdoor": FakeState("5.0", unit="°C"),
                     "switch.circ": FakeState("on"), "sensor.buffer": FakeState("80", unit="°C"), **(states or {})})
    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "space_circulation_pump_entity": "switch.circ",
           "mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "target_temperature": 21.0, "min_temperature": 20.0, "max_temperature": 24.0, **extra}
    coord = Coord(hass, FakeEntry(data={k: v for k, v in cfg.items() if v is not None}, entry_id=f"ts_{name}"))
    coord._mode = "auto"
    coord._optimization_result = SimpleNamespace(power_schedule=[plan] * 96, dhw_power_schedule=[0.0] * 96, optimal_setpoints=[21.0] * 96,
                                                 room_temp_trajectory=[], timestamps=[_TS_T0 + timedelta(minutes=15 * i) for i in range(96)])
    coord._current_action = {"heat_pump_on": plan > 0.05, "displace_value": 0.0}
    coord._plan_is_stale = lambda *a, **k: False
    return hass, coord


async def _ts_pass(coord, minutes=0, before=None):
    _ca_dt.freeze(_TS_T0 + timedelta(minutes=minutes))
    try:
        await coord._update_current_state()
        if before is not None:
            before()
        await coord._async_drive_pumps()
    finally:
        _ca_dt.freeze(None)


def _ts_play(name, states=None, before=None, plan=1.0, away_state=None, **extra):
    hass, coord = _ts_coord(name, states, plan, **extra)
    if away_state is not None:
        coord._away_state = away_state
    coord._ctx._current_state.room_temperature = coord._ctx._current_state.upper_floor_temperature = 24.0
    _ca_run(_ts_pass(coord, before=None if before is None else (lambda: before(coord))))
    return [svc for svc, entity in _rf_sent(hass) if entity == "switch.circ"], _ts_circ._standing(coord.entry).tank.holds


def _ts_boost(coord):
    _ts_cm.boost.held_for(coord).until["space"] = _TS_T0 + timedelta(hours=1)


def _ts_fault(coord):
    _ts_cm.fault_hold._latch(coord.entry).holding = True


_TS_SAME = {
    "volume not entered": dict(buffer_tank_volume=None), "no throttling valve": dict(mixing_valve_mode="none"), "95 L": dict(buffer_tank_volume=95.0),
    "combi store": dict(combi_store='layered', dhw_enabled=True),
    "a wood tank the plan lacks": dict(wood_furnace_enabled=True, wood_tank_top_entity="sensor.w", states={"sensor.w": FakeState("60", unit="°C")}),
    "0.1 K under the top": dict(states={"sensor.indoor": FakeState("23.9", unit="°C")}),
    "freezing": dict(states={"sensor.outdoor": FakeState("-1.0", unit="°C")}), "outdoor lost": dict(states={"sensor.outdoor": FakeState("unavailable")}),
    "zone lost": dict(states={"sensor.indoor": FakeState("unavailable")}), "comfort mode": dict(before=lambda c: setattr(c, "_mode", "comfort")),
    "boost mode": dict(before=lambda c: setattr(c, "_mode", "boost")), "space boost": dict(before=_ts_boost), "fault held": dict(before=_ts_fault),
    "no plan": dict(before=lambda c: setattr(c, "_optimization_result", None)),
    "source under manual control": dict(before=lambda c: _ts_cm.hybrid_source.adopt(c, _ts_cm.hybrid_source.HybridFlags(manual=True)), hybrid_source_enabled=True),
    "fire, tank over the line": dict(wood_furnace_enabled=True, buffer_tank_temp_entity="sensor.buffer"),
    "fire, no tank thermometer": dict(wood_furnace_enabled=True), "outside heat detected": dict(before=lambda c: setattr(c, "_external_heat_active", True)), "a room near its floor": dict(
        states={"sensor.r1": FakeState("20.2", unit="°C")}, room_temperature_entities=["sensor.r1"]),
    "a room asking for more": dict(states={"climate.r1": FakeState("heat", attributes={"current_temperature": 22.0, "temperature": 23.0})}, room_temperature_entities=["climate.r1"])}
_TS_STOPS = {
    "plain": {}, "economy": dict(before=lambda c: setattr(c, "_mode", "economy")), "smart valve": dict(mixing_valve_mode="smart_write"),
    "tank thermometer and no fire": dict(buffer_tank_temp_entity="sensor.buffer"),
    "fire, tank under the line": dict(wood_furnace_enabled=True, buffer_tank_temp_entity="sensor.buffer", states={"sensor.buffer": FakeState("66", unit="°C")}),
    "curve range from 0": dict(ecl110_displace_min=0.0), "two floors, the lower unread": dict(two_zone_mode="on"),
    "a room warm enough": dict(states={"climate.r1": FakeState("heat", attributes={"current_temperature": 22.0, "temperature": 21.0})}, room_temperature_entities=["climate.r1"])}
_ts_same = {k: _ts_play(f"same_{i}", **v) for i, (k, v) in enumerate(_TS_SAME.items())}
_ts_stop = {k: _ts_play(f"stop_{i}", **v) for i, (k, v) in enumerate(_TS_STOPS.items())}
R.check("behind a proven tank the pump is told to stop with a zone at the top, planned heat or not",
        set(map(str, _ts_stop.values())) == {str((["turn_off"], True))}, f"{_ts_stop}")
R.check("null control: every row that stays as today tells the pump to run, and records no stop",
        set(map(str, _ts_same.values())) == {str((["turn_on"], False))}, f"{ {k: v for k, v in _ts_same.items() if v != (['turn_on'], False)} }")
_ts_nopump = _ts_coord("no_pump", space_circulation_pump_entity=None)
_ca_run(_ts_pass(_ts_nopump[1]))
R.check("null control: without a pump entity nothing is written and nothing is remembered",
        _ts_nopump[0].services.calls == [] and _ts_circ._standing(_ts_nopump[1].entry).tank == _ts_none, f"{_ts_nopump[0].services.calls}")

_ts_home_soon = _ts_away.AwayState(active=True, target_temperature=16.0, return_time=_TS_T0 + timedelta(hours=10), hours_until_return=10.0)
_ts_gone = _ts_replace(_ts_home_soon, return_time=None, hours_until_return=None)
_ts_between = {"states": {"sensor.indoor": FakeState("20.8", unit="°C")}, "max_temperature": 20.8}
_ts_trip = {k: _ts_play(f"away_{k}", away_state=v, **_ts_between) for k, v in (("home soon", _ts_home_soon), ("gone", _ts_gone))}
R.check("away with a return inside 24 h: a room between the away target and the configured one is heated for the return, never held; "
        "with no return in the plan it is held", _ts_trip == {"home soon": (["turn_on"], False), "gone": (["turn_off"], True)}, f"{_ts_trip}")

@_ts_safe
def _ts_follows(hour, displace=0.0, dt_hours=1.0, stamps=True):
    plan = SimpleNamespace(power_schedule=[0.0, 0.0, 0.0, 1.0, 0.0, 0.0], dhw_power_schedule=[0.0] * 6,
                           timestamps=[_TS_T0 + timedelta(hours=h) for h in range(6)] if stamps else [])
    return _ts_ps.space_pump_follows(plan, {"displace_value": displace}, _TS_T0 + timedelta(hours=hour), dt_hours, [(22.0, 20.0)], 5.0)[0]


_ts_steps = ([_ts_follows(h) for h in (-1, 0, 1, 2, 3, 3.9, 4, 9)], _ts_follows(3, stamps=False), _ts_follows(0.0, dt_hours=0.0),
             [_ts_follows(0, d) for d in (0.01, 0.011, -0.011)])
R.check("today's answer reads the plan's step at now and the one after it, and a curve that is driven by more than 0.01 K",
        _ts_steps == ([False, False, False, True, True, True, False, False], False, False, [False, True, True]), f"{_ts_steps}")

_ts_grid = []
for _ts_heat in (False, True):
    for _ts_out in (-1.0, 5.0):
        for _ts_t in (20.1, 22.0, 24.0):
            for _ts_vol in (None, 500.0):
                _ts_h, _ts_c = _ts_coord(f"grid_{_ts_heat}{_ts_out}{_ts_t}{_ts_vol}", {
                    "sensor.indoor": FakeState(str(_ts_t), unit="°C"), "sensor.outdoor": FakeState(str(_ts_out), unit="°C")}, 1.0 if _ts_heat else 0.0, buffer_tank_volume=_ts_vol)
                _ca_run(_ts_pass(_ts_c))
                _ts_today = _ts_heat or _ts_out < 0.0 or _ts_t < 20.3
                _ts_grid.append((_ts_today, _rf_sent(_ts_h)[-1][0] == "turn_on", _ts_vol, _ts_t, _ts_out, _ts_circ._standing(_ts_c.entry).alone))
R.check("without the entered volume the command is the idle rule's; behind the 500 L tank, which gives the rooms heat on a step the plan books none "
        "(#5104), the pump stands for the tank stop alone",
        len(_ts_grid) == 24 and all(on == today for today, on, vol, *_rest in _ts_grid if vol is None)
        and [row[3:] for row in _ts_grid if row[2] and not row[1]] == [(24.0, 5.0, True)] * 2
        and not any(row[-1] for row in _ts_grid if row[2] is None or row[1]), f"{_ts_grid}")


async def _ts_let_go(how):
    """A stand, then ``how`` lets the pump go for a day, then a warm heating pass 5 K colder than the top."""
    hass, coord = _ts_coord(f"let_go_{how}")
    await _ts_pass(coord)
    held = _ts_circ._standing(coord.entry).tank.holds
    hass.states.set("switch.circ", FakeState("off"))
    hass.states.set("sensor.indoor", FakeState("22.0", unit="°C"))
    if how == "off":
        await _ts_or.async_restore(hass, coord.entry, coord._ctx._config, "mode_off")
    elif how == "stale":
        coord._plan_is_stale = lambda *a, **k: True
        await _ts_or.async_cycle(hass, coord.entry, coord._ctx._config, off=False, stale=True)
    elif how == "cooling":
        await _ts_or.async_cycle(hass, coord.entry, coord._ctx._config, off=False, stale=False, cooling=True)
    elif how == "failed restore":
        coord._mode = "off"
        await _ts_pass(coord, 24 * 60)
        coord._mode = "auto"
    gone = _ts_circ._standing(coord.entry)
    after = gone.tank, gone.alone
    coord._plan_is_stale = lambda *a, **k: False
    await _ts_pass(coord, 24 * 60 + 5)
    return held, after == (_ts_none, False), _rf_sent(hass)[-1][0]


_ts_gone_by = {how: _ca_run(_ts_let_go(how)) for how in ("off", "stale", "cooling", "failed restore", "never")}
R.check("the stop is forgotten when the pump is handed back: Off, a stale plan, a day of cooling, an Off whose restore wrote nothing",
        {k: v for k, v in _ts_gone_by.items() if k != "never"} == dict.fromkeys(("off", "stale", "cooling", "failed restore"), (True, True, "turn_on")), f"{_ts_gone_by}")
R.check("null control: a stop that nobody handed back is there the next day", _ts_gone_by["never"][:2] == (True, False), f"{_ts_gone_by['never']}")


_TS_NO_TANK = {"buffer_tank_volume": None, "mixing_valve_mode": None}  # an idle step stands the pump only where no tank feeds the rooms


async def _ts_shut(held, racing=False):
    hass, coord = _ts_coord(f"shut_{held}_{racing}", plan=1.0 if held else 0.0, **({} if held else _TS_NO_TANK))
    _ts_circ.async_setup(hass, coord.entry, coord._ctx._config)
    closing, real, gate = [], hass.services.async_call, _asyncio.Event()

    async def call(domain, service, data=None, **kw):
        if racing and service == "turn_off":
            await gate.wait()
        closing.append((service, _ts_or._RECORDS[coord.entry].closing))
        return await real(domain, service, data, **kw)
    hass.services.async_call = call
    going = _asyncio.ensure_future(_ts_pass(coord))
    if racing:
        for _ in range(2000):
            if _ts_or._RECORDS.get(coord.entry) and _ts_or._RECORDS[coord.entry].writing:
                break
            await _asyncio.sleep(0)
    else:
        await going
    ends = _asyncio.ensure_future(hass.bus.listeners_for(_TS_STOP)[-1](None))
    for _ in range(5):
        await _asyncio.sleep(0)
    beside = _asyncio.ensure_future(_ts_pass(coord, 1))
    await _asyncio.sleep(0)
    gate.set()
    await going
    await ends
    await beside
    late = len(closing)
    await _ts_pass(coord, 45)
    return closing[:late], len(closing) - late, _ts_or._RECORDS[coord.entry].closing, sorted(_ts_or._RECORDS[coord.entry].armed)


_ts_shuts = {k: _ca_run(_ts_shut(*k)) for k in ((True, False), (True, True), (False, False))}
R.check("when Home Assistant stops, a pump only the tank stop holds is told to run before arming closes, after a write in flight, "
        "stays armed for the next start, and no later pass commands it",
        [(calls[-1], {c for c in calls[:-1]}, *rest) for calls, *rest in (_ts_shuts[True, False], _ts_shuts[True, True])]
        == [(("turn_on", False), {("turn_off", False)}, 0, True, ["circulation_space"])] * 2, f"{_ts_shuts}")
R.check("null control: a pump today's own rule has stopped is left as it is, and nothing is closed",
        _ts_shuts[False, False][0] == [("turn_off", False)] and _ts_shuts[False, False][2] is False, f"{_ts_shuts[False, False]}")


async def _ts_set_up(**extra):
    hour = _ca_dt.now().replace(minute=0, second=0, microsecond=0)
    hass = FakeHass({"switch.circ": FakeState("on"), "sensor.prices": FakeState("0.5", attributes={"raw_today": [
        {"start": (hour + timedelta(hours=h)).isoformat(), "end": (hour + timedelta(hours=h + 1)).isoformat(), "value": 0.5} for h in range(48)]})})
    await _ts_setup(_ts_integ, hass, FakeEntry(data={**_LC_DATA, **extra}, entry_id=f"ts_set_up_{len(extra)}"))
    return {fn.__module__.rpartition(".")[2] for fn in hass.bus.listeners_for(_TS_STOP)}


_ts_hears = [_ca_run(_ts_set_up(space_circulation_pump_entity="switch.circ")), _ca_run(_ts_set_up())]
R.check("the integration's setup listens for that stop where there is a space pump, and nowhere else",
        _ts_hears[1] == set(_ts_hears[1]) and set(_ts_hears[0]) - set(_ts_hears[1]) == {"circulation"}, f"{_ts_hears}")
_ts_bare = FakeHass({})
_ts_circ.async_setup(_ts_bare, FakeEntry(data={}, entry_id="ts_bare"), {})
R.check("null control: an install without a space pump listens for no stop", _ts_bare.bus.listeners == [], f"{_ts_bare.bus.listeners}")


def _ts_flows(name, readings, **extra):
    hass, coord = _ts_coord(name, **extra)
    out = []
    for value, minute in readings:
        hass.states.set("switch.circ", FakeState(value, last_updated=_TS_T0 + timedelta(minutes=minute)))
        _ts_circ.observe_flow(coord, hass, coord._ctx._config, coord._ctx._thermal_params)
        out.append(_ts_circ.flow_of(coord))
    return out


_TS_READS = [("on", 0), ("on", 0), ("off", 5), ("off", 5), ("off", 9), ("on", 12), ("on", 12), ("on", 15), ("unavailable", 20), ("unavailable", 20), ("on", 21), ("on", 21)]
_ts_told = _ts_flows("flows", _TS_READS)
R.check("the learners hear nothing while the pump ran all through, still where it stood, mixed where it changed, was not read, or was off and on between two reads",
        _ts_told == ["mixed", None, "mixed", "still", "mixed", "mixed", None, "mixed", "mixed", "mixed", "mixed", None], f"{_ts_told}")
_ts_asis = {k: _ts_flows(f"flows_{i}", _TS_READS, **v) for i, (k, v) in enumerate({
    "no pump entity": dict(space_circulation_pump_entity=None), "no throttling valve": dict(mixing_valve_mode="none"), "volume not entered": dict(buffer_tank_volume=None),
    "95 L": dict(buffer_tank_volume=95.0), "combi store": dict(combi_store='layered', dhw_enabled=True)}.items())}
R.check("null control: in every row that stays as today they hear nothing, whatever the pump does",
        set(map(str, _ts_asis.values())) == {str([None] * len(_TS_READS))} and _ts_circ.flow_of(_ts_coord) is None, f"{_ts_asis}")


async def _ts_asked(pump, tripped=False, **extra):
    hass, coord = _ts_coord(f"asked_{pump}_{tripped}_{len(extra)}", **extra)
    hass.states.set("switch.circ", FakeState(pump, last_updated=_TS_T0 - timedelta(hours=3)))
    for minutes in (0, 15):
        await _ts_pass(coord, minutes)
        hass.states.set("switch.circ", FakeState(pump, last_updated=_TS_T0 - timedelta(hours=3)))
    learners_of(coord).vent_cusum.tripped = tripped
    return coord._learning_frozen("indoor_temp_entity")


_ts_answers = [_ca_run(_ts_asked(*a, **k)) for a, k in ((("off",), {}), (("off", True), {}), (("on", True), {}), (("on",), {}), (("off",), dict(buffer_tank_volume=None)))]
R.check("a learner of the room is refused while the pump stands, ahead of an open window, so the window detector is not fed; null control: with it running, or no proven tank, it is not",
        _ts_answers == ["space_pump_still", "space_pump_still", "ventilation", None, None], f"{_ts_answers}")


async def _ts_let_go_stop(held, racing=False, reason="stop", supply=False):
    """Exercise off_restore.async_setup + circulation.async_setup (and async_let_go) together on stop or removal."""
    extra = {**({"heat_pump_switch_entity": "switch.hp"} if supply else {}), **({} if held else _TS_NO_TANK)}
    hass, coord = _ts_coord(f"let_go_stop_{held}_{racing}_{reason}_{supply}", plan=1.0 if held else 0.0, **extra)
    if supply:
        hass.states.set("switch.hp", FakeState("on"))
    await _ts_or.async_setup(hass, coord.entry, coord._ctx._config)
    _ts_circ.async_setup(hass, coord.entry, coord._ctx._config)
    seen, real, gate = [], hass.services.async_call, _asyncio.Event()

    async def call(domain, service, data=None, **kw):
        entity = (data or {}).get("entity_id")
        if racing and entity == "switch.circ" and service == "turn_off":
            await gate.wait()
        if entity in ("switch.circ", "switch.hp"):
            seen.append((entity, service, _ts_or._RECORDS[coord.entry].closing))
        out = await real(domain, service, data, **kw)
        if entity == "switch.hp":
            hass.states.set("switch.hp", FakeState("on" if service == "turn_on" else "off"))
        return out

    hass.services.async_call = call
    if supply:
        await _ts_or.async_arm(hass, coord.entry, coord._ctx._config, "pump_arbiter_supply")
        await call("homeassistant", "turn_off", {"entity_id": "switch.hp"})
    going = _asyncio.ensure_future(_ts_pass(coord))
    if racing:
        for _ in range(2000):
            if _ts_or._RECORDS.get(coord.entry) and _ts_or._RECORDS[coord.entry].writing.get("circulation_space"):
                break
            await _asyncio.sleep(0)
    else:
        await going
    if reason == "stop":
        ends = _asyncio.ensure_future(ha_stop_event(hass, jobs=True))
    else:
        ends = _asyncio.ensure_future(_ts_or.async_let_go(hass, coord.entry, coord._ctx._config, reason))
    for _ in range(5):
        await _asyncio.sleep(0)
    gate.set()
    await going
    await ends
    before_late = len(seen)
    await _ts_pass(coord, 45)
    rec = _ts_or._RECORDS[coord.entry]
    circ_seen = [(svc, cl) for ent, svc, cl in seen[:before_late] if ent == "switch.circ"]
    hp_seen = [svc for ent, svc, _cl in seen[:before_late] if ent == "switch.hp"]
    return circ_seen, hp_seen, len(seen) - before_late, rec.closing, sorted(rec.armed)


_ts_lg = {k: _ca_run(_ts_let_go_stop(*k)) for k in (
    (True, False, "stop", False),
    (True, True, "stop", False),
    (True, False, "stop", True),
    (False, False, "stop", True),
    (True, False, "remove", False),
)}
R.check("when Home Assistant stops via off_restore.async_let_go before EVENT_HOMEASSISTANT_STOP, a pump only the tank stop holds is told to run after closing, after an in-flight write, stays armed, and no later pass commands it",
        _ts_lg[True, False, "stop", False] == ([("turn_off", False), ("turn_on", True)], [], 0, True, ["circulation_space"])
        and _ts_lg[True, True, "stop", False] == ([("turn_off", True), ("turn_on", True)], [], 0, True, ["circulation_space"]),
        f"{_ts_lg}")
R.check("when Home Assistant stops with both a tank-held space pump and an armed power switch, both are switched on and arming closes",
        _ts_lg[True, False, "stop", True] == ([("turn_off", False), ("turn_on", True)], ["turn_off", "turn_on"], 0, True, ["circulation_space"]),
        f"{_ts_lg[True, False, 'stop', True]}")
R.check("null control: when today's rule stopped the pump, async_let_go leaves it off while still closing and restoring the power switch; a removal gives the pump back to what it read, by its hold",
        _ts_lg[False, False, "stop", True] == ([("turn_off", False)], ["turn_off", "turn_on"], 0, True, ["circulation_space"])
        and _ts_lg[True, False, "remove", False] == ([("turn_off", False), ("turn_on", True)], [], 0, True, []),
        f"{_ts_lg}")


async def _ts_already_closed():
    """Once off_restore has closed, a late circulation.async_stop returns without waiting on a stuck write."""
    hass, coord = _ts_coord("already_closed", plan=1.0)
    await _ts_pass(coord)
    rec = await _ts_or._armed_record(hass, coord.entry)
    rec.closing = True
    rec.writing[_ts_circ.SPACE] = {_asyncio.Event()}
    try:
        await _asyncio.wait_for(_ts_circ.async_stop(hass, coord.entry, coord._ctx._config), timeout=0.2)
        await _asyncio.wait_for(_ts_circ.async_stop(hass, coord.entry, coord._ctx._config, close=False), timeout=0.2)
    finally:
        rec.writing.pop(_ts_circ.SPACE, None)
    return _rf_sent(hass)[-1][0]


R.check("once off_restore has closed, a late circulation.async_stop returns without waiting or sending",
        _ca_run(_ts_already_closed()) == "turn_off")


async def _ts_stop_hang(case):
    """Shut down (stage 1 async_let_go) with a hung/failing circulation path and an armed power switch."""
    hass, coord = _ts_coord(f"stop_hang_{case}", plan=1.0, heat_pump_switch_entity="switch.hp")
    hass.states.set("switch.hp", FakeState("on"))
    await _ts_or.async_setup(hass, coord.entry, coord._ctx._config)
    await _ts_pass(coord)
    await _ts_or.async_arm(hass, coord.entry, coord._ctx._config, "pump_arbiter_supply")
    hass.states.set("switch.hp", FakeState("off"))
    rec = await _ts_or._armed_record(hass, coord.entry)
    real, stuck = hass.services.async_call, _asyncio.Event()
    made = _ts_or._FACTORIES[_ts_circ.SPACE]

    async def call(domain, service, data=None, **kw):
        entity = (data or {}).get("entity_id")
        if case == "circ_on_hangs" and entity == "switch.circ" and service == "turn_on":
            await stuck.wait()
        if entity == "switch.hp" and service == "turn_on":
            await _asyncio.sleep(0)
        out = await real(domain, service, data, **kw)
        if entity == "switch.hp":
            hass.states.set("switch.hp", FakeState("on" if service == "turn_on" else "off"))
        return out

    async def boom_hook(_hass, _entry, _config):
        raise RuntimeError("hook failed")

    hass.services.async_call = call
    if case == "inflight_alone_false":
        _ts_circ._standing(coord.entry).alone = False
        rec.writing[_ts_circ.SPACE] = {_asyncio.Event()}
    elif case == "inflight_alone_true":
        rec.writing[_ts_circ.SPACE] = {_asyncio.Event()}
    elif case == "hook_raises":
        _ts_or.register_consumer(_ts_circ.SPACE, lambda cfg: _ts_replace(made(cfg), before_stop=boom_hook))
    wait = _ts_or.STOP_WAIT_S
    _ts_or.STOP_WAIT_S = 0.2
    t0 = _asyncio.get_running_loop().time()
    try:
        async with _asyncio.timeout(0.6):
            await _ts_or.async_let_go(hass, coord.entry, coord._ctx._config, "stop")
    except TimeoutError:
        return ("TIMED_OUT", hass.states.get("switch.hp").state, rec.closing, sorted(rec.armed))
    finally:
        elapsed = _asyncio.get_running_loop().time() - t0
        _ts_or.STOP_WAIT_S = wait
        rec.writing.pop(_ts_circ.SPACE, None)
        _ts_or.register_consumer(_ts_circ.SPACE, made)
    fast = elapsed < 0.05 if case == "inflight_alone_false" else elapsed < 0.6
    return ("COMPLETED", hass.states.get("switch.hp").state, rec.closing, sorted(rec.armed), fast)


_ts_hangs = {k: _ca_run(_ts_stop_hang(k)) for k in (
    "inflight_alone_false", "inflight_alone_true", "circ_on_hangs", "hook_raises")}
R.check("a hung circulation write or hanging/raising before_stop never starves pump_arbiter_supply restore on stop",
        all(v == ("COMPLETED", "on", True, ["circulation_space"], True) for v in _ts_hangs.values()),
        f"{_ts_hangs}")


async def _ts_stop_cancel_retry():
    """Cancelling the first async_let_go inside before_stop must not re-run it on retry."""
    hass, coord = _ts_coord("stop_cancel_retry", plan=1.0, heat_pump_switch_entity="switch.hp")
    hass.states.set("switch.hp", FakeState("on"))
    await _ts_or.async_setup(hass, coord.entry, coord._ctx._config)
    await _ts_pass(coord)
    await _ts_or.async_arm(hass, coord.entry, coord._ctx._config, "pump_arbiter_supply")
    hass.states.set("switch.hp", FakeState("off"))
    rec = await _ts_or._armed_record(hass, coord.entry)
    made = _ts_or._FACTORIES[_ts_circ.SPACE]
    entered, release, calls = _asyncio.Event(), _asyncio.Event(), 0
    real = hass.services.async_call

    async def call(domain, service, data=None, **kw):
        out = await real(domain, service, data, **kw)
        if (data or {}).get("entity_id") == "switch.hp":
            hass.states.set("switch.hp", FakeState("on" if service == "turn_on" else "off"))
        return out

    async def slow_hook(_hass, _entry, _config):
        nonlocal calls
        calls += 1
        entered.set()
        await release.wait()

    hass.services.async_call = call
    _ts_or.register_consumer(_ts_circ.SPACE, lambda cfg: _ts_replace(made(cfg), before_stop=slow_hook))
    try:
        first = _asyncio.ensure_future(_ts_or.async_let_go(hass, coord.entry, coord._ctx._config, "stop"))
        await _asyncio.wait_for(entered.wait(), timeout=0.5)
        first.cancel()
        try:
            await first
        except _asyncio.CancelledError:
            pass
        after_first = (rec.closing, hass.states.get("switch.hp").state, calls)
        release.set()
        await _ts_or.async_let_go(hass, coord.entry, coord._ctx._config, "stop")
        return after_first, (rec.closing, hass.states.get("switch.hp").state, calls, sorted(rec.armed))
    finally:
        _ts_or.register_consumer(_ts_circ.SPACE, made)


_ts_retry = _ca_run(_ts_stop_cancel_retry())
R.check("cancelling the first async_let_go inside before_stop leaves closing=True and retry runs before_stop once and restores pump_arbiter_supply",
        _ts_retry == ((True, "off", 1), (True, "on", 1, ["circulation_space"])), f"{_ts_retry}")


async def _ts_stop_concurrent_off():
    """A concurrent command(SPACE, False) after async_landed returns cannot leave switch.circ off."""
    hass, coord = _ts_coord("stop_concurrent_off", plan=1.0)
    await _ts_or.async_setup(hass, coord.entry, coord._ctx._config)
    _ts_circ.async_setup(hass, coord.entry, coord._ctx._config)
    await _ts_pass(coord)
    rec = await _ts_or._armed_record(hass, coord.entry)
    _ts_circ.commanded(coord.entry).pop("switch.circ", None)
    real, calls, late, turned_on = hass.services.async_call, [], [], _asyncio.Event()
    second_take = []

    async def call(domain, service, data=None, **kw):
        entity = (data or {}).get("entity_id")
        if entity == "switch.circ" and service == "turn_on":
            second_take.append(_ts_or.take_stop(coord.entry, _ts_circ.SPACE) if hasattr(_ts_or, "take_stop") else "missing")
            late.append(_asyncio.ensure_future(
                _ts_circ.command(hass, coord.entry, coord._ctx._config, _ts_circ.SPACE, False, "concurrent")))
            await _asyncio.sleep(0)
        elif entity == "switch.circ" and service == "turn_off":
            await turned_on.wait()
        if entity == "switch.circ":
            calls.append((entity, service, rec.closing))
        out = await real(domain, service, data, **kw)
        if entity == "switch.circ":
            hass.states.set("switch.circ", FakeState("on" if service == "turn_on" else "off"))
            if service == "turn_on":
                turned_on.set()
        return out

    hass.services.async_call = call
    await ha_stop_event(hass, jobs=True)
    turned_on.set()
    await _asyncio.gather(*late)
    _ts_circ.commanded(coord.entry).pop("switch.circ", None)
    await _ts_circ.command(hass, coord.entry, coord._ctx._config, _ts_circ.SPACE, False, "after_stop")
    return calls, hass.states.get("switch.circ").state, rec.closing, second_take


_ts_race = _ca_run(_ts_stop_concurrent_off())
R.check("a concurrent turn_off during or after before_stop cannot run or leave switch.circ off, and the stop exemption is single-use",
        _ts_race == ([("switch.circ", "turn_on", True)], "on", True, [False]), f"{_ts_race}")


R.section("R12-SEAM-actuation-feedback part 2: proportional power-feedback law and combined two-leg level (#4654)")
_AF_T0 = _FB_T0
_AF_SET, _AF_RET, _AF_SUP, _AF_POW = "number.af_set", "sensor.af_ret", "sensor.af_sup", "sensor.af_pow"
_AF_MODE, _AF_TANK, _AF_DHW = "select.af_mode", "sensor.af_tank", "number.af_dhw"
_af_ids = _cs_itertools.count(1)


def _af_try(fn):
    try:
        return fn()
    except (AttributeError, TypeError) as err:
        return f"ERR:{type(err).__name__}:{err}"


def _af_coord(*, unit="flow", water=47.0, sup_water=None, flow_heat_c=45.0, high_limit_c=44.0, step=0.5,
              entity_min=15.0, entity_max=65.0, space=None, dhw=None, floor_kw=1.0, p_max=6.0,
              heat_min=None, dhw_min=None, tank=42.0, power_kw=2.0, duty_mode="control", include_sup=True):
    space = [2.0, 2.0] if space is None else space
    dhw = [0.0] * len(space) if dhw is None else dhw
    sup_val = water if sup_water is None else sup_water
    states = {
        _AF_SET: FakeState("35.0", attributes={"min": entity_min, "max": entity_max, "step": step}),
        _AF_RET: FakeState(f"{water:.2f}", unit="°C"),
        _AF_POW: FakeState(f"{power_kw:.2f}", unit="kW"),
        _AF_MODE: FakeState("Heating", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
        _AF_TANK: FakeState(f"{tank:.2f}", unit="°C"),
        _AF_DHW: FakeState("48.0", attributes={"min": 40.0, "max": 63.0, "step": 1.0}),
    }
    if include_sup:
        states[_AF_SUP] = FakeState(f"{sup_val:.2f}", unit="°C")
    raw = {
        "pump_duty_mode": duty_mode,
        "space_setpoint_entity": _AF_SET,
        "space_setpoint_unit": unit,
        "heat_pump_return_temp_entity": _AF_RET,
        "heat_pump_power_entity": _AF_POW,
        "heat_pump_mode_entity": _AF_MODE,
        "dhw_setpoint_entity": _AF_DHW,
        "dhw_temp_entity": _AF_TANK,
        "space_setpoint_power_feedback": True,
        "flow_heat_c": flow_heat_c,
        "space_setpoint_high_limit_c": high_limit_c,
    }
    if include_sup:
        raw["heat_pump_supply_temp_entity"] = _AF_SUP
    if heat_min is not None:
        raw["mode_leg_heat_min_minutes"] = heat_min
    if dhw_min is not None:
        raw["mode_leg_dhw_min_minutes"] = dhw_min
    cfg = _AlConfig.from_mapping(raw)
    plan = SimpleNamespace(
        timestamps=[_AF_T0 + timedelta(minutes=15 * i) for i in range(len(space))],
        power_schedule=list(space),
        dhw_power_schedule=list(dhw),
        optimal_setpoints=[21.0] * len(space),
        room_temp_trajectory=[21.0] * len(space),
        duty_floor_kw=floor_kw,
        solve_band={"planned_min_kw": floor_kw, "planned_max_kw": p_max},
    )
    params = SimpleNamespace(
        dhw_setpoint=45.0, dhw_tank_setpoint=45.0, dhw_max_temp=55.0, dhw_everyday_max_c=55.0, dhw_cycle_temp=None,
        min_electrical_power=floor_kw, max_electrical_power=p_max, dhw_enabled=True,
        **SEPARATE_TANK,
    )
    hass = FakeHass(states)
    entry = FakeEntry(entry_id=f"af{next(_af_ids)}")
    state = SimpleNamespace(
        outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
        dhw_start_hysteresis_k=5.0, space_start_hysteresis_k=None,
    )

    class _AfCoord:
        def __init__(self):
            self.hass, self.entry, self.config, self.params, self.plan, self.state = hass, entry, cfg, params, plan, state

        def arbiter_inputs(self, measured=power_kw):
            return _ca_pa.ArbiterInputs(
                hass=hass, config=self.config, mode=_PA_AUTO, plan=plan, plan_stale=False,
                entry_released=False, state=state,
                thermal=SimpleNamespace(params=params, curve_flow_temp=lambda _o: 34.0),
                params=params, action={"mode": "eco", "power": 0.0},
                measured_power_kw=measured, disinfecting=False, draw=None,
            )

    return _AfCoord()


# 1. Outer upper bound clamp (point1_ceiling_outer_clamp + offset and fractional step)
def _af_chk_outer_clamp():
    c = _af_coord(water=47.0, flow_heat_c=45.0, high_limit_c=44.0, step=0.5, power_kw=2.0)
    inp = c.arbiter_inputs(measured=2.0)
    held = _ca_pa.ArbiterState()
    held.feedback = _ca_pa.FeedbackRun(_AF_T0 - timedelta(minutes=1), 40.0, _AF_T0 - timedelta(minutes=1), running=True)
    b1 = _ca_pa._feedback_bounds(held.feedback, inp, 47.0)
    o1 = _ca_pa._feedback(held, inp, _AF_T0, 40.0, True)
    c2 = _af_coord(water=44.5, flow_heat_c=45.0, high_limit_c=44.0, step=0.5, power_kw=1.5)
    h2 = _ca_pa.ArbiterState(offset_k=1.0)
    b2 = _ca_pa._feedback_bounds(_ca_pa.FeedbackRun(_AF_T0, 40.0, _AF_T0, running=True), c2.arbiter_inputs(1.5), 45.5)
    o2 = _ca_pa._feedback(h2, c2.arbiter_inputs(1.5), _AF_T0, 40.0, True)
    c3 = _af_coord(water=47.0, flow_heat_c=45.0, high_limit_c=44.2, step=0.5, power_kw=2.0)
    o3 = _ca_pa._feedback(_ca_pa.ArbiterState(), c3.arbiter_inputs(2.0), _AF_T0, 40.0, True)
    return b1, o1, held.feedback.w_c, b2, o2, o3


_af_p1 = _af_try(_af_chk_outer_clamp)
R.check(
    "point1_ceiling_outer_clamp: _feedback_bounds keeps hi outer and _feedback never exceeds hi (offset + fractional step)",
    _af_p1 == ((46.7, 44.0), 44.0, 44.0, (45.2, 44.0), 44.0, 44.0),
    f"{_af_p1!r}",
)

# 2. Default 10-min collapse, collapsed latch, and split latch (#4654)
def _af_chk_default_collapse():
    c = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[1.5, 1.5], floor_kw=1.0, p_max=6.0)
    rec = _al_ds.record_for(c)
    rec.loaded = True
    inp = c.arbiter_inputs(2.0)
    cfg_ec = _AlConfig.from_mapping(inp.config)
    ct = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[1.5, 1.5], floor_kw=1.0, p_max=3.0)
    rect = _al_ds.record_for(ct)
    rect.loaded = True
    return (
        cfg_ec.mode_leg_dhw_min_minutes, cfg_ec.mode_leg_heat_min_minutes,
        _al_ds.heating_level_kw(inp.plan, 0, rec, cfg_ec),
        _al_ds.heating_level_kw(inp.plan, 0),  # DEFAULT_RULE (0-min minimums) splits -> 3.5
        _al_ds.heating_level_kw(inp.plan, 9),
        _ca_pa._step_kw(inp.plan, _AF_T0, rec, cfg_ec),
        _ca_pa._step_kw(inp.plan, _AF_T0, None, cfg_ec),
        _ca_pa._level_kw(inp, _AF_T0, False, rec),
        _ca_pa._served_split_kw(rec, _ca_boost.held_for(c), inp, (2.0, 0.0), _AF_T0),
        _ca_pa._feedback_on(ct.arbiter_inputs(2.0), "space", _AF_T0, _ca_boost.BoostState(), rect),
        _ca_pa._feedback(_ca_pa.ArbiterState(), inp, _AF_T0, 40.0, True, rec),
        _ca_pa.desired(c, inp, "space", _AF_T0).space_setpoint,
    )


_af_p2_def = _af_try(_af_chk_default_collapse)
R.check(
    "point2_default_10min_collapse: default 10-min leg minimums collapse heating level to 2.0 across every caller (DEFAULT_RULE=3.5)",
    _af_p2_def == (10.0, 10.0, 2.0, 3.5, None, 2.0, 2.0, 2.0, 2.0, True, 35.0, 35.0),
    f"{_af_p2_def!r}",
)


def _af_chk_latches():
    cl = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[1.0, 1.0], floor_kw=1.0, p_max=6.0, heat_min=0.0, dhw_min=0.0, tank=38.0)
    recl = _al_ds.record_for(cl)
    recl.loaded = True
    recl.order = (_AF_T0, (("dhw", 15.0),))
    inpl = cl.arbiter_inputs(2.0)
    ecl = _AlConfig.from_mapping(inpl.config)
    sl = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=0.2, p_max=6.0, heat_min=10.0, dhw_min=10.0, tank=38.0)
    recs = _al_ds.record_for(sl)
    recs.loaded = True
    recs.order = (_AF_T0, (("dhw", 7.5), ("space", 7.5)))
    inps = sl.arbiter_inputs(2.0)
    ecs = _AlConfig.from_mapping(inps.config)
    # Timestamp mismatch falls back to plan legs[0] (collapsed 2.0).
    recs_mm = _al_ds.record_for(_af_coord(water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=0.2, p_max=6.0, heat_min=10.0, dhw_min=10.0, tank=38.0))
    recs_mm.loaded = True
    recs_mm.order = (_AF_T0 + timedelta(minutes=15), (("dhw", 7.5), ("space", 7.5)))
    # Missing/short dhw schedule returns s.
    no_dhw = SimpleNamespace(timestamps=inps.plan.timestamps, power_schedule=[2.0, 2.0], duty_floor_kw=0.2)
    return (
        _al_ds.heating_level_kw(inpl.plan, 0, None, ecl),
        _ca_pa._step_kw(inpl.plan, _AF_T0, recl, ecl),
        _ca_pa._level_kw(inpl, _AF_T0, False, recl),
        _ca_pa._served_split_kw(recl, _ca_boost.held_for(cl), inpl, (2.0, 0.0), _AF_T0),
        _ca_pa._feedback(_ca_pa.ArbiterState(), inpl, _AF_T0, 40.0, True, recl),
        _ca_pa.desired(cl, inpl, "space", _AF_T0).space_setpoint,
        _al_ds.heating_level_kw(inps.plan, 0, None, ecs),
        round(_ca_pa._step_kw(inps.plan, _AF_T0, recs, ecs), 9),
        round(_ca_pa._level_kw(inps, _AF_T0, False, recs), 9),
        round(_ca_pa._served_split_kw(recs, _ca_boost.held_for(sl), inps, (2.0, 0.0), _AF_T0), 9),
        _ca_pa._feedback(_ca_pa.ArbiterState(), inps, _AF_T0, 40.0, True, recs),  # 35.4 rounds UP on 0.5 step -> 35.5
        _ca_pa.desired(sl, inps, "space", _AF_T0).space_setpoint,
        _al_ds.heating_level_kw(inps.plan, 0, recs_mm, ecs),
        _al_ds.heating_level_kw(no_dhw, 0, None, ecs),
    )


_af_p2_lat = _af_try(_af_chk_latches)
R.check(
    "point2_collapsed_latch and point2_split_latch: latched rec.order governs two-leg level and lo=rec.w_c rounds up (35.4 -> 35.5)",
    _af_p2_lat == (3.0, 2.0, 2.0, 2.0, 35.0, 35.0, 2.0, 2.4, 2.4, 2.4, 35.5, 35.5, 2.0, 2.0),
    f"{_af_p2_lat!r}",
)

# 3. latched_split_dhw_below_floor and rec.loaded=False
def _af_chk_dbf():
    c = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=1.0, p_max=6.0, heat_min=10.0, dhw_min=10.0, tank=38.0)
    rec = _al_ds.record_for(c)
    rec.loaded = True
    rec.order = (_AF_T0, (("dhw", 7.5), ("space", 7.5)))
    inp = c.arbiter_inputs(2.0)
    cfg_ec = _AlConfig.from_mapping(inp.config)
    ul = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=0.2, p_max=6.0, heat_min=10.0, dhw_min=10.0, tank=38.0)
    recul = _al_ds.record_for(ul)
    recul.loaded = False
    recul.order = (_AF_T0, (("dhw", 7.5), ("space", 7.5)))
    inpul = ul.arbiter_inputs(2.0)
    ecul = _AlConfig.from_mapping(inpul.config)
    ul2 = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[1.5, 1.5], floor_kw=1.0, p_max=6.0, heat_min=0.0, dhw_min=0.0, tank=38.0)
    recul2 = _al_ds.record_for(ul2)
    recul2.loaded = False
    recul2.order = (_AF_T0, (("dhw", 15.0),))
    inpul2 = ul2.arbiter_inputs(2.0)
    ecul2 = _AlConfig.from_mapping(inpul2.config)
    # s below floor while w >= floor still returns s (never s + w).
    sb = _af_coord(water=35.0, space=[0.4, 0.4], dhw=[1.5, 1.5], floor_kw=1.0, p_max=6.0, heat_min=0.0, dhw_min=0.0, tank=38.0)
    inpsb = sb.arbiter_inputs(0.4)
    return (
        _ca_pa.step_duty(inp.plan, _AF_T0),
        _al_ds.heating_level_kw(inp.plan, 0, rec, cfg_ec),
        _ca_pa._step_kw(inp.plan, _AF_T0, rec, cfg_ec),
        _ca_pa._level_kw(inp, _AF_T0, False, rec),
        _ca_pa._served_split_kw(rec, _ca_boost.held_for(c), inp, (2.0, 0.0), _AF_T0),
        _ca_pa._feedback(_ca_pa.ArbiterState(), inp, _AF_T0, 40.0, True, rec),
        _ca_pa.desired(c, inp, "space", _AF_T0).space_setpoint,
        _al_ds.heating_level_kw(inpul.plan, 0, recul, ecul),
        _ca_pa._step_kw(inpul.plan, _AF_T0, recul, ecul),
        _al_ds.heating_level_kw(inpul2.plan, 0, recul2, ecul2),
        _al_ds.heating_level_kw(inpsb.plan, 0, None, _AlConfig.from_mapping(inpsb.config)),
    )


_af_dbf = _af_try(_af_chk_dbf)
R.check(
    "latched_split_dhw_below_floor: dhw below duty_floor_kw and unloaded rec.order return single-leg level",
    _af_dbf == ("space", 2.0, 2.0, 2.0, 2.0, 35.0, 35.0, 2.0, 2.0, 3.5, 0.4),
    f"{_af_dbf!r}",
)

# 4. _served_split_kw invariants
def _af_chk_served_split():
    c = _af_coord(water=35.0, space=[2.0, 0.0], dhw=[1.5, 0.0], floor_kw=1.0, p_max=6.0, heat_min=0.0, dhw_min=0.0, tank=38.0)
    rec = _al_ds.record_for(c)
    rec.loaded = True
    held = _ca_boost.held_for(c)
    inp = c.arbiter_inputs(2.0)
    cc = _af_coord(water=35.0, space=[2.0, 0.0], dhw=[1.5, 0.0], floor_kw=1.0, p_max=6.0, heat_min=0.0, dhw_min=0.0, tank=52.0)
    recc = _al_ds.record_for(cc)
    recc.loaded = True
    co = _af_coord(water=35.0, space=[2.0, 0.0], dhw=[1.5, 0.0], floor_kw=1.0, p_max=6.0, heat_min=0.0, dhw_min=0.0, tank=38.0, duty_mode="observe")
    reco = _al_ds.record_for(co)
    reco.loaded = True
    cs = _af_coord(water=35.0, space=[2.0, 0.0], dhw=[0.0, 0.0], floor_kw=1.0, p_max=6.0, heat_min=0.0, dhw_min=0.0, tank=38.0)
    recs = _al_ds.record_for(cs)
    recs.loaded = True
    return (
        _ca_pa._served_split_kw(rec, held, inp, (2.0, 0.0), _AF_T0),
        _ca_pa._served_split_kw(rec, held, inp, (0.0, 1.5), _AF_T0),
        _ca_pa._served_split_kw(rec, held, inp, (2.0, 1.5), _AF_T0),
        _ca_pa._served_split_kw(rec, held, inp, (0.0, 0.0), _AF_T0),
        _ca_pa._served_split_kw(recc, _ca_boost.held_for(cc), cc.arbiter_inputs(), (2.0, 0.0), _AF_T0),
        _ca_pa._served_split_kw(reco, _ca_boost.held_for(co), co.arbiter_inputs(), (2.0, 0.0), _AF_T0),
        _ca_pa._served_split_kw(recs, _ca_boost.held_for(cs), cs.arbiter_inputs(), (2.0, 0.0), _AF_T0),
    )


_af_sskw = _af_try(_af_chk_served_split)
R.check(
    "served_split_kw_invariants: open split two-leg sums to 3.5; idle, closed tank, observe mode, and space-only do not",
    _af_sskw == (3.5, 3.5, 3.5, 0.0, 2.0, 2.0, 2.0),
    f"{_af_sskw!r}",
)

# 5. pass_origin progression and 3-min gap reset (persisting offset_k)
def _af_chk_origin_and_gap():
    c = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.5, power_kw=2.0)
    inp = c.arbiter_inputs(2.0)
    held = _ca_pa.ArbiterState()
    got = []
    for m in (0, 2, 4, 6):
        t = _AF_T0 + timedelta(minutes=m)
        _ca_pa._feedback(held, inp, t, 40.0, True)
        got.append((m, _ca_pa.pass_origin(inp, "space", False, held.feedback, t)))
    # Exact 3-min gap (== FEEDBACK_WINDOW) keeps the run.
    kept_run = held.feedback
    t_eq = _AF_T0 + timedelta(minutes=9)
    _ca_pa._feedback(held, inp, t_eq, 40.0, True)
    kept_ok = held.feedback is kept_run and _ca_pa.pass_origin(inp, "space", False, held.feedback, t_eq) == "feedback"
    # 4-min gap (> 3-min FEEDBACK_WINDOW) resets run while offset_k=0.06 persists.
    held.offset_k = 0.06
    t_gap = _AF_T0 + timedelta(minutes=13)
    _ca_pa._feedback(held, inp, t_gap, 40.0, True)
    return got, kept_ok, _ca_pa.pass_origin(inp, "space", False, held.feedback, t_gap), held.feedback.start == t_gap, held.offset_k


_af_orig = _af_try(_af_chk_origin_and_gap)
R.check(
    "pass_origin_and_gap_reset: start->feedback at 5 min, exact 3-min gap keeps run, 4-min gap resets while offset_k=0.06 persists",
    _af_orig == ([(0, "feedback_start"), (2, "feedback_start"), (4, "feedback_start"), (6, "feedback")], True, "feedback_start", True, 0.06),
    f"{_af_orig!r}",
)

# 6. _learn_offset hold expiry (min 1..29) and stopped->running reset
def _af_chk_hold_expiry():
    c = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.5, power_kw=2.0)
    held = _ca_pa.ArbiterState()
    _ca_pa._feedback(held, c.arbiter_inputs(2.0), _AF_T0, 42.0, True)
    trace = []
    for m in range(1, 30):
        t = _AF_T0 + timedelta(minutes=m)
        out = _ca_pa._feedback(held, c.arbiter_inputs(0.0), t, 42.0, True)
        trace.append((m, out, round(held.offset_k, 4)))
    # Restarting at min 30 resets rec.start so pass_origin returns feedback_start.
    t_restart = _AF_T0 + timedelta(minutes=30)
    _ca_pa._feedback(held, c.arbiter_inputs(2.0), t_restart, 42.0, True)
    # base < lift uses base (min(base, lift)).
    c2 = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.5, power_kw=0.0)
    o_base = _ca_pa._feedback(_ca_pa.ArbiterState(), c2.arbiter_inputs(0.0), _AF_T0, 38.0, True)
    return trace[0], trace[4], trace[5], trace[14], trace[28], held.feedback.start == t_restart, o_base


_af_hold = _af_try(_af_chk_hold_expiry)
R.check(
    "learn_offset_hold_expiry: offset stops at 0.3 K after minute 5, output falls back to base 42.0, restart resets start",
    _af_hold == ((1, 40.0, 0.06), (5, 40.0, 0.3), (6, 42.0, 0.3), (15, 42.0, 0.3), (29, 42.0, 0.3), True, 38.0),
    f"{_af_hold!r}",
)

# 7. Backward clock step clamps elapsed time to 0.0
def _af_chk_clock_back():
    c = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.5, power_kw=2.0)
    held = _ca_pa.ArbiterState()
    _ca_pa._feedback(held, c.arbiter_inputs(2.0), _AF_T0, 42.0, True)
    _ca_pa._feedback(held, c.arbiter_inputs(0.0), _AF_T0 + timedelta(minutes=1), 42.0, True)
    before = held.offset_k
    _ca_pa._feedback(held, c.arbiter_inputs(0.0), _AF_T0, 42.0, True)
    return round(before, 4), round(held.offset_k, 4)


_af_clk = _af_try(_af_chk_clock_back)
R.check(
    "clock_step_back: backward jump clamps elapsed time to 0.0 (offset_k stays 0.06, never negative)",
    _af_clk == (0.06, 0.06),
    f"{_af_clk!r}",
)

# 8. dr-p2-r3-4: neutral rec.ask_k = 0.0 on clamped/below-floor pass and stop behavior after it
def _af_chk_neutral_ask():
    # Clamped at ceiling == level -> wanted > 0, sent == 0 -> rec.ask_k == 0.0
    c_cl = _af_coord(water=35.0, flow_heat_c=35.0, high_limit_c=35.0, step=0.1, space=[3.0, 3.0], power_kw=2.0)
    h_cl = _ca_pa.ArbiterState()
    _ca_pa._feedback(h_cl, c_cl.arbiter_inputs(2.0), _AF_T0, 35.0, True)
    ask_clamped = h_cl.feedback.ask_k
    # Stop immediately after neutral ask_k=0.0: during 5-min hold still learns FEEDBACK_DOWN_K (+0.06/min), then stops at min 6.
    for m in range(1, 7):
        _ca_pa._feedback(h_cl, c_cl.arbiter_inputs(0.0), _AF_T0 + timedelta(minutes=m), 42.0, True)
    off_after_6 = round(h_cl.offset_k, 4)
    ask_after_6 = h_cl.feedback.ask_k
    # Level below _heating_floor_c -> rec.ask_k == 0.0 even with wanted * sent > 0.
    c_low = _af_coord(water=16.0, entity_min=15.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[3.0, 3.0], power_kw=2.0)
    h_low = _ca_pa.ArbiterState()
    _ca_pa._feedback(h_low, c_low.arbiter_inputs(2.0), _AF_T0, 35.0, True)
    return ask_clamped, off_after_6, ask_after_6, h_low.feedback.ask_k


_af_neut = _af_try(_af_chk_neutral_ask)
R.check(
    "dr-p2-r3-4: neutral rec.ask_k=0.0 on clamped/below-floor running pass; subsequent stop winds offset to 0.3 K by min 5 then clears ask_k",
    _af_neut == (0.0, 0.3, None, 0.0),
    f"{_af_neut!r}",
)

# 9. Law terms, unit selection, unread supply, clamps, and offset learning sign/bounds
def _af_chk_law_bounds():
    # Return reads return sensor (28.0) and ignores supply (42.0).
    cr = _af_coord(unit="return", water=28.0, sup_water=42.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[3.0, 3.0], power_kw=2.0)
    out_ret = _ca_pa._feedback(_ca_pa.ArbiterState(), cr.arbiter_inputs(2.0), _AF_T0, 40.0, True)
    # Flow reads supply sensor (35.0) and ignores return (28.0).
    cf = _af_coord(unit="flow", water=28.0, sup_water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[3.0, 3.0], power_kw=2.0)
    hf = _ca_pa.ArbiterState()
    out_flow = _ca_pa._feedback(hf, cf.arbiter_inputs(2.0), _AF_T0, 40.0, True)
    # Flow with unread supply disables loop (returns base, clears held.feedback).
    cu = _af_coord(unit="flow", include_sup=False, water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[2.0, 2.0], power_kw=2.0)
    hu = _ca_pa.ArbiterState()
    hu.feedback = _ca_pa.FeedbackRun(_AF_T0, 35.0, _AF_T0, running=True)
    out_unr = _ca_pa._feedback(hu, cu.arbiter_inputs(2.0), _AF_T0, 40.0, True)
    # Floor aim 1.1 * low when step_kw < 1.1 * low: low=1.0, step=0.5, draw=0.5 -> 35.0 + 1.0*(1.1 - 0.5) = 35.6.
    ca = _af_coord(unit="flow", water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[0.5, 0.5], floor_kw=1.0, p_max=6.0, power_kw=0.5)
    out_aim = _ca_pa._feedback(_ca_pa.ArbiterState(), ca.arbiter_inputs(0.5), _AF_T0, 40.0, True)
    # aim >= top disables loop.
    ctop = _af_coord(unit="flow", water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[6.0, 6.0], floor_kw=1.0, p_max=6.0, power_kw=2.0)
    htop = _ca_pa.ArbiterState()
    htop.feedback = _ca_pa.FeedbackRun(_AF_T0, 35.0, _AF_T0, running=True)
    out_top = _ca_pa._feedback(htop, ctop.arbiter_inputs(2.0), _AF_T0, 40.0, True)
    # Lower clamp lo = level - 0.3: water=35.0, aim=2.0, draw=4.0 -> 34.7 (not 33.0).
    clo = _af_coord(unit="flow", water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[2.0, 2.0], power_kw=4.0)
    out_lo = _ca_pa._feedback(_ca_pa.ArbiterState(), clo.arbiter_inputs(4.0), _AF_T0, 40.0, True)
    # Missing power or missing base disables loop.
    hn = _ca_pa.ArbiterState()
    out_nop = _ca_pa._feedback(hn, cf.arbiter_inputs(None), _AF_T0, 40.0, True)
    out_nob = _ca_pa._feedback(_ca_pa.ArbiterState(), cf.arbiter_inputs(2.0), _AF_T0, None, True)
    # Running offset learning: follow -> unchanged; stall -> +0.18 capped at 3-min window, clamped at +-1.5 K.
    hpos = _ca_pa.ArbiterState()
    recp = hpos.feedback = _ca_pa.FeedbackRun(_AF_T0, 36.0, _AF_T0, draw_kw=2.0, ask_k=1.0, running=True)
    _ca_pa._learn_offset(hpos, recp, _AF_T0 + timedelta(minutes=1), 2.5)
    follow_off = hpos.offset_k
    _ca_pa._learn_offset(hpos, recp, _AF_T0 + timedelta(minutes=11), 2.5)  # 10 min capped to 3 min -> +0.18
    cap_step = round(hpos.offset_k, 4)
    for k in range(1, 12):
        _ca_pa._learn_offset(hpos, recp, _AF_T0 + timedelta(minutes=11 + 3 * k), 2.5)
    hneg = _ca_pa.ArbiterState()
    recn = hneg.feedback = _ca_pa.FeedbackRun(_AF_T0, 34.0, _AF_T0, draw_kw=2.5, ask_k=-1.0, running=True)
    for k in range(1, 12):
        _ca_pa._learn_offset(hneg, recn, _AF_T0 + timedelta(minutes=3 * k), 2.5)
    return (
        out_ret, out_flow, hf.feedback.ask_k, out_unr, hu.feedback,
        round(out_aim, 4), out_top, htop.feedback, round(out_lo, 4),
        out_nop, hn.feedback, out_nob,
        follow_off, cap_step, round(hpos.offset_k, 4), round(hneg.offset_k, 4),
    )


_af_law = _af_try(_af_chk_law_bounds)
R.check(
    "proportional feedback law: unit selection, unread supply, 1.1*low aim, top exit, lo clamp, offset sign and +-1.5 K bounds",
    _af_law == (29.0, 36.0, 1.0, 40.0, None, 35.6, 40.0, None, 34.7, 40.0, None, None, 0.0, 0.18, 1.5, -1.5),
    f"{_af_law!r}",
)


# 10. Boundary & mutation killers for FeedbackRun defaults, out=None, missing band/step, limits[0], served_kw, and kw>s
def _af_chk_mut_killers():
    fr_def = _ca_pa.FeedbackRun(_AF_T0, 35.0, _AF_T0).draw_kw
    # i == len(legs) -> None; i == len(stamps) with rec.loaded & rec.order -> falls back to legs[i] (never IndexError)
    c2 = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=0.2, p_max=6.0, heat_min=10.0, dhw_min=10.0)
    h_oob = _al_ds.heating_level_kw(c2.arbiter_inputs().plan, 2)
    short_ts = SimpleNamespace(
        timestamps=[_AF_T0], power_schedule=[2.0, 2.0], dhw_power_schedule=[0.4, 0.4],
        duty_floor_kw=0.2, solve_band={"planned_min_kw": 0.2, "planned_max_kw": 6.0},
    )
    r_oob = _al_ds.record_for(c2)
    r_oob.loaded = True
    r_oob.order = (_AF_T0, (("dhw", 7.5), ("space", 7.5)))
    h_ts_oob = _al_ds.heating_level_kw(short_ts, 1, r_oob, _AlConfig.from_mapping(c2.arbiter_inputs().config))
    # out is None (unavailable entity) with wanted > 0 -> sent=0.0, rec.ask_k=0.0 (kills 0.0->1.0 and >0 -> >=0)
    c_unav = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[3.0, 3.0], power_kw=2.0)
    c_unav.hass.states._states.pop(_AF_SET, None)
    h_unav = _ca_pa.ArbiterState()
    o_unav = _ca_pa._feedback(h_unav, c_unav.arbiter_inputs(2.0), _AF_T0, 40.0, True)
    # Missing low in solve_band -> 0.0 (not 1.0); missing step_kw -> 0.0 (not 1.0)
    c_nl = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[0.5, 0.5], floor_kw=0.5, p_max=6.0, power_kw=0.5)
    c_nl.arbiter_inputs().plan.solve_band = {"planned_min_kw": None, "planned_max_kw": 6.0}
    o_nl = _ca_pa._feedback(_ca_pa.ArbiterState(), c_nl.arbiter_inputs(0.5), _AF_T0, 40.0, True)
    c_ns = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[0.5, 0.5], floor_kw=0.5, p_max=6.0, power_kw=0.5)
    c_ns.plan.timestamps = [_AF_T0 + timedelta(minutes=30), _AF_T0 + timedelta(minutes=45)]
    o_ns = _ca_pa._feedback(_ca_pa.ArbiterState(), c_ns.arbiter_inputs(0.5), _AF_T0, 40.0, True)
    # _setpoint_limits_c(inp)[0] binds lower bound (36.0, not high limit 44.0)
    c_lim = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[2.0, 2.0], power_kw=2.0)
    c_lim.hass.states.set("sensor.af_lo", FakeState("36.0", unit="°C"))
    c_lim.hass.states.set("sensor.af_hi", FakeState("44.0", unit="°C"))
    c_lim.config = _AlConfig.from_mapping({**dict(c_lim.config), "space_setpoint_low_limit_entity": "sensor.af_lo", "space_setpoint_high_limit_entity": "sensor.af_hi"})
    b_lim = _ca_pa._feedback_bounds(_ca_pa.FeedbackRun(_AF_T0, 35.0, _AF_T0), c_lim.arbiter_inputs(2.0), 35.0)
    # served_kw public wrapper and kw > s (not >= s) when collapsed
    c_sk = _af_coord(water=35.0, space=[2.0, 0.0], dhw=[1.5, 0.0], floor_kw=1.0, p_max=6.0, heat_min=0.0, dhw_min=0.0, tank=38.0)
    _al_ds.record_for(c_sk).loaded = True
    _ca_dt.freeze(_AF_T0)
    sk_val = _ca_pa.served_kw(c_sk, (2.0, 1.2), None)  # the step's level, 3.5, and not the sum
    c_eq = _af_coord(water=35.0, space=[2.0, 0.0], dhw=[1.5, 0.0], floor_kw=1.0, p_max=6.0, heat_min=10.0, dhw_min=10.0, tank=38.0)
    r_eq = _al_ds.record_for(c_eq)
    r_eq.loaded = True
    r_eq.order = (_AF_T0, (("dhw", 15.0),))
    eq_val = _ca_pa._served_split_kw(r_eq, _ca_boost.held_for(c_eq), c_eq.arbiter_inputs(2.0), (0.0, 1.5), _AF_T0)
    # _space_target directly on flow unit
    sp_dir = _ca_pa._space_target(c_lim.arbiter_inputs(2.0), c_lim.arbiter_inputs().plan, _AF_T0, "space", boosted=False)
    sp_want = _ca_pa._flow_target(c_lim.arbiter_inputs(2.0), "space", _AF_T0)
    return fr_def, h_oob, h_ts_oob, o_unav, h_unav.feedback.ask_k, round(o_nl, 4), round(o_ns, 4), b_lim, sk_val, eq_val, sp_dir == sp_want


_af_mk = _af_try(_af_chk_mut_killers)
R.check(
    "boundary killers: FeedbackRun.draw_kw=0.0, OOB index, out=None ask_k=0.0, missing band/step, low limit, served_kw, and kw>s",
    _af_mk == (0.0, None, 2.0, None, 0.0, 35.0, 35.1, (36.0, 44.0), 3.5, 1.5, True),
    f"{_af_mk!r}",
)


# 11. rec threading through _arbitrate -> _note_pass -> _pass_record -> _map_inputs, unclamped offset_k, and stopped low-limit clamp
def _af_chk_pass_and_stopped_limit():
    c = _af_coord(water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=0.2, p_max=6.0, heat_min=10.0, dhw_min=10.0, tank=38.0)
    rec = _al_ds.record_for(c)
    rec.loaded = True
    rec.order = (_AF_T0, (("dhw", 7.5), ("space", 7.5)))
    inp = c.arbiter_inputs(2.0)
    held = _ca_pa.state_for(c)
    held.loaded = True
    held.written["space_setpoint"] = (35.5, _AF_T0)
    # Drive _note_pass directly (with rec and without rec) and verify _pass_record threads rec to _map_inputs.
    _ca_pa._note_pass(held, inp, "space", False, _AF_T0, rec)
    lvl_rec = round(held.last_pass.level_kw, 9)
    _ca_pa._note_pass(held, inp, "space", False, _AF_T0, None)
    lvl_norec = round(held.last_pass.level_kw, 9)
    # Drive _arbitrate end-to-end so dropping rec at the _note_pass call site fails.
    c.hass.states.set(_AF_SET, FakeState("35.5", attributes={"min": 15.0, "max": 65.0, "step": 0.5}))
    _asyncio.run(_ca_pa._arbitrate(c, held, inp, "control", _AF_T0))
    lvl_arb = round(held.last_pass.level_kw, 9) if held.last_pass is not None else None
    # Unclamped non-zero offset_k moves output (35.0 + 0.5 = 35.5, not 35.0).
    co = _af_coord(water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[2.0, 2.0], power_kw=2.0)
    out_off = round(_ca_pa._feedback(_ca_pa.ArbiterState(offset_k=0.5), co.arbiter_inputs(2.0), _AF_T0, 40.0, True), 4)
    # Stopped pass honors space_setpoint_low_limit_entity without lifting above base (I3).
    csl = _af_coord(water=25.9, flow_heat_c=40.0, high_limit_c=40.0, step=0.1, space=[1.2, 1.2], power_kw=0.0)
    csl.hass.states.set("sensor.af_sl_lo", FakeState("28.0", unit="°C"))
    csl.hass.states.set("sensor.af_sl_hi", FakeState("40.0", unit="°C"))
    csl.config = _AlConfig.from_mapping({**dict(csl.config), "flow_min_lift_k": 0.5, "space_setpoint_low_limit_entity": "sensor.af_sl_lo", "space_setpoint_high_limit_entity": "sensor.af_sl_hi"})
    out_sl_clamped = _ca_pa._feedback(_ca_pa.ArbiterState(), csl.arbiter_inputs(0.0), _AF_T0, 31.9, True)
    out_sl_i3 = _ca_pa._feedback(_ca_pa.ArbiterState(), csl.arbiter_inputs(0.0), _AF_T0, 26.4, True)
    return lvl_rec, lvl_norec, lvl_arb, out_off, out_sl_clamped, out_sl_i3


_af_ps = _af_try(_af_chk_pass_and_stopped_limit)
R.check(
    "rec threading (_arbitrate -> _note_pass -> _pass_record -> _map_inputs), unclamped offset_k, and stopped low-limit clamp (I3 preserved)",
    _af_ps == (2.4, 2.0, 2.4, 35.5, 28.0, 26.4),
    f"{_af_ps!r}",
)


# 12. Boundary killers for exact heating floor (>= vs >) and negative FEEDBACK_DOWN_K clamp
def _af_chk_floor_and_neg_clamp():
    c_probe = _af_coord(water=25.0, entity_min=15.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[3.0, 3.0], power_kw=2.0)
    floor_eq = _ca_pa._heating_floor_c(c_probe.arbiter_inputs(2.0))[0]
    c_eqf = _af_coord(water=floor_eq, entity_min=15.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.1, space=[3.0, 3.0], power_kw=2.0)
    h_eqf = _ca_pa.ArbiterState()
    _ca_pa._feedback(h_eqf, c_eqf.arbiter_inputs(2.0), _AF_T0, 40.0, True)
    hneg = _ca_pa.ArbiterState()
    recn = hneg.feedback = _ca_pa.FeedbackRun(_AF_T0, 34.0, _AF_T0, draw_kw=2.5, ask_k=-1.0, running=True)
    _ca_pa._learn_offset(hneg, recn, _AF_T0 + timedelta(minutes=3), 2.5)
    return h_eqf.feedback.ask_k, round(hneg.offset_k, 4)


_af_fn = _af_try(_af_chk_floor_and_neg_clamp)
R.check(
    "boundary killers: ask_k kept at exact heating floor (level == floor) and negative ask clamped to -FEEDBACK_DOWN_K",
    _af_fn == (1.0, -0.18),
    f"{_af_fn!r}",
)


# 13. Carry audit checks: disinfection clears closed latch (#6) and stale open dhw_run clears on _effective early return / MODE_OFF (#8)
def _af_chk_disinfect_and_stale_run():
    # Carry [6]: a run latched closed before a disinfection step is cleared by _effective so solve_fields counts its draw.
    cd, rd = _al_dhw(tank=45.0, space=(0.0,))
    _al_step(cd, 1)
    cd._current_action["dhw_reason"] = _ca_pa.REASON_LEGIONELLA
    _al_step(cd, 1, minute=3)
    sig_h = SimpleNamespace(mode=_ca_pa.pump_mode.capability("Heating"), mode_observed=True)
    dis_runs = _al_ds.solve_fields(rd, _AlState(), sig_h, {"power": 0.0, "dhw_power": 2.0})["compressor_running"]
    # Carry [8] early-return expiry: an open run older than one plan step (or ahead of the clock) is dropped by _effective
    # during boost/disinfection/no-plan, while one within [0, 15 min] is kept.
    cs, rs = _al_dhw(tank=45.0, space=(0.0,))
    _ca_boost.held_for(cs).until[_ca_boost.CHANNEL_DHW] = _FB_T0 + timedelta(hours=4)
    rs.run_step, rs.run_open = None, None
    _ca_pa._effective(rs, _ca_boost.held_for(cs), cs.arbiter_inputs(), _FB_T0 + timedelta(minutes=1))
    none_stays = rs.run_open
    rs.run_step, rs.run_open = _FB_T0, True
    _ca_pa._effective(rs, _ca_boost.held_for(cs), cs.arbiter_inputs(), _FB_T0 + timedelta(minutes=1))
    kept_zero = rs.run_open is True
    rs.run_step, rs.run_open = _FB_T0, True
    _ca_pa._effective(rs, _ca_boost.held_for(cs), cs.arbiter_inputs(), _FB_T0 + timedelta(minutes=16))
    kept_eq = rs.run_open is True
    rs.run_step, rs.run_open = _FB_T0, True
    _ca_pa._effective(rs, _ca_boost.held_for(cs), cs.arbiter_inputs(), _FB_T0 + timedelta(minutes=31))
    stale_30m = rs.run_open
    rs.run_step, rs.run_open = _FB_T0 + timedelta(hours=5), True
    _ca_pa._effective(rs, _ca_boost.held_for(cs), cs.arbiter_inputs(), _FB_T0 + timedelta(hours=3))
    stale_ahead = rs.run_open
    # Non-aligned step stamp: _effective uses inp.plan.timestamps[i] (not plan_step_start(now)).
    cn, rn = _al_dhw(tank=45.0, space=(0.0,))
    cn._optimization_result.timestamps = [_FB_T0 + timedelta(minutes=5 + 15 * k) for k in range(24)]
    _ca_boost.held_for(cn).until[_ca_boost.CHANNEL_DHW] = _FB_T0 + timedelta(hours=4)
    rn.run_step, rn.run_open = _FB_T0 + timedelta(minutes=5), True
    _ca_pa._effective(rn, _ca_boost.held_for(cn), cn.arbiter_inputs(), _FB_T0 + timedelta(minutes=6))
    kept_offgrid = rn.run_open is True
    # i is None (past the 24-step plan) uses plan_step_start(now) and clears stale open run.
    rs.run_step, rs.run_open = _FB_T0, True
    _ca_pa._effective(rs, _ca_boost.held_for(cs), cs.arbiter_inputs(), _FB_T0 + timedelta(hours=7))
    none_idx = rs.run_open
    # Carry [8] MODE_OFF: a Control pass with optimizer MODE_OFF forgets run_open, run_step, charge, and charge_peak_c.
    co, ro = _al_dhw(tank=45.0, space=(0.0,))
    ro.run_step, ro.run_open, ro.charge, ro.charge_peak_c = _FB_T0, True, True, 45.0
    ho = _ca_pa.state_for(co)
    inp_off = _ca_pa.replace(co.arbiter_inputs(), mode=_ca_pa.MODE_OFF)
    _asyncio.run(_ca_pa._arbitrate(co, ho, inp_off, _ca_pa.DUTY_CONTROL, _FB_T0 + timedelta(hours=3)))
    off_state = (ro.run_open, ro.charge, ro.charge_peak_c)
    return dis_runs, none_stays, kept_zero, kept_eq, stale_30m, stale_ahead, kept_offgrid, none_idx, off_state


_af_ds = _af_try(_af_chk_disinfect_and_stale_run)
R.check(
    "carry audit (#6/#8): disinfection clears closed latch; stale or ahead open dhw_run clears on _effective early return and MODE_OFF drops run",
    _af_ds == (True, None, True, True, None, None, True, None, (None, None, None)),
    f"{_af_ds!r}",
)

# 14. R12-SEAM-actuation-feedback-P2 carries [7] & [10]: no-mode-select 4 kW HW draw from 44 C and 2.0 K hysteresis cells pin == 1 HW start.
def _af_chk_no_mode_and_hyst2():
    class _NmCoord:
        def __init__(self, **kw):
            self.__dict__.update(kw)

        def arbiter_inputs(self):
            return self._inp

    def _run_cell(hyst_k, draw_kw, tank0):
        tank = tank0
        hw_running = False
        hw_starts = 0
        states = {
            "number.nm_space_set": FakeState("32.0", attributes={"min": 15.0, "max": 60.0, "step": 0.5}),
            "sensor.nm_ret": FakeState("30.0", unit="°C"),
            "sensor.nm_sup": FakeState("34.0", unit="°C"),
            "sensor.nm_pow": FakeState("0.0", unit="kW"),
            "sensor.nm_tank": FakeState(f"{tank:.2f}", unit="°C"),
            "number.nm_dhw_set": FakeState("45.0", attributes={"min": 30.0, "max": 60.0, "step": 1.0}),
        }
        cfg = _AlConfig.from_mapping({
            "pump_duty_mode": "control",
            "space_setpoint_entity": "number.nm_space_set",
            "space_setpoint_unit": "flow",
            "heat_pump_return_temp_entity": "sensor.nm_ret",
            "heat_pump_supply_temp_entity": "sensor.nm_sup",
            "heat_pump_power_entity": "sensor.nm_pow",
            "dhw_setpoint_entity": "number.nm_dhw_set",
            "dhw_temp_entity": "sensor.nm_tank",
            "space_setpoint_power_feedback": True,
            "dhw_start_hysteresis_k": hyst_k,
        })
        plan = SimpleNamespace(
            timestamps=[_AF_T0 + timedelta(minutes=15 * i) for i in range(8)],
            power_schedule=[0.0] * 4 + [1.5] * 4,
            dhw_power_schedule=[2.0] * 4 + [0.0] * 4,
            optimal_setpoints=[21.0] * 8,
            room_temp_trajectory=[21.0] * 8,
            duty_floor_kw=0.5,
            solve_band={"planned_min_kw": 0.5, "planned_max_kw": 6.0},
        )
        params = SimpleNamespace(
            dhw_setpoint=50.0, dhw_tank_setpoint=55.0, dhw_max_temp=55.0, dhw_cycle_temp=None,
            min_electrical_power=0.5, max_electrical_power=6.0, dhw_enabled=True, combi_heat_stop_c=None, one_store=False, combi_read_lower_probe=True,
        )
        hass = FakeHass(states)
        orig_call = hass.services.async_call

        async def _call(domain, service, data, **kw):
            await orig_call(domain, service, data, **kw)
            if domain == "number" and service == "set_value":
                eid = data["entity_id"]
                cur = hass.states.get(eid)
                hass.states.set(eid, FakeState(str(data["value"]), attributes=dict(cur.attributes) if cur else {}))

        hass.services.async_call = _call
        coord = _NmCoord(hass=hass, entry=FakeEntry(entry_id=f"nm_{hyst_k}_{draw_kw}_{tank0}"),
                         config=cfg, params=params, plan=plan)
        held = _ca_pa.state_for(coord)
        _al_ds.record_for(coord).loaded = True
        for m in range(120):
            now = _AF_T0 + timedelta(minutes=m)
            hass.states.set("sensor.nm_tank", FakeState(f"{tank:.2f}", unit="°C"))
            st = SimpleNamespace(
                outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
                dhw_start_hysteresis_k=hyst_k, space_start_hysteresis_k=None,
            )
            inp = _ca_pa.ArbiterInputs(
                hass=hass, config=cfg, mode=_PA_AUTO, plan=plan, plan_stale=False,
                entry_released=False, state=st,
                thermal=SimpleNamespace(params=params, curve_flow_temp=lambda _o: 34.0),
                params=params, action={"mode": "eco", "power": 0.0},
                measured_power_kw=2.5 if hw_running else 0.0, disinfecting=False, draw=None,
            )
            coord._inp = inp
            _asyncio.run(_ca_pa._arbitrate(coord, held, inp, _ca_pa.DUTY_CONTROL, now))
            dhw_sp = float(hass.states.get("number.nm_dhw_set").state)
            if not hw_running and tank <= dhw_sp - hyst_k:
                hw_running = True
                hw_starts += 1
            elif hw_running and tank >= dhw_sp:
                hw_running = False
            tank += ((6.0 if hw_running else 0.0) - (draw_kw if m < 60 else 0.0)) * (1.0 / 60.0) / 0.232
        return hw_starts, round(tank, 1)

    c_5k_4kw = _run_cell(5.0, 4.0, 44.0)
    c_2k_4kw = _run_cell(2.0, 4.0, 44.0)
    c_2k_44 = _run_cell(2.0, 0.0, 44.0)
    c_2k_47 = _run_cell(2.0, 0.0, 47.0)
    return c_5k_4kw, c_2k_4kw, c_2k_44, c_2k_47


_af_nm = _af_try(_af_chk_no_mode_and_hyst2)
R.check(
    "actuation-feedback P2 (#7/#10): no-mode-select 4 kW HW draw from 44 C and 2.0 K hysteresis cells pin exactly 1 HW start",
    isinstance(_af_nm, tuple) and all(s == 1 and t >= 50.0 for s, t in _af_nm),
    f"{_af_nm!r}",
)


R.section("R13-HOTFIX-LIVE-1: the power-feedback law does not follow the water up on a coarse step (#5064)")
from plants import _sc_loop  # noqa: E402


def _sp_written(step, reading, draw, *, offset=0.0, last=None, hyst=5.0, since=600, low=0.5, stopped=None, waited=None, age=None, before=60, **limits):
    """What the law writes for a pump that has run ``since`` seconds on a ``step`` grid, plan 1 kW, high limit 44.

    ``last`` is the loop's own last value and ``hyst`` the pump's start hysteresis as read. The power entity reported ``age`` s
    ago, and ``before`` s before that."""
    c = _af_coord(water=reading, flow_heat_c=45.0, step=step, power_kw=draw, space=[1.0, 1.0], floor_kw=low, p_max=6.0, **limits)
    held = _ca_pa.ArbiterState(offset_k=offset, low_stop=None if stopped is None else _AF_T0 - stopped)
    held.feedback = _ca_pa.FeedbackRun(_AF_T0, reading, _AF_T0, running=True, loop_c=last)
    held.feedback.start, held.feedback.raise_at = _AF_T0 - timedelta(seconds=since), waited and _AF_T0 - waited
    inp = c.arbiter_inputs(draw)
    inp.state.space_start_hysteresis_k = hyst
    c.hass.states.get(_AF_POW).last_reported = None if age is None else _AF_T0 - timedelta(seconds=age)
    if None not in (age, before):
        held.feedback.reported = _AF_T0 - timedelta(seconds=age + before)
        held.feedback.often_from = held.feedback.reported - timedelta(seconds=60)
    return _ca_pa._feedback(held, inp, _AF_T0, 40.0, True), held


def _sp_grid():
    """(a draw well over the plan: writes that are not the last value, one step under the rounded target, or on a 0.1 or 0.3 K step not under the
    water; a draw under it: writes not over the water)."""
    wrong = ([], [])
    for step in (0.1, 0.3, 0.5, 1.0, 2.0):
        for tenth in range(300, 420):
            plain = _sp_written(step, tenth / 10, 2.5)[0]
            kept = _sp_written(step, tenth / 10, 2.5, last=plain - step)[0]
            if (kept != plain - step) if step > 0.3 else (kept != plain or kept >= tenth / 10):
                wrong[0].append((step, tenth / 10, kept))
            if (up := _sp_written(step, tenth / 10, 0.7, last=44.0)[0]) <= tenth / 10:
                wrong[1].append((step, tenth / 10, up))
    return wrong


_sp_over, _sp_under = _af_try(_sp_grid)
R.check("#5064: on a step of 0.5, 1 or 2 K a draw well over the plan never raises the last value, on one of 0.1 or 0.3 K it is written under the water, and a draw "
        "under the plan is written over it", not _sp_over and not _sp_under, f"over {_sp_over[:3]} ({len(_sp_over)}), under {_sp_under[:3]} ({len(_sp_under)})")

_sp_fine = [_sp_written(0.1, 35.0, d, last=34.0)[0] for d in (1.0, 1.05, 1.1, 2.5)]
R.check("#5064: a 0.1 K step is written as before: on the plan the water, 0.1 kW over it 0.1 K under, far over it 0.3 K under, whatever the last value",
        _sp_fine == [35.0, 35.0, 34.9, 34.7], f"{_sp_fine}")

_sp_hold = [_sp_written(1.0, 36.0, d, last=35.0)[0] for d in (2.5, 1.1, 0.75, 0.6)], [_sp_written(1.0, r, 2.5, last=35.0)[0] for r in (35.4, 37.0, 39.5, 39.6)], _sp_written(1.0, 36.0, 2.5, last=44.0)[0]
R.check("#5064: a pump over its plan keeps the loop's last value and the water does not pull it up, as deep as its hysteresis of 5 K less 0.5; 0.4 kW under "
        "its plan it is raised at once, 0.25 kW not; and a lower target is written at once, never under the water",
        _sp_hold == ([35.0, 35.0, 35.0, 37.0], [35.0, 35.0, 35.0, 40.0], 36.0), f"{_sp_hold!r}")

_sp_wait = timedelta(minutes=8)
_sp_base = {"the sensor's degree": _sp_written(0.5, 36.0, 2.5, last=35.5, hyst=1.0)[0],
            "over it": _sp_written(0.5, 36.0, 2.5, last=35.5, hyst=1.1)[0], "the step": _sp_written(2.0, 36.0, 2.5, last=34.0, hyst=2.0)[0],
            "over the step": _sp_written(2.0, 36.0, 2.5, last=34.0, hyst=2.5)[0], "the first write": _sp_written(1.0, 36.0, 2.5)[0],
            "at its minimum": _sp_written(1.0, 36.0, 1.7, last=35.0, low=1.6, waited=_sp_wait)[0], "over it, kW": _sp_written(1.0, 36.0, 1.8, last=35.0, low=1.6, waited=_sp_wait)[0],
            "starting": _sp_written(1.0, 36.0, 2.5, last=35.0, since=179)[0], "started": _sp_written(1.0, 36.0, 2.5, last=35.0, since=180)[0]}
R.check("#5064: the target rounds up as before where the hysteresis read is no larger than the step or a whole-degree sensor, on a run's first "
        "write and in the three minutes of a start; 10% over the minimum draw is no draw over a lower plan", _sp_base == {
            "the sensor's degree": 36.0, "over it": 35.5, "the step": 36.0, "over the step": 34.0, "the first write": 36.0,
            "at its minimum": 37.0, "over it, kW": 35.0, "starting": 36.0, "started": 35.0}, f"{_sp_base!r}")


def _sp_raise(*passes):
    """A run's answers to ``(seconds, kW under the plan)`` with 35 written last and a target of 36."""
    run = _ca_pa.FeedbackRun(_AF_T0, 35.0, _AF_T0, loop_c=35.0)
    return [run.placed(36.0, 20.0, 35.5, 4.5, short, _AF_T0 + timedelta(seconds=at)) for at, short in passes]


_sp_up = [_sp_raise((0, 0.0), (479, 0.3), (480, 0.0), (481, 0.0)), _sp_raise((0, 0.0), (240, -0.1), (480, 0.0)),
          _sp_raise((0, 0.31), (480, 0.0)), _sp_raise((0, -3.0), (9999, -3.0))]
_sp_up_end = [_sp_written(*a, last=35.0, **k)[0] for a, k in (((1.0, 36.0, 1.0), {}), ((1.0, 36.0, 1.0), {"hyst": 1.0}), ((0.1, 36.0, 1.0), {}), ((1.0, 41.0, 1.0), {}),
                                                                       ((1.0, 36.0, 1.0), {"waited": _sp_wait}), ((0.5, 36.0, 2.5), {"waited": _sp_wait}))]
_sp_up_base = (_sp_written(1.0, 35.9, 0.75, last=36.0, hyst=1.0)[0], _sp_written(0.1, 36.0, 0.75, last=36.0)[0],
               [_sp_written(st, 36.2, 2.5, last=36.0, hyst=1.0)[1].feedback.low for st in (1.0, 0.1)])
R.check("#5064: a draw at or under its plan gets the higher value on a coarse step once it has wanted it for eight minutes in a row, or at once where it is over "
        "0.3 kW under, and a draw over the plan never; where the law writes the released version's values, on a 0.1 K step and where the last value stands too deep, always at once",
        _sp_up == [[35.0, 35.0, 36.0, 35.0], [35.0, 35.0, 35.0], [36.0, 35.0], [35.0, 35.0]] and _sp_up_end == [35.0, 36.0, 36.0, 41.0, 36.0, 35.0]
        and _sp_up_base == (37.0, 36.3, [False, False]), f"{_sp_up!r} {_sp_up_end!r} {_sp_up_base!r}")

_sp_day = timedelta(days=1)
_sp_unread = [_sp_written(st, rd, 2.5, last=la, hyst=None, stopped=ago)[0] for st, rd, la, ago in (
    (0.5, 36.0, 35.5, None), (1.0, 36.0, 35.0, None), (2.0, 37.0, 36.0, None))] + [_sp_written(1.0, 36.0, 2.5, last=35.0, stopped=ago)[0] for ago in (
    None, timedelta(0), _sp_day - timedelta(seconds=1), _sp_day, timedelta(seconds=-1))]
R.check("#5064: with the hysteresis not read no value is kept, and the target rounds up as in the released version; where it is read, so it does for a day after a stop on "
        "a kept value, not before and not after", _sp_unread == [36.0, 36.0, 38.0, 35.0, 36.0, 36.0, 35.0, 35.0], f"{_sp_unread!r}")

_sp_aged = [_sp_written(1.0, 36.0, 2.5, last=35.0, age=s)[0] for s in (0, 120, 121, -121, 300)]
R.check("#5064: a draw the power entity reported over 2 minutes ago may hide a stop: the target rounds up as in the released version",
        _sp_aged == [35.0, 35.0, 36.0, 36.0, 36.0], f"{_sp_aged!r}")


def _sp_heard(*passes):
    """Whether a run's meter counts as one that reports often, at each ``(minute of the pass, minute it last reported)``."""
    run, meter = _ca_pa.FeedbackRun(_AF_T0, 35.0, _AF_T0), FakeState("2.5", unit="kW")
    out = []
    for at, reported in passes:
        meter.last_reported = _AF_T0 + timedelta(minutes=reported)
        out.append(run.heard(meter, _AF_T0 + timedelta(minutes=at)))
    return out


_sp_often = _af_try(lambda: ([_sp_written(1.0, 36.0, 2.5, last=35.0, age=0, before=s)[0] for s in (60, 120, 59, 121, None)],
                             _sp_heard((0, 0), (1, 1), (2, 2), (4, 2), (5, 5), (6, 6), (7, 7), (17, 17), (18, 18), (27, 27))))
R.check("#5064: a meter that reports less often than every 2 minutes keeps no value after a report either, so the set-point does not swing with its reports: the target rounds "
        "up as in the released version until its reports have come that close for 2 minutes; two in one minute are not enough",
        _sp_often == ([35.0, 35.0, 36.0, 36.0, 36.0], [False, False, True, True, False, False, True, False, False, False]), f"{_sp_often!r}")


def _sp_let_go(silent):
    """The writes of a pass that keeps its value and of the next, whose report is then ``silent`` s old; and whether a stop after it
    counts as one on a kept value."""
    out, held = _sp_written(1.0, 36.0, 2.5, last=35.0, age=0)
    c = _af_coord(water=36.0, flow_heat_c=45.0, step=1.0, power_kw=2.5, space=[1.0, 1.0], floor_kw=0.5, p_max=6.0)
    c.hass.states.get(_AF_POW).last_reported, now = _AF_T0, _AF_T0 + timedelta(seconds=silent)
    inp = c.arbiter_inputs(2.5)
    inp.state.space_start_hysteresis_k = 5.0
    return out, _ca_pa._feedback(held, inp, now, 40.0, True), _ca_pa._feedback(held, c.arbiter_inputs(0.0), now, 40.0, True) and held.low_stop is not None


_sp_gone = _af_try(lambda: [_sp_let_go(s) for s in (60, 121)])
R.check("#5064: a stop counts as one on a kept value only where the last pass kept it, not where that pass let it go",
        _sp_gone == [(35.0, 35.0, True), (35.0, 36.0, False)], f"{_sp_gone!r}")


def _sp_stops():
    """When a stop is kept, by whether its value was a kept one, and the store's round trip."""
    def one(*offs, low=True):
        c = _af_coord(water=36.0, flow_heat_c=45.0, step=1.0, power_kw=0.0, space=[1.0, 1.0], floor_kw=0.5, p_max=6.0)
        held = _ca_pa.ArbiterState(feedback=_ca_pa.FeedbackRun(_AF_T0, 35.0, _AF_T0, running=True, loop_c=35.0, low=low))
        for off in offs:
            _ca_pa._feedback(held, c.arbiter_inputs(0.0), _AF_T0 + timedelta(seconds=off), 40.0, True)
        return held
    after = [one(*offs, **k).low_stop for offs, k in (((0,), {}), ((0, 120), {}), ((0, 120), {"low": False}))]
    saved = {}

    class _Store:
        bounded = None

        async def async_save(self, data):
            if callable(data):  # a store builds the document at its write
                data = data()
            if callable(data):  # a store builds the document at its write
                data = data()
            saved.update(__import__("json").loads(__import__("json").dumps(data)))

        async def async_load(self):
            return saved
    record = __import__("sys").modules[type(one(0)).__module__]
    back = []
    for stop in (_AF_T0, None):
        saved.clear()
        held, fresh = _ca_pa.ArbiterState(low_stop=stop), _ca_pa.ArbiterState()
        __import__("asyncio").run(record.persist_record(held, _Store(), type("_SpOwner", (), {})()))
        __import__("asyncio").run(record.load_record(fresh, _Store, None))
        back.append(fresh.low_stop)
    return after, back


_sp_stop = _af_try(_sp_stops)
R.check("#5064: a stop on a kept value is kept with its instant at the first pass without a draw, over a restart too; a stop on another value is not",
        _sp_stop == ([_AF_T0, _AF_T0, None], [_AF_T0, None]), f"{_sp_stop!r}")


def _sp_limits():
    """A controller cut, a low limit and the gate hold though a kept value would pass them; the high limit holds upward."""
    c = _af_coord(water=35.0, flow_heat_c=45.0, step=1.0, power_kw=2.5, space=[1.0, 1.0], floor_kw=0.5, p_max=6.0)

    def one(last, **k):
        run = _ca_pa.FeedbackRun(_AF_T0, 35.0, _AF_T0, running=True, loop_c=last, **k)
        run.start, inp = _AF_T0 - timedelta(minutes=10), c.arbiter_inputs(2.5)
        inp.state.space_start_hysteresis_k = 5.0
        return _ca_pa._feedback(_ca_pa.ArbiterState(feedback=run), inp, _AF_T0, 40.0, True), run.low
    cut, free = one(34.0, cut_lo_c=35.0), one(34.0)
    c.hass.states.set("sensor.sp_lo", FakeState("34.5", unit="°C"))
    c.config = type(c.config).from_mapping({**dict(c.config), "space_setpoint_low_limit_entity": "sensor.sp_lo"})
    low = one(34.0)
    c.hass.states.set(_AF_SUP, FakeState("35.6", unit="°C"))
    kept = one(34.0)[0], one(35.0)[0]
    gate = _ca_pa._gate_c(c.arbiter_inputs())
    return (*cut, *free), low, kept, _sp_written(1.0, gate + 1.0, 2.5, last=gate)[0] - gate, _sp_written(1.0, 47.0, 2.5)[0], _sp_written(2.0, 44.5, 0.7)[0]


_sp_lim = _af_try(_sp_limits)
R.check("#5064: no kept value passes a controller cut, its low limit or the gate, and no target the high limit; one the limit raised is no kept value",
        _sp_lim == ((35.0, False, 34.0, True), (35.0, False), (36.0, 35.0), 1.0, 44.0, 44.0), f"{_sp_lim!r}")


_sp_off_side = [_sp_written(1.0, 36.0, 2.5, offset=o, last=la, hyst=h)[0] for o, la, h in (
    (0.6, 35.0, 1.5), (0.0, 35.0, 1.5), (-0.6, 35.0, 1.5), (0.6, 34.0, 3.2), (0.6, 34.0, 3.0), (-0.6, 34.0, 2.0), (-0.6, 34.0, 1.8))]
R.check("#5064: the water the last value is measured against is the pump's own reading, the sensor's moved by the learned offset",
        _sp_off_side == [37.0, 35.0, 35.0, 34.0, 37.0, 34.0, 36.0], f"{_sp_off_side}")

# The pump, its water and the arbiter in one loop (tests/plants.py): the sensor reads 0.5 K over the pump's own.
_sp_live = dict(plan=0.5, load=8.0, bias=0.5, kw=0.53, hours=2.0, step=1.0)
_sp_cold = dict(plan=0.5, load=4.0, bias=0.5, kw=1.5, supply=33.0, hours=2.0, step=1.0)
_sp_home = dict(plan=0.5, load=8.0, step=1.0, sensor=1.0, stop_k=5.0, start_k=2.0, lift=5.0, low=0.5, hours=3.0)
_sp_loop = {n: _sc_loop(**{**base, **a}) for n, (base, a) in {
    "whole": (_sp_live, {}), "const": (_sp_live, {"const": True}), "fine": (_sp_live, {"step": 0.1, "sensor": 0.1}), "cold": (_sp_cold, {}),
    **{f"meter 0 at {m}": (_sp_live, {"dark": (m,)}) for m in (1, 10, 25, 40)}, "cold, meter 0 at 10": (_sp_cold, {"dark": (10,)}),
    "stopped": (_sp_live, {"stopped": True}), "reporting house, offset": (_sp_home, {"bias": 0.8}),
    "reporting house, offset, released": (_sp_home, {"bias": 0.8, "released": True}), "reporting house, offset, not read": (_sp_home, {"bias": 0.8, "hyst": False})}.items()}
_sp_seen = {n: (round(r["kw"], 2), max(x[3] for x in r["rows"]), round(r["starts"], 1)) for n, r in _sp_loop.items()}
R.check("#5064 closed loop, plan 0.5 kW, whole-degree step and sensor: the set-point does not climb (was 55), nor from a cold start at 33 (was 55), and two hours' "
        "mean draw is under 1.7 and 1.3 kW (was 2.8 and 3.6); null controls, a held reading and a 0.1 K step; the day after a stop on a kept value is the released version's",
        _sp_seen["whole"][:2] < (1.7, 46.0) and _sp_seen["whole"][1] <= 45.0 and _sp_seen["cold"][0] < 1.3 and _sp_seen["cold"][1] <= 33.0 and _sp_seen["fine"][0] < 1.0
        and _sp_seen["const"][1] <= 46.0 and _sp_seen["stopped"][1] == 55.0, f"{_sp_seen!r}")
R.check("#5064 closed loop: a minute of 0 kW on the meter, which is no stop of the set-point's, brings no climb back",
        all(v[0] < 2.1 and v[1] <= 48.0 for n, v in _sp_seen.items() if n.startswith("meter")) and _sp_seen["cold, meter 0 at 10"][1] <= 36.0, f"{_sp_seen!r}")
R.check("#5064 closed loop: the reporting house (1 K step and sensor, stops 5 K over, hysteresis of 2 K read) with its sensor 0.8 K over the pump's: three hours stay at 46 "
        "(was 55) and draw a quarter less than the released version, which it is where the hysteresis is not read", _sp_seen["reporting house, offset"][1] <= 46.0 < _sp_seen["reporting house, offset, released"][1]
        and _sp_seen["reporting house, offset"][0] < 0.75 * _sp_seen["reporting house, offset, released"][0]
        and _sp_loop["reporting house, offset, not read"]["rows"] == _sp_loop["reporting house, offset, released"]["rows"], f"{_sp_seen!r}")


def _sp_houses(read):
    """Cells of the houses grid (dev/audit/harnesses/r13_setpoint_climb.py) that use more energy, start more often or are written higher with the
    law than without, which writes the released version's values; and the energy saved, kWh."""
    worse, saved = [], 0.0
    for case in (dict(step=1.0, sensor=1.0, bias=0.8, stop_k=2.0, plan=0.5), dict(step=1.0, sensor=0.1, bias=-0.5, stop_k=2.0, plan=1.5, kill=20),
                 dict(step=0.5, sensor=1.0, bias=0.0, stop_k=4.0, plan=0.5, hot=15), dict(step=2.0, sensor=0.1, bias=0.5, stop_k=8.0, plan=0.0, reboot=20),
                 dict(step=1.0, sensor=0.1, bias=0.0, stop_k=0.5, plan=3.0), dict(step=1.0, sensor=1.0, bias=1.4, stop_k=8.0, plan=3.0, dark=(20,)),
                 dict(step=0.5, sensor=0.1, bias=1.0, stop_k=0.5, plan=0.5, low=1.0, pmin=1.0), dict(step=1.0, sensor=1.0, bias=-0.5, stop_k=4.0, plan=0.0, dark=tuple(range(20, 26)))):
        case = {"load": 6.0, "kw": 1.0, "hours": 1.5, "low": 0.5, "pmin": 0.5, "start_k": min(case["stop_k"], 2.0), **case}
        mine, base = _sc_loop(**case, hyst=read), _sc_loop(**case, released=True)
        top = [max(x[3] for x in r["rows"]) for r in (mine, base)]
        saved += (base["kw"] - mine["kw"]) * case["hours"]
        if mine["kw"] > base["kw"] + 0.03 or mine["starts"] > base["starts"] or top[0] > top[1]:
            worse.append((case, round(mine["kw"], 2), round(base["kw"], 2), mine["starts"], base["starts"], top))
    return worse, round(saved, 2)


_sp_house = _af_try(lambda: _sp_houses(True))
_sp_slack = _af_try(lambda: _sp_houses(False))
R.check("#5064 closed loop: over eight houses, steps, sensors and histories, the hysteresis read, the law never uses more energy, never starts more often and never "
        "writes higher than the released version, and saves energy; not read, it is that version", not _sp_house[0] and _sp_house[1] > 1.0 and _sp_slack == ([], 0.0), f"{_sp_house!r} {_sp_slack!r}")


# A pump that stops nearer its set-point than the hysteresis read: one stop on a kept value, and none again that day.
_sp_near = {n: _sc_loop(**{**dict(plan=0.5, load=3.0, step=0.5, sensor=0.1, stop_k=2.0, start_k=2.0, low=0.5, pmin=1.05, kw=1.05, hours=4.0), **a}) for n, a in
            {"law": {}, "released": {"released": True}}.items()}
_sp_nears = {n: (r["starts"], round(r["kw"], 2)) for n, r in _sp_near.items()}
R.check("#5064 closed loop: a pump that cannot go under 0.55 kW over its plan stops at most once more in four hours than with the released version",
        _sp_nears["law"][0] <= _sp_nears["released"][0] + 1, f"{_sp_nears!r}")
_sp_bias = _sc_loop(**{**_sp_live, "bias": 0.8, "hours": 3.0})
R.check("#5064 closed loop: a sensor 0.8 K over the pump's own is still corrected on a whole-degree step",
        _sp_bias["rows"][-1][4] < -0.5, f"{_sp_bias['kw']:.2f}, {_sp_bias['rows'][-1][4]}")


def _sp_kinds():
    """(the loop's first write on water at 36, draw well over plan, and a 0 kW step's) with each value that is no heating set-point of this run in force."""
    out = []
    for value in (None, 25.0, 45.0, 50.0, 31.0):
        first = _af_coord(water=36.0, flow_heat_c=45.0, high_limit_c=45.0, step=1.0, power_kw=2.5, space=[1.0, 1.0], floor_kw=0.5, p_max=6.0)
        none = _af_coord(water=36.0, flow_heat_c=45.0, high_limit_c=45.0, step=1.0, power_kw=0.0, space=[0.0, 0.0], dhw=[2.0, 2.0], floor_kw=0.5, p_max=6.0)
        for c in (first, none):
            if value is not None:
                _ca_pa.state_for(c).written["space_setpoint"] = _ca_pa.state_for(c).dropped["space_setpoint"] = (value, _AF_T0)
                _ca_pa.state_for(c).dropped["space_setpoint"] = value
        out.append((_ca_pa._feedback(_ca_pa.state_for(first), first.arbiter_inputs(2.5), _AF_T0, 40.0, True),
                    _ca_pa.desired(none, none.arbiter_inputs(0.0), "space", _AF_T0).space_setpoint))
    c = _af_coord(water=36.0, flow_heat_c=45.0, step=1.0, power_kw=2.5, space=[1.0, 1.0], floor_kw=0.5, p_max=6.0)
    held = _ca_pa.ArbiterState(feedback=_ca_pa.FeedbackRun(_AF_T0, 33.0, _AF_T0, running=True, loop_c=33.0))
    _ca_pa._feedback(held, c.arbiter_inputs(0.0), _AF_T0, 40.0, True)
    return out, held.feedback.loop_c


_sp_kind = _af_try(_sp_kinds)
R.check("#5064: only the loop's own last value of this run is held: with none, the gate after hot water, the ceiling, a boost's or a person's value, or "
        "one from before a restart in force, the first write is the same, and so is a 0 kW step's; a stop ends the value held",
        _sp_kind[0][0][0] == 36.0 and len(set(_sp_kind[0])) == 1 and _sp_kind[1] is None, f"{_sp_kind!r}")


def _sp_unplanned():
    """The set-point of a heating pass: by planned heating, kW, the value last worked out for a planned level, the duty and the mode."""
    def one(kw, fitted=None, duty="space", mode=None, state=False):
        c = _af_coord(water=32.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.5, power_kw=0.0, space=[kw, kw], dhw=[2.0, 2.0], floor_kw=0.5, p_max=6.0)
        _ca_pa.state_for(c).fitted_c = fitted
        c.config = type(c.config).from_mapping({**dict(c.config), "space_setpoint_power_feedback": False})
        inp = c.arbiter_inputs() if mode is None else __import__("dataclasses").replace(c.arbiter_inputs(), mode=mode)
        value = _ca_pa.desired(c, inp, duty, _AF_T0).space_setpoint
        return (value, _ca_pa.state_for(c).fitted_c) if state else value

    def direct(duty, boosted, mode=None):
        c = _af_coord(water=32.0, step=0.5, space=[0.0, 0.0], dhw=[2.0, 2.0], floor_kw=0.5, p_max=6.0)
        inp = __import__("dataclasses").replace(c.arbiter_inputs(), mode=mode or _PA_AUTO)
        return _ca_pa._unplanned_heat_c(_ca_pa.ArbiterState(fitted_c=40.0), inp, duty, _AF_T0, 44.0, boosted, None)
    least, planned = one(0.5), one(3.0, state=True)
    return [one(0.0, 40.0), one(0.0, 40.0, "both"), one(0.0) == least, one(0.0, 30.0) == least, one(0.0, 50.0), one(0.7, 30.0) > least, one(0.0, 40.0, "dhw"),
            direct("space", False, "comfort") == 44.0, direct("space", True), direct("idle", False), direct("space", False),
            planned[0] == planned[1] > least, one(0.0, 40.0, state=True)[1]], least


_sp_un = _af_try(_sp_unplanned)
R.check("#5079: heating that runs on a step with 0 kW of planned heating keeps the last value a planned level gave, and no less than the lowest level's, "
        "and never goes to the ceiling for that; a planned level, a hot-water step, comfort and a boost are as before",
        _sp_un[0] == [40.0, 40.0, True, True, 45.0, True, 25.0, True, 44.0, 44.0, 40.0, True, 40.0] and _sp_un[1] < 40.0, f"{_sp_un!r}")


def _sp_outage():
    """The offset and the first write across twenty minutes of an unavailable set-point entity."""
    r = _sc_loop(plan=1.0, step=0.1, sensor=0.1, load=8.0, kw=2.0, outage=(40, 60), hours=1.1)
    return r["rows"][59][4] - r["rows"][40][4], r["rows"][60][3] - r["rows"][59][3]


_sp_out = _af_try(_sp_outage)
R.check("#5064: an unavailable set-point entity teaches the offset nothing (was -1.0 K in 20 minutes), and the first write after it moves as any other",
        abs(_sp_out[0]) < 0.05 and abs(_sp_out[1]) < 0.5, f"{_sp_out!r}")

# --- R13-SEAM-WRITE-DOOR: one door for every command to a device (ADR-R13-001) ---------------------------------
from heatpump_optimizer import circulation as _wd_ci, inputs as _wd_in, mixing_valve as _wd_mv  # noqa: E402
from heatpump_optimizer import repairs as _wd_rp, write_door as _wd, write_record as _wr  # noqa: E402

from heatpump_optimizer import early_cutoff, freq_control, number_restore, pump_slots  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

from homeassistant.helpers import storage as hc_storage  # noqa: E402

_WD_T0 = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


class _WdLog(logging.Handler):
    """The records at WARNING or above that the integration logs inside the block."""

    def __enter__(self):
        self.rows = []
        logging.getLogger("heatpump_optimizer").addHandler(self)
        return self.rows

    def emit(self, record):
        if record.levelno >= logging.WARNING:
            self.rows.append(record.getMessage())

    def __exit__(self, *_exc):
        logging.getLogger("heatpump_optimizer").removeHandler(self)


def _wd_hass(states, fail=lambda _data: False, drop=False):
    """A hass whose calls land on the entity's state; ``fail(data)`` raises, ``drop`` makes the device ignore them."""
    hc_storage._reset_store_disk()
    hass, hass_calls = FakeHass(states), []

    async def call(domain, service, data=None, blocking=False, **_kw):
        hass_calls.append((domain, service, dict(data)))
        if fail(data):
            raise RuntimeError("the device did not answer")
        entity = data.get("entity_id")
        if entity and not drop:
            state = hass.states.get(entity)
            state.state = {"turn_on": "on", "turn_off": "off"}.get(service, str(data.get("value")))
    hass.services.async_call = call
    return hass, hass_calls


class _WdClock:
    """Home Assistant's clock at ``_WD_T0`` plus what :meth:`on` adds."""

    def __init__(self):
        self.now, self._real = _WD_T0, (_ca_dt.now, _ca_dt.utcnow, _wd.time)

    def on(self, **delta):
        self.now += timedelta(**delta)

    def __enter__(self):
        _ca_dt.now = _ca_dt.utcnow = lambda *_a: self.now
        _wd.time = SimpleNamespace(time=lambda: self.now.timestamp())
        return self

    def __exit__(self, *_exc):
        _ca_dt.now, _ca_dt.utcnow, _wd.time = self._real


def _wd_run(scenario):
    """The scenario's answer, or the exception as text, so a check names what broke."""
    try:
        return _asyncio.run(scenario)
    except Exception as err:  # noqa: BLE001
        return f"{type(err).__name__}: {err}"


async def _wd_door():
    out = {}
    for name, state in (("on", "on"), ("unknown", "unknown"), ("unavailable", "unavailable"), ("missing", None)):
        hass, calls = _wd_hass({} if state is None else {"switch.a": FakeState(state)})
        sent = await _wd.call(hass, "switch", "turn_off", {"entity_id": "switch.a"})
        out[name] = (sent.name, bool(sent), len(calls))
    hass, calls = _wd_hass({})
    out["topic"] = ((await _wd.call(hass, "mqtt", "publish", {"topic": "t"})).name, len(calls))
    hass, calls = _wd_hass({"switch.a": FakeState("on")}, fail=lambda _d: bad[0])
    bad, owner = [True], FakeEntry()
    with _WdLog() as rows:
        said = [(await _wd.send_command(hass, "switch", "turn_off", {"entity_id": "switch.a"}, owner=owner, key="k", text="%s: %s", args=("a",))).name
                for _ in range(5)]
        bad[0] = False
        said.append((await _wd.send_command(hass, "switch", "turn_off", {"entity_id": "switch.a"}, owner=owner, key="k", text="%s: %s", args=("a",))).name)
        bad[0] = True
        await _wd.send_command(hass, "switch", "turn_off", {"entity_id": "switch.a"}, owner=owner, key="k", text="%s: %s", args=("a",))
    out["said"], out["rows"] = said, rows
    return out


_wd_d = _wd_run(_wd_door())
R.check("the door calls nothing for an entity that cannot hear it and says the command is owed; an unknown entity and a topic take it; only a landed "
        "command is true",
        isinstance(_wd_d, dict) and (_wd_d["on"], _wd_d["unknown"], _wd_d["unavailable"], _wd_d["missing"], _wd_d["topic"])
        == (("LANDED", True, 1), ("LANDED", True, 1), ("OWED", False, 0), ("OWED", False, 0), ("LANDED", 1)), f"{_wd_d!r}")
R.check("a send that keeps failing is owed each time and logged once; after one that lands, the next failure is logged again",
        isinstance(_wd_d, dict) and _wd_d["said"] == ["OWED"] * 5 + ["LANDED"] and len(_wd_d["rows"]) == 2, f"{_wd_d!r}")


def _wd_standing(*passes, person=(), by_hand=False):
    """``resend``'s answer per ``(hours, reading)`` of a standing 1.0 written at 0 over 0.0, landing where due; ``person``: the passes a person
    set; an hour given as text: the entity went away before it."""
    held, out = _wr.Standing(), []
    held.note(1.0, 0.0, 0.0, by_hand=by_hand)
    for i, (hours, reading) in enumerate(passes):
        held.gone, hours = held.gone or isinstance(hours, str), float(hours)
        state = SimpleNamespace(context=SimpleNamespace(user_id="u" if i in person else None))
        try:
            due = held.resend(state, reading, 0.25, hours * 3600.0)
        except Exception as err:  # noqa: BLE001
            return [f"{type(err).__name__}: {err}"]
        if due:
            held.note(1.0, hours * 3600.0)
        out.append(due)
    return out


_wd_s = {name: _wd_standing(*passes, person=(0,) if name == "a person's" else ()) for name, passes in {
    "holds": ((1, 1.0), (2, 1.25), (3, 0.75)),
    "past the tolerance": (("1", 1.26),),
    "inside the grace": ((89 / 3600, 0.0), (90 / 3600, 0.0)),
    "no reading": ((1, None), (9, None)),
    "never held": ((1, 0.0), (2, 0.0), (6.9, 0.0), (7, 0.0), (8, 0.0), (13, 0.0)),
    "lost again after it held": ((1, 0.0), (2, 1.0), (3, 0.0)),
    "lost each hour": [(h / 2, float(h % 2)) for h in range(2, 30)],
    "a person's": ((1, 0.0), (2, 0.0), (9, 0.0), (10, 1.0), (11, 0.0)),
    "another value": ((1, 2.0), (2, 0.0), (3, 1.0), (4, 0.0)), "another value after it went away": (("1", 2.0), (2, 2.0), (9, 2.0)),
    "within the tolerance of the one before": ((1, 0.25),), "past it": ((1, -0.26), (2, 0.0)),
    "first seen again after 6 h": ((1, 0.0), (2, 0.0), (8, 0.0)),
}.items()}
R.check("a standing value the entity lost is sent again once after the grace, then every 6 h. Lost is the value from before it, or any after the entity went "
        "away; a reading inside the tolerance, none, or any other value sends nothing, until the entity has shown the value again",
        (_wd_s["another value"], _wd_s["another value after it went away"], _wd_s["within the tolerance of the one before"], _wd_s["past it"])
        == ([False, False, False, True], [True, False, False], [True], [False, False])
        and (_wd_s["first seen again after 6 h"], _wd_s["holds"], _wd_s["past the tolerance"], _wd_s["inside the grace"], _wd_s["no reading"], _wd_s["never held"], _wd_s["lost again after it held"],
         _wd_s["a person's"])
        == ([True, False, True], [False] * 3, [True], [False, True], [False, False], [True, False, False, True, False, True], [True, False, True], [False, False, False, False, True]),
        f"{_wd_s!r}")
_wd_h = [_wd_standing(*passes, by_hand=True) for passes in (((1, 0.0),), ((1, 1.0), (2, 0.0), (3, 0.0)), ((1, 1.0), ("2", 0.0), (3, 0.0)), ((0.02, 1.0), (1, 0.0)))]
R.check("on a device turned by hand the value from before is a loss only where ours was never kept past the grace, or the entity went away since",
        _wd_h == [[True], [False, False, False], [False, True, False], [False, True]], f"{_wd_h!r}")


def _wd_saw(at, shown=1.0, after=0.0):
    """Whether an entity sent 1.0 at 0 counts as having kept it, when it stops showing ``shown`` at ``at``."""
    held = _wr.Standing()
    held.note(1.0, 0.0, 0.0)
    held.saw(shown, after, False, False, 0.25, at)
    return held.kept


_wd_kp = [_wd_saw(*case) for case in ((89.0,), (90.0,), (90.0, 0.75), (90.0, 0.7), (90.0, None), (90.0, 1.0, 1.0), (90.0, 1.0, None))]
R.check("an entity kept the value where it still showed it, within the tolerance, as the 90 s grace ended and then showed another or none",
        _wd_kp == [False, True, True, False, False, False, True], f"{_wd_kp!r}")


def _wd_marks():
    """What a standing 2.0, written over 1.0 on an entity that read 0.0, is sent again at hour 2 for: the changes before it, then the reading."""
    out = {}
    for name, by_hand, steps, reading in (
        ("away, back with ours, then another", False, ((2.0, None, 1), (None, 2.0, 0), (2.0, 5.0, 0)), 5.0), ("the same on a knob, undone", True, ((2.0, None, 1), (None, 2.0, 0), (2.0, 0.0, 0)), 0.0),
        ("another, then away", False, ((2.0, 5.0, 0), (5.0, None, 1), (None, 5.0, 0)), 5.0), ("undone on a knob, then away", True, ((2.0, 0.0, 0), (0.0, None, 1), (None, 0.0, 0)), 0.0),
        ("the one before, then away", False, ((2.0, 0.0, 0), (0.0, None, 1), (None, 7.0, 0)), 7.0), ("away twice, a default between", False, ((2.0, None, 1), (None, 7.0, 0), (7.0, None, 1), (None, 7.0, 0)), 7.0),
        ("away, a default that stands", False, ((2.0, None, 1), (None, 7.0, 0), (7.0, 7.0, 0)), 7.0), ("another, ours again, then away", False, ((2.0, 5.0, 0), (5.0, 2.0, 0), (2.0, None, 1), (None, 7.0, 0)), 7.0),
        ("the earlier command, late", False, ((2.0, 1.0, 0),), 1.0), ("the earlier one on a knob that kept ours", True, ((2.0, 1.0, 0),), 1.0),
        ("away, back with a default, then another", False, ((2.0, None, 1), (None, 7.0, 0), (7.0, 5.0, 0)), 5.0), ("no value, not away", False, ((2.0, None, 0), (None, 9.0, 0)), 9.0),
        ("a call that raised and had arrived", False, "raise", 9.0), ("a call not made", False, "held", 9.0), ("one that raised and arrives a minute on", False, (60.0, (2.0, 9.0, 0)), 9.0),
        ("another, a minute and a half on", False, (90.0, (2.0, 9.0, 0)), 9.0), ("one that arrived, then another", False, (60.0, (2.0, 9.0, 0), (9.0, 5.0, 0)), 5.0)):
        held = _wr.Standing()
        held.note(1.0, 0.0, 0.0)
        held.note(2.0, 0.0, 0.0, by_hand=by_hand)
        since = steps[0] if steps and isinstance(steps[0], float) else None
        if steps == "raise" or since is not None:
            held.unsent(3600.0)
        elif steps == "held":
            held.unsent()
        for before, after, away in () if isinstance(steps, str) else steps[since is not None:]:
            held.saw(before, after, False, bool(away), 0.25, 3600.0 + (since or 0.0))
        out[name] = held.resend(None, reading, 0.25, 7200.0)
    return out


_wd_mk = _wd_marks()
R.check("an outage ends once the entity shows our value again, and a value somebody set before it stays theirs; an earlier command that lands late, and a call that "
        "raised and arrived, are the optimizer's own and are put right",
        [k for k, due in _wd_mk.items() if due] == ["the one before, then away", "away twice, a default between", "away, a default that stands", "another, ours again, then away", "the earlier command, late", "a call that raised and had arrived", "one that raised and arrives a minute on"],
        f"{_wd_mk!r}")


async def _wd_stop():
    """The tank stop's off raises and arrives, then Home Assistant stops: whether the pump is told on again."""
    hass, calls = _wd_hass({"switch.p": FakeState("off")})
    real, entry, key = hass.services.async_call, FakeEntry(data={"space_circulation_pump_entity": "switch.p"}), {"space_circulation_pump_entity": "switch.p"}

    async def late(*args, **kw):
        await real(*args, **kw)
        if args[1] == "turn_off":
            raise RuntimeError("the device answered late")
    hass.services.async_call = late
    with _WdClock() as clock, _WdLog():
        said = []
        for on in (True, True, False, True):
            said.append((await _wd_ci.command(hass, entry, key, _wd_ci.SPACE, on, "t")).name)
            clock.on(minutes=10)
    return said, hass.states.get("switch.p").state


_wd_st = _wd_run(_wd_stop())
R.check("a pump whose off raised and arrived is told on again when that is asked next", _wd_st == (["LANDED", "HELD", "LANDED", "LANDED"], "on"), f"{_wd_st!r}")


async def _wd_read_before():
    """A number whose call raises: what the door answers where it takes the value all the same, and where it read it before the call."""
    said = []
    for first, arrives in (("24", True), ("22", False), ("24", False)):
        hass, _calls = _wd_hass({"number.n": FakeState(first, attributes={"min": 10, "max": 40, "step": 1})})

        async def refuses(*_a, hass=hass, arrives=arrives, **_k):
            if arrives:
                hass.states.get("number.n").state = "22"
            raise RuntimeError("no answer")
        hass.services.async_call = refuses
        try:
            said.append((await _wd_in.write_setpoint(hass, "number.n", 22.0)).name)
        except RuntimeError:
            said.append("raised")
    return said


_wd_rb = _wd_run(_wd_read_before())
R.check("a call that raised has landed where the entity took its value, not where it read that value before the call: it may be yet to show the write before",
        _wd_rb == ["LANDED", "raised", "raised"], f"{_wd_rb!r}")
R.check("an entity that holds each value and loses it again gets it six times a day, no more",
        _wd_s["lost each hour"].count(True) == _wr.RESENDS_PER_DAY == 6, f"{_wd_s['lost each hour']!r}")


def _wd_unsent():
    """A resend that did not land is no miss: it is due again at once; one of a value not held stays latched."""
    held = _wr.Standing()
    held.note(1.0, 0.0, 0.0)
    first = held.resend(None, 0.0, 0.25, 3600.0)
    held.unsent()
    again = held.resend(None, 0.0, 0.25, 3660.0)
    held.note(1.0, 3660.0)
    latched = held.resend(None, 0.0, 0.25, 7200.0)
    held.unsent()
    return first, again, latched, held.misses


R.check("a resend that did not arrive is still due on the next pass, and one the entity does not hold stays latched",
        _wd_unsent() == (True, True, False, 2), f"{_wd_unsent()!r}")


async def _wd_pump(pump, key, *, first="off", on=True, lose=None, person=False, fail=False, drop=False, passes=3):
    """A circulation pump told ``on`` and losing it after the first pass: (answers, calls, warnings, last state)."""
    hass, calls = _wd_hass({"switch.p": FakeState(first)}, fail=lambda _d: fail, drop=drop)
    entry, said = FakeEntry(data={key: "switch.p"}), []
    with _WdClock() as clock, _WdLog() as rows:
        for i in range(passes):
            said.append((await _wd_ci.command(hass, entry, {key: "switch.p"}, pump, on, "test")).name)
            if i == 0 and lose is not None:
                hass.states.get("switch.p").state = lose
                hass.states.get("switch.p").context = SimpleNamespace(user_id="u" if person else None)
            clock.on(minutes=5)
    return said, len(calls), len(rows), hass.states.get("switch.p").state


_WD_PUMPS = ((_wd_ci.SPACE, "space_circulation_pump_entity"), (_wd_ci.DHW, "vvc_pump_entity"))
_wd_p = [{
    "holds": _wd_run(_wd_pump(p, k)),
    "lost": _wd_run(_wd_pump(p, k, lose="off")),
    "a person's": _wd_run(_wd_pump(p, k, lose="off", person=True)),
    "away": _wd_run(_wd_pump(p, k, lose="unavailable")),
    "away first": _wd_run(_wd_pump(p, k, first="unavailable")),
    "fails": _wd_run(_wd_pump(p, k, fail=True, passes=48)),
} for p, k in _WD_PUMPS]
R.check("a circulation pump that loses its command is told again on the next pass, one a person switched is left alone, and one that is away is owed and "
        "called by nothing (D16-s1-06); null: a pump that holds is told once",
        all((p["holds"], p["lost"], p["a person's"], p["away"][:2], p["away first"][:2])
            == ((["LANDED", "HELD", "HELD"], 1, 0, "on"), (["LANDED", "LANDED", "HELD"], 2, 0, "on"), (["LANDED", "HELD", "HELD"], 1, 0, "off"),
                (["LANDED", "OWED", "OWED"], 1), (["OWED"] * 3, 0)) for p in _wd_p), f"{_wd_p!r}")
R.check("a pump command that fails on 48 passes is sent on each and logged once (D10-s1-01), and owed to the next minute for the day's first 15 only",
        all(p["fails"][:3] == (["OWED"] * 15 + ["HELD"] * 33, 48, 1) for p in _wd_p), f"{[p['fails'][1:] for p in _wd_p]!r}")


async def _wd_valve(unit, low, high, target_c, device, minutes=5):
    """The valve's target through its owner, the device showing ``device`` afterwards: (answers, values sent, in the entity's unit)."""
    hass, calls = _wd_hass({"number.v": FakeState(str(low), unit=unit, attributes={"min": low, "max": high, "step": 1.0})})
    valve, said = _wd_mv.ValveTarget(0.1), []

    async def send(value_c):
        await _wd_in.write_setpoint_c(hass, "number.v", value_c, rounding="down")

    async def arm():
        return True
    for i in range(3):
        state = hass.states.get("number.v")
        said.append((await valve.command(target_c, arm, send, _wd_in.setpoint_grid(hass, "number.v"), state,
                                         _wd_in.read_setpoint(hass, "number.v"), i * minutes * 60.0)).name)
        if i == 0 and device is not None:
            hass.states.get("number.v").state = device
    return said, [c[2]["value"] for c in calls]


_wd_v = {name: _wd_run(_wd_valve(*args)) for name, args in {
    "holds": ("°C", 15.0, 35.0, 24.0, None), "lost": ("°C", 15.0, 35.0, 24.0, "15"), "by hand": ("°C", 15.0, 35.0, 24.0, "30"), "half a step off": ("°C", 15.0, 35.0, 24.0, "24.5"),
    "°F holds": ("°F", 60.0, 95.0, 24.0, None), "°F lost": ("°F", 60.0, 95.0, 24.0, "60"), "within the grace": ("°C", 15.0, 35.0, 24.0, "15", 0.5),
    "no reading": ("°C", 15.0, 35.0, 24.0, "unknown")}.items()}
R.check("a valve that loses its target gets it again on the next pass, °C and °F; one set by hand, one that reads it within half its step or reads nothing, and one that had it less than "
        "the grace ago do not (D16-s1-06)",
        _wd_v == {"holds": (["LANDED", "HELD", "HELD"], [24]), "lost": (["LANDED", "LANDED", "HELD"], [24, 24]), "by hand": (["LANDED", "HELD", "HELD"], [24]),
                  "half a step off": (["LANDED", "HELD", "HELD"], [24]), "°F holds": (["LANDED", "HELD", "HELD"], [75]),
                  "°F lost": (["LANDED", "LANDED", "HELD"], [75, 75]), "within the grace": (["LANDED", "HELD", "HELD"], [24]),
                  "no reading": (["LANDED", "HELD", "HELD"], [24])}, f"{_wd_v!r}")


async def _wd_grid():
    """What one write sends and answers, per entity range."""
    out = {}
    for name, entity, value, attrs in (
        ("no step in range", "number.x", 20.5, {"min": 20.1, "max": 20.9, "step": 1.0}), ("a step in range", "number.x", 20.5, {"min": 20.0, "max": 20.9, "step": 1.0}),
        ("climate, none", "climate.x", 68.4, {"min_temp": 68.1, "max_temp": 68.9, "target_temp_step": 1.0}), ("sensor", "sensor.x", 20.0, {}),
        ("away", "number.x", 20.0, None)):
        hass, calls = _wd_hass({entity: FakeState("unavailable" if attrs is None else "20", attributes=attrs or {})})
        out[name] = ((await _wd_in.write_setpoint(hass, entity, value)).name, [v for c in calls for k, v in c[2].items() if k != "entity_id"])
    hass = FakeHass({"number.x": FakeState("0", attributes={"min": -9.0, "max": 9.0, "step": 1.0})})
    out["band"] = [_wd_in.on_entity_grid(hass, "number.x", v, b) for v, b in ((3.6, (-3.6, 3.6)), (-3.6, (-3.6, 3.6)), (1.8, (-3.6, 3.6)), (0.6, (0.3, 0.9)), (20.0, (-30.0, 30.0)), (1.0, (2.6, 3.4)))]
    return out


_wd_g = _wd_run(_wd_grid())
_wd_hs = [_wd_mv.ValveTarget(0.25).half_step_k(g) for g in (None, _wd_in.SetpointGrid("°C", 1.0, None, None), _wd_in.SetpointGrid("°C", 0.1, None, None))]
_wd_off = FakeState("unavailable", attributes={"temperature": 24.0})
R.check("a valve shows its target within half its step, and never closer than the write threshold; a thermostat that is away shows none, whatever it still states",
        _wd_hs == [0.25, 0.5, 0.25] and _wd_in.setpoint_shown(FakeHass({}), "climate.v", _wd_off) is None, f"{_wd_hs!r}")
R.check("a range that holds no multiple of the entity's step is not written, where the value under its minimum was (D16-s1-75); null: one that holds a step is",
        _wd_g == {"no step in range": ("HELD", []), "a step in range": ("LANDED", [20]), "climate, none": ("HELD", []), "sensor": ("HELD", []), "away": ("OWED", []),
                  "band": [3.0, -3.0, 2.0, 1.0, 9.0, 3.0]}, f"{_wd_g!r}")


def _wd_curve_coord(unit, reading, kind, **extra):
    hc_storage._reset_store_disk()
    c = _rb_coord({"number.c": FakeState(str(reading), unit=unit, attributes={"min": -9.0, "max": 30.0, "step": 1.0})},
                  heat_curve_displace_entity="number.c", heat_curve_target_kind=kind, heat_curve_offset_band_k=2.0, heat_curve_persistent_band_k=2.0, **extra)
    return c


async def _wd_band(unit, reading, kind, displace):
    """What the curve entity is sent for ``displace`` K, and what the record says was written."""
    c = _wd_curve_coord(unit, reading, kind)
    await _hc_mod.publish(c.hass, c.entry, c.effective_config, displace, {})
    sent = [d["value"] for _, s, d in c.hass.services.calls if s == "set_value"]
    record = _hc_or.consumer_state(c.entry, _hc_mod.CONSUMER).get("written") if kind == "persistent" else _hc_mod.state_for(c.entry).written
    return sent, record


_wd_b = [_wd_run(_wd_band(*case)) for case in (
    ("°C", 0.6, "persistent", 2), ("°C", 0.6, "persistent", -2), ("°C", 0.0, "persistent", 2), ("°F", 0, "offset", 2), ("°F", 0, "offset", -2), ("°F", 0, "offset", 1),
    ("K", 0, "offset", 2))]
R.check("a heat-curve write stays inside the household's band after the step rounded it, and the record is the value sent (D16-s1-76); null: a baseline on the "
        "step, a kelvin offset and a shift the band does not limit are as before",
        _wd_b == [([2], 2.0), ([-1], -1.0), ([2], 2.0), ([3], 3.0), ([-3], -3.0), ([2], 2.0), ([2], 2.0)], f"{_wd_b!r}")


async def _wd_gone():
    """A persistent entity that goes away while the record written ahead is saved: (answer, calls, writes counted, the record)."""
    c = _wd_curve_coord("°C", 0.0, "persistent")
    real, saves = _hc_or.async_save_state, []

    async def save(hass, entry):
        saves.append(1)
        await real(hass, entry)
        if len(saves) == 1:
            c.hass.states.get("number.c").state = "unavailable"
    with _BrSwap(_hc_or, async_save_state=save):
        sent = await _hc_mod.publish(c.hass, c.entry, c.effective_config, 2, {})
    state = _hc_or.consumer_state(c.entry, _hc_mod.CONSUMER)
    return sent.name, len([1 for _, s, _d in c.hass.services.calls if s == "set_value"]), state.get("count"), state.get("written")


_wd_gn = _wd_run(_wd_gone())
R.check("a persistent curve write the entity left before the call spends no write of the day and no dwell, and is owed (D16-s1-77)",
        _wd_gn == ("OWED", 0, None, None), f"{_wd_gn!r}")


async def _wd_busy(busy):
    """The topics' publishes while their restore is in flight (``busy``): (answer, publishes)."""
    c = _rb_coord(ecl110_displace_set_topic="e/set", ecl110_command_topic="e/cmd")
    held = await _hc_or._armed_record(c.hass, c.entry)
    if busy:
        held.busy.add(_hc_mod.MQTT_CONSUMER)
    sent = await _hc_mod.publish(c.hass, c.entry, c.effective_config, 2, {"command": {"displace": 2}})
    return sent.name, sum(s == "publish" for _, s, _d in c.hass.services.calls)


_wd_bz = [_wd_run(_wd_busy(b)) for b in (True, False)]
R.check("a displace is not published over the restore of its topics in flight (D16-s3-78); null: with none in flight both topics take it",
        _wd_bz == [("HELD", 0), ("LANDED", 2)], f"{_wd_bz!r}")


async def _wd_curve_owed(state, **extra):
    """An offset entity in ``state``: what the tail is told, and the answers once it is back."""
    c = _wd_curve_coord("K", 0, "offset", **extra)
    c.hass.states.get("number.c").state = state

    async def one():
        owed = await _hc_mod.owed_after(c.entry, _hc_mod.publish(c.hass, c.entry, c.effective_config, 2, {}))
        return owed, sum(s in ("set_value", "publish") for _, s, _d in c.hass.services.calls)
    first = await one()
    c.hass.states.get("number.c").state = "0"
    return first, await one()


_wd_co = [_wd_run(_wd_curve_owed("unavailable")), _wd_run(_wd_curve_owed("0")), _wd_run(_wd_curve_owed("unavailable", ecl110_displace_set_topic="e/set"))]
R.check("an offset entity that is away is owed its displace, sent once it is back (D16-s2-02); beside a topic that took its own the next step sends it, so the "
        "topic is not published each minute",
        _wd_co == [((True, 0), (False, 1)), ((False, 1), (False, 1)), ((False, 1), (False, 3))], f"{_wd_co!r}")


async def _wd_switch(state, on, fail=False):
    """The power switch told ``on`` three times: (answer, calls, restores armed, ledger rows, warnings)."""
    c = _rb_coord({"switch.hp": FakeState(state)}, heat_pump_switch_entity="switch.hp")
    c.entry.runtime_data = c
    hass, calls = _wd_hass({"switch.hp": FakeState(state)}, fail=lambda _d: fail)
    with _WdLog() as rows:
        sent = [(await _ca_pa.switch_supply(hass, c.entry, c.effective_config, "switch.hp", on, "plan")).name for _ in range(3)][-1]
    return sent, len(calls), _hc_or.armed(c.entry, _ca_pa.SUPPLY), len(_ca_pa.state_for(c).writes), len(rows)


_wd_w = [_wd_run(_wd_switch(*case)) for case in (("unavailable", False), ("unavailable", True), ("on", False), ("off", True), ("on", False, True))]
R.check("a power switch that is away is owed its command and hears no call, arms no restore, books no write and is logged once (D16-s2-76); one that "
        "raises is owed and logged once; null: a switch that hears is written, armed on off and booked",
        _wd_w == [("OWED", 0, False, 0, 1), ("OWED", 0, False, 0, 1), ("LANDED", 3, True, 3, 0), ("LANDED", 3, False, 3, 0), ("OWED", 3, True, 0, 1)], f"{_wd_w!r}")


async def _wd_supply_tick(answers):
    """The supply half over one step whose write is answered ``answers`` in turn (None: a gate wrote nothing): the minutes that write."""
    held, wrote = _ca_pa.ArbiterState(), []
    left = list(answers)

    async def write(on):
        wrote.append(minute)
        if left.pop(0) == "owed":
            held.supply_told.sending(1.0)
    wiring = _step_pass.SupplyWiring(lambda: SimpleNamespace(entry_released=False), None, write, None)
    step = _WD_T0
    held.supply = (step - timedelta(minutes=15), False)
    with _BrSwap(_step_pass, step_supply=lambda *_a: True):
        for minute in range(6):
            await _step_pass._supply_half(held, wiring, step, step + timedelta(minutes=minute))
    return wrote


_wd_t = [_wd_run(_wd_supply_tick(a)) for a in (["sent"], ["owed", "owed", "sent"], ["owed", None])]
R.check("a supply write lost at a step boundary is sent again each minute until it arrives (D16-s2-02); null: one that arrived is not repeated",
        _wd_t == [[0], [0, 1, 2], [0, 1]], f"{_wd_t!r}")


async def _wd_tail():
    """The writers run per pass: a new step's, the same step's again while ``b`` owes, then a new step's."""
    held, ran, owes = _ca_pa.ArbiterState(), [], {"b"}

    def writer(name):
        async def write():
            ran[-1] += name
            return name in owes
        return write
    inputs, writers = (lambda: SimpleNamespace(entry_released=False)), [writer(n) for n in "abc"]

    async def tail():
        return await _step_pass.run_writers(held, inputs, writers)
    wiring, told = _step_pass.SupplyWiring(inputs, None, None, None, tail=tail), []
    with _BrSwap(_step_pass, step_gate=lambda *_a: True, in_step=lambda *_a: True):
        for minute in (0, 1, 2, 15):
            ran.append("")
            if minute == 2:
                owes.clear()
            await _step_pass._step_writes(held, wiring, _WD_T0 + timedelta(minutes=minute))
            told.append(held.step_pending)
    return ran, told


_wd_tl = _wd_run(_wd_tail())
R.check("the tick's run of a step again is the owing writer's alone, so what landed is not sent each minute; a new step runs them all",
        _wd_tl == (["abc", "b", "b", "abc"], [True, True, False, False]), f"{_wd_tl!r}")


async def _wd_fix(state, low=30, high=65, entity="number.sp"):
    """The set-point Fix button over an entity in ``state`` and range: (the flow's end, its reason, notice cleared)."""
    hass, _calls = _wd_hass({} if state is None else {entity: FakeState(state, attributes={"min": low, "max": high, "step": 1})})
    cleared, flow = [], _wd_rp.DhwSetpointRepairFlow()
    flow.hass, flow.data = hass, {"entity_id": entity, "target": 50.0, "value": 50.0}
    with _BrSwap(_wd_rp, clear_issue=lambda _h, issue: cleared.append(issue)):
        answer = await flow.async_step_confirm({})
    return answer["type"], answer.get("reason"), len(cleared)


_wd_fx = [_wd_run(_wd_fix(*s)) for s in (("45",), ("unavailable",), (None,), ("45.5", 45.2, 45.9), ("on", 0, 1, "switch.sp"))]
R.check("the set-point Fix button keeps its notice where the entity is away, missing or has no step in its range (D1-s3-03); null: one that took it, or that no service can set, clears it",
        _wd_fx == [("create_entry", None, 1)] + [("abort", "not_written", 0)] * 3 + [("create_entry", None, 1)], f"{_wd_fx!r}")


def _wd_loop():
    """A loop target that moves less than the tolerance: what the run and the record say before and after it lands."""
    held, rec = _ca_pa.ArbiterState(), _ca_pa.FeedbackRun(_WD_T0, 36.0, _WD_T0)
    held.feedback, held.written["space_setpoint"] = rec, (36.0, _WD_T0)
    _ca_pa._loop_landed(held, "space_setpoint", 36.1)  # not the loop's: nothing is booked
    _ca_pa._loop_due(held, rec, 36.1, 40.0)
    before = rec.sent_c, rec.prev_c, held.written["space_setpoint"][0], _ca_pa._value_due(held, "space_setpoint", held.written["space_setpoint"], 36.1)
    _ca_pa._loop_landed(held, "space_setpoint", 36.1)
    after = rec.sent_c, rec.prev_c, held.dropped.get("space_setpoint"), rec.due
    _ca_pa._loop_due(held, rec, 36.0, 40.0)
    return before, after, rec.due, _ca_pa._value_due(held, "dhw_setpoint", (36.0, _WD_T0), 36.0)


_wd_lp = _wd_loop()
R.check("a feedback target is due however small its move, and the run books it as sent only once it landed (D16-s2-75)",
        _wd_lp == ((None, None, 36.0, True), (36.1, 36.0, 36.0, None), None, False), f"{_wd_lp!r}")


async def _wd_numbers():
    """The valve's and the frequency's command through their owner, per case: (answer, warnings, lines told, calls) of each pass."""
    out = {}
    real_info = number_restore._LOGGER.info
    for name, passes, case in (
        ("lands", 2, {}), ("away", 1, {"state": "unavailable"}), ("raises", 2, {"fail": True}), ("not held", 3, {"drop": True}),
        ("no step in range", 1, {"attrs": {"min": 20.1, "max": 20.9, "step": 1.0}}), ("refused arm", 1, {"ours": False})):
        for what in ("valve", "freq"):
            entity, infos, said = f"number.{what}", [], []
            attrs = case.get("attrs", {"min": 15.0, "max": 80.0, "step": 1.0})
            hass, calls = _wd_hass({entity: FakeState(case.get("state", "20"), unit="°C" if what == "valve" else "Hz", attributes=attrs)},
                                   fail=lambda _d, bad=case.get("fail", False): bad, drop=case.get("drop", False))
            key = {"valve": "mixing_valve_write_entity", "freq": "compressor_freq_entity"}[what]
            entry = FakeEntry(data={key: entity, "mixing_valve_mode": "smart_write", "freq_control_mode": "control"})
            config = EntryConfig.from_mapping(entry.data)
            owner = _wd_mv.ValveTarget(0.1) if what == "valve" else freq_control.FrequencyWatchdog()

            async def arm(armed, ours=case.get("ours", True)):
                return await armed and ours
            number_restore._LOGGER.info = lambda *a, told=infos: told.append(a[0])
            try:
                with _WdClock() as clock, _WdLog() as rows:
                    for _ in range(passes):
                        said.append((await getattr(number_restore, {"valve": "command_valve", "freq": "command_frequency"}[what])(
                            hass, entry, config, owner, 24.0, arm)).name)
                        clock.on(minutes=5)
            finally:
                number_restore._LOGGER.info = real_info
            out[name, what] = said, len(rows), len(infos), len(calls)
    return out


_wd_n = _wd_run(_wd_numbers())
R.check("the valve's and the frequency's command: landed once and told once; owed where the entity is away or raises, told once; held where the step ended; a "
        "valve that never keeps its target is sent it once more and then told of",
        _wd_n == {("lands", "valve"): (["LANDED", "HELD"], 0, 1, 1), ("lands", "freq"): (["LANDED", "HELD"], 0, 1, 1),
                  ("away", "valve"): (["OWED"], 0, 0, 0), ("away", "freq"): (["OWED"], 0, 0, 0),
                  ("raises", "valve"): (["OWED", "OWED"], 1, 0, 2), ("raises", "freq"): (["OWED", "OWED"], 1, 0, 2),
                  ("not held", "valve"): (["LANDED", "LANDED", "HELD"], 1, 2, 2), ("not held", "freq"): (["LANDED", "HELD", "HELD"], 0, 1, 1),
                  ("no step in range", "valve"): (["OWED"], 1, 0, 0), ("no step in range", "freq"): (["HELD"], 0, 0, 0),
                  ("refused arm", "valve"): (["HELD"], 0, 0, 0), ("refused arm", "freq"): (["HELD"], 0, 0, 0)}, f"{_wd_n!r}")


async def _wd_valve_problem():
    """What the valve's latch says of a write no service takes, one that is away, and one that landed."""
    out = []
    for entity, state, attrs in (("sensor.v", "20", {}), ("number.v", "unavailable", {}), ("number.v", "20", {"min": 15.0, "max": 30.0, "step": 1.0})):
        hass, _calls = _wd_hass({entity: FakeState(state, unit="°C", attributes=attrs)})
        out.append(str(await number_restore._valve_write_problem(hass, entity, 21.0))[:11])
    return out


_wd_vp = _wd_run(_wd_valve_problem())
R.check("the valve's latch tells an entity no service can set from one that is away", _wd_vp == ["is a sensor", "is unavaila", "None"], f"{_wd_vp!r}")


def _wd_valve_near():
    """A target exactly ``epsilon_k`` from the last write is a new one."""
    valve, sent = _wd_mv.ValveTarget(0.5), []

    async def go():
        async def arm():
            return True

        async def send(value):
            sent.append(value)
        return [(await valve.command(t, arm, send)).name for t in (20.0, 20.25, 20.5)]
    return _wd_run(go()), sent


R.check("a valve target the write threshold away is written, one nearer is not", _wd_valve_near() == (["LANDED", "HELD", "LANDED"], [20.0, 20.5]), f"{_wd_valve_near()!r}")


async def _wd_night(low, high):
    """A night register's hour written to a range: (landed, the values sent)."""
    hass, calls = _wd_hass({"number.n": FakeState("2", attributes={"min": low, "max": high, "step": 1})})
    with _WdLog():
        landed = await pump_slots.send(hass, FakeEntry(), "night_start_hour", "number.n", 1)
    return landed, [c[2]["value"] for c in calls]


_wd_nt = [_wd_run(_wd_night(*case)) for case in ((0, 23), (1.2, 1.8))]
R.check("a night register whose range holds no step is sent nothing and is not recorded; null: one that holds the hour takes it",
        _wd_nt == [(True, [1]), (False, [])], f"{_wd_nt!r}")


async def _wd_slot(state, fail):
    """One arbiter slot written three times: what it is told, and the warnings."""
    hass, calls = _wd_hass({"select.m": FakeState(state, attributes={"options": ["Heating"]}), "number.s": FakeState(state, unit="°C", attributes={"min": 20, "max": 60, "step": 1})},
                           fail=lambda _d: fail)
    entry, out = FakeEntry(), []
    with _WdLog() as rows:
        for _ in range(3):
            out.append(await pump_slots.send(hass, entry, "space_setpoint", "number.s", 35.0))
    return out, len(calls), len(rows)


_wd_sl = [_wd_run(_wd_slot(*case)) for case in (("30", False), ("30", True), ("unavailable", False))]
R.check("an arbiter slot is written only where the call landed, and a slot that keeps failing is told once",
        _wd_sl == [([True] * 3, 3, 0), ([False] * 3, 3, 1), ([False] * 3, 0, 1)], f"{_wd_sl!r}")


async def _wd_write(value, fail, before=None):
    """``_write`` of the water set-point: (its answer, calls, the record's value, rows of the ledger)."""
    c = _rb_coord({"number.w": FakeState("30", unit="°C", attributes={"min": 20, "max": 60, "step": 1})}, space_setpoint_entity="number.w", space_setpoint_unit="flow",
                  pump_duty_mode="control")
    hass, calls = _wd_hass({"number.w": c.hass.states.get("number.w")}, fail=lambda _d: fail)
    c.hass.services.async_call = hass.services.async_call
    held = _ca_pa.state_for(c)
    if before is not None:
        held.written["space_setpoint"] = (before, _WD_T0)
    answer = await _ca_pa._write(c, c.arbiter_inputs(), "space_setpoint", value, _WD_T0 + timedelta(minutes=1))
    return answer, len(calls), (held.written.get("space_setpoint") or (None,))[0]


_wd_wr = [_wd_run(_wd_write(*case)) for case in ((35.0, False), (35.0, True), (None, False), (35.0, False, 35.0), (35.0, False, 30.0))]
R.check("the arbiter records a set-point once its call landed: one that raised is owed and unrecorded, one on record is not sent again",
        _wd_wr == [(True, 1, 35.0), (False, 1, None), (True, 0, None), (True, 0, 35.0), (True, 1, 35.0)], f"{_wd_wr!r}")


def _wd_not_held():
    """Four misses in a row of one slot, its values moving: the warnings; then one it held, and a new run."""
    held, hass = _ca_pa.ArbiterState(), FakeHass()
    inp = SimpleNamespace(hass=hass, entry_id="e")
    told = []
    with _BrSwap(_ca_pa.issues, create_issue=lambda *_a, **_k: told.append(1)), _WdLog() as rows:
        for n in range(1, 5):
            held.misses["space_setpoint"] = n
            _ca_pa._not_held(inp, held, "space_setpoint", {"entity": "number.w", "observed": str(n), "value": "35"}, _WD_T0) if n > 1 else None
    return len(rows), len(told)


R.check("a set-point the pump does not hold is warned of once in a run of misses, whatever it reads meanwhile (D10-s1-01); the repair follows each",
        _wd_not_held() == (1, 3), f"{_wd_not_held()!r}")


async def _wd_coord_owes(state, refuses=None, **without):
    """What the coordinator's frequency and pump writers answer the tail for entities in ``state``, and whether the write is stamped; ``refuses`` raises."""
    c = _rb_coord({"number.f": FakeState(state, unit="Hz", attributes={"min": 20, "max": 100, "step": 1}), "switch.v": FakeState(state), "switch.s": FakeState(state)},
                  compressor_freq_entity="number.f", freq_control_mode="control", **{"vvc_pump_entity": "switch.v", "space_circulation_pump_entity": "switch.s", **without})
    for hz in range(20, 101, 4):
        for _ in range(40):
            learners_of(c).freq_map.observe(float(hz), hz / 20.0, 20.0, 100.0)
    c._current_action = {"mode": "eco", "power": 2.5, "dhw_power": 0.0, "heat_pump_on": True}
    c._plan_is_stale = lambda *_a, **_k: False
    c._freq_last_write = None
    real = c.hass.services.async_call

    async def call(domain, service, data=None, **kw):
        if data["entity_id"] == refuses:
            raise RuntimeError("the pump did not answer")
        return await real(domain, service, data, **kw)
    c.hass.services.async_call = call
    with _BrSwap(_ca_pa, in_step=lambda *_a: True), _WdLog():
        pumps, freq = await c._async_drive_pumps(), await c._command_frequency()
    return pumps, freq, c._freq_last_write is not None, sorted(d["entity_id"] for _, s, d in c.hass.services.calls)


_wd_ow = [_wd_run(_wd_coord_owes(s)) for s in ("off", "unavailable")]
_wd_ow += [_wd_run(_wd_coord_owes("unknown")), _wd_run(_wd_coord_owes("unavailable", vvc_pump_entity=None))]
_wd_rf = [_wd_run(_wd_coord_owes("off", refuses)) for refuses in ("switch.v", "switch.s")]
R.check("with both pumps set up, one that refuses is owed though the other took its command, whichever it is",
        _wd_rf == [(True, False, True, ["number.f", took]) for took in ("switch.s", "switch.v")], f"{_wd_rf!r}")
R.check("the frequency and the circulation pumps owe the tick what an entity that is away did not take; null: one that took it owes nothing and is stamped",
        _wd_ow == [(False, False, True, ["number.f", "switch.s", "switch.v"]), (True, True, False, []), (False, False, True, ["number.f", "switch.s", "switch.v"]),
                   (True, True, False, [])], f"{_wd_ow!r}")


async def _wd_pump_refused(busy):
    """A pump command while its restore is in flight, and one with no pump set up."""
    hass, calls = _wd_hass({"switch.p": FakeState("off")})
    key, entry = "vvc_pump_entity", FakeEntry(data={"vvc_pump_entity": "switch.p"})
    if busy:
        (await _hc_or._armed_record(hass, entry)).busy.add(_wd_ci.DHW)
    return (await _wd_ci.command(hass, entry, {key: "switch.p"}, _wd_ci.DHW, True, "t")).name, \
        (await _wd_ci.command(hass, entry, {}, _wd_ci.DHW, True, "t")).name, len(calls)


_wd_pr = [_wd_run(_wd_pump_refused(b)) for b in (True, False)]
R.check("a pump command is held, not owed, while its restore is in flight and where no pump is set up",
        _wd_pr == [("HELD", "HELD", 0), ("LANDED", "HELD", 1)], f"{_wd_pr!r}")
_wd_pn = [_wd_run(_wd_pump(p, k, drop=True, passes=4)) for p, k in _WD_PUMPS]
R.check("a circulation pump that never keeps its command is told twice, then warned of once",
        all(p[:3] == (["LANDED", "LANDED", "HELD", "HELD"], 2, 1) for p in _wd_pn), f"{_wd_pn!r}")


def _wd_day():
    """Six resends, then one exactly 24 h after the first and one just past it."""
    held, out = _wr.Standing(), []
    for hours in (24.0, 24.001):
        held.note(1.0, 0.0, 0.0)
        held.resent.clear()
        held.resent.extend([3600.0] + [7200.0] * 5)
        held.misses, held.written_at = 0, 7200.0
        out.append(held.resend(None, 0.0, 0.25, 3600.0 + hours * 3600.0))
    return out


R.check("a day's bound of resends looks back exactly 24 h", _wd_day() == [False, True], f"{_wd_day()!r}")


async def _wd_curve_call(fail, state="0", fault=False):
    """A stored curve value whose call raises or which the entity left before it: (answer, the day's count, the entity's write flag)."""
    c = _wd_curve_coord("°C", 0.0, "persistent")
    c.hass.states.get("number.c").state = state
    hass, calls = _wd_hass({"number.c": c.hass.states.get("number.c")}, fail=lambda _d: fail)
    c.hass.services.async_call = hass.services.async_call
    with _BrSwap(_hc_mod.fault_hold, holding=lambda *_a, **_k: fault):
        sent = await _hc_mod.publish(c.hass, c.entry, c.effective_config, 2, {})
        again = await _hc_mod.publish(c.hass, c.entry, c.effective_config, 2, {})
    return sent.name, again.name, len(calls), _hc_or.consumer_state(c.entry, _hc_mod.CONSUMER).get("count")


_wd_cc = [_wd_run(_wd_curve_call(*case)) for case in ((False,), (True,), (False, "unavailable"), (False, "0", True))]
R.check("a stored curve write that raised keeps its dwell and its place in the day's count, as it may have arrived; one never called keeps neither; a fault holds it",
        _wd_cc == [("LANDED", "LANDED", 1, 1), ("OWED", "LANDED", 1, 1), ("OWED", "OWED", 0, None), ("HELD", "HELD", 0, None)], f"{_wd_cc!r}")


async def _wd_offset_lost(fails=()):
    """An offset the entity lost: the calls of four publishes ten minutes apart; publish n in ``fails`` raises, -n is not armed."""
    c, clock, calls = _wd_curve_coord("K", 0, "offset"), [0.0], []
    real, arm = c.hass.services.async_call, _hc_or.async_arm

    async def call(*args, **kw):
        await real(*args, **kw)
        if len(calls) in fails:
            raise RuntimeError("the device did not answer")

    async def refused(*args):
        return -len(calls) not in fails and await arm(*args)
    c.hass.services.async_call = call
    with _BrSwap(_hc_mod, time=SimpleNamespace(monotonic=lambda: clock[0])), _BrSwap(_hc_or, async_arm=refused), _WdLog():
        for _ in range(4):
            await _hc_mod.publish(c.hass, c.entry, c.effective_config, 2, {})
            calls.append(len(c.hass.services.calls))
            c.hass.states.get("number.c").state = "0"
            clock[0] += 600.0
    return calls


R.check("an offset the entity lost is sent once more and then left for six hours; a resend that raised or was not armed is no miss and is sent again next", (_wd_ol := [_wd_run(_wd_offset_lost(f)) for f in ((), (1,), (-1,))])
        == [[1, 2, 2, 2], [1, 2, 3, 3], [1, 1, 2, 2]], f"{_wd_ol!r}")


def _wd_half_gone():
    """A supply write owed while the plan says nothing of the step: the action's command is sent, and an action that says nothing ends it."""
    out = []
    for action in (True, None):
        held, wrote = _ca_pa.ArbiterState(), []
        held.supply = (_WD_T0, True)
        held.supply_told.sending(1.0)

        async def write(on, wrote=wrote):
            wrote.append(on)
        wiring = _step_pass.SupplyWiring(lambda: SimpleNamespace(entry_released=False), None, write, None)
        with _BrSwap(_step_pass, step_supply=lambda *_a: None, _action_supply=lambda *_a, action=action: action):
            _wd_run(_step_pass._supply_half(held, wiring, _WD_T0, _WD_T0))
        out.append((wrote, held.supply_owed))
    return out


R.check("an owed supply write the plan does not speak for takes the action's command, and dies where there is none",
        _wd_half_gone() == [([True], False), ([], False)], f"{_wd_half_gone()!r}")


async def _wd_recuts():
    """Over four minutes of one step whose tail owes: how often the action is cut again."""
    held, cuts = _ca_pa.ArbiterState(), []

    async def tail():
        return True
    wiring = _step_pass.SupplyWiring(lambda: SimpleNamespace(entry_released=False), None, None, None, recut=lambda: cuts.append(1), tail=tail)
    with _BrSwap(_step_pass, step_gate=lambda *_a: True):
        for minute in range(4):
            await _step_pass._step_writes(held, wiring, _WD_T0 + timedelta(minutes=minute))
    return len(cuts)


R.check("a step's action is cut once, not with each minute its tail owes", (_wd_rc := _wd_run(_wd_recuts())) == 1, f"{_wd_rc!r}")


async def _wd_bound():
    """One entity and one topic whose calls raise, and an entity that is away: what each is owed after n failures, and a day later."""
    hass, _calls = _wd_hass({"switch.a": FakeState("on"), "switch.b": FakeState("unavailable")}, fail=lambda _d: True)
    out = {"entity": [], "topic": [], "away": []}
    sends = {"entity": ("switch", "turn_off", {"entity_id": "switch.a"}), "topic": ("mqtt", "publish", {"topic": "t"}), "away": ("switch", "turn_off", {"entity_id": "switch.b"})}
    with _WdClock() as clock, _WdLog():
        for _ in range(17):
            for name, call in sends.items():
                out[name].append((await _wd.send_command(hass, *call, owner=hass, key=name, text="%s")).name)
            clock.on(minutes=1)
        last = [_wd.owed(hass, "switch.a").name, _wd.owed(hass, None, "switch.b").name, _wd.owed(hass, "switch.b", "t").name]
        clock.on(hours=23, minutes=44)  # 24 h to the second failure: the first has left the day
        last.append(_wd.owed(hass, "switch.a").name)
        clock.on(minutes=1)
        last.append(_wd.owed(hass, "switch.a").name)
    return [(v.count("OWED"), v[-1]) for v in out.values()], last


_wd_bd = _wd_run(_wd_bound())
R.check("a call that raises is owed to the next minute 15 times in 24 h and is then the next step's; an entity that is away costs no call and stays owed",
        _wd_bd == ([(15, "HELD"), (15, "HELD"), (17, "OWED")], ["HELD", "OWED", "HELD", "HELD", "OWED"]), f"{_wd_bd!r}")


async def _wd_spent():
    """With the day's retries spent, what each writer whose call raises answers, and the curve's day count."""
    hass, calls = _wd_hass({e: FakeState(v, attributes={"min": 15, "max": 80, "step": 1}) for e, v in
                            (("switch.hp", "on"), ("number.valve", "20"), ("number.freq", "20"), ("number.c", "0"))}, fail=lambda _d: True)
    c = _wd_curve_coord("K", 0, "offset", heat_pump_switch_entity="switch.hp", mixing_valve_write_entity="number.valve", compressor_freq_entity="number.freq")
    c.hass.services.async_call = hass.services.async_call

    async def arm(armed):
        return await armed
    for entity in ("switch.hp", "number.valve", "number.freq"):
        c.hass.states.set(entity, hass.states.get(entity))

    async def each():
        return [(await _ca_pa.switch_supply(c.hass, c.entry, c.effective_config, "switch.hp", False, "t")).name,
                (await number_restore.command_valve(c.hass, c.entry, c._config, _wd_mv.ValveTarget(0.1), 24.0, arm)).name,
                (await number_restore.command_frequency(c.hass, c.entry, c._config, freq_control.FrequencyWatchdog(), 50.0, arm)).name,
                (await _hc_mod.publish(c.hass, c.entry, c.effective_config, 2, {})).name]
    with _WdLog():
        first = await each()
        for entity in ("switch.hp", "number.valve", "number.freq", "number.c"):
            _wd._raised(c.hass, entity).extend([_wd.time.time()] * 15)
        return first, await each(), len(_hc_mod.state_for(c.entry).writes)


_wd_sp = _wd_run(_wd_spent())
R.check("the power switch, the valve, the frequency and the curve are owed a call that raised, and no more once the day's retries are spent; the curve's day "
        "counts none of them, so a fault refuses no later write",
        _wd_sp == (["OWED"] * 4, ["HELD"] * 4, 0), f"{_wd_sp!r}")


async def _wd_drift():
    """A valve that falls back after every write while the target alternates inside the write threshold, for a day of steps: the values sent."""
    valve, sent = _wd_mv.ValveTarget(0.25), []

    async def arm():
        return True

    async def send(value):
        sent.append(value)
    for step in range(96):
        await valve.command(22.0 + 0.1 * (step % 2), arm, send, None, None, 21.0, step * 900.0)
    return sent, valve.standing.misses


_wd_df = _wd_run(_wd_drift())
R.check("a valve that loses each write is sent its standing value within the day's bound, whatever the plan moves inside the write threshold",
        _wd_df == ([22.0] * 5, 2), f"{_wd_df!r}")


async def _wd_who(entity, case):
    """One output through its owner for a day of steps, its entity changed as ``case`` tells: (writes after the first, the listeners before and
    after the unload). The change comes at minute 50, or with the write itself for a command that is lost."""
    climate, pump = entity.startswith("climate."), entity == "switch.p"
    attrs = {"min_temp": 15, "max_temp": 45, "target_temp_step": 0.5, "temperature": 21} if climate else {} if pump else {"min": 15, "max": 45, "step": 0.5}
    old, default, hand = ("off",) * 3 if pump else (21, 18, 30)
    hass, entry = FakeHass({entity: FakeState("heat" if climate else str(old), unit="°C", attributes=dict(attrs))}), FakeEntry(data={"vvc_pump_entity": "switch.p"})
    hc_storage._reset_store_disk()
    valve, calls = _wd_mv.ValveTarget(0.1), []

    def put(value, who=None, **more):
        was = hass.states.get(entity)
        now = FakeState("unavailable" if value is None else "heat" if climate else str(value), unit="°C", attributes={
            **attrs, **({"temperature": value} if climate and value is not None else {}), **more})
        now.context = SimpleNamespace(user_id=who)
        hass.states.set(entity, now)
        for ids, heard in list(getattr(hass, "state_listeners", None) or []):
            if entity in ids:
                heard(SimpleNamespace(data={"entity_id": entity, "old_state": was, "new_state": now}))

    async def call(_domain, service, data=None, **_kw):
        calls.append(service)
        if case != "lost" or len(calls) > 1:
            put(service[5:] if pump else data.get("temperature", data.get("value")))
    hass.services.async_call = call

    async def arm(armed):
        return await armed
    with _WdClock() as clock:
        for minute in range(0, 24 * 60, 5):
            if minute == 10 and case == "soon":
                put(old)
            if case == "blip" and minute in (50, 55, 65):
                put({50: None, 55: "on" if pump else 24, 65: hand}[minute])
            if minute == 50 and case.startswith("cut"):
                put(None)
            elif minute == 50 and case in ("before", "hand", "person", "touch"):
                shown = "on" if pump else 24
                put({"before": old, "hand": hand, "person": old, "touch": shown}[case], "u" if case in ("person", "touch") else None, fan=1)
            if minute == 55 and case.startswith("cut"):
                put(default if case == "cut default" else old)
            elif minute == 55 and case == "touch":
                put(old)
            elif minute == 55 and case == "person":
                put(old, room=20.1)
            if minute % 15 == 0:
                if pump:
                    await _wd_ci.command(hass, entry, {"vvc_pump_entity": entity}, _wd_ci.DHW, True, "t")
                else:
                    await number_restore.command_valve(hass, entry, EntryConfig.from_mapping({"mixing_valve_write_entity": entity}), valve, 24.0, arm)
            clock.on(minutes=5)
    listening = len(hass.state_listeners)
    for end in entry._on_unload:
        end()
    return len(calls) - 1, listening, len(hass.state_listeners)


_WD_CASES = ("none", "lost", "cut old", "cut default", "before", "hand", "person", "touch", "soon", "blip")
_wd_wh = {e: [_wd_run(_wd_who(e, c)) for c in _WD_CASES] for e in ("climate.v", "switch.p", "number.v")}
R.check("a thermostat and a pump are sent a command again that never arrived, and one lost to a power cut, back with the old value or the default; what is undone "
        "or set there by hand later, before the next step or after a short dropout too, is left alone, whoever did it; null: nothing is sent where nothing changed; one listener, gone with the entry",
        all(_wd_wh[e] == [(n, 1, 0) for n in (0, 1, 1, 1, 0, 0, 0, 0, 0, 0)] for e in ("climate.v", "switch.p")), f"{_wd_wh!r}")
R.check("a valve behind a number is sent its target again after each of these, and where it reads the value from before the write; another value set by hand, "
        "and a signed-in person's, are left alone",
        _wd_wh["number.v"] == [(n, 1, 0) for n in (0, 1, 1, 1, 1, 0, 0, 1, 1, 0)], f"{_wd_wh!r}")


async def _wd_between(what, how, changes, want=lambda _minute: True, minutes=6):
    """One output told its value at minute 0 and asked again each minute, as the tick does: the minutes it was called.

    ``how(minute)`` is what a call does: ``raise``, ``arrive`` and raise, ``late`` (raise, and arrive ahead of the next
    minute), ``unread`` (raise, and the entity reads unknown), ``slow`` (no raise, shown two minutes later) or None, it
    lands. ``changes``: minute -> (the state shown ahead of that minute's pass, the user who set it); ``want``: what it is told."""
    entity = {"switch": "switch.hp", "pump": "switch.p", "valve": "number.v"}[what]
    old, told = ("21", "24.2") if what == "valve" else ("off", "on")  # a valve that shows a command on its own step
    c = _rb_coord({entity: FakeState(old, unit="°C", attributes={"min": 15, "max": 45, "step": 0.5})}, **{
        {"switch": "heat_pump_switch_entity", "pump": "vvc_pump_entity", "valve": "mixing_valve_write_entity"}[what]: entity})
    c.entry.runtime_data = c
    hc_storage._reset_store_disk()
    valve, late, calls = _wd_mv.ValveTarget(0.1), [], []

    def put(value, who=None):
        was = c.hass.states.get(entity)
        c.hass.states.set(entity, now := FakeState(value, unit="°C", attributes=dict(was.attributes)))
        now.context = SimpleNamespace(user_id=who)
        for ids, heard in list(getattr(c.hass, "state_listeners", None) or []):
            if entity in ids:
                heard(SimpleNamespace(data={"entity_id": entity, "old_state": was, "new_state": now}))

    async def call(_domain, _service, _data=None, **_kw):
        calls.append(minute)
        does = how(minute)
        if does in (None, "arrive", "unread"):
            put("unknown" if does == "unread" else told if want(minute) else old)
        if does in ("late", "slow"):
            late.append((minute + (2 if does == "slow" else 1), told if want(minute) else old))
        if does not in (None, "slow"):
            raise RuntimeError("the device did not answer in time")
    c.hass.services.async_call = call

    async def arm(armed):
        return await armed

    async def write(on):
        await _ca_pa.write_supply(c, entity, on, "plan")
    held = _ca_pa.state_for(c)
    wiring = _step_pass.SupplyWiring(lambda: SimpleNamespace(entry_released=False), None, write, None)
    with _WdClock() as clock, _WdLog(), _BrSwap(_step_pass, step_supply=lambda *_a: True):
        held.supply = (_WD_T0 - timedelta(minutes=15), False)
        for minute in range(minutes):
            while late and late[0][0] == minute:
                put(late.pop(0)[1])
            if minute in changes:
                put(*changes[minute])
            if what == "switch":
                await _step_pass._supply_half(held, wiring, _WD_T0, clock.now)
            elif what == "pump":
                await _wd_ci.command(c.hass, c.entry, c.effective_config, _wd_ci.DHW, want(minute), "t")
            else:
                await number_restore.command_valve(c.hass, c.entry, EntryConfig.from_mapping(c.effective_config), valve, 24.0 if want(minute) else 21.0, arm)
            clock.on(minutes=1)
    return calls


def _wd_betweens(what):
    """:func:`_wd_between`'s rows for one output."""
    old, by_hand = ("21", "30") if what == "valve" else ("off", "off")
    return {name: _wd_run(_wd_between(what, how, changes)) for name, how, changes in (
        ("raised and arrived, a person at 2", lambda _m: "arrive", {2: (by_hand, "u")}),
        ("raised and arrived, back by itself at 3", lambda _m: "arrive", {3: (by_hand, None)}),
        ("raised, arrived before the next minute, a person then", lambda _m: "late", {1: (by_hand, "u")}),
        ("raised, arrived before the next minute", lambda _m: "late", {}),
        ("raised, reads unknown, a person at 3", lambda _m: "unread", {3: (by_hand, "u")}),
        ("refused to 2", lambda m: "raise" if m < 3 else None, {}),
        ("refused, then away and back", lambda m: "raise" if m < 1 else None, {1: ("unavailable", None), 2: (old, None)}),
        ("landed, shown two minutes later", lambda _m: "slow", {}), ("landed, a person at 2", lambda _m: None, {2: (by_hand, "u")}))}


_wd_bw = {what: _wd_betweens(what) for what in ("switch", "pump", "valve")}
R.check("a command that raised and arrived, at once or before the next minute, is not sent again over what a person or the device does next, by the power switch, a pump "
        "or a valve; an entity that reads unknown is told again until a person sets it; null: one refused, or away meanwhile, is told until it lands",
        all(list(rows.values()) == [[0], [0], [0], [0], [0, 1, 2], [0, 1, 2, 3], [0, 2], [0], [0]] for rows in _wd_bw.values()), f"{_wd_bw!r}")



async def _wd_supply_again(shown, slow):
    """The power switch told on while it shows ``shown``: whether the minute tick owes it with the call under way, and once the call raised."""
    c = _rb_coord({"switch.hp": FakeState(shown)}, heat_pump_switch_entity="switch.hp")
    c.entry.runtime_data = c
    hc_storage._reset_store_disk()
    held, ends = _ca_pa.state_for(c), _asyncio.Event()

    async def call(*_args, **_kw):
        if slow:
            await ends.wait()
        raise RuntimeError("the device did not answer in time")
    c.hass.services.async_call = call
    with _WdClock(), _WdLog():
        asks = _asyncio.ensure_future(_ca_pa.write_supply(c, "switch.hp", True, "plan"))
        await _asyncio.sleep(0.05)
        meanwhile = held.supply_owed
        ends.set()
        await asks
    return meanwhile, held.supply_owed


_wd_sa = {name: _wd_run(_wd_supply_again(*house)) for name, house in (("off", ("off", False)), ("shown", ("on", False)), ("under way", ("off", True)))}
R.check("the cycle's command to a power switch that shows it already is not owed where the call raises, so nobody's change after it is undone within the minute; "
        "null: one that does not show it is", (_wd_sa["shown"][1], _wd_sa["off"][1]) == (False, True), f"{_wd_sa!r}")
R.check("a call to the power switch that has not returned yet is not owed, so the minute tick sends no second one beside it; it is owed once it raised",
        _wd_sa["under way"] == (False, True), f"{_wd_sa!r}")

# Told its old value, then another that is lost, then the old one again: the lost command is over, whoever sets it next.
_wd_un = [_wd_run(_wd_between(what, lambda m: "raise" if m == 1 else "slow", {3: (value, "u")}, lambda m: m == 1)) for what, value in (("pump", "on"), ("valve", "24"))]
R.check("a lost command the plan took back is over: a person who sets that value later keeps it", _wd_un == [[0, 1]] * 2, f"{_wd_un!r}")


def _wd_sending(before, after, person):
    """A command for 24 to an entity that read 21, which then changes from ``before`` to ``after``: (still asked for, written, theirs)."""
    told = _wr.Standing()
    told.sending(24.0, 21.0, by_hand=True)
    told.saw(before, after, person, after is None, 0.25, 0.0)
    return told.asked is not None, told.written, told.written and told.theirs


_wd_as = [_wd_sending(*case) for case in ((21.0, 24.0, False), (21.0, 22.0, True), (21.0, 22.0, False), (21.0, None, True), (21.0, 21.0, True), (None, 21.0, False))]
R.check("a command on its way has arrived once the entity shows it and is over where a person sets another value; null: a value nobody signed for, one that "
        "is gone and a change that leaves the value leave it asked for",
        _wd_as == [(False, 24.0, False), (False, 24.0, True)] + [(True, None, None)] * 4, f"{_wd_as!r}")


async def _wd_heard(entity, *states):
    """What the record of an entity that is on or off shows once it was told on and went through ``states``."""
    c, told = _rb_coord({entity: FakeState(states[0])}), _wr.Standing()
    c.hass.state_listeners = []
    told.sending(1.0)
    _hc_or.watch_switch(c.hass, c.entry, entity, lambda: told)
    for old, new in zip(states, states[1:]):
        for ids, heard in c.hass.state_listeners:
            heard(SimpleNamespace(data={"entity_id": ids[0], "old_state": FakeState(old), "new_state": FakeState(new)}))
    return told.written


_wd_hd = [_wd_run(_wd_heard(*case)) for case in (("switch.p", "off", "on"), ("climate.p", "off", "fan_only"), ("switch.p", "on", "off"), ("climate.p", "heat", "off"), ("switch.p", "off", "unknown"))]
R.check("a switch and a climate entity are heard to have taken an on; null: one that goes off or unknown has not", _wd_hd == [1.0, 1.0, None, None, None], f"{_wd_hd!r}")


async def _wd_reads(write, entity, state):
    """What ``write`` answers where its call raises and the entity then shows ``state``."""
    hass = FakeHass(states={entity: FakeState("20", unit="°C", attributes={"step": 0.5})})

    async def call(*_a, **_kw):
        hass.states.set(entity, state)
        raise RuntimeError("the device did not answer in time")
    hass.services.async_call = call
    try:
        return (await write(hass)).name
    except RuntimeError:
        return "raised"


_wd_rd = [_wd_run(_wd_reads(lambda h, e=entity: _wd_in.write_setpoint(h, e, 24.0), entity, FakeState(state, attributes={"step": 0.5, "target_temp_step": 0.5, **attrs})))
          for entity, state, attrs in (("number.v", "24", {}), ("number.v", "24.25", {}), ("number.v", "24.3", {}), ("number.v", "unknown", {}),
                                       ("climate.v", "heat", {"temperature": 24.0}), ("climate.v", "heat", {"temperature": 20.0}), ("climate.v", "heat", {}))]
_wd_rd += [_wd_run(_wd_reads(lambda h: _wd_ci._send(h, "switch.p", 1.0), "switch.p", FakeState(state))) for state in ("on", "off")]
R.check("a set-point or a pump's restore whose call raised landed where the entity shows it, within half a step; null: any other reading, or none, raises",
        _wd_rd == ["LANDED", "LANDED", "raised", "raised", "LANDED", "raised", "raised", "LANDED", "raised"], f"{_wd_rd!r}")


async def _wd_cut(fail, spent=0, late=False, on_for=120, cut_at=None):
    """Three warm readings 15 minutes apart on a pump that runs: (calls, cuts counted, the cut booked, what held the last reading back). ``late``:
    the off arrives and the call raises all the same; ``on_for``: the minutes the switch has read on at the second reading and the third;
    ``cut_at``: an earlier cycle's cut."""
    c = _rb_coord({"switch.hp": FakeState("on", last_updated=_WD_T0 - timedelta(hours=2)), "sensor.room": FakeState("23.0", unit="°C")},
                  heat_pump_switch_entity="switch.hp", indoor_temp_entity="sensor.room")
    calls, spawned = [], []

    async def call(_domain, service, _data=None, **_kw):
        calls.append(service)
        if late or not fail:
            c.hass.states.get("switch.hp").state = "off"
        if fail:
            raise RuntimeError("the device did not answer")
    c.hass.services.async_call = call
    _wd._raised(c.hass, "switch.hp").extend([_wd.time.time()] * spent)
    held = early_cutoff.CutoffState(cycle_end=_WD_T0 + timedelta(hours=1), cut_at=cut_at)
    wiring = early_cutoff.CutoffInputs(c.arbiter_inputs, None, c.entry, lambda job, **_kw: spawned.append(job), lambda: False)
    with _WdClock() as clock, _WdLog(), _BrSwap(early_cutoff, _exempt=lambda *_a, **_k: None, switch_age=lambda *_a: timedelta(minutes=on_for if calls else 120),
                                                threshold=lambda *_a: 21.0, _other_zone_cold=lambda *_a: False):
        for _ in range(3):
            early_cutoff.on_room_event(held, wiring, SimpleNamespace(data={"new_state": FakeState("23.0", unit="°C")}))
            while spawned:
                await spawned.pop()
            clock.on(minutes=15)
    return len(calls), held.count, held.cut_this_cycle, held.last_held


_wd_cu = [_wd_run(_wd_cut(*case)) for case in ((False,), (True,), (True, 0, True), (True, 15), (True, 0, False, 14), (True, 0, False, 15), (False, 0, False, 120, _WD_T0 - timedelta(hours=3)))]
R.check("an early cut-off the switch did not hear is sent again at each warm reading and counted once; null: one that arrived, its call raised or not, "
        "one past the day's retries and one switched on again since stay one call; every one stays booked for the learners",
        _wd_cu == [(1, 1, True, "already_cut"), (3, 1, True, None)] + [(1, 1, True, "already_cut")] * 3 + [(3, 1, True, None), (1, 1, True, "already_cut")], f"{_wd_cu!r}")


R.section("Heating the frost hold began is no leg of the plan (#5079)")


def _fl_modes(phases):
    """Every mode written, as (minute, mode). Hot water runs from minute 0; each of ``phases`` starts at its minute.
    A phase is a plan's duties, one per quarter, or ``"frost"`` (an idle plan, frost hold) or ``"boost"`` (idle, a person's heating)."""
    coord = _PaCoord(_PA_TUYA, duties="dddd")
    _fl_config(coord, {"mode_leg_heat_min_minutes": 10, "mode_leg_dhw_min_minutes": 10})
    out = []
    for m in range(45):
        if m in phases:
            what, at = phases[m], _PA_T0 + timedelta(minutes=m)
            coord._optimization_result = _pa_result("----" if what in ("frost", "boost") else what)
            _pa.state_for(coord).frost_holding = what == "frost"
            _fl_boost.held_for(coord).set("space", what == "boost", at)
        _pa_run(coord, m)
        for _d, _sv, data in coord.hass.services.calls:
            coord.device(data["entity_id"], str(data.get("option", data.get("value"))))
            if "option" in data:
                out.append((m, {"Heating": "heat", "DHW (Hot Water)": "dhw"}.get(data["option"], data["option"])))
        coord.hass.services.calls.clear()
    return out


from harness import with_config as _fl_config  # noqa: E402
from heatpump_optimizer import boost as _fl_boost  # noqa: E402
from plants import _pa_result  # noqa: E402

_fl_frost = {
    "hot water planned in the hold's fifth minute": _fl_modes({10: "frost", 15: "dddd"}),
    "and again in the next": _fl_modes({10: "frost", 15: "dddd", 26: "frost", 31: "dddd"}),
    "after an idle step the hold has left": _fl_modes({10: "frost", 13: "----", 15: "dddd"}),
}
R.check(
    "#5079: hot water planned over heating the frost hold began is written at once, each time, and after the hold ends; the hold itself "
    "writes Heating at its first pass, as before",
    _fl_frost == {
        "hot water planned in the hold's fifth minute": [(0, "dhw"), (10, "heat"), (15, "dhw")],
        "and again in the next": [(0, "dhw"), (10, "heat"), (15, "dhw"), (26, "heat"), (31, "dhw")],
        "after an idle step the hold has left": [(0, "dhw"), (10, "heat"), (15, "dhw")]},
    f"{_fl_frost}",
)
_fl_kept = {
    "no frost": _fl_modes({10: "ssss", 15: "dddd"}),
    "no frost, hot water a minute later": _fl_modes({10: "ssss", 11: "dddd"}),
    "the plan heats after the hold": _fl_modes({10: "frost", 13: "ssss", 15: "dddd"}),
    "a person heats after the hold": _fl_modes({10: "frost", 13: "boost", 15: "dddd"}),
    "the hold over the plan's heating": _fl_modes({10: "ssss", 12: "frost", 15: "dddd"}),
}
R.check(
    "#5079 null: a heating leg the plan or a person asked for keeps its ten minutes, in frost and without",
    set(map(tuple, _fl_kept.values())) == {((0, "dhw"), (10, "heat"), (20, "dhw"))}, f"{_fl_kept}",
)

from heatpump_optimizer import boost as _rb_boost  # noqa: E402

# A crash runs no unload and no stop job: the store still names the switch the last run put off, and the next run gives it
# back only if something runs before a plan does. ``_cr_scn`` is two runs over one store and one set of states.
async def _cr_scn(meets, at=(89, 91), *, cut=True, off=True, unload=False, ahead=0, unavailable=False, boosted=False, mode=None):
    """A run that starts after a crash and ``meets`` a fault: "solve fails", "solve hangs", "read hangs", "read fails" or "plan".
    Returns the switch at each minute of ``at``, its writes, the arbiter's passes, and the ticks armed by the setup and left."""
    _ca_dt.freeze(_R11AR_T0)
    hass, last, coord, _landed = await _lc_setup()
    if mode:  # chosen, and the crash came before a cycle carried it out
        coord._mode = mode
        await coord._async_save_accuracy()
    if boosted:
        await _rb_boost.set_channel(coord, "space", True, refresh=False, duration=timedelta(hours=5))
    if cut:
        await _lc_cut(hass, last, coord)
    if off:
        hass.states.set("switch.hp", FakeState("off"))
    if unload:
        await _lc_unload(hass, last)
        hass.states.set("switch.hp", FakeState("off"))  # a person's, after the unload
    entry, never = FakeEntry(entry_id=last.entry_id, data=dict(last.data)), _asyncio.Event()
    hass.config_entries.entries.clear()
    clock, ticks, passes, runs, seen = {"m": 0.0}, [], [], [], []
    writes, real, restore = [], hass.services.async_call, _rb_boost.restore

    async def _call(domain, service, payload=None, **kw):
        if "switch.hp" in str((payload or {}).get("entity_id")):
            writes.append((clock["m"], service))
        return await real(domain, service, payload, **kw)

    async def _read(self):
        if meets == "read hangs":
            await never.wait()
        if meets == "read fails":
            raise _lc_cm.UpdateFailed("no price")
        return {}

    async def _solve(self):
        if meets == "solve hangs":
            await never.wait()
        if meets == "solve fails":
            raise _lc_cm.UpdateFailed("no plan")
        self._optimization_result, self._last_optimization = _r11ar_plan("-" * 24), _ca_dt.now()
        self._cut_action()

    async def _late(_coord):  # a store read takes the executor's time
        await _asyncio.sleep(0.02)
        await restore(_coord)

    async def _pass(_coord, now=None):
        passes.append(clock["m"] if _rb_boost.space_boost_active(_coord) == boosted else -1)

    def _every(_hass, action, _each, **_kw):
        ticks.append(action)
        return lambda: ticks.remove(action)

    async def _go(coro):
        runs.append(_asyncio.ensure_future(coro))
        await _asyncio.wait(runs[-1:], timeout=0.3)

    async def _start():
        try:
            await _rb_setup(_rb_integ, hass, entry)
        except _lc_cm.ConfigEntryNotReady:
            pass

    hass.services.async_call = _call
    co = _lc_cm.HeatPumpOptimizerCoordinator
    with _lc_mock.patch.object(_rb_or, "time", SimpleNamespace(monotonic=lambda: clock["m"] * 60.0), create=True), \
            _lc_mock.patch.object(_rb_or, "async_track_time_interval", _every, create=True), _lc_mock.patch.object(_ca_pa, "apply", _pass), \
            _lc_mock.patch.object(_rb_boost, "restore", _late), \
            _lc_mock.patch.object(co, "_async_first_refresh_light", _read), _lc_mock.patch.object(co, "async_run_optimization", _solve):
        if unavailable:
            hass.states.set("switch.hp", FakeState("unavailable"))
        await _go(_start())
        armed = len(ticks)
        for clock["m"] in at:
            _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=clock["m"] + ahead))
            _rb_prices(hass)
            if unavailable:
                hass.states.set("switch.hp", FakeState("off"))
            if meets == "read fails":
                await _go(_start())  # Home Assistant tries the setup again
            elif meets != "read hangs" and runs[-1].done():
                await _go(entry.runtime_data.async_refresh())
            for tick in list(ticks):
                await _go(tick())
            seen.append(hass.states.get("switch.hp").state)
        left = len(ticks)
        for run in runs:
            run.cancel()
        await _asyncio.gather(*runs, return_exceptions=True)
    return seen, [w for w in writes if w[1] == "turn_on"], passes, armed, left


def _cr(meets, *args, **kw):
    return _af_try(lambda: _lc_run(_cr_scn(meets, *args, **kw)))


_CR_FAULTS = ("solve fails", "solve hangs", "read hangs", "read fails")
_cr_got = {m: _cr(m) for m in _CR_FAULTS}
R.check("a crash while the plan held the pump off, then no plan: 91 minutes after the start, not 89, the switch the last run put off goes "
        "back on in one write, where solves fail, the first cycle hangs, the setup's own read hangs or that read fails on every try",
        all(g[0] == ["off", "on"] and g[1] == [(91, "turn_on")] for g in _cr_got.values()), f"{_cr_got!r}")
R.check("... and the pass a stale plan gets runs with it, for the mode and set-points the crash left; not before",
        all(g[2] and min(g[2]) == 91 for g in _cr_got.values()), f"{_cr_got!r}")
_cr_boosted = {m: _cr(m, (91, 93), boosted=True)[2] for m in _CR_FAULTS}
R.check("... and no pass runs before a boost kept over the crash is read back: each new try would write the pump's mode back and the boost's again",
        all(p and min(p) == 91 for p in _cr_boosted.values()), f"{_cr_boosted!r}")
_cr_fixed = {(m, v): _cr(m, mode=v)[0] for m in ("read hangs", "read fails") for v in ("comfort", "boost", "off")}
R.check("... Comfort or Boost stored and never carried out is handed back the same where no cycle gets that far",
        all(got == ["off", "on"] for (_m, v), got in _cr_fixed.items() if v != "off"), f"{_cr_fixed!r}")


class _CrMode:
    """A coordinator with no plan since the start: the mode in force, and the one its action was adopted in."""
    _last_optimization = entry = None

    def __init__(self, mode, base):
        self._mode, self.base = mode, base


with _lc_mock.patch.object(_rb_or, "plan_overdue", lambda *_a: True), _lc_mock.patch.object(_lc_cm, "_ctx_of", lambda _c: SimpleNamespace(_config=None)), \
        _lc_mock.patch.object(_rb_boost, "base_mode", lambda c: c.base):
    _cr_lets = {(mode, base) for mode in ("auto", "economy", "comfort", "boost", "off") for base in (None, mode, "off")
                if _lc_cm._plan_let_go(_CrMode(mode, base))}
R.check("... an overdue plan lets go in a plan mode and in Comfort or Boost no cycle has carried out, Off before them or nothing; not in one carried out, and not in Off",
        _cr_lets == {("auto", None), ("auto", "auto"), ("economy", None), ("economy", "economy"), ("comfort", None), ("boost", None),
                     ("auto", "off"), ("economy", "off"), ("comfort", "off"), ("boost", "off")}, f"{_cr_lets!r}")
_cr_left = [_cr(m, (89,)) for m in _CR_FAULTS]
R.check("... and a try that failed leaves no tick behind: one stands where the setup goes on, none where it failed",
        [g[4] for g in _cr_left] == [1, 1, 1, 0], f"{_cr_left!r}")
_cr_kept = {(m, n): _cr(m, (89, 91, 300), **kw) for m in _CR_FAULTS for n, kw in {
    "a person's off before the crash": dict(cut=False), "a person's off after an unload": dict(unload=True)}.items()}
R.check("... null control: a switch the last run did not put off stays off for five hours without a plan, and the start arms no tick",
        all(g[0] == ["off"] * 3 and not g[1] and g[3] == 0 for g in _cr_kept.values()), f"{_cr_kept!r}")
_cr_odd = {n: _cr("read hangs", **kw) for n, kw in {
    "clock on 3 h": dict(ahead=180), "clock back 3 h": dict(ahead=-180), "unavailable at the start": dict(unavailable=True)}.items()}
R.check("... a clock that jumps three hours either way moves nothing, and a switch unavailable at the start is given back the same",
        all(g[0] == ["off", "on"] for g in _cr_odd.values()), f"{_cr_odd!r}")
_cr_plan = _cr("plan", (1, 89, 91))
R.check("... null control: a plan solved in time keeps the switch as that plan has it, and the start's own tick ends",
        _cr_plan[0] == ["off"] * 3 and not _cr_plan[1] and _cr_plan[3:] == (1, 0), f"{_cr_plan!r}")


async def _cr_begun():
    """Minutes counted at 50: after a first try at 0 and a second at 40, and after an unload between them."""
    out, clock = [], {"m": 0.0}
    with _lc_mock.patch.object(_rb_or, "time", SimpleNamespace(monotonic=lambda: clock["m"] * 60.0), create=True):
        for unload in (False, True):
            clock["m"] = 0.0
            hass, entry, coord, _landed = await _lc_setup()
            clock["m"] = 40.0
            if unload:
                await _rb_or.async_unload(hass, entry, coord.effective_config, final=True)
            await _rb_or.async_setup(hass, entry, coord.effective_config)
            clock["m"] = 50.0
            out.append(clock["m"] - _rb_or._RECORDS[entry].begun / 60.0)
    return out


async def _cr_modes():
    """Minutes counted after each mode chosen at 200, the start at 0."""
    out, clock = [], {"m": 0.0}
    with _lc_mock.patch.object(_rb_or, "time", SimpleNamespace(monotonic=lambda: clock["m"] * 60.0), create=True):
        hass, entry, coord, _landed = await _lc_setup()
        clock["m"] = 200.0
        for old, new in (("auto", "economy"), ("auto", "comfort"), ("comfort", "auto")):
            await _rb_or.async_mode_change(hass, entry, coord.effective_config, old, new)
            out.append(clock["m"] - _rb_or._RECORDS[entry].begun / 60.0)
    return out


_cr_moded = _af_try(lambda: _lc_run(_cr_modes()))
R.check("the minutes since a plan was first asked for begin again where a plan mode is entered from one that asks for no plan, so hours in Comfort are no failed plans",
        _cr_moded == [200.0, 200.0, 0.0], f"{_cr_moded!r}")


_cr_count = _af_try(lambda: _lc_run(_cr_begun()))
R.check("the minutes since the start run on over a setup tried again, and begin again after an unload",
        _cr_count == [50.0, 10.0], f"{_cr_count!r}")

_cr_bound = []
with _lc_mock.patch.object(_rb_or, "time", SimpleNamespace(monotonic=lambda: 90 * 60.0)):
    for _cr_from in (1.0, 0.0, -1.0):
        with _lc_mock.patch.object(_rb_or, "_RECORDS", {"entry": SimpleNamespace(begun=_cr_from)}):
            _cr_bound.append(_rb_or.plan_overdue("entry", 90))
R.check("a plan is overdue once more than its limit has passed: not a second before 90 minutes nor at them, and a second later it is",
        _cr_bound == [False, False, True], f"{_cr_bound!r}")


R.section("R13-SEAM-HOLD-LEDGER: one hold per entity, given back by its own record")
# The houses are tests/plants.py's, with every entity the optimizer writes configured, driven through the real setup,
# unload and removal. What an entity reads is what the last call left it at, so a check is on the device, not on the code.
from heatpump_optimizer import coordinator as _hl_cm, issues as _hl_issues, number_restore as _hl_nr, off_restore as _hl_or  # noqa: E402
from heatpump_optimizer import disinfection as _hl_dis, fault_hold as _hl_fh, pump_slots as _hl_ps, supply_hold as _hl_sh  # noqa: E402
from homeassistant.helpers import entity_registry as _hl_er  # noqa: E402
from plants import learners_of as _hl_learners  # noqa: E402
import dataclasses as _hl_dc  # noqa: E402

_HL_SILENT, _HL_SPACE = "switch.hp_silent", "switch.space_pump"
_HL_NIGHT = {"number.hp_night_mode_start_hour": "21", "number.hp_night_mode_start_minute": "0",
             "number.hp_night_mode_end_hour": "5", "number.hp_night_mode_end_minute": "0"}
_HL_FAULT = "binary_sensor.hp_fault"
_HL_FLAG = "binary_sensor.hp_night_mode_frequency_reduction_active"
#: config key -> the entity written through it.
_HL_KEYS = {"heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
            "space_setpoint_entity": "number.water_set", "heat_pump_switch_entity": "switch.hp",
            "compressor_freq_entity": "number.freq", "mixing_valve_write_entity": "number.valve",
            "vvc_pump_entity": "switch.vvc", "space_circulation_pump_entity": _HL_SPACE,
            "heat_curve_displace_entity": "number.offset", "heat_pump_capacity_limited_entity": _HL_SILENT}
_HL_ENTITIES = (*_HL_KEYS.values(), *_HL_NIGHT)


def _hl_plant(night="switch", **over):
    _ca_dt.freeze(_R11AR_T0)
    hass = _r11ar_hass()
    _rb_prices(hass)
    hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
    for entity, value in ((_HL_SPACE, "on"), (_HL_SILENT, "off"), (_HL_FLAG, "off"), (_HL_FAULT, "off")):
        hass.states.set(entity, FakeState(value, last_updated=_R11AR_T0 - timedelta(hours=1)))
    for entity, value in _HL_NIGHT.items():
        hass.states.set(entity, FakeState(value, attributes={"min": 0, "max": 59 if entity.endswith("minute") else 23}))
    cfg = {**_rb_cfg(), "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw", "space_circulation_pump_entity": _HL_SPACE,
           "heat_pump_capacity_limited_entity": _HL_SILENT if night == "switch" else _HL_FLAG,
           "quiet_silent_windows": "05:00-08:00", "silent_mode_fraction": 0.7, **over}
    return hass, FakeEntry(data=cfg, entry_id=f"hl_{next(_R11AR_IDS)}")


def _hl_read(hass, entities=_HL_ENTITIES):
    out = {}
    for entity in entities:
        value = hass.states.get(entity).state
        try:
            out[entity] = float(value)
        except ValueError:
            out[entity] = value
    return out


async def _hl_pass(c, duties, minute=2):
    """One controlling pass of every writer, at ``minute``; the device takes what it is sent. 'x': the plan has run out."""
    ended = _R11AR_T0 - timedelta(hours=4) if duties[0] == "x" else _R11AR_T0
    c._mode, c._optimization_result = "auto", _r11ar_plan(duties.replace("x", "s"), ended)
    c._current_action = {"heat_pump_on": duties[0] != "-", "displace_value": 2.0, "valve_target": 20.0}
    _hl_learners(c).freq_map.recommend = lambda *_a, **_k: 45.0
    c._freq_last_write = None
    await _r11ar_cycle(c, minute)
    _r11ar_settle(c.hass)


async def _hl_start(hass, entry, duties="ssssssss", minute=2):
    await _rb_setup(_rb_integ, hass, entry)
    _r11ar_settle(hass)
    await entry.runtime_data._legionella.async_load()
    await _hl_pass(entry.runtime_data, duties, minute)
    return entry.runtime_data


async def _hl_off(hass, entry, minute=32):
    await entry.runtime_data.async_set_mode(_RB_OFF, refresh=False)
    _r11ar_settle(hass)
    await _r11ar_cycle(entry.runtime_data, minute, post=True)
    _r11ar_settle(hass)


async def _hl_gone(hass, entry, final):
    entry.disabled_by = "user" if final else None
    await _rb_unload(_rb_integ, hass, entry)
    _r11ar_settle(hass)


def _hl_run(coro):
    async def _bounded():  # a scenario that waits for ever fails its check
        return await _asyncio.wait_for(coro, 30)
    try:
        return _asyncio.run(_bounded())
    except Exception as err:  # noqa: BLE001 - a scenario that breaks fails its check by name
        return repr(err)
    finally:
        _ca_dt.freeze(None)


def _hl_left(hass, base, held, skip=()):
    """The entities the plan moved that do not read what they read before it."""
    now = _hl_read(hass)
    return sorted(e for e in base if e not in skip and held[e] != base[e] and now[e] != base[e])


# #5238, #5244: another entity in the slot, or none, while the plan holds the old one.
async def _hl_repoint(key, edit, duties, out):
    hass, entry = _hl_plant()
    old, base = _HL_KEYS[key], _hl_read(hass)
    await _hl_start(hass, entry, duties)
    held, state = _hl_read(hass), hass.states.get(old)
    if held[old] == base[old]:
        return None  # not written on this step
    if out:
        state.state, was = "unavailable", state.state
    await _hl_gone(hass, entry, False)
    if out:
        state.state = was
    if edit == "clear":
        entry.data.pop(key)
    elif edit == "swap":
        text = str(base[old])
        hass.states.set(old + "_b", FakeState(text, attributes=dict(state.attributes)))
        entry.data[key] = old + "_b"
    await _hl_start(hass, entry, duties, 20)
    new = None if edit != "swap" else _hl_read(hass, (old + "_b",))[old + "_b"]
    after = _hl_read(hass)[old]
    await _hl_off(hass, entry)
    done = [_hl_read(hass)[old]] + ([_hl_read(hass, (old + "_b",))[old + "_b"]] if edit == "swap" else [])
    return after == base[old], new in (None, held[old]), done == [base[old]] * len(done)


_hl_rp = {(key, edit, duties[0], out): got for key in _HL_KEYS for edit in ("swap", "clear") for out in (False, True)
          for duties in ("ssssssss", "--------") if (got := _hl_run(_hl_repoint(key, edit, duties, out))) is not None}
R.check("#5238: an entity taken out of its slot while the plan holds it is given back as the new configuration starts, unavailable at the "
        "unload or not, and the entity put in its place is held and given back at Off like any other",
        len(_hl_rp) == 60 and set(_HL_KEYS) - {k[0] for k in _hl_rp} == {"space_circulation_pump_entity"} and all(v == (True, True, True) for v in _hl_rp.values()),
        f"{len(_hl_rp)} { {k: v for k, v in _hl_rp.items() if v != (True, True, True)} }")


async def _hl_swapped_values():
    """The old silent switch rested on and its replacement off: what each reads after Off."""
    hass, entry = _hl_plant(quiet_silent_windows="22:00-23:00")
    hass.states.get(_HL_SILENT).state = "on"
    await _hl_start(hass, entry)
    written = hass.states.get(_HL_SILENT).state
    await _hl_gone(hass, entry, False)
    hass.states.set("switch.silent_b", FakeState("off"))
    entry.data["heat_pump_capacity_limited_entity"] = "switch.silent_b"
    await _hl_start(hass, entry, minute=20)
    await _hl_off(hass, entry)
    return written, hass.states.get(_HL_SILENT).state, hass.states.get("switch.silent_b").state


_hl_sv = _hl_run(_hl_swapped_values())
R.check("#5244: the value the old silent switch had goes to the old one, and never to its replacement", _hl_sv == ("off", "on", "off"), f"{_hl_sv}")


# #5239, #5240, #5246: each hold is tried by itself.
async def _hl_still_away():
    """The timer of a disabled integration, run while the valve is still away and again once it is back: what it left each time."""
    hass, entry = _hl_plant()
    base = _hl_read(hass)
    await _hl_start(hass, entry)
    held, valve = _hl_read(hass), hass.states.get("number.valve")
    valve.state, was = "unavailable", valve.state
    await _hl_gone(hass, entry, True)
    out = []
    for state in ("unavailable", was):
        valve.state = state
        due = [action for delay, action in hass.timers if delay == _hl_or.UNLOAD_GRACE_S]
        for action in due:
            await action(_R11AR_T0)
        _r11ar_settle(hass)
        out.append((len(due), len(_hl_left(hass, base, held, () if state == was else ("number.valve",)))))
    return out, [d for d, _a in hass.timers if d == _hl_or.UNLOAD_GRACE_S], _hl_or._RECORDS[entry].armed


_hl_aw = _hl_run(_hl_still_away())
R.check("#5239: with the integration disabled an entity that is still away after five minutes is tried again after five more, and then no timer runs",
        _hl_aw == ([(1, 0), (1, 0)], [], {}), f"{_hl_aw}")


async def _hl_sibling(night, dead, duties, how):
    """What is left on the plan's value after the let-go with ``dead`` unavailable, and once it is back."""
    hass, entry = _hl_plant(night)
    base = _hl_read(hass)
    await _hl_start(hass, entry, duties)
    held = _hl_read(hass)
    hass.states.get(dead).state, was = "unavailable", hass.states.get(dead).state
    if how == "off":
        await _hl_off(hass, entry)
    else:
        await _hl_gone(hass, entry, True)
    during = _hl_left(hass, base, held, (dead,))
    hass.states.get(dead).state = was
    if how == "off":
        await _r11ar_cycle(entry.runtime_data, 62, post=True)
    else:
        for delay, action in list(hass.timers):
            if delay == _hl_or.UNLOAD_GRACE_S:
                await action(_R11AR_T0)
    _r11ar_settle(hass)
    return during, _hl_left(hass, base, held), [d for d, _a in hass.timers if d == _hl_or.UNLOAD_GRACE_S]


_hl_sb = {(n, d, s[0], h): _hl_run(_hl_sibling(n, d, s, h))
          for n, dead in (("switch", ("select.pump_mode", "number.dhw_set", "number.valve")), ("modbus", ("select.pump_mode", "number.hp_night_mode_start_hour")))
          for d in dead for s in ("ssssssss", "--------") for h in ("off", "disable")}
R.check("#5239, #5246: with one entity unavailable every other is given back at Off and at a disable, and it is itself as soon as it answers: "
        "under Off by the cycle, with the integration disabled by a timer that then ends",
        len(_hl_sb) == 20 and all(v == ([], [], []) for v in _hl_sb.values()), f"{ {k: v for k, v in _hl_sb.items() if v != ([], [], [])} }")


async def _hl_retrying():
    """A disable while a mode the pump did not hold waits for its five minutes."""
    hass, entry = _hl_plant()
    base = _hl_read(hass)
    c = await _hl_start(hass, entry)
    for minute in (4, 6):
        hass.states.get("select.pump_mode").state = base["select.pump_mode"]
        c._mode = "auto"
        await _r11ar_cycle(c, minute)
        hass.services.calls.clear()  # the pump drops the write
    hass.states.get("select.pump_mode").state = "Heating"
    waits, held = sorted(_ca_pa.state_for(c).retry), _hl_read(hass)
    await _hl_gone(hass, entry, True)
    return waits, _hl_left(hass, base, held)


_hl_rt = _hl_run(_hl_retrying())
R.check("#5240: a disable while a mode write waits for its retry gives the mode back all the same", _hl_rt == (["mode"], []), f"{_hl_rt}")


# #5243: a fault over a reload into another duty mode, and over a removal.
async def _hl_faulted(how, clears):
    hass, entry = _hl_plant(heat_pump_fault_entity=_HL_FAULT)
    base = _hl_read(hass)
    c = await _hl_start(hass, entry)
    held = _hl_read(hass)
    hass.states.set(_HL_FAULT, FakeState("on", last_updated=_R11AR_T0 - timedelta(minutes=30)))
    await _hl_pass(c, "ssssssss", 4)
    await _hl_gone(hass, entry, False)
    if clears:
        hass.states.set(_HL_FAULT, FakeState("off", last_updated=_R11AR_T0 + timedelta(minutes=5)))
    if how == "remove":
        await _rb_integ.async_remove_entry(hass, entry)
        _r11ar_settle(hass)
        return _hl_left(hass, base, held)
    hass.states.set(_HL_FAULT, FakeState("on", last_updated=_R11AR_T0 - timedelta(minutes=30)))
    entry.data["pump_duty_mode"] = "off"
    await _rb_setup(_rb_integ, hass, entry)
    _r11ar_settle(hass)
    if clears:
        hass.states.set(_HL_FAULT, FakeState("off", last_updated=_R11AR_T0 + timedelta(minutes=5)))
    entry.runtime_data._mode, entry.runtime_data._optimization_result = "auto", _r11ar_plan("ssssssss")
    await _r11ar_cycle(entry.runtime_data, 32)
    _r11ar_settle(hass)
    return sorted(set(_hl_left(hass, base, held)) & {"select.pump_mode", "number.dhw_set", _HL_SILENT})


_hl_ft = {(h, c): _hl_run(_hl_faulted(h, c)) for h in ("reload", "remove") for c in (True, False)}
R.check("#5243: what a fault kept an unload from giving back is given back once the alarm clears, by the next cycle though the duty mode is now off, "
        "and at a removal; null: while the alarm is on the pump is written nothing",
        _hl_ft == {(h, c): [] if c else [_HL_SILENT, "select.pump_mode"][::-1] for h in ("reload", "remove") for c in (True, False)}, f"{_hl_ft}")


# #5241, #5245: the frequency watchdog.
async def _hl_watchdog(fault):
    hass, entry = _hl_plant(compressor_freq_sensor="sensor.hz", heat_pump_fault_entity=_HL_FAULT)
    hass.states.set("sensor.hz", FakeState("45", unit="Hz"))
    base = hass.states.get("number.freq").state
    c = await _hl_start(hass, entry)
    written = hass.states.get("number.freq").state
    if fault:
        hass.states.set(_HL_FAULT, FakeState("on", last_updated=_R11AR_T0 - timedelta(minutes=30)))
    hass.states.get("sensor.hz").state = "85"
    for minute in range(4, 34, 5):
        await _hl_pass(c, "ssssssss", minute)
        c._current_action.update(power=1.5, dhw_power=0.0)
        c._observe_frequency()
        await _hl_cm._async_hand_back(c)
        _r11ar_settle(hass)
    return written != base, c._freq_fallback, hass.states.get("number.freq").state == base, _hl_or.armed(entry, _hl_nr.FREQUENCY_RESTORE)


_hl_wd = {fault: _hl_run(_hl_watchdog(fault)) for fault in (False, True)}
R.check("#5241: when frequency control stands down the register goes back to what it read before the first write; #5245: under a latched fault, "
        "which writes nothing, readings off the command stand nothing down",
        _hl_wd == {False: (True, True, True, False), True: (True, False, False, True)}, f"{_hl_wd}")


async def _hl_stood_under_fault():
    """Control stands down and the alarm is on by the next hand-back: the register then, and once the alarm has cleared."""
    hass, entry = _hl_plant(compressor_freq_sensor="sensor.hz", heat_pump_fault_entity=_HL_FAULT)
    hass.states.set("sensor.hz", FakeState("45", unit="Hz"))
    base = hass.states.get("number.freq").state
    c = await _hl_start(hass, entry)
    c._freq_fallback, reads = True, []
    for alarm in ("on", "off"):
        hass.states.set(_HL_FAULT, FakeState(alarm, last_updated=_R11AR_T0 - timedelta(minutes=30)))
        _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=5))
        await _hl_cm._async_hand_back(c)
        _r11ar_settle(hass)
        reads.append(hass.states.get("number.freq").state == base)
    return reads


_hl_su = _hl_run(_hl_stood_under_fault())
R.check("#5241: frequency control that stood down gives the register nothing while a fault alarm holds the pump, and gives it back once that has cleared",
        _hl_su == [False, True], f"{_hl_su}")


async def _hl_off_in_fault(off):
    """Off while the alarm has been on for half an hour; null: no Off."""
    hass, entry = _hl_plant(heat_pump_fault_entity=_HL_FAULT)
    base = _hl_read(hass)
    c = await _hl_start(hass, entry)
    held = _hl_read(hass)
    hass.states.set(_HL_FAULT, FakeState("on", last_updated=_R11AR_T0 - timedelta(minutes=30)))
    await _hl_pass(c, "ssssssss", 4)
    await (_hl_off(hass, entry) if off else _r11ar_cycle(c, 32, post=True))
    return [e for e in _hl_left(hass, base, held) if e in ("select.pump_mode", "number.dhw_set", _HL_SILENT)]


_hl_of = {off: _hl_run(_hl_off_in_fault(off)) for off in (True, False)}
R.check("Off gives the mode and the silent switch back at once, though a fault alarm holds the pump; null: while it is on and the optimizer is, they stay",
        _hl_of == {True: [], False: ["select.pump_mode", _HL_SILENT]}, f"{_hl_of}")


# #5242: a person turns the pump to cooling on an idle step.
async def _hl_cooling(block):
    hass, entry = _hl_plant()
    c = await _hl_start(hass, entry, "--------")
    off = hass.states.get("switch.hp").state
    hass.states.get("select.pump_mode").state = "Cooling"
    reads = []
    with _BrSwap(_ca_boost.BoostState, full_block=lambda _self, _now=None: block):
        for minute in (4, 8):
            _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
            await _hl_sh.cycle_pass(entry, _ca_pa.state_for(c), c.arbiter_inputs(), c._pump_signals)
            reads.append((hass.services.calls and [s for _d, s, d in hass.services.calls if (d or {}).get("entity_id") == "switch.hp"]) or [])
            _r11ar_settle(hass)
    return off, reads, hass.states.get("switch.hp").state


_hl_co = {block: _hl_run(_hl_cooling(block)) for block in (False, True)}
R.check("#5242: a pump switched off for an idle step is switched on once when its mode is turned to cooling; null: a block of both channels keeps it off",
        _hl_co == {False: ("off", [["turn_on"], []], "on"), True: ("off", [[], []], "off")}, f"{_hl_co}")


# What v12.0.0 had on disk in a house of every writer, on an idle step, taken from a run of that release's own package
# (the finders' h10_upgrade.py): the silent switch, and the night registers with the curve's persistent kind.
_HL_AT = "2026-01-10T06:02:00+00:00"
_HL_V12 = {
    "armed": {"pump_arbiter_row": None, "pump_arbiter_space": {"entity_id": "number.water_set", "value": 45.0}, "pump_arbiter_supply": None,
              "heat_curve_mqtt": None, "heat_curve": None, "compressor_frequency": {"entity_id": "number.freq", "value": 70.0},
              "mixing_valve_target": {"entity_id": "number.valve", "value": 22.0}, "circulation_dhw": {"entity_id": "switch.vvc", "value": 1.0},
              "circulation_space": {"entity_id": _HL_SPACE, "value": 1.0}}}
_HL_V12_DUTY = {
    "switch": {"written": {"mode": ["heat", _HL_AT], "dhw_setpoint": [40.0, _HL_AT], "space_setpoint": [25.0, _HL_AT], "silent": [True, _HL_AT]},
               "dropped": {}, "night_before": {"silent": False}},
    "modbus": {"written": {"dhw_setpoint": [40.0, _HL_AT], "space_setpoint": [25.0, _HL_AT], "night_start_hour": [5, _HL_AT], "night_start_minute": [0, _HL_AT],
                           "night_end_hour": [8, _HL_AT], "night_end_minute": [0, _HL_AT]},
               "dropped": {}, "night_before": {"night_start_hour": 21, "night_start_minute": 0, "night_end_hour": 5, "night_end_minute": 0}},
}
_HL_V12_READS = {"select.pump_mode": "Heating", "number.dhw_set": "40", "number.water_set": "25", "switch.hp": "off", "number.freq": "45",
                 "number.valve": "20", "switch.vvc": "off", _HL_SPACE: "off", "number.offset": "2"}


async def _hl_update(night, how):
    """This release's first start on v12.0.0's stores, then ``how``: what does not read as before that release's first write."""
    import json
    hass, entry = _hl_plant(night)
    base = _hl_read(hass)
    reads = {**_HL_V12_READS, **({_HL_SILENT: "on"} if night == "switch" else {"number.hp_night_mode_start_hour": "5", "number.hp_night_mode_end_hour": "8"})}
    for entity, value in reads.items():
        hass.states.get(entity).state = value
    held = _hl_read(hass)
    for name, doc in (("off_restore", _HL_V12), ("pump_duty", _HL_V12_DUTY[night])):
        _rb_storage._DISK[f"heatpump_optimizer_{entry.entry_id}_{name}"] = json.dumps(doc)
    if how == "remove":
        await _rb_integ.async_remove_entry(hass, entry)
        _r11ar_settle(hass)
        return len([e for e in held if held[e] != base[e]]), _hl_left(hass, base, held)
    await _rb_setup(_rb_integ, hass, entry)
    _r11ar_settle(hass)
    if how == "plan, off":
        await entry.runtime_data._legionella.async_load()
        await _hl_pass(entry.runtime_data, "ssssssss", 20)
    stored = json.loads(_rb_storage._DISK[f"heatpump_optimizer_{entry.entry_id}_off_restore"])["armed"]
    whole = all(isinstance(hold, dict) and hold["entity_id"] for hold in stored.values()) and "pump_arbiter_row" not in stored
    await (_hl_gone(hass, entry, True) if how == "disable" else _hl_off(hass, entry))
    return len([e for e in held if held[e] != base[e]]), _hl_left(hass, base, held), whole


_hl_up = {(n, h): _hl_run(_hl_update(n, h)) for n in ("switch", "modbus") for h in ("off", "disable", "plan, off", "remove")}
R.check("a hold of each kind stored by v12.0.0 before the update is given back after it: at Off, at a disable, after a plan has run on, and at a removal "
        "with no start in between; the record then names an entity for each",
        {k: v[0] for k, v in _hl_up.items()} == {k: 10 if k[0] == "switch" else 11 for k in _hl_up}
        and all(v[1:] in (([], True), ([],)) for v in _hl_up.values()), f"{_hl_up}")


async def _hl_update_renamed(night, leave, kept):
    """The same update, the plan going on as it was for a pass; then every entity gets a new name, picked in the options: what ``leave`` leaves."""
    import json
    hass, entry = _hl_plant(night)
    base, names, renamed = _hl_read(hass), _hl_er.async_get(hass), {k: e for k, e in _HL_KEYS.items() if entry.data[k] == e}
    for entity in base if kept else ():
        names.add(entity, unique_id=entity, id=f"id of {entity}")
    for entity, value in {**_HL_V12_READS, **({_HL_SILENT: "on"} if night == "switch" else {"number.hp_night_mode_start_hour": "5", "number.hp_night_mode_end_hour": "8"})}.items():
        hass.states.get(entity).state = value
    held = _hl_read(hass)
    for name, doc in (("off_restore", _HL_V12), ("pump_duty", _HL_V12_DUTY[night])):
        _rb_storage._DISK[f"heatpump_optimizer_{entry.entry_id}_{name}"] = json.dumps(doc)
    await _hl_start(hass, entry, "--------")
    await _hl_gone(hass, entry, False)
    for key, old in renamed.items():
        hass.states._states[old + "_new"] = hass.states._states.pop(old)
        entry.data[key] = old + "_new"
        if kept:
            names.entities[old + "_new"] = names.entities.pop(old)
    await _rb_setup(_rb_integ, hass, entry)
    _r11ar_settle(hass)
    await (_hl_off(hass, entry) if leave == "off" else _hl_gone(hass, entry, leave == "disable"))
    if leave == "remove":
        await _rb_integ.async_remove_entry(hass, entry)
        _r11ar_settle(hass)
    now = _hl_read(hass, [f"{e}_new" if e in renamed.values() else e for e in base])
    return [e for e in base if held[e] != base[e] and now.get(f"{e}_new", now.get(e)) != base[e]]


_hl_ur = {(n, leave, kept): _hl_run(_hl_update_renamed(n, leave, kept))
          for n in ("switch", "modbus") for leave in ("off", "disable", "remove") for kept in (True, False)}
R.check("an entity renamed after an update from v12.0.0, before the plan moved it once, goes back to what it read before that release's first write",
        all(v == [] for v in _hl_ur.values()), f"{ {k: v for k, v in _hl_ur.items() if v != []} }")


# What the record says was written last is what the pump was last told. The write raised, and arrived or not; or Home
# Assistant restarts without an unload. One of the two values is the one to go back to.
async def _hl_last(first, then, how):
    hass, entry = _hl_plant()
    c = await _hl_start(hass, entry, first * 8)
    real, refused = hass.services.async_call, []

    async def call(domain, service, data=None, **kw):
        if service == "select_option" and not refused:
            refused.append(data["option"])
            if how == "arrives":
                await real(domain, service, data, **kw)
            raise RuntimeError("the cloud did not answer")
        return await real(domain, service, data, **kw)
    if how != "restart":
        hass.services.async_call = call
    await _hl_pass(c, then * 8, 20)
    before = hass.states.get("select.pump_mode").state
    if how == "restart":
        states, entry = hass.states._states, FakeEntry(data=dict(entry.data), entry_id=entry.entry_id)
        hass, _unused = _hl_plant()
        hass.states._states.update(states)
        await _rb_setup(_rb_integ, hass, entry)
        _r11ar_settle(hass)
    await _hl_off(hass, entry)
    return before, hass.states.get("select.pump_mode").state


_hl_la = {(first, then, how): _hl_run(_hl_last(first, then, how))
          for first, then, how in (("s", "x", "lost"), ("x", "s", "arrives"), ("x", "s", "restart"))}
R.check("a mode is given back from the one the pump holds: after a write that did not arrive, one that raised and did, and a restart",
        list(_hl_la.values()) == [("Heating", _RB_HD)] * 3, f"{_hl_la}")


# The set-point a call brought though it raised is the optimizer's own, and no person's to keep; null: one set by hand is.
async def _hl_doubt(raised):
    hass, entry = _hl_plant()
    c = await _hl_start(hass, entry)
    first, real = _hl_read(hass)["number.water_set"], hass.services.async_call

    async def call(domain, service, data=None, **kw):
        await real(domain, service, data, **kw)
        if (data or {}).get("entity_id") == "number.water_set":
            hass.services.async_call = real
            raise RuntimeError("timeout")
    if raised:
        hass.services.async_call = call
        await _hl_pass(c, "dddddddd", 17)
    else:
        hass.states.get("number.water_set").state = "33"
    stood = _hl_read(hass)["number.water_set"]
    for minute in (32, 47):
        await _hl_pass(c, "ssssssss", minute)
    await _hl_off(hass, entry, 62)
    return stood != first, _hl_read(hass)["number.water_set"]


_hl_db = {raised: _hl_run(_hl_doubt(raised)) for raised in (True, False)}
R.check("a heating set-point that arrived by a call that raised is not taken for a person's: Off gives the person's own back; null: one set by hand is kept",
        _hl_db == {True: (True, 45.0), False: (True, 33.0)}, f"{_hl_db}")


# An entity out of its slot while it did not answer, and in it again before it did.
async def _hl_back_again():
    hass, entry = _hl_plant()
    base = _hl_read(hass)["number.valve"]
    await _hl_start(hass, entry)
    valve, slot = hass.states.get("number.valve"), entry.data["mixing_valve_write_entity"]
    was, valve.state = valve.state, "unavailable"
    await _hl_gone(hass, entry, False)
    entry.data.pop("mixing_valve_write_entity")
    await _rb_setup(_rb_integ, hass, entry)
    left = [key for key, _hold in _hl_or._RECORDS[entry].left]
    await _hl_gone(hass, entry, False)
    entry.data["mixing_valve_write_entity"], valve.state = slot, was
    await _hl_start(hass, entry, minute=20)
    held = _hl_or._RECORDS[entry]
    return left, held.left, held.armed["mixing_valve_target"].before == base, _hl_read(hass)["number.valve"] == base


_hl_ba = _hl_run(_hl_back_again())
R.check("an entity put back in its slot before it answered is held again with the value it read before the first write, and the plan's write stands",
        _hl_ba == (["mixing_valve_target"], [], True, False), f"{_hl_ba}")


# The everyday hot-water set-point is changed in the options, and the optimizer turned off before it wrote again.
async def _hl_option(duties, cycle=False):
    """``cycle``: a disinfection cycle runs as the optimizer is turned off."""
    hass, entry = _hl_plant()
    await _hl_start(hass, entry, duties)
    await _hl_gone(hass, entry, False)
    entry.data["dhw_setpoint"] = 55.0
    await _rb_setup(_rb_integ, hass, entry)
    _r11ar_settle(hass)
    if cycle:
        c, asked = entry.runtime_data, entry.runtime_data.arbiter_inputs
        c.arbiter_inputs = lambda: _hl_dc.replace(asked(), disinfecting=True)
    await _hl_off(hass, entry)
    return _hl_read(hass)["number.dhw_set"]


_hl_op = {d[0]: _hl_run(_hl_option(d)) for d in ("ssssssss", "dddddddd")}
R.check("a hot-water set-point changed in the options is the one Off gives the tank, though no pass ran since",
        _hl_op == {"s": 55.0, "d": 55.0}, f"{_hl_op}")
_hl_oc = _hl_run(_hl_option("dddddddd", cycle=True))
R.check("Off in the middle of a disinfection cycle gives the tank the everyday set-point, not the cycle's", _hl_oc == 55.0, f"{_hl_oc}")


# A device replaced by another: the old one is gone from Home Assistant, and the options name the new one.
async def _hl_replaced(key):
    """(the new one takes the plan's value, and what it reads after Off)"""
    hass, entry = _hl_plant()
    await _hl_start(hass, entry)
    old, told = _HL_KEYS[key], _hl_read(hass)[_HL_KEYS[key]]
    new = hass.states._states.pop(old)
    await _hl_gone(hass, entry, False)
    own = "on" if new.state in ("on", "off") else "24" if "valve" in old else "60"
    hass.states.set(old + "_b", FakeState(own, attributes=dict(new.attributes)))
    entry.data[key] = old + "_b"
    await _hl_start(hass, entry, minute=20)
    took = _hl_read(hass, [old + "_b"])[old + "_b"] == told
    await _hl_off(hass, entry)
    return took, hass.states.get(old + "_b").state == own


_hl_rd = {key: _hl_run(_hl_replaced(key)) for key in ("mixing_valve_write_entity", "compressor_freq_entity", "vvc_pump_entity")}
R.check("the device put in the place of one that is gone is commanded at once, and gets its own value back at Off",
        set(_hl_rd.values()) == {(True, True)}, f"{_hl_rd}")


# A device that never answers again.
async def _hl_deleted(days, configured, again=False):
    """(repairs up, holds left) ``days`` after a valve was deleted, taken out of its slot or not; then back where it is still configured,
    in Off or ``again`` commanded by the plan."""
    hass, entry = _hl_plant()
    await _hl_start(hass, entry)
    valve = hass.states._states.pop("number.valve")
    await _hl_gone(hass, entry, False)
    if not configured:
        entry.data.pop("mixing_valve_write_entity")
    with _BrSwap(_hl_issues.ir, async_create_issue=lambda _h, _d, issue, **kw: up.__setitem__(issue, kw["translation_placeholders"]),
                 async_delete_issue=lambda _h, _d, issue: up.pop(issue, None)):
        up = {}
        await _rb_setup(_rb_integ, hass, entry)
        await entry.runtime_data.async_set_mode(_RB_OFF, refresh=False)
        for day in (0, days):
            _ca_dt.freeze(_R11AR_T0 + timedelta(days=day, minutes=5))
            await _hl_or.async_cycle(hass, entry, entry.runtime_data._config, True, False)
        said = [v for k, v in up.items() if k.startswith(_hl_or.ISSUE_OWED)]
        held = _hl_or._RECORDS[entry]
        kept = [*held.armed, *(key for key, _hold in held.left)]
        hass.states._states["number.valve"] = valve
        if again:
            await _hl_pass(entry.runtime_data, "ssssssss", 20)
        else:
            await _hl_or.async_cycle(hass, entry, entry.runtime_data._config, True, False)
        return said, kept, [k for k in up if k.startswith(_hl_or.ISSUE_OWED)], float(valve.state)


_hl_dl = {(d, c): _hl_run(_hl_deleted(d, c)) for d in (6, 8) for c in (True, False)}
_hl_dl_again = _hl_run(_hl_deleted(8, True, again=True))
_HL_SAID = [{"entity": "number.valve", "value": "22.0 °C"}]
R.check("an entity deleted for good ends with a repair naming it and its value after seven days, and is owed no more where its slot is empty; one still "
        "configured stays owed, and is given back and the repair cleared when it answers; null: at six days there is no repair and both are owed",
        {k: v[:3] for k, v in _hl_dl.items()} == {(6, True): ([], ["mixing_valve_target"], []), (6, False): ([], ["mixing_valve_target"], []),
                                                  (8, True): (_HL_SAID, ["mixing_valve_target"], []),
                                                  (8, False): (_HL_SAID, [], [k for k in (_hl_dl[(8, False)][2] or [None])])}
        and len(_hl_dl[(8, False)][2]) == 1, f"{_hl_dl}")
R.check("the repair clears as soon as the plan commands the entity again, whose value it must not ask a person to set",
        isinstance(_hl_dl_again, tuple) and (_hl_dl_again[0], _hl_dl_again[2], _hl_dl_again[3]) == (_HL_SAID, [], 20.0), f"{_hl_dl_again}")


# A device that answers slowly when the timer an unload left gives back what it holds, and a setup meanwhile.
async def _hl_slow(again):
    """(devices the timer moved after the setup's first pass, its timers left); null: no setup, and it gives all of it back."""
    hass, entry = _hl_plant()
    base = _hl_read(hass)
    await _hl_start(hass, entry)
    await _hl_gone(hass, entry, False)
    real, answered, asked = hass.services.async_call, _asyncio.Event(), _asyncio.Event()

    async def call(domain, service, data=None, **kw):
        if service == "select_option" and not asked.is_set():
            asked.set()
            await answered.wait()
        return await real(domain, service, data, **kw)
    hass.services.async_call = call
    due = next(action for delay, action in hass.timers if delay == _hl_or.UNLOAD_GRACE_S)
    running = _asyncio.ensure_future(due(None))
    await asked.wait()
    if again:
        await _hl_start(hass, entry, minute=20)
    held = _hl_read(hass)
    answered.set()
    await running
    _r11ar_settle(hass)
    now = _hl_read(hass)
    moved = sorted(e for e in held if e != "select.pump_mode" and now[e] != held[e])
    return moved, [d for d, _a in hass.timers if d == _hl_or.UNLOAD_GRACE_S], sorted(e for e in base if now[e] != base[e])


_hl_sl = {again: _hl_run(_hl_slow(again)) for again in (True, False)}
R.check("a setup ends the timer an unload left, also while that waits for a slow device: what the plan holds stays and no timer runs on",
        _hl_sl[True][:2] == ([], []), f"{_hl_sl}")
R.check("null: with no setup the same timer gives everything back and runs no more", _hl_sl[False][1:] == ([], []), f"{_hl_sl}")


# Two slots that trade entities while one of them is away: each hold follows its entity.
async def _hl_traded(one, two, away):
    hass, entry = _hl_plant()
    a, b = _HL_KEYS[one], _HL_KEYS[two]
    for entity in (a, b):
        hass.states.get(entity).attributes.update({"min": 15, "max": 90} if entity.startswith("number") else {})
    base = _hl_read(hass)
    await _hl_start(hass, entry)
    gone = hass.states.get((a, b)[away])
    was, gone.state = gone.state, "unavailable"
    await _hl_gone(hass, entry, False)
    entry.data.update({one: b, two: a})
    await _hl_start(hass, entry, minute=17)
    gone.state = was
    await _hl_pass(entry.runtime_data, "ssssssss", 32)
    await _hl_off(hass, entry, 47)
    now = _hl_read(hass)
    return [e for e in base if now[e] != base[e]]


_hl_td = {(one, two, away): _hl_run(_hl_traded(one, two, away)) for away in (0, 1) for one, two in (
    ("mixing_valve_write_entity", "space_setpoint_entity"), ("vvc_pump_entity", "space_circulation_pump_entity"))}
R.check("two entities that trade slots while one is away both go back to what they read before the optimizer",
        list(_hl_td.values()) == [[]] * 4, f"{_hl_td}")


async def _hl_renamed(duties, leave, kept):
    """Every entity under another name while it is held, ``kept`` in the registry or not, and the plan going on as it was: what does
    not read what it read before the optimizer after ``leave``."""
    hass, entry = _hl_plant()
    base, names = _hl_read(hass), _hl_er.async_get(hass)
    for entity in base if kept else ():
        names.add(entity, unique_id=entity, id=f"id of {entity}")
    await _hl_start(hass, entry, duties)
    await _hl_gone(hass, entry, False)
    for key, old in _HL_KEYS.items():
        hass.states._states[old + "_new"] = hass.states._states.pop(old)
        entry.data[key] = old + "_new"
        if kept:
            names.entities[old + "_new"] = names.entities.pop(old)
    await _hl_start(hass, entry, duties, 4)
    if leave == "off":
        await _hl_off(hass, entry)
    else:
        await _hl_gone(hass, entry, True)
    if leave == "remove":
        await _rb_integ.async_remove_entry(hass, entry)
        _r11ar_settle(hass)
    now = _hl_read(hass, [f"{e}_new" if e in _HL_KEYS.values() else e for e in base])
    return [e for e in base if now.get(f"{e}_new", now.get(e)) != base[e]]


_hl_rn = {(d[0], leave, kept): _hl_run(_hl_renamed(d, leave, kept))
          for d in ("ssssssss", "dddddddd", "--------") for leave in ("off", "disable", "remove") for kept in (True, False)}
R.check("entities renamed while they are held go back to what they read before, though the plan moves none of them after",
        all(v == [] for v in _hl_rn.values()), f"{ {k: v for k, v in _hl_rn.items() if v != []} }")


# The ledger's own rules, one at a time, on a consumer that only notes what it is sent.
class _HlUnit:
    def __init__(self, entity="number.u", state="5", said="", **how):
        self.sent, self.answer, self.hass = [], True, FakeHass({entity: FakeState(state), "number.v": FakeState("7")})
        self.entry, self.cfg = FakeEntry(entry_id=f"hlu_{next(_R11AR_IDS)}"), {"e": entity}
        self.how = {"baseline_of": lambda h, e: {"5": 5.0, "7": 7.0}.get(h.states.get(e).state), **how}
        self.log = logging.Handler()
        self.log.emit = lambda record: said_all.append(record.getMessage())
        self.said = said_all = []

    async def write(self, _hass, entity, value):
        self.sent.append((entity, value))
        return self.answer

    async def __aenter__(self):
        _hl_or.register_consumer("_hl_u", lambda cfg: _hl_or.Restorer(cfg["e"], self.write, **self.how))
        _hl_or._LOGGER.addHandler(self.log)
        return self

    async def __aexit__(self, *_exc):
        _hl_or._FACTORIES.pop("_hl_u", None)
        _hl_or._LOGGER.removeHandler(self.log)

    async def arm(self, key="_hl_u"):
        return await _hl_or.async_arm(self.hass, self.entry, self.cfg, key)

    async def give(self, reason="mode_off", **kw):
        return await _hl_or.async_restore(self.hass, self.entry, self.cfg, reason, **kw)

    @property
    def held(self):
        return _hl_or._RECORDS[self.entry]

    def armed(self):
        hold = self.held.armed.get("_hl_u") if self.entry in _hl_or._RECORDS else None
        return hold and (hold.entity_id, hold.before)


_hl_u = {}  # what each rule gave
_HL_U = {}  # what it is to give


async def _hl_arming():
    for name, unit, want in (
        ("no entity configured", _HlUnit(write_unread=True), (False, None)),
        ("a switch that is off already", _HlUnit("switch.u", "off", switch=True, neutral=1.0), (True, None)),
        ("an unread entity", _HlUnit(state="unknown"), (False, None)),
        ("an unread entity of a writer that writes it all the same", _HlUnit(state="unknown", write_unread=True), (True, ("number.u", None))),
    ):
        async with unit as u:
            u.cfg["e"] = "" if name.startswith("no entity") else u.cfg["e"]
            _hl_u[name], _HL_U[name] = (await u.arm(), u.armed()), want
    async with _HlUnit() as u:
        _hl_u["a key no writer registered"], _HL_U["a key no writer registered"] = await u.arm("_hl_nobody"), False
    async with _HlUnit() as u:
        await u.arm()
        u.cfg["e"] = "number.v"
        _hl_u["another entity"] = await u.arm(), u.sent, u.armed(), await _hl_or.async_armed_entry(u.hass, u.entry, "_hl_u") is u.held.armed["_hl_u"]
        _HL_U["another entity"] = True, [("number.u", 5.0)], ("number.v", 7.0), True
        moved = [await _hl_or.async_rebaseline(u.hass, u.entry, "_hl_u", e, v) for e, v in (("number.v", 9.0), ("number.u", 1.0))]
        _hl_u["a value before that moves"], _HL_U["a value before that moves"] = (moved, u.armed()), ([True, False], ("number.v", 9.0))


async def _hl_giving():
    async with _HlUnit() as u:
        await u.arm()
        u.answer = False
        refused = await u.give(), u.armed(), u.held.armed["_hl_u"].owed_since is not None
        u.answer = True
        landed = await u.give(), u.armed(), len(u.sent)
        again = _HlUnit()  # a restart reads the record: nothing is held
        again.entry = FakeEntry(entry_id=u.entry.entry_id)
        await _hl_or._armed_record(u.hass, again.entry)
        _hl_u["a write refused, then taken"] = refused, landed, again.armed()
        _HL_U["a write refused, then taken"] = (0, ("number.u", 5.0), True), (1, None, 2), None
        _hl_u["a key that holds nothing"], _HL_U["a key that holds nothing"] = await u.give(only={"_hl_u"}) or len(u.sent), 2
    async with _HlUnit() as u:
        await u.arm()
        u.hass.states.get("number.u").state = "unavailable"
        _hl_u["an entity that is away"], _HL_U["an entity that is away"] = (await u.give(), u.sent, u.armed()), (0, [], ("number.u", 5.0))
    for name, how, want in (("one taken over by a person", {"theirs": lambda _h, _e: True}, (0, [], None)),
                            ("one that stands at its value", {"same_stands": True}, (1, [], None)),
                            ("one written again", {}, (1, [("number.u", 5.0)], None))):
        async with _HlUnit(**how) as u:
            await u.arm()
            await _hl_or.landed(u.entry, "_hl_u", 5.0)
            _hl_u[name], _HL_U[name] = (await u.give(), u.sent, u.armed()), want
    async with _HlUnit(state="unknown", write_unread=True) as u:
        await u.arm()
        _hl_u["a value before that was never read"], _HL_U["a value before that was never read"] = (await u.give(), u.sent, u.armed()), (0, [], None)
    async with _HlUnit() as u:
        await u.arm()
        _hl_or._FACTORIES.pop("_hl_u")
        _hl_u["a hold with no writer left"] = await u.give(), u.armed(), [m for m in u.said if "No writer left" in m and "number.u" in m] != []
        _HL_U["a hold with no writer left"] = 0, None, True
    async with _HlUnit() as u:  # two exits at once, and one that meets a write in flight
        await u.arm()
        async with _hl_or.writing(u.hass, u.entry, "_hl_u"):
            tries = [_asyncio.ensure_future(u.give()) for _n in range(2)]
            for _n in range(5):
                await _asyncio.sleep(0)
            early = list(u.sent)
        _hl_u["a write in flight, and two exits at once"] = early, sorted(await _asyncio.gather(*tries)), u.sent
        _HL_U["a write in flight, and two exits at once"] = [], [0, 1], [("number.u", 5.0)]


async def _hl_doubted():
    """A restart while a command was under way: the record never says that the value before stands; null: a landed one does."""
    for name, lands, want in (("a call nobody heard back from", False, [("number.u", 5.0)]), ("a call that landed", True, [])):
        async with _HlUnit(same_stands=True) as u:
            for value in (5.0, 9.0):
                await u.arm()
                if value == 5.0 or lands:
                    await _hl_or.landed(u.entry, "_hl_u", 5.0)
            u.entry = FakeEntry(entry_id=u.entry.entry_id)
            await u.give()
            _hl_u[name], _HL_U[name] = u.sent, want
    for name, before, want in (("what is told of a value that stood", 5.0, 1), ("of another", 9.0, 0), ("of none", None, 0)):
        async with _HlUnit() as u:
            await u.arm()
            await _hl_or.landed(u.entry, "_hl_u", before)
            saves = []

            async def save(_held, saves=saves):
                saves.append(1)
            with _BrSwap(_hl_or, _save=save):
                await u.arm()
            _hl_u[name], _HL_U[name] = len(saves), want
    # An entity in the slot of one that is gone: the same by its registry id, or where that is not kept by what it shows. Where
    # the registry keeps neither and nobody knows what was written, a new name is likelier than a new device.
    for name, ids, written, there, want in (
            ("the same by id", ("a", "a"), 1.0, False, (5.0, 0, "a")), ("another by id", ("a", "b"), 7.0, False, (7.0, 1, "b")),
            ("the same by its value", (None, None), 7.0, False, (5.0, 0, None)), ("the old one not kept", (None, "b"), 7.0, False, (5.0, 0, "b")),
            ("another by its value", (None, None), 6.0, False, (7.0, 1, None)), ("nobody knows what was written", ("a", None), None, False, (7.0, 1, None)),
            ("nor of one the registry keeps now", (None, "b"), None, False, (7.0, 1, "b")), ("nor of two it does not", (None, None), None, False, (5.0, 0, None)),
            ("the old one is there", (None, None), 7.0, True, (7.0, 0, None))):
        async with _HlUnit(state="7") as u:
            for entity, known in zip(("number.old", "number.u"), ids):
                if known:
                    _hl_er.async_get(u.hass).add(entity, unique_id=entity, id=known)
            if there:
                u.hass.states.set("number.old", FakeState("7"))
            (await _hl_or._armed_record(u.hass, u.entry)).left = [("_hl_u", _hl_or.Hold("number.old", 5.0, written=written, registry_id=ids[0]))]
            await u.give(only=())
            await u.arm()
            _hl_u[name], _HL_U[name] = (u.held.armed["_hl_u"].before, len(u.held.left), u.held.armed["_hl_u"].registry_id), want
    shown = FakeHass({"select.m": FakeState("Heating"), "switch.s": FakeState("off"), "number.n": FakeState("38.04"), "number.o": FakeState("0")})
    _hl_u["what an entity shows"] = [_hl_or._shows(shown, e, v) for e, v in (
        ("select.m", "heat"), ("select.m", "DHW"), ("switch.s", 0.0), ("switch.s", 1.0), ("number.n", 38.0), ("number.n", 37.0), ("number.x", 38.0), ("number.o", 0.1))]
    _HL_U["what an entity shows"] = [True, False, True, False, True, False, False, True]
    for name, step in (("a start", lambda u: _hl_or.async_setup(u.hass, u.entry, u.cfg)),
                       ("a cycle", lambda u: _hl_or.async_cycle(u.hass, u.entry, u.cfg, False, False))):
        async with _HlUnit() as u:
            await u.arm()
            await _hl_or.landed(u.entry, "_hl_u", 7.0)
            del u.hass.states._states["number.u"]
            u.cfg["e"] = "number.v"
            if name == "a cycle":
                u.held.left = [("_hl_u", u.held.armed.pop("_hl_u"))]
            await step(u)
            u.entry = FakeEntry(entry_id=u.entry.entry_id)
            await _hl_or._armed_record(u.hass, u.entry)
            _hl_u[f"{name} saves the new name"], _HL_U[f"{name} saves the new name"] = u.armed(), ("number.v", 5.0)


async def _hl_twice():
    """Two exits at once over two entities their slots have left, the first slow: each is given back once."""
    async with _HlUnit() as u:
        answered, take = _asyncio.Event(), u.write

        async def write(hass, entity, value):
            if entity == "number.u":
                await answered.wait()
            return await take(hass, entity, value)
        u.write = write
        await u.arm()
        u.held.armed.clear()
        u.held.left = [("_hl_u", _hl_or.Hold("number.u", 5.0)), ("_hl_u", _hl_or.Hold("number.v", 7.0))]
        tries = []
        for _n in range(2):
            tries.append(_asyncio.ensure_future(u.give()))
            for _m in range(9):
                await _asyncio.sleep(0)
        answered.set()
        _hl_u["two exits over two entities left"] = *await _asyncio.gather(*tries), sorted(u.sent), u.held.left
        _HL_U["two exits over two entities left"] = 1, 1, [("number.u", 5.0), ("number.v", 7.0)], []


async def _hl_row():
    """What v12.0.0's row becomes: a hold on each entity a service can write, and no value last written."""
    from heatpump_optimizer import hold_migration
    for mode in ("select.pump_mode", "sensor.pump_mode"):
        hass, entry = _hl_plant(heat_pump_mode_entity=mode)
        await _ca_pa.store_of(hass, entry.entry_id).async_save({"written": {"mode": ["HEATDHW", 0], "dhw_setpoint": [50.0, 0], "silent": [True, 0]}})
        new = await hold_migration.async_migrated(hass, entry, {"armed": {hold_migration.ROW: None}}, _hl_or._FACTORIES)
        _hl_u[f"the row with {mode}"] = {v["entity_id"]: (v["value"], v.get("written")) for v in new["armed"].values()}
        _HL_U[f"the row with {mode}"] = {**({mode: ("HEATDHW", None)} if mode.startswith("select") else {}),
                                         "number.dhw_set": (50.0, None), _HL_SILENT: (0.0, None)}


async def _hl_disinfection():
    """The switch whose ON raised but arrived is off again once the cycle is over; one with no state is asked nothing and owned by nobody."""
    for name, state, arrives, want in (("an ON that raised and arrived", "off", True, (False, ["switch.d"], 1, "off", [])),
                                       ("an ON that raised and did not", "off", False, (False, ["switch.d"], 1, "off", [])),
                                       ("an ON to a switch with no state", "unknown", False, (False, [], 0, "unknown", []))):
        now, saves, sent = [state], [], []

        async def service(_domain, what, _data, now=now, sent=sent, arrives=arrives):
            sent.append(what)
            if what == "turn_off" or arrives:
                now[0] = what[5:]
            if what == "turn_on":
                raise RuntimeError("timeout")

        async def persist(saves=saves):
            saves.append(1)
        switch = _hl_dis.DisinfectionSwitch(
            {"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": "control"}, service, lambda _e, now=now: now[0])
        switch.persist, switch.observed = persist, False
        on = await switch.turn_on(dhw_blocked=False)
        owned = list(switch.owned)
        on = await switch.turn_on(dhw_blocked=False) or on
        switch.end_boost()
        for _n in range(2):
            switch._readings = {"switch.d": (now[0] == "on" if now[0] in ("on", "off") else None, None)}
            await switch.release(_R11AR_T0)
        _hl_u[name], _HL_U[name] = (on, owned, len(saves), now[0], switch.owned), want


async def _hl_closing():
    hooked = []

    async def hook(*_a):
        hooked.append(1)
    kinds = {**_hl_or.HOLDS, "_hl_u": _hl_or._given_on("a unit", "stop")}
    for name, reason, closing, want in (("a stop runs the hook", "stop", False, 1), ("a stop after an unload does not", "stop", True, 0),
                                        ("a removal does not", "remove", False, 0)):
        async with _HlUnit(before_stop=hook) as u:
            failed = []
            with _BrSwap(_hl_or, HOLDS=kinds, log_held=lambda _o, key, on, *_a, **_k: on and failed.append(key)):
                await u.arm()
                u.held.closing, u.held.later = closing, lambda: hooked.append("timer")
                hooked.clear()
                await _hl_or.async_let_go(u.hass, u.entry, u.cfg, reason)
            _hl_u[name] = hooked.count(1), "timer" in hooked, u.sent, failed
            _HL_U[name] = want, reason == "remove", [("number.u", 5.0)], []
    async with _HlUnit() as u:
        await u.arm()
        hold = u.held.armed.pop("_hl_u")
        u.held.left.append(("_hl_u", hold))
        await _hl_or.async_let_go(u.hass, u.entry, u.cfg, "stop")
        _hl_u["a stop leaves an entity its slot left to the next start"], _HL_U["a stop leaves an entity its slot left to the next start"] = u.sent, []
    async with _HlUnit() as u:
        await u.arm()
        u.held.left.append(("_hl_u", u.held.armed.pop("_hl_u")))
        await _hl_or.async_let_go(u.hass, u.entry, u.cfg, "remove")
        _hl_u["a removal gives it back, though nothing else is held"] = u.sent, u.held.left
        _HL_U["a removal gives it back, though nothing else is held"] = [("number.u", 5.0)], []
    for name, kind in (("a start after a stop that did not land says so", "stop"), ("no other hold is named so", "mode_off")):
        async with _HlUnit() as u:
            with _BrSwap(_hl_or, HOLDS={"_hl_u": _hl_or._given_on("a unit", kind)}):
                await u.arm()
                await _hl_or.async_setup(u.hass, u.entry, u.cfg)
            _hl_u[name], _HL_U[name] = [m.split(";")[0] for m in u.said], (
                ["The last run ended without switching a unit back on"] if kind == "stop" else [])
    _hl_u["names"] = _hl_or._names(["x", "heat_curve", "disinfection"])
    _HL_U["names"] = "the disinfection switch and the heat-curve entity and x"
    async with _HlUnit() as u:
        await u.arm()
        with _BrSwap(_hl_or.fault_hold, held=lambda _entry: True):
            kept = [await _hl_or.async_cycle(u.hass, u.entry, {"e": "number.v"}, off, False) for off in (False, True)]
        _hl_u["a latched fault keeps what the config does not command, until Off"] = kept, u.sent
        _HL_U["a latched fault keeps what the config does not command, until Off"] = [0, 1], [("number.u", 5.0)]


async def _hl_kept():
    """What is saved, and what is read back."""
    saved = []

    class _Store:
        async def async_save(self, data):
            saved.append(data)
    async with _HlUnit() as u:  # a record of v12.0.0 names no registry id: it is asked for once, and kept
        _hl_er.async_get(u.hass).add("number.u", unique_id="u", id="id of u")
        store = _hl_or._store(u.hass, u.entry.entry_id)
        await store.async_save({"armed": {"_hl_u": {"entity_id": "number.u", "value": 5.0}}, "left": {"_hl_u": [{"entity_id": "number.v", "value": 7.0}]}})
        found = []
        for _start in range(2):
            held = await _hl_or._armed_record(u.hass, u.entry)
            found.append((held.armed["_hl_u"].registry_id, held.left[0][1].registry_id))
            _hl_er.async_get(u.hass).entities.pop("number.u", None)
            u.entry = FakeEntry(entry_id=u.entry.entry_id)
        _hl_u["the registry id of an older record"], _HL_U["the registry id of an older record"] = found, [("id of u", None)] * 2
    hold = _hl_or.Hold("number.u", 5.0)
    for what in ({}, {"left": [("k", hold)]}, {"consumers": {"k": {}}}):
        await _hl_or._save(_hl_or._Held(_Store(), **what))
    _hl_u["what is saved"], _HL_U["what is saved"] = [sorted(d) for d in saved], [["armed"], ["armed", "left"], ["armed", "state"]]
    rows = ({"value": 1.0}, {"entity_id": "e"}, {"entity_id": "e", "value": "abc"}, {"entity_id": "e", "value": "HEATDHW", "written": "abc"},
            {"entity_id": "e", "value": None}, {"entity_id": "e", "value": 2, "written": 3, "fixed": True})
    _hl_u["what is read back"] = [_hl_or._hold_of(row) for row in rows]
    _HL_U["what is read back"] = [None, None, None, _hl_or.Hold("e", "HEATDHW"), _hl_or.Hold("e", None), _hl_or.Hold("e", 2.0, True, 3.0)]


async def _hl_owing():
    """The repair at exactly seven days, and its value in the words of a switch."""
    asked = []
    for entity, before in (("switch.u", 0.0), ("switch.u", 1.0), ("number.u", 5.0), ("select.u", "HEATDHW")):
        async with _HlUnit(entity, "x", write_unread=True) as u:
            await u.arm()
            u.held.armed["_hl_u"].before = before
            with _BrSwap(_hl_issues, set_issue=lambda _h, _i, _on, **kw: asked.append(kw["placeholders"]["value"])):
                for days, seconds in ((0, 0), (7, -1), (7, 0)):
                    _ca_dt.freeze(_R11AR_T0 + timedelta(days=days, seconds=seconds))
                    _hl_or._owe(u.hass, u.entry, "_hl_u", u.held.armed["_hl_u"])
                    asked.append(None)
    _hl_u["the repair"] = asked
    _HL_U["the repair"] = [v for said in ("off", "on", "5.0", "Heating + DHW") for v in (None, None, said, None)]


async def _hl_reading():
    """The slots' own rules beside the ledger."""
    hass = FakeHass({"select.m": FakeState("Cooling", attributes={"options": ["Cooling", "Heating"]}), "number.h": FakeState("21.4"),
                     _HL_FAULT: FakeState("on", last_updated=_R11AR_T0 + timedelta(hours=1))})
    try:
        put = await _hl_ps.put("mode", hass, "select.m", "HEATDHW")
    except RuntimeError as err:
        put = str(err)
    after = _hl_fh.FAULT_HOLD_AFTER
    _hl_u["the slots"] = (put, hass.services.calls, _hl_ps.cools(hass, "select.m"), _hl_ps.slot_reading(hass, "night_start_hour", "number.h"),
                          [_hl_fh._long_enough(_R11AR_T0, _R11AR_T0 + after - timedelta(seconds=s)) for s in (0, 1)],
                          _hl_fh._since(None, hass, {"heat_pump_fault_entity": _HL_FAULT}, _R11AR_T0)[0])
    _HL_U["the slots"] = "the select offers no HEATDHW", [], True, 21, [True, False], _R11AR_T0
    cfg = {"heat_curve_displace_entity": "number.c", "heat_curve_target_kind": "persistent"}
    sent = []
    for fixed, before in ((True, 0.0), (False, 30.0)):  # the offset kind's 0, still held, is no level; a level of its own is
        hass, entry = FakeHass({"number.c": FakeState("30", unit="°C", attributes={"min": 20, "max": 60, "step": 1})}), FakeEntry(
            data=cfg, entry_id=f"hlu_{next(_R11AR_IDS)}")
        (await _hl_or._armed_record(hass, entry)).armed["heat_curve"] = _hl_or.Hold("number.c", before, fixed)
        await _wh_hc.write_persistent(hass, entry, _hl_cm.EntryConfig.from_mapping(cfg), 2)
        sent.append([call[2]["value"] for call in hass.services.calls])
    _hl_u["a curve level"], _HL_U["a curve level"] = sent, [[32.0], [32.0]]
    hass, entry = _hl_plant()
    c = await _hl_start(hass, entry)
    inp, held = c.arbiter_inputs(), _ca_pa.state_for(c)
    held.written["mode"] = ("heat", _R11AR_T0)
    _ca_pa._slot_restored("mode", entry, "select.old", "HEATDHW")
    _hl_u["another entity than the slot's leaves its record"], _HL_U["another entity than the slot's leaves its record"] = held.written.get("mode"), ("heat", _R11AR_T0)
    told = []
    with _BrSwap(_ca_pa, _report_write=lambda *a: told.append((a[4], a[5][0], a[-1]))):
        for value in ("heat", "HEATDHW"):
            _ca_pa._slot_restored("mode", entry, "select.pump_mode", value)
            held.written.setdefault("mode", ("heat", _R11AR_T0))
    kept = []  # what a restore of another entity, then of the slot's own, leaves of the arbiter's record
    for supply, water in (("switch.old", "number.old"), ("switch.hp", "number.water_set")):
        _ca_pa._supply_restored(entry, supply, 1.0)
        _ca_pa._space_restored(entry, water, 45.0)
        kept.append((held.supply is not None, "space_setpoint" in held.written))
    _hl_u["whose record a restore ends"], _HL_U["whose record a restore ends"] = kept, [(True, True), (False, False)]
    hass.services.calls.clear()
    hass.states.get("switch.hp").state = "off"
    _hl_u["the arbiter"] = (_ca_pa._everyday_c(inp), _ca_pa._everyday_now(FakeEntry()), told, await _ca_pa._write(c, inp, "space_setpoint", None, _R11AR_T0),
                            hass.services.calls, [_ca_pa._row_waits(hass, entry, c._config, why) for why in ("mode_off", "unload", "remove")])
    _HL_U["the arbiter"] = 50.0, None, [("mode", "heat", "release")], True, [], [True, False, False]


async def _hl_begun():
    """A start hands back at once where the last run left something owed, also on an entity its slot names no more."""
    back = []
    for what in ({"armed": {"_hl_u": _hl_or.Hold("number.u", 5.0)}}, {"left": [("_hl_u", _hl_or.Hold("number.old", 5.0))]}, {}):
        async with _HlUnit() as u:
            _hl_or._RECORDS[u.entry] = _hl_or._Held(_hl_or._store(u.hass, u.entry.entry_id), loaded=True, **what)

            async def _hand_back(what=tuple(what)):
                back.append(what)
            await _hl_or.async_begin(u.hass, u.entry, u.cfg, _hand_back, lambda: True)
    _hl_u["a start's hand-back"], _HL_U["a start's hand-back"] = back, [("armed",), ("left",)]


for _hl_part in (_hl_arming, _hl_giving, _hl_doubted, _hl_twice, _hl_row, _hl_disinfection, _hl_closing, _hl_kept, _hl_owing, _hl_reading, _hl_begun):
    _hl_u[_hl_part.__name__], _HL_U[_hl_part.__name__] = _hl_run(_hl_part()), None
R.check("the ledger's rules one at a time: what is held, what is sent back, what is saved and what is asked of a person",
        _hl_u == _HL_U, f"{ {k: (v, _HL_U.get(k)) for k, v in _hl_u.items() if v != _HL_U.get(k, ...)} }")


# R13-SEAM-STEP-PASS (ADR-R13-002). One pass in the cycle's own order, on one record of what the house can do. The plant is
# the round-11 arbiter's on the real coordinator; the device takes what it is sent, and every answer is read from it.
R.section("R13-SEAM-STEP-PASS: the rows on what the house can do")
_SP_SINGLE = ["Heating", "DHW (Hot Water)"]
_SP_TANK, _SP_MODE, _SP_ROOM = "number.dhw_set", "select.pump_mode", "number.water_set"
_SP_BOTH = {"tuya": "Heating + DHW", "modbus": "Heat + DHW"}
_SP_SELECTS = {"tuya": _R11AR_TUYA, "modbus": _AS_MODBUS, "single": _SP_SINGLE}


class _Sp:
    """One house: the select reads ``select``, the plan is ``duties`` for two hours, the switch has been on three minutes."""

    def __init__(self, select="Heating", options=_R11AR_TUYA, duties="s" * 8, tank=47.0, hysteresis=5.0, room="21", out="-5", dis="off",
                 entry_id=None, hass=None, **config):
        self.hass = _r11ar_hass() if hass is None else hass
        for ent, st in ({} if hass is not None else {
                _SP_MODE: FakeState(select, attributes={"options": list(options)}),
                _SP_TANK: FakeState("47", attributes={"min": 10, "max": 63, "step": 1}),
                _SP_ROOM: FakeState("20", attributes={"min": 5, "max": 63, "step": 1}),
                "switch.hp": FakeState("on", last_updated=_R11AR_T0 - timedelta(minutes=3)),
                "sensor.indoor": FakeState(room, unit="°C"), "sensor.outdoor": FakeState(out, unit="°C"),
                "switch.dis": FakeState(dis)}).items():
            self.hass.states.set(ent, st)
        self.entry = FakeEntry(data={**_r11ar_config(), **config}, entry_id=entry_id or f"sp_{next(_R11AR_IDS)}")
        self.c, self.sent = _r11ar_coord(self.hass, self.entry), []
        self.c._mode, self.c._optimization_result = _PA_AUTO, _r11ar_plan(duties)
        self.c._legionella.disinfect.memo = dis == "on"
        now = self.c._current_state
        now.dhw_temperature, now.dhw_start_hysteresis_k, now.outdoor_temperature = tank, hysteresis, float(out)

    async def run(self, *minutes):
        for m in minutes:
            await _r11ar_cycle(self.c, m)
            self.sent += [(m, _r11ar_key(d), d.get("option", d.get("value"))) for _do, _s, d in _r11ar_settle(self.hass)]
        return self

    def to(self, entity):
        return [v for _m, e, v in self.sent if e == entity]

    def read(self, entity):
        return self.hass.states.get(entity).state


def _sp(fn, *args, **kw):
    """The run's answer, or its exception by name."""
    return _as(fn, *args, **kw)


async def _sp_cells(hot_water, duties=("s", "-", "b"), minutes=(1, 16), **config):
    """What one house after another sends its tank set-point and its select, per select, duty and unit."""
    out = {}
    for name, options in _SP_SELECTS.items():
        for duty in duties:
            for unit in ("flow", "indoor"):
                h = await _Sp(_SP_BOTH.get(name, "Heating"), options, duty * 8, dhw_enabled=hot_water, space_setpoint_unit=unit, **config).run(*minutes)
                out[name, duty, unit] = (h.to(_SP_TANK), h.to(_SP_MODE))
    return out


_sp_off, _sp_on = _sp(_sp_cells, False), _sp(_sp_cells, True)
R.check(
    "#5092: with hot water off no row sends the tank's set-point or moves a select that heats, over three selects, "
    "three duties and both units; null control: with hot water on every cell is sent a set-point",
    isinstance(_sp_off, dict) and len(_sp_off) == 18 and not any(t or m for t, m in _sp_off.values())
    and isinstance(_sp_on, dict) and all(t for t, _m in _sp_on.values()),
    f"off {_sp_off!r} on {_sp_on!r}",
)


async def _sp_left(options, hot_water=False):
    """A pump somebody left in hot water only, a heating step planned: what the select is sent."""
    return (await _Sp("DHW (Hot Water)", options, dhw_enabled=hot_water).run(1, 2, 16)).to(_SP_MODE)


_sp_dhw_only = {k: _sp(_sp_left, v) for k, v in _SP_SELECTS.items() if k != "modbus"}
R.check(
    "#5092: with hot water off a heating step moves the pump only out of a mode that does not heat, once, to the "
    "mode with hot water in it where the select has one; null control: with hot water on, to Heating alone",
    _sp_dhw_only == {"tuya": ["Heating + DHW"], "single": ["Heating"]} and _sp(_sp_left, _R11AR_TUYA, True) == ["Heating"],
    f"{_sp_dhw_only!r} on {_sp(_sp_left, _R11AR_TUYA, True)!r}",
)


async def _sp_switched_off(select, options):
    """Hot water on for a heating step, then the option off and a restart: what the house reads, and what a person sets then."""
    a = await _Sp(select, options, space_setpoint_unit="flow").run(1, 2)
    held = a.read(_SP_MODE), float(a.read(_SP_TANK))
    b = await _Sp(hass=a.hass, entry_id=a.entry.entry_id, dhw_enabled=False).run(16, 17)
    back, sent = (b.read(_SP_MODE), float(b.read(_SP_TANK))), (b.to(_SP_MODE), b.to(_SP_TANK))
    b.hass.states.get(_SP_TANK).state, b.sent = "44", []
    await b.run(18, 31, 46)
    return held, back, sent, float(b.read(_SP_TANK)), b.to(_SP_TANK) + b.to(_SP_MODE)


_sp_opt = {"tuya": _sp(_sp_switched_off, "Heating + DHW", _R11AR_TUYA), "modbus": _sp(_sp_switched_off, "Heat + DHW", _AS_MODBUS),
           "single": _sp(_sp_switched_off, "Heating", _SP_SINGLE)}
R.check(
    "#5092: hot water switched off in the options gives the tank its everyday set-point and the pump its own thermostats "
    "back, once each, and a person's set-point then stands",
    all(isinstance(v, tuple) for v in _sp_opt.values())
    and {k: v[1] for k, v in _sp_opt.items()} == {"tuya": ("Heating + DHW", 50.0), "modbus": ("Heat + DHW", 50.0), "single": ("Heating", 50.0)}
    and all(v[3:] == (44.0, []) and max(map(len, v[2])) <= 1 for v in _sp_opt.values())
    and _sp_opt["modbus"][0][1] == 30.0,
    f"{_sp_opt!r}",
)


async def _sp_idle(select, options, tank=47.0, switch="switch.hp", minutes=(1, 2)):
    return float((await _Sp(select, options, "-" * 8, tank=tank, heat_pump_switch_entity=switch).run(*minutes)).read(_SP_TANK))


_sp_through = {name: _sp(_sp_idle, *args, switch="") for name, args in {
    "modbus": ("Heat + DHW", _AS_MODBUS), "tuya both": ("Heating + DHW", _R11AR_TUYA), "tuya hot water": ("DHW (Hot Water)", _R11AR_TUYA),
    "single": ("DHW (Hot Water)", _SP_SINGLE), "unrecognised": ("Mystery", ["Mystery"])}.items()}
R.check(
    "#5186: with no power switch the pump runs through an idle step, so the tank is asked for no charge (30, under tank 47 "
    "and hysteresis 5) in every mode that makes hot water or is unknown",
    set(_sp_through.values()) == {30.0}, f"{_sp_through!r}",
)
_sp_idle_null = {
    "heating only": _sp(_sp_idle, "Heating", _R11AR_TUYA, switch=""), "short of the tap": _sp(_sp_idle, "Heat + DHW", _AS_MODBUS, 36.0, ""),
    "a switch, heating": _sp(_sp_idle, "Heating", _R11AR_TUYA), "a switch, unrecognised": _sp(_sp_idle, "Mystery", ["Mystery"])}
R.check(
    "#5186 null control: a select in Heating, a tank short of the tap and a house with a power switch keep the configured 50",
    set(_sp_idle_null.values()) == {50.0}, f"{_sp_idle_null!r}",
)


async def _sp_let_go(options, case, tank=46.0):
    """Minutes the select bars the house from heating after the arbiter let go of an all hot-water plan, and its tank likewise.
    No indoor reading is fresh, which the lease counts as a house under its plan."""
    h = _Sp("Heating", options, "d" * 8, tank=tank, hysteresis=None, out="-15" if case == "lease" else "2")
    lo, hi = {"lease": (35, 120), "stale": (20, 200), "ended": (125, 300)}[case]
    barred = [0, 0]
    for m in range(0, hi, 5):
        if case == "stale" and m == lo:
            h.c._plan_is_stale = lambda *_a, **_k: True
        await h.run(m)
        can = _ca_pm.capability(h.read(_SP_MODE))
        if m >= lo:
            barred[0] += 5 * (not can.space_heat)
            barred[1] += 5 * (not can.dhw)
    return barred[0], barred[1], hi - lo


_sp_free = {case: _sp(_sp_let_go, _SP_SINGLE, case) for case in ("ended", "stale", "lease")}
_sp_free_null = {case: _sp(_sp_let_go, _R11AR_TUYA, case) for case in ("ended", "stale", "lease")}
R.check(
    "#5236: a select with single duties only goes to Heating when the plan ends, goes stale or the lease lapses on a cold "
    "house; null control: with Heating + DHW offered neither the house nor the tank is barred",
    all(isinstance(v, tuple) and v[0] == 0 for v in _sp_free.values())
    and all(isinstance(v, tuple) and v[:2] == (0, 0) for v in _sp_free_null.values()),
    f"{_sp_free!r} null {_sp_free_null!r}",
)
_sp_turns = {case: _sp(_sp_let_go, _SP_SINGLE, case, 30.0) for case in ("ended", "stale")}
R.check(
    "#5236: left to itself with the tank short of the tap, such a pump gives hot water and the house turns of one lease "
    "each, neither longer than the other by more than a lease",
    all(isinstance(v, tuple) and min(v[:2]) > 0 and abs(v[0] - v[1]) <= _ca_pa.LEASE_MINUTES and v[0] + v[1] == v[2] for v in _sp_turns.values()),
    f"{_sp_turns!r}",
)


async def _sp_cycle_held(options, out="2", minutes=(2,)):
    return (await _Sp("Heating", options, dis="on", out=out, tank=52.0).run(*minutes)).read(_SP_MODE)


_sp_dis = {"single": _sp(_sp_cycle_held, _SP_SINGLE), "tuya": _sp(_sp_cycle_held, _R11AR_TUYA),
           "cold house": _sp(_sp_cycle_held, _SP_SINGLE, "-15", (1, 20, 32, 40))}
R.check(
    "#5236: a disinfection held over a heating step runs in hot water on a select with single duties only, and a house "
    "under its plan gets Heating back after the lease; null control: Heating + DHW where it is offered",
    _sp_dis == {"single": "DHW (Hot Water)", "tuya": "Heating + DHW", "cold house": "Heating"}, f"{_sp_dis!r}",
)


async def _sp_boosted(options):
    """A hot-water boost over a heating step on a warm tank: what the select is sent."""
    h = _Sp("Heating", options, "s" * 8, tank=47.0)
    _ca_boost.held_for(h.c).until[_ca_boost.CHANNEL_DHW] = _R11AR_T0 + timedelta(hours=2)
    return (await h.run(1, 2)).to(_SP_MODE)


_sp_bo = {k: _sp(_sp_boosted, _SP_SELECTS[k]) for k in ("single", "tuya")}
R.check("#5236: a hot-water boost over a heating step gets its hot water on a select with single duties only; null control: Heating + DHW where it is offered",
        _sp_bo == {"single": ["DHW (Hot Water)"], "tuya": ["Heating + DHW"]}, f"{_sp_bo!r}")


# R13-SEAM-STEP-PASS: one pass a minute, in the cycle's own order, on the plan the pump serves.


class _SpDay(_Sp):
    """A house with real cuts: one cycle at minute 1, then the integration's own minute ticker, the device taking each write at once."""

    async def day(self, upto, start=1, reasons=None, each=lambda _h, _m: None):
        plan, c = self.c._optimization_result, self.c
        plan.dhw_reasons = list(reasons or ["partial" if kw > 0 else "" for kw in plan.dhw_power_schedule])
        plan.heat_pump_on_schedule = [a + b > 0 for a, b in zip(plan.power_schedule, plan.dhw_power_schedule)]
        c._thermal_params.dhw_legionella_enabled, real = True, self.hass.services.async_call

        async def lands(*a, **kw):
            out = await real(*a, **kw)
            self.sent += [(self.m, _r11ar_key(d), d.get("option", d.get("value", s))) for _do, s, d in _r11ar_settle(self.hass)]
            return out
        self.hass.services.async_call, held = lands, _ca_pa.state_for(c)
        for self.m in range(start, upto):
            _ca_dt.freeze(_R11AR_T0 + timedelta(minutes=self.m))
            if self.m == start:
                c._pump_signals = _ca_pa.own(c, _ca_pa.pump_signals.PumpSignals(  # this cycle's reading
                    mode=_ca_pm.capability(self.read(_SP_MODE)), mode_observed=True))
                c._cut_action()
                await c._actuate_plan()
            else:
                if getattr(held.wiring, "row", None) is None:  # two tickers, the row's first
                    await _ca_pa.apply(c)
                await _step_pass.supply_tick(held, held.wiring)
            each(self, self.m)
        return self


async def _sp_refused(tank, switch, duties="dddd" + "-" * 8, select="Heating + DHW"):
    """How the power switch stands after an hour of ``duties``."""
    h = _SpDay(select, duties=duties, tank=tank, hysteresis=5.0, dhw_temp_entity="sensor.tank")
    h.hass.states.set("sensor.tank", FakeState(str(tank), unit="°C"))
    h.hass.states.get("switch.hp").state = switch
    h.hass.states.get("switch.hp").last_changed = h.hass.states.get("switch.hp").last_updated = _R11AR_T0 - timedelta(hours=1)
    await h.day(59)
    return h.read("switch.hp")


_sp_ref = {(t, s, d[0]): _sp(_sp_refused, t, s, d) for t in (47.0, 40.0) for s in ("on", "off") for d in ("dddd" + "-" * 8, "bbbb" + "-" * 8)}
R.check(
    "#5083: a hot-water run the pump would not start (tank 47, target 50 less 5) leaves the switch off, and turns one off that was on; null "
    "control: a tank at 40 is charged, and a shared step heats the house either way",
    _sp_ref == {(t, s, d): "off" if (t, d) == (47.0, "d") else "on" for t, s, d in _sp_ref}, f"{_sp_ref!r}",
)


async def _sp_disinfects(duties, reasons, select="Heating", follows=True, upto=44):
    """The minutes of the commanded disinfection (from 15 on) the switch is not on, and the tank's set-point each minute."""
    h, late, target = _SpDay(select, duties=duties, tank=40.0, hysteresis=None), [], {}
    if not follows:
        h.hass.states.get(_SP_MODE).attributes["options"] = ["Heating"]

    def each(h, m):
        target[m] = float(h.read(_SP_TANK))
        if m >= 15 and h.read("switch.dis") != "on":
            late.append(m)
    await h.day(upto, reasons=reasons, each=each)
    return late, target, h.c._legionella.disinfect.on_attempts


_SP_LEG = ["", "legionella", "legionella", "partial"] + [""] * 4
_sp_dis_on = _sp(_sp_disinfects, "sddd----", _SP_LEG)
_sp_dis_held = _sp(_sp_disinfects, "sddd----", _SP_LEG, "Heating", False, 30)
R.check(
    "#5210: the disinfection switch goes on in the minute the disinfection step begins, after a heating step too, because its guard asks "
    "the mode the select shows now; null control: a pump that makes no hot water is asked nothing and no try is used up",
    isinstance(_sp_dis_on, tuple) and _sp_dis_on[0] == [] and _sp_dis_on[2] == 1
    and isinstance(_sp_dis_held, tuple) and _sp_dis_held[0] == list(range(15, 30)) and _sp_dis_held[2] == 0,
    f"{_sp_dis_on!r} held {_sp_dis_held!r}",
)
_sp_edge = _sp(_sp_disinfects, "dddd----", ["partial", "legionella", "partial", "partial"] + [""] * 4, "DHW (Hot Water)")
R.check(
    "#5211: at each step's first minute the tank is asked for that step's own temperature: 50, 60 from minute 15, and not the step's before",
    isinstance(_sp_edge, tuple) and [_sp_edge[1][m] for m in (1, 14, 15, 16)] == [50.0, 50.0, 60.0, 60.0], f"{_sp_edge!r}",
)


async def _sp_resolved(probe):
    """A hot-water step whose plan is solved again five minutes into it, the tank at 40 with a probe or none: the select's and the switch's writes."""
    h = _SpDay("Heating", duties="sdd-----", tank=40.0, hysteresis=5.0, **({"dhw_temp_entity": "sensor.tank"} if probe else {}))
    h.hass.states.set("sensor.tank", FakeState("40.0", unit="°C"))

    def each(house, minute):
        if minute == 20:
            new = house.c._optimization_result = _r11ar_plan("dd------", _R11AR_T0 + timedelta(minutes=15))
            new.dhw_reasons, new.heat_pump_on_schedule = ["partial"] * 2 + [""] * 6, [True] * 2 + [False] * 6
    await h.day(50, each=each)
    return [(m, v) for m, e, v in h.sent if e in (_SP_MODE, "switch.hp")]


_sp_re = [_sp(_sp_resolved, probe) for probe in (False, True)]
R.check("a charge is carried through a re-solve in the middle of its step, with no tank probe as with one: one mode, and the switch off only as the plan goes idle",
        _sp_re == [[(1, "Heating"), (1, "turn_on"), (15, "DHW (Hot Water)"), (45, "turn_off")]] * 2, f"{_sp_re!r}")


async def _sp_read_late():
    """An unload while the stored record is being read: what is on disk after, and after the read has landed."""
    stored, opened, go = {"written": {"dhw_setpoint": [50.0, _R11AR_T0.isoformat()]}}, [], _asyncio.Event()
    held = _ca_pa.ArbiterState()

    async def reads(_store, _what):
        await go.wait()
        return stored
    with _BrSwap(_ca_pa.arbiter_record, load_mapping=reads):
        load = _asyncio.create_task(_ca_pa.arbiter_record.load_record(held, lambda: SimpleNamespace(bounded=lambda *_a: None), None))
        await _asyncio.sleep(0)
        opened.append(held.loaded)
        go.set()
        await load
    return opened + [held.loaded, held.written["dhw_setpoint"][0]]


R.check("a record still being read is not one that is loaded, so an unload meanwhile saves nothing over it; null control: read, it is",
        (_sp_rl := _sp(_sp_read_late)) == [False, True, 50.0], f"{_sp_rl!r}")


def _sp_heats(duty=None, served=True, switch="on", frost=False, mode=_PA_AUTO, **config):
    """Whether the pump heats the house now, after a pass that served ``duty``."""
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data={**_r11ar_config(), **config}, entry_id=f"sp_{next(_R11AR_IDS)}"))
    c._mode, held = mode, _ca_pa.state_for(c)
    c.hass.states.get("switch.hp").state = switch
    held.frost_holding, held.served = frost, SimpleNamespace(duty=duty) if served else None
    return _ca_pa.heats_house(c)


_sp_heat = {"a heating leg kept": _sp_heats("space"), "left to its thermostats": _sp_heats(None), "a frost hold": _sp_heats("dhw", frost=True)}
_sp_cool = {"hot water": _sp_heats("dhw"), "idle": _sp_heats("idle"), "switched off": _sp_heats("space", switch="off"),
            "nothing served yet": _sp_heats(served=False), "duty observed": _sp_heats("space", pump_duty_mode="observe"), "Off": _sp_heats("space", mode="off")}
R.check("#5103: the space pump hears that the heat pump heats the house on a step that books hot water or nothing, where the last pass served it so; "
        "null control: not in hot water, idle, switched off, with no pass or where Control does not hold the pump",
        set(_sp_heat.values()) == {True} and set(_sp_cool.values()) == {False}, f"{_sp_heat} {_sp_cool}")


async def _sp_hung_row(off):
    """A minute pass beside a row whose call never returns: what it writes, the switch last commanded on or off."""
    held, done = _ca_pa.ArbiterState(), []
    held.supply = (_R11AR_T0 - timedelta(minutes=15), off)

    async def step(name, *_a, **_k):
        done.append(name)
        return False
    wiring = _step_pass.SupplyWiring(lambda: SimpleNamespace(entry_released=False, config={"heat_pump_switch_entity": "switch.hp"}), None,
                                 lambda on: step(f"switch {on}"), None, tail=lambda **_k: step("tail"), row=lambda: step("row"))
    async with held.lock:
        with _BrSwap(_step_pass, step_gate=lambda *_a: True, step_supply=lambda *_a: not off):
            await _asyncio.wait_for(_step_pass.supply_tick(held, wiring, _R11AR_T0), 5)
    return done


_sp_hung = (_sp(_sp_hung_row, True), _sp(_sp_hung_row, False))
R.check("a row in a call that does not return keeps neither the switch-off nor the tail of the new step waiting", _sp_hung == (["switch False", "tail"], ["tail"]), f"{_sp_hung}")


from heatpump_optimizer import pump_schedule as _sp_ps  # noqa: E402
from heatpump_optimizer.legionella import FollowerCycle as _sp_Follower  # noqa: E402


async def _sp_rules():
    """The pass's rules one at a time, each at its edge."""
    out, held, gone, released = {}, _ca_pa.ArbiterState(), [], [False]
    wiring = {row: _step_pass.SupplyWiring(lambda: SimpleNamespace(hass=FakeHass({}), entry_released=released[0]), None, None, None,
                                           row=(lambda: None) if row else None) for row in (False, True)}
    for row in (False, True):
        for had in (False, True):
            held = _ca_pa.ArbiterState()
            if had:
                held.row_unsub = lambda: gone.append(1)
                held.unsubs.append(held.row_unsub)
            _step_pass.note_supply(held, wiring[row], True, _R11AR_T0)
            out["a pass with the row ends the row's own ticker", row, had] = (len(gone), held.row_unsub is None, len(held.unsubs), held.ticks())
            gone.clear()
    follow = [0]

    async def followed(_tank):
        follow[0] += 1
    out["a follow tells what it still owes"] = [await _sp_Follower(followed, lambda owes=owes: owes).async_follow() for owes in (True, False)]
    plan = SimpleNamespace(timestamps=[_R11AR_T0 + timedelta(minutes=15 * i) for i in range(6)], power_schedule=[0.0, 1.5, 0.0, 0.0, 1.5, 1.5],
                           dhw_power_schedule=[2.0, 2.0, 2.0, 0.0, 2.0], heat_pump_on_schedule=[True, True, True, False, True, True])
    rec = SimpleNamespace(run_open=False, run_step=_R11AR_T0)
    served = _al_ds.served_plan(rec, plan, _R11AR_T0)
    out["a refused run goes with its flags, to its end and no further"] = (served.dhw_power_schedule, served.heat_pump_on_schedule)
    out["a run judged on another step, open or unjudged, stands"] = [_al_ds.served_plan(SimpleNamespace(run_open=o, run_step=s), plan, _R11AR_T0) is plan
                                                                     for o, s in ((False, None), (True, _R11AR_T0), (None, _R11AR_T0))]
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=_r11ar_config(), entry_id=f"sp_{next(_R11AR_IDS)}"))
    c._mode, held, inp = _PA_AUTO, _ca_pa.state_for(c), c.arbiter_inputs()
    inp.state.room_temperature, inp.state.outdoor_temperature = 15.0, 5.0
    for served_duty, minutes in (("dhw", 90), ("dhw", 91), ("space", 5)):
        held.dhw_since = _R11AR_T0
        with _BrSwap(_ca_pa, _below_plan=lambda *_a: True):
            out["the lease", served_duty, minutes] = (_ca_pa._leased(inp, held, served_duty, _R11AR_T0 + timedelta(minutes=minutes)), held.dhw_since is None)
    _ca_pa._listen(c)
    first = len(held.unsubs)
    _ca_pa._listen(c)
    out["a house is listened to once"] = len(held.unsubs) - first
    for duty, gone_entry in (("control", False), ("control", True), ("off", False)):
        c = _r11ar_coord(_r11ar_hass(), FakeEntry(data={**_r11ar_config(), "pump_duty_mode": duty}, entry_id=f"sp_{next(_R11AR_IDS)}"))
        c._mode, c._entry_released = _PA_AUTO, gone_entry
        _ca_pa.state_for(c)
        _ca_pa._supply_restored(c.entry, "switch.hp", 1.0)
        out["the row ticks again once the supply is handed back", duty, gone_entry] = _ca_pa.state_for(c).ticks()
    for kept in (False, True):
        held, ran = _ca_pa.ArbiterState(), []

        async def write(name, ran=ran):
            ran.append(name)
        held.step_cut, held.step_pending, held.owing = _R11AR_T0, True, {1}
        again = _step_pass.SupplyWiring(lambda: SimpleNamespace(entry_released=False), None, None, None, kept=lambda kept=kept: kept,
                                        tail=lambda held=held: _step_pass.run_writers(held, lambda: SimpleNamespace(entry_released=False), [lambda n=n: write(n) for n in range(3)]))
        with _BrSwap(_step_pass, step_gate=lambda *_a: True, in_step=lambda *_a: True):
            await _step_pass._step_writes(held, again, _R11AR_T0)
        out["a write owed runs alone, unless the pump is in the other duty", kept] = ran
    released[0] = True
    out["a released entry commands no supply"] = _step_pass._supply_due(held, wiring[False], _R11AR_T0)
    params = SimpleNamespace(one_store=False, buffer_tank_volume=100.0)
    out["a tank of 100 litres feeds the rooms"] = [_sp_ps.fed_by_a_store(SimpleNamespace(**{**vars(params), "buffer_tank_volume": v}), {}) for v in (99.0, 100.0)]
    idle = SimpleNamespace(power_schedule=[0.0] * 4, dhw_power_schedule=[0.0] * 4, timestamps=plan.timestamps[:4])
    out["a curve moved by more than 0.01 is driven"] = [_sp_ps.space_pump_follows(idle, {"displace_value": d}, _R11AR_T0, 0.25, [(25.0, 20.0)], 10.0)[0] for d in (0.01, 0.02)]
    return out


_sp_ru = _sp(_sp_rules)
_SP_RU = {
    ("a pass with the row ends the row's own ticker", False, False): (0, True, 0, False), ("a pass with the row ends the row's own ticker", False, True): (0, False, 1, True),
    ("a pass with the row ends the row's own ticker", True, False): (0, True, 0, True), ("a pass with the row ends the row's own ticker", True, True): (1, True, 0, True),
    "a follow tells what it still owes": [True, False],
    "a refused run goes with its flags, to its end and no further": ([0.0, 0.0, 0.0, 0.0, 2.0], [False, True, False, False, True, True]),
    "a run judged on another step, open or unjudged, stands": [True] * 3,
    ("the lease", "dhw", 90): ("dhw", False), ("the lease", "dhw", 91): (None, False), ("the lease", "space", 5): ("space", True),
    "a house is listened to once": 0,
    ("the row ticks again once the supply is handed back", "control", False): True, ("the row ticks again once the supply is handed back", "control", True): False,
    ("the row ticks again once the supply is handed back", "off", False): False,
    ("a write owed runs alone, unless the pump is in the other duty", False): [1],
    ("a write owed runs alone, unless the pump is in the other duty", True): [0, 1, 2],
    "a released entry commands no supply": None, "a tank of 100 litres feeds the rooms": [False, True], "a curve moved by more than 0.01 is driven": [False, True]}
R.check("the pass's rules one at a time: its one ticker, what it owes, the plan it serves, the lease and the space pump's facts, each at its edge",
        _sp_ru == _SP_RU, f"{ {k: (v, _SP_RU.get(k)) for k, v in _sp_ru.items() if v != _SP_RU.get(k, ...)} if isinstance(_sp_ru, dict) else _sp_ru }")


# R13-SEAM-STEP-PASS: an idle step stands the space pump, and only where nothing else gives the rooms heat.

def _sp_circ(name, duty="-", displace=-3.3, before=None, states=None, **extra):
    """What the space pump is told on a mild day with the rooms at 22 °C over a floor of 20, on a step of ``duty`` cut by the
    optimizer's own cutter. The plan names a displace, as every solve does."""
    hass, coord = _ts_coord(f"sp_{name}", {"sensor.indoor": FakeState("22.0", unit="°C"), **(states or {})}, 0.0,
                            **{"mixing_valve_mode": None, "buffer_tank_volume": None, **extra})
    plan = coord._optimization_result = _r11ar_plan(duty * 96, _TS_T0)
    plan.displace_schedule = [displace] * 96
    _ca_dt.freeze(_TS_T0)
    coord._cut_action()
    _ca_run(_ts_pass(coord, before=None if before is None else (lambda: before(coord))))
    return _rf_sent(hass)[-1][0]


_SP_CURVE = dict(heat_curve_displace_entity="number.curve", states={"number.curve": FakeState("0")})
_sp_stands = {k: _sp_circ(f"stand_{i}", **v) for i, (k, v) in enumerate({
    "idle": {}, "hot water only": dict(duty="d"), "the curve at rest": dict(displace=0.0, **_SP_CURVE)}.items())}
R.check("#5104, #5103: with no heat-curve output an idle step stands the pump though the plan names a displace, and so does a step for hot water only",
        set(_sp_stands.values()) == {"turn_off"}, f"{_sp_stands}")
_sp_runs = {k: _sp_circ(f"run_{i}", **v) for i, (k, v) in enumerate({
    "heating": dict(duty="s"), "both": dict(duty="b"), "a curve the plan drives": _SP_CURVE, "freezing": dict(states={"sensor.outdoor": FakeState("-1.0", unit="°C")}),
    "near its floor": dict(states={"sensor.indoor": FakeState("20.2", unit="°C")}), "a lost thermometer": dict(states={"sensor.indoor": FakeState("unavailable")}),
    "500 L with no valve": dict(buffer_tank_volume=500.0), "500 L behind a valve, under the top": dict(buffer_tank_volume=500.0, mixing_valve_mode="manual"),
    "combi store": dict(combi_store="layered", dhw_enabled=True, mixing_valve_mode="manual"), "wood furnace": dict(wood_furnace_enabled=True),
    "outside heat": dict(before=lambda c: setattr(c, "_external_heat_active", True)), "space boost": dict(before=_ts_boost), "fault held": dict(before=_ts_fault),
    "second source": dict(before=lambda c: _ts_cm.hybrid_source.adopt(c, _ts_cm.hybrid_source.HybridFlags(manual=True)), hybrid_source_enabled=True)}.items())}
R.check("null control: the pump runs on a step that gives the house heat, and on an idle one wherever a tank, a fire, a second source or an override "
        "does, the house is cold or nothing reads it", set(_sp_runs.values()) == {"turn_on"}, f"{_sp_runs}")


# R13-SEAM-STEP-PASS (F1): when the hot-water lease lapses inside a step, the minute pass wakes the tail so the space
# pump starts in that minute; and _space_facts passes heats_house(coord) as served=.
def _sp_lapse_circ():
    """Drive a hot-water lease lapse inside a step through step_pass.supply_tick on the real coordinator."""
    async def _run():
        t0, options = _TS_T0, ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling"]
        def _num(v, lo, hi, st, u):
            return FakeState(v, unit=u, last_updated=t0 - timedelta(hours=2), attributes={"min": lo, "max": hi, "step": st})
        hass = FakeHass({
            "switch.hp": FakeState("off", last_updated=t0 - timedelta(hours=2)),
            "switch.circ": FakeState("off"),
            "select.mode": FakeState("Heating", last_updated=t0 - timedelta(hours=2), attributes={"options": options}),
            "number.dhw": _num("50", 25, 65, 1, "°C"), "number.space": _num("35", 20, 63, 0.5, "°C"),
            "sensor.tank": FakeState("47", unit="°C"), "sensor.indoor": FakeState("20.6", unit="°C"),
            "sensor.outdoor": FakeState("4.0", unit="°C"), "sensor.power": FakeState("0.05", unit="kW"),
        })
        def _put(e, text):
            s = hass.states.get(e)
            f = FakeState(text, last_updated=_ca_dt.utcnow(), attributes=s.attributes)
            f.last_changed = _ca_dt.utcnow() if text != s.state else s.last_changed
            hass.states.set(e, f)
        async def _call(_domain, service, data=None, **_k):
            e = (data or {}).get("entity_id")
            v = (data or {}).get("option", (data or {}).get("value", (data or {}).get("temperature", service)))
            if e and hass.states.get(e) is not None:
                _put(e, {"turn_on": "on", "turn_off": "off"}.get(service, str(v)))
        hass.services.async_call = _call
        entry = FakeEntry(data={
            "price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home", "frost_hold": False,
            "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.mode",
            "space_circulation_pump_entity": "switch.circ", "dhw_setpoint_entity": "number.dhw",
            "space_setpoint_entity": "number.space", "space_setpoint_unit": "flow", "dhw_temp_entity": "sensor.tank",
            "dhw_tank_volume": 200.0, "dhw_setpoint": 50.0, "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "heat_pump_power_entity": "sensor.power",
            "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0, "staleness_watchdog_enabled": False,
            "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0, "buffer_tank_volume": 0.0,
            "dhw_enabled": True, "pump_duty_mode": "control",
        }, entry_id=f"sp_lapse_{next(_R11AR_IDS)}")
        coord = Coord(hass, entry)
        entry.runtime_data, coord._mode = coord, "auto"
        plan = coord._optimization_result = _r11ar_plan("d" * 96, t0)
        plan.room_temp_trajectory = [21.0] * 97
        plan.displace_schedule = [0.0] * 96
        held = _ca_pa.state_for(coord)
        out = {}
        try:
            _ca_dt.freeze(t0 + timedelta(seconds=20))
            await coord._update_current_state()
            coord._last_optimization = _ca_dt.now()
            coord._cut_action()
            await coord._apply_action()
            async with held.tail_lock:
                await held.run_tail(coord._async_step_tail)
            # Step 8 starts at minute 120; keep the plan fresh and place dhw_since so the 90-minute lease holds at 121 and lapses at 122.
            _ca_dt.freeze(t0 + timedelta(minutes=120, seconds=20))
            coord._last_optimization = _ca_dt.now()
            held.dhw_since = t0 + timedelta(minutes=31, seconds=20)
            _put("sensor.power", "2.4")
            await _step_pass.supply_tick(held, held.wiring, _ca_dt.now())
            for minute in (121, 122):
                _ca_dt.freeze(t0 + timedelta(minutes=minute, seconds=20))
                await _step_pass.supply_tick(held, held.wiring, _ca_dt.now())
                out[minute] = (hass.states.get("select.mode").state, hass.states.get("switch.circ").state, _ca_pa.heats_house(coord))
            return out
        finally:
            _ca_dt.freeze(None)
    return _ca_run(_run())


_sp_lapse = _sp_lapse_circ()
R.check("when the hot-water lease lapses inside a step, the minute pass runs the tail and starts the space circulation pump in that minute",
        _sp_lapse == {121: ("DHW (Hot Water)", "off", False), 122: ("Heating + DHW", "on", True)}, f"{_sp_lapse!r}")

_sp_served_sw = dict(heat_pump_switch_entity="switch.hp", pump_duty_mode="control", states={"sensor.indoor": FakeState("22.0", unit="°C"), "switch.hp": FakeState("on")})
_sp_served = {
    label: _sp_circ(f"served_{i}", duty="d", before=lambda c, d=duty: setattr(_ca_pa.state_for(c), "served", SimpleNamespace(duty=d)), **_sp_served_sw)
    for i, (label, duty) in enumerate((("space served", "space"), ("dhw served", "dhw")))
}
R.check("_space_facts passes heats_house as served=: on a hot-water step serving heating the space pump turns on; null control: serving hot water turns it off",
        _sp_served == {"space served": "turn_on", "dhw served": "turn_off"}, f"{_sp_served!r}")

def _sp_stands_edges():
    out = {}
    for label, state, written, alone, entity in (
        ("none configured", "off", 0.0, False, None),
        ("running", "on", 0.0, False, "switch.circ"),
        ("unavailable", "unavailable", 0.0, False, "switch.circ"),
        ("tank stop", "off", 0.0, True, "switch.circ"),
        ("person switched off", "off", 1.0, False, "switch.circ"),
        ("never commanded", "off", None, False, "switch.circ"),
        ("commanded off", "off", 0.0, False, "switch.circ"),
    ):
        hass = FakeHass({"switch.circ": FakeState(state)})
        entry = FakeEntry(data={}, entry_id=f"sp_st_{next(_R11AR_IDS)}")
        _ts_circ._standing(entry).alone = alone
        if written is not None:
            _ts_circ.commanded(entry)["switch.circ"] = _ts_circ.Standing(written=written)
        out[label] = _ts_circ.space_stands(hass, entry, entity)
    return out


_sp_st = _sp_stands_edges()
_SP_ST = {
    "none configured": False, "running": False, "unavailable": False, "tank stop": False,
    "person switched off": False, "never commanded": True, "commanded off": True,
}
R.check("circulation.space_stands is true only when a configured pump stands off with no tank stop and no standing on command",
        _sp_st == _SP_ST, f"{_sp_st!r}")


sys.exit(R.close("FEATURE CHECKS (ACTUATION SEAM)"))
