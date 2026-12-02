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
import sys
from datetime import datetime, timedelta
from types import SimpleNamespace

from homeassistant.util import dt as _ca_dt

from harness import FakeEntry, FakeHass, FakeState, Results, UTC
from plants import _LC_DATA

from heatpump_optimizer import boost as _ca_boost
from heatpump_optimizer import pump_arbiter as _ca_pa
from heatpump_optimizer import pump_mode as _ca_pm
from heatpump_optimizer import supply_hold as _ca_sh
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

R = Results("Feature modules: the actuation seam")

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
    wiring = _ca_pa.SupplyWiring(coord.arbiter_inputs, _ca_boost.held_for(coord), coord._write_supply)
    _ca_pa.note_supply(held, wiring, on, _CA_T0)
    seen = [(_ca_calls(hass), _ca_issues(hass))]
    if acked:
        _ca_mode(hass, "select.hp_mode", "Heating", minute=0)
    for minute in (1, 2):
        _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
        try:
            await _ca_pa.supply_tick(held, wiring)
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
    wiring = _ca_pa.SupplyWiring(coord.arbiter_inputs, _ca_boost.held_for(coord), coord._write_supply)
    _ca_pa.note_supply(held, wiring, on, _CA_T0)
    seen = [(_ca_calls(hass), _ca_issues(hass))]
    for minute, alarm in ((1, state), (2, "off")):
        hass.states.set(_CA_FAULT, FakeState(alarm, last_updated=_CA_T0 + timedelta(minutes=-11 if alarm == state else minute)))
        _ca_dt.freeze(_CA_T0 + timedelta(minutes=minute))
        try:
            await _ca_pa.supply_tick(held, wiring)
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


sys.exit(R.close("FEATURE CHECKS (ACTUATION SEAM)"))
