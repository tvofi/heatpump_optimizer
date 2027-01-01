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
def _bb_kept_own(armed):
    held = _bb_arb.state_for(_bb_owner())
    with _BrSwap(_bb_arb, _observed=lambda *_args: True), _BrSwap(_bb_arb.off_restore, async_arm=_bb_later(armed)):
        return _br_at_noon(lambda: _bb_arb._held_back(_bb_ns(hass=None, config={}), None, held, "silent", "switch.s", _R9F13_NOW)), held.night_before
_br_table("a switch is written once its restore is armed, with what it read kept for the return; until then it waits and nothing is kept",
          _bb_kept_own, ((True,), (False, {"silent": True})), ((False,), (True, {})))
def _bb_returned(*refused):
    """Whether every own value was given back, and those still owed."""
    owner = _bb_owner(night_before={"silent": True, "night_start_hour": 22})

    async def write(_coord, _inp, slot, *_args, **_kw):
        return slot not in refused

    with _BrSwap(_bb_arb, _write=write):
        return _br_at_noon(lambda: _bb_arb._return_own(owner, None, _R9F13_NOW)), sorted(_bb_arb.state_for(owner).night_before)
_br_table("every value of the pump's own is given back in turn, and one it does not take stays owed with those after it",
          _bb_returned, ((), (True, [])), (("night_start_hour",), (False, ["night_start_hour"])), (("silent",), (False, ["night_start_hour", "silent"])))
def _bb_night(kept, windows):
    """How often a pass gives the night registers their own values back."""
    given = []
    owner = _bb_owner(night_before=kept)

    async def back(*_args):
        given.append(1)

    with _BrSwap(_bb_arb, _return_own=back, _persist=_bb_later(None), EntryConfig=_bb_ns(from_mapping=lambda _config: _bb_ns(quiet_silent_windows=windows))), \
            _BrSwap(_bb_arb.quiet_windows, gchv_schedule_ready=lambda *_args: False):
        _br_at_noon(lambda: _bb_arb._write_night_schedule(owner, _bb_ns(config={}, hass=_bb_ns(states=_bb_ns(get=None))), _R9F13_NOW))
    return len(given)
_br_table("the night registers get their own values back where the silent windows were cleared, and only what was kept",
          _bb_night, (({"night_start_hour": 22}, ""), 1), (({"night_start_hour": 22}, "22:00-06:00"), 0), (({}, ""), 0), (({}, "22:00-06:00"), 0))
def _bb_writers(running=True, owes=(), released_after=None):
    """The writers run, ``running`` telling after them whether their step still runs, and whether a write is owed."""
    ran = []

    def writer(name):
        async def write():
            ran.append(name)
            return name in owes
        return write

    with _BrSwap(_bb_arb, in_step=lambda *_args: running):
        owed = _br_at_noon(lambda: _bb_arb.run_writers(
            None, lambda: _bb_ns(entry_released=len(ran) == released_after), [writer("a"), writer("b")]))
    return "".join(ran), owed
_br_table("a step's writers run once and stop at a released entry; a write owed, or a step that ended meanwhile, is told to the tick",
          lambda case: _bb_writers(**case), (({},), ("ab", False)), (({"owes": "a"},), ("ab", True)), (({"running": False},), ("ab", True)),
          (({"released_after": 0},), ("", False)), (({"released_after": 1},), ("a", False)))
def _bb_baseline(disinfecting):
    asked = []
    inp = _bb_arb.ArbiterInputs(**{**dict.fromkeys(("hass", "plan", "state", "thermal", "params", "measured_power_kw")), "config": {}, "mode": "auto",
                                   "plan_stale": False, "entry_released": False, "disinfecting": disinfecting, "action": {"dhw_reason": "legionella", "power": 1.0}})
    row = _bb_arb.PumpCommand("auto", 45.0, 30.0, True)
    with _BrSwap(_bb_arb, desired=lambda _coord, inp, duty, _now: asked.append((inp.disinfecting, inp.action, duty)) or row):
        got = _bb_arb.baseline_row(None, inp, _R9F13_NOW)
    return (got.mode, got.dhw_setpoint, got.space_setpoint, got.silent), asked
_bb_plain_row = (("auto", 45.0, None, None), [(False, {"power": 1.0}, None)])
_br_table("the pump is handed back on the row of no duty, without a cycle's hold and without the two values it has of its own",
          _bb_baseline, ((True,), _bb_plain_row), ((False,), _bb_plain_row))
def _bb_released(row=True, own=True):
    """Whether the hand-back is done, and which records it leaves."""
    owner = _bb_owner(written={"mode": ("auto", _R9F13_NOW), "space_setpoint": (30.0, _R9F13_NOW)})
    with _BrSwap(_bb_arb, _load=_bb_later(None), _pump_off=lambda *_args: False, baseline_row=lambda *_args: None, _command=_bb_later(row), _return_own=_bb_later(own)):
        done = _br_at_noon(lambda: _bb_arb._release_row(None, _bb_ns(runtime_data=owner), None, "off"))
    return done, sorted(_bb_arb.state_for(owner).written)
_br_table("a hand-back is done once the pump took the row and its own values, and forgets the row then only",
          _bb_released, ((), (True, ["space_setpoint"])), ((True, False), (False, ["mode", "space_setpoint"])), ((False, True), (False, ["mode", "space_setpoint"])))
R.section("Ledgered survivors, actuation seam: the peak guard at its bounds, and the valve advice")
from heatpump_optimizer import mixing_valve as _sa2_mv  # noqa: E402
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
_sa2_got = _sa2_guard(("a", 4.0, False), ("a", 4.0, False)), _sa2_guard(("a", 4.1, False), ("a", 4.1, False))
def _sa2_advice(top, ratio=None):
    return _sa2_mv.recommend_target(comfort_min=20.0, comfort_max=top, price_ratio=ratio).reason.split(" ", 3)[:3]
_sa2_got = [_sa2_advice(*a) for a in ((20.9,), (21.0,), (23.0, 0.9), (23.0, 0.91))]
_CA_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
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
def _ca_run(coro):
    try:
        return _asyncio.run(coro)
    except Exception as err:  # noqa: BLE001 -- the check reports what raised
        return repr(err)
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
    await _cw_or.async_restore(hass, entry, cfg, "off")
    return [(svc, (data or {}).get("entity_id")) for _d, svc, data in hass.services.calls[n0:]], armed
_cw_prior_rows = [(p, w, False) for p in ("off", "on") for w in ((True,), (True, False), (False,), (False, True))]
_cw_prior_got = {row: _ca_run(_cw_prior_restore(*row)) for row in _cw_prior_rows}
_cw_prior_want = {row: ([("turn_on" if row[0] == "on" or row[2] else "turn_off", "switch.circ")],
                        None if row[2] else {"entity_id": "switch.circ", "value": 1.0 if row[0] == "on" else 0.0})
                  for row in _cw_prior_rows}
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
_sw_unasked = {
    _sw_sid.armable(_sw_cfg(), _SW_T0, last, samples, probe, None)[0]
    for last in (None, _SW_T0 - timedelta(days=3))
    for samples in (150, 482)
    for probe in (None, _mr_dr.DrawRange(), _sw_store(12, 31), _sw_store(4, 3))
}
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
_sw_rows = tuple((rows, kw) for rows, kw in zip((2, 0, 1, 3, 0), _sw_sid.sweep_levels_kw(1.0, 4.0)))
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
_SW_CEIL, _SW_MID, _SW_GATE = (_mr_pa.FlowCommand(w, 25.0, 55.0) for w in (55.0, 40.0, 25.0))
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
from heatpump_optimizer import const as _pi_c  # noqa: E402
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
_sw_n_rows = [r for r in _sw_n.coord.draw.map.rows if r[15] == "sweep"]
_sw_no_top = _sw_night(levels=tuple((0, kw) for kw in (1.0, 2.5, 1.75, 3.25)))
_sw_top_row = [r for r in _sw_n_rows if r[6] == 4.0][0]
_sw_night_of = lambda start, end: [  # noqa: E731
    h for h in range(24) if _sw_sid._in_night(_sw_cfg(start_hour=start, end_hour=end), h)]
from plants import _NH_NOW, _NH_ROOMS_COLD, _NH_ROOMS_WARM, _nh_cycle, _nh_plan  # noqa: E402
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
_NH_ROOMS_FLOOR = {"climate.a": 15.0, "climate.b": 15.2}
_nh_floor = {k: _nh_rails(i, r, outdoor=5.0, plan_c=15.0)[2] for k, i, r in (
    ("indoor 15", 15.0, _NH_ROOMS_NOQUORUM), ("absent, quorum at the floor", None, _NH_ROOMS_FLOOR),
    ("absent, no quorum", None, _NH_ROOMS_NOQUORUM))}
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
    ("assistant, first 23", 21.3, {"zone_groups": _bf_form(*_bf_za.suggested_answers(
        [{"label": "Bath", "area_m2": 20, "day_c": 23.0}, {"label": "Living", "area_m2": 60}], {}))}),
    ("stored at 17, 20", 15.8, {"zone_groups": _bf_stored(17.0, 20.0)}),
    ("stored at 21, 17", 19.8, {"zone_groups": _bf_stored(21.0, 17.0)}))}
R.check(
    "D17-s3-02: the block is released within 0.3 K of the first zone's comfort floor in force less 1.5 K, "
    "never below 15 degC, and not above it, whichever way the zones were made",
    _bf == {name: (_nh_boost.RELEASE_ROOM, None) for name in _bf},
    str({name: cell for name, cell in _bf.items() if cell != (_nh_boost.RELEASE_ROOM, None)}),
)
from heatpump_optimizer.power_guard import GuardState as _pg_Guard
from heatpump_optimizer.power_guard import MIN_EVENT_SPACING_S as _PG_SPACING
from heatpump_optimizer.power_guard import has_lever as _pg_has_lever
from plants import _t2_coord as _pg_coord
def _pg_listeners(coord):
    """The listeners the guard's own setup adds (the running signal listens from construction)."""
    before = list(getattr(coord.hass, "state_listeners", []))
    _asyncio.run(coord._async_setup_peak_guard())
    return [e for e in getattr(coord.hass, "state_listeners", []) if e not in before]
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
from harness import ha_setup_entry as _dg_setup_entry  # noqa: E402
from homeassistant.exceptions import HomeAssistantError as _DgHAE  # noqa: E402
import heatpump_optimizer as _dg_integ  # noqa: E402
from heatpump_optimizer import button as _dg_button  # noqa: E402
from heatpump_optimizer.coordinator import ProcessWorkerUnavailable as _DgWorkerDown  # noqa: E402
_dg_hass = FakeHass()
_dg_at = _ca_dt.now().replace(minute=0, second=0, microsecond=0)
_dg_hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
    {"start": (_dg_at + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
import heatpump_optimizer as _rb_integ  # noqa: E402
from harness import ha_setup_entry as _rb_setup, ha_stop as _rb_stop, ha_unload_entry as _rb_unload  # noqa: E402
from homeassistant.helpers import storage as _rb_storage  # noqa: E402
from plants import (  # noqa: E402
    _R11AR_IDS, _R11AR_T0, _r11ar_config, _r11ar_coord, _r11ar_drive, _r11ar_hass, _r11ar_plan, _r11ar_settle,
)
from heatpump_optimizer import off_restore as _rb_or  # noqa: E402
from heatpump_optimizer.const import MODE_OFF as _RB_OFF  # noqa: E402
_RB_ROW = ("select.pump_mode", "number.dhw_set")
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
_rb_rm, _rb_dis, _rb_exp, _rb_held = (_rb_run("dddddddd", kind=k) for k in ("remove", "disable", "expire", "unload"))
class _RbRuntime:
    """A runtime whose arbiter reads ``mode`` under ``duty``: what ``_retakes`` decides on."""

    def __init__(self, mode, duty):
        self.inp = SimpleNamespace(mode=mode, config={"pump_duty_mode": duty})

    def arbiter_inputs(self):
        return self.inp
_rb_keeps = {(m, d): _ca_pa._retakes(SimpleNamespace(runtime_data=_RbRuntime(m, d)))
             for m in ("auto", _RB_OFF) for d in ("control", "observe", "off")}
_rb_nt, _rb_nt_null = (_rb_run("dddddddd", kind=k, night=True, duty_after="observe") for k in ("unload-stop", "reload"))
_rb_rmr, _rb_twice = _rb_run("dddddddd", kind="unload-stop", after="remove"), _rb_run("dddddddd", after="unload")
async def _rb_registry(keep, end):
    calls, key = [], "_rb_release"

    async def release(_hass, owner, config, reason):
        calls.append((type(owner).__name__, getattr(owner, "runtime_data", None), config, reason))
        return True
    _rb_or.register_release(key, release, keeps=lambda _entry: keep)
    try:
        hass, entry = FakeHass(), FakeEntry(data={}, entry_id=f"rb_reg_{next(_R11AR_IDS)}")
        entry.runtime_data = "old runtime"
        await _rb_or.async_arm(hass, entry, {}, key)
        await _rb_or.async_unload(hass, entry, {"at": "unload"}, final=False)
        deferred = list(calls)
        entry.runtime_data = "new runtime"
        await (_rb_or.async_expire(hass, entry) if end == "expire" else _rb_or.async_setup(hass, entry, {"at": "setup"}))
        return deferred, calls, _rb_or.diagnostics(entry)["armed"]
    finally:
        for table in (_rb_or._RELEASES, _rb_or._STALE, _rb_or._COOLING_RESTORES, _rb_or._KEEPS):
            table.pop(key, None)
_rb_reg = {(k, e): _asyncio.run(_rb_registry(k, e)) for k, e in ((True, "expire"), (True, "setup"), (False, "setup"))}
_rb_pending = {r[5] for r in (_rb_held, _rb_twice) if not isinstance(r, BaseException)}  # no setup followed
_rb_disk = [k for k in _rb_storage._DISK if k.endswith("_off_restore") and "deferred" in _rb_storage._DISK[k]
            and len(_rb_pending) == 2 and not any(f"_{p}_" in k for p in _rb_pending)]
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
_cs_idle = _cs_step(0.0, 0.0, 0.0, "idle", heat_pump_on=False)
_cs_flag_bad = []
for _cs_solved, _cs_tank, (_cs_b, _cs_bc) in _cs_itertools.product(
        (False, True), (_CS_DHW, _CS_NO_DHW), _CS_BLOCKS.items()):
    _cs_got = _cs_show(_cs_coord(_cs_tank), _cs_idle, boost=_cs_bc, solved=_cs_solved)
    _cs_want = "dhw" in _cs_bc and _cs_tank is _CS_DHW
    if _cs_got["attrs"]["dhw_heating_active"] is not _cs_want:
        _cs_flag_bad.append(f"solved={_cs_solved} tank={_cs_tank is _CS_DHW} boost {_cs_b}")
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
from heatpump_optimizer import climate as _ov_climate  # noqa: E402
from plants import _t2_coord as _ov_coord  # noqa: E402
class _OvSavingStore:
    def __init__(self):
        self.saved = None

    async def async_wait_for_read(self):
        return None

    async def async_save_if_changed(self, payload):
        self.saved = payload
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
from homeassistant.config_entries import ConfigEntryState as _rs_EntryState  # noqa: E402
from homeassistant.helpers import storage as _rs_storage  # noqa: E402
from heatpump_optimizer import boost as _rs_boost  # noqa: E402
from heatpump_optimizer import const as _rs_const  # noqa: E402
from heatpump_optimizer import coordinator as _rs_cm  # noqa: E402
from heatpump_optimizer import room_source as _rs_mod  # noqa: E402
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
_oo_got = [_oo_commanded(d) for d in ({}, _OO_MOD, _OO_OFF, {"clamp_planned_levels": True})]
_oo_modes = [_oo_fc.mode_in_force(cfg, down) for cfg, down in (
    ({}, False), (_OO_CONTROL, False), ({"compressor_freq_sensor": "sensor.hz", **_OO_CONTROL}, False),
    ({**_OO_NUMBER, **_OO_CONTROL}, True), ({**_OO_NUMBER, **_OO_CONTROL}, False),
    ({**_OO_NUMBER, **_OO_CONTROL, **_OO_OFF}, False))]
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
_mf_bands, _ = _mf_away.solve_bands(_MF_BASE, _MF_DHW, _mf_state(6))
_mf_flat, _ = _mf_away.solve_bands(_MF_BASE, _MF_DHW, _mf_away.AwayState())
_mf_rows = {name: (_mf_solve(house, _mf_bands), _mf_solve(house, _mf_flat)) for name, house in _MF_HOUSES.items()}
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
_mf_rail = [
    _mf_away.delivered_floor_c(_MF_BASE, st, _MF_T0, frozenset(), 0.0, lambda _o: None)
    for st in (_mf_state(6), _mf_state(1.0), _mf_away.AwayState())]
_mf_resolved = [asyncio.run(_mf_away.resolve(
    _mf_away.AwayConfig(away_temperature=15.5, presence_entity="calendar.away"), now=_MF_T0, presence_raw=raw,
    presence_attributes=None, return_raw=None, comfort_temp=21.0,
    estimate_recovery=lambda _t: asyncio.sleep(0, 10.0),
    override_active=raw is None, override_return_time=_MF_T0 + timedelta(hours=6))) for raw in (None, "on")]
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
_mf_gaps = {k: g for k, (opt, plan, st) in _mf_sp.items() if (g := _mf_floor_gaps(opt, plan, st))}
_mf_o, _mf_p, _ = _mf_sp["space only", "in 12 h"]
_mf_empty = _MfNs(timestamps=[])
_mf_idle = [_mf_o.get_current_action(_mf_empty, _MF_T0 + timedelta(hours=h))["setpoint"] for h in (0, 11, 12)]
_mf_folds = {k: _mf_coord._fold_away(st, _MF_BASE) for k, st in _mf_edges.items()}
_mf_floors = {k: (v.get("min_temperature"), v.get("configured_min_temperature")) for k, v in _mf_folds.items()}
_mf_solved = {k: replace(_MF_BASE, **_mf_away.solve_bands(_MF_BASE, _MF_DHW, st)[0]).in_force_at(_MF_T0).min_temp
              for k, st in _mf_edges.items()}
from heatpump_optimizer import heat_curve as _ud_hc  # noqa: E402
from heatpump_optimizer import off_restore as _ud_or  # noqa: E402
async def _ud_release(state: str):
    """The arbiter's release write of the DHW set-point to a target reading ``state``; the step's write alike."""
    coord = _PaCoord(_PA_TUYA)
    coord.hass.states.set("number.dhw_set", FakeState(state, attributes={"min": 40, "max": 63}))
    inp, now = coord.arbiter_inputs(), _PA_T0
    released = await _ca_pa._write(coord, inp, "dhw_setpoint", 48.0, now, release=True)
    stepped = await _ca_pa._write(coord, inp, "dhw_setpoint", 48.0, now)
    return released, stepped
_ud_rel = {s: _asyncio.run(_ud_release(s)) for s in ("unavailable", "53")}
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
_da_offs = [c for c in _da_svc.calls if c[1] == "turn_off"]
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
import asyncio as _rb_asyncio  # noqa: E402
from harness import FakeEntry as _rb_entry, FakeHass as _rb_hass  # noqa: E402
from heatpump_optimizer import boost as boost_mod, pump_arbiter as _rb_pa, sensor as _sa_sensor  # noqa: E402
from heatpump_optimizer.const import CONF_ECL110_DISPLACE_SET_TOPIC as _rb_set_key  # noqa: E402
from plants import _rb_coord  # noqa: E402
from heatpump_optimizer.freq_control import FREQ_MIN_SAMPLES as _r4409_samples  # noqa: E402
from heatpump_optimizer import climate as _hc_climate  # noqa: E402
from heatpump_optimizer import heat_curve as _hc_mod  # noqa: E402
from heatpump_optimizer import off_restore as _hc_or  # noqa: E402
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
import logging as _r4409_log  # noqa: E402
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
    for run in (c._actuate_plan, c._async_step_tail, c._async_step_tail):
        await run()
        out.append((held.step_pending, sum(s == "set_value" for _, s, _d in c.hass.services.calls)))
        c.hass.states.set("number.v", FakeState("22", unit="°C", attributes={"min": 15.0, "max": 35.0}))
    return out
_r4409_u = {start: _rb_asyncio.run(_r4409_unavailable(start)) for start in ("unavailable", "22")}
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
_pa_frosts = [_pa_both_dhw(20.0, until=135, space_kw=0.0, frost=range(30, 40), optimizer_off=off) for off in ((), (40,), (35,))]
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
        await _pa.supply_tick(held, held.wiring)
    return before, written, c._current_action["power"]
_as_cut = (_as(_as_late, timedelta(minutes=15, seconds=10)), _as(_as_late, timedelta(minutes=14, seconds=50)),
           _as(_as_late, timedelta(minutes=15, seconds=10), stale=True))
def _as_window(value):
    c = _rb_coord(**{_rb_set_key: "ecl/set"})
    c._async_handle_ecl110_state_message(SimpleNamespace(
        payload='{"displace": %s, "effective_displace": %s}' % (value, value)))
    return c._ecl110_current_displace, c._ctx._current_state.ecl110_effective_displace
_as_edges = [_as_window(v) for v in (-20, 20, -20.5, 20.5)]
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
class _AsEntry:
    pass
_as_e = _AsEntry()
_as_hours = [_hc_mod.lag_hours(_as_e, _PA_T0 + timedelta(minutes=m), 30) for m in (0, 0, 45)]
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
    return (kept and float(kept["value"]), float(coord.hass.states.get(water).state), seen, bool(held.retry))
_as_woken = {
    "first arm, taken": [_as_wake(lag=v) for v in (3.0, 25.0)],
    "first arm, dropped": [_as_wake(lag=v, takes=False) for v in (3.0, 25.0)],
    "armed, dropped": [_as_wake(lag=v, armed="40", takes=False) for v in (3.0, 25.0)],
    "armed, taken": [_as_wake(lag=v, armed="40") for v in (3.0, 25.0)],
    "restart, nothing stored": [_as_wake(lag=v, restart=True) for v in (3.0, 25.0)],
    "restart, stored, dropped": [_as_wake(lag=v, restart=True, armed="40", takes=False) for v in (3.0, 25.0)],
}
_as_dead = {
    "unreadable switch": [_as_wake(on=state) for state in ("unavailable", "unknown")],
    "unreadable set-point": [_as_wake(off=state, lag=25.0) for state in ("unavailable", "unknown")],
    "indoor": _as_wake(flow=False, off="16", own="21"),
    "no switch": _as_wake(switch=False),
    "awake already": [_as_wake(awake="45"), _as_wake(awake="21", flow=False, off="16", own="21")],
    "same number off and on": _as_wake(off="45"),
}
_as_edits = {
    "armed": [_as_wake(lag=v, armed="40", edit="47") for v in (0.0, 3.0, 25.0)],
    "just captured": [_as_wake(lag=v, edit="47") for v in (0.0, 3.0, 25.0)],
    "awake already": [_as_wake(awake="45", edit="47")],
    "unread while off": [_as_wake(off="unavailable", armed="40", edit="47")],
    "indoor": [_as_wake(flow=False, off="16", own="21", edit="22")],
    "dropped, then taken": [_as_wake(armed="40", takes=False, edit="47")],
}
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
    return kept and float(kept["value"])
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
def _as_age(seconds, on=True):
    from heatpump_optimizer.runs import supply_settled
    since = None if seconds is None else _PA_T0 - timedelta(seconds=seconds)
    return supply_settled(SimpleNamespace(last_changed=since), on, _PA_T0)
_as_ages = [_as_age(v) for v in (0, 44, 45, None, -5)] + [_as_age(600, on) for on in (False, None)]
from unittest.mock import patch as _cb_patch  # noqa: E402
def _cb_probe(run_days, now_days=0.0, sampled_days=None):
    """The ceiling probe's wait for a run and a stored sample ``*_days`` from T0, asked at ``now_days``."""
    at = lambda d: _SW_T0 + timedelta(days=d)
    probe = SimpleNamespace(learned_max_kw=lambda now_s: None,
                            probe_since=lambda: None if sampled_days is None else at(sampled_days).timestamp())
    return _sw_sid._probe_waits(probe, None if run_days is None else at(run_days), at(now_days))
def _cb_fit(run_days):
    return _sw_sid._fit_waits(_sw_cfg(), _SW_T0, _SW_T0 + timedelta(days=run_days), 0)
_cb_days = [_cb_probe(-d) is None for d in (1, 6.9, 7)], [_cb_fit(-d) is None for d in (1, 29.9, 30)]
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
import ast as _ik_ast  # noqa: E402
from pathlib import Path as _IkPath  # noqa: E402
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
async def _lc_late():
    """Calls sent by handlers that reach their write only after a reload's unload; and the deferred row."""
    hass, entry, coord, landed = await _lc_setup(ecl110_displace_set_topic="lc/set")
    cfg = coord.effective_config
    await _rb_or.async_arm(hass, entry, cfg, _ca_pa.ROW)
    await _lc_unload(hass, entry, final=False)
    entry.runtime_data = coord  # what the handler still holds
    held, before = _rb_or._RECORDS[entry], len(landed)
    row = (_ca_pa.ROW in held.armed, _ca_pa.ROW in held.deferred)
    await _lc_boost_on(hass, entry, coord)
    await _lc_cut(hass, entry, coord, on=True)
    await _lc_cut(hass, entry, coord)
    from heatpump_optimizer import heat_curve
    published = await heat_curve.publish(hass, entry, EntryConfig.from_mapping(cfg), 3, {})
    sent = len(landed) - before
    restored = await _rb_or.async_restore(hass, entry, cfg, "mode_off")
    kept = (_ca_pa.ROW in held.armed, _ca_pa.ROW in held.deferred)
    held.closing = False  # the next setup: the same calls are taken again
    await _lc_cut(hass, entry, coord, on=True)
    return row, sent, published, restored, kept, len(landed) - before
_lc_got = _lc_run(_lc_late())
async def _lc_arm_during_close():
    """An arm asked while the unload still waits for a write in flight, and one asked before it."""
    hass, entry, coord, _landed = await _lc_setup()
    cfg = coord.effective_config
    before = await _rb_or.async_arm(hass, entry, cfg, _ca_pa.CONSUMER, baseline_c=21.0)
    coord.tasks.spawn(_lc_cut(hass, entry, coord), stop=True)
    await _asyncio.sleep(0.03)
    unload = _asyncio.ensure_future(_lc_unload(hass, entry))
    await _asyncio.sleep(0.03)
    during = not unload.done() and await _rb_or.async_arm(hass, entry, cfg, _ca_pa.CONSUMER, baseline_c=21.0)
    await unload
    return before, during
_lc_got = _lc_run(_lc_arm_during_close())
async def _lc_mode_off():
    """The mode return is out when the optimizer is set Off, with no unload: what the slot's restore finds landed."""
    hass, entry, coord, landed = await _lc_setup(no_cooling_circuit=True)
    slot = coord.effective_config["heat_pump_mode_entity"]
    hass.states.set(slot, FakeState("Cooling", attributes={"options": ["Cooling", "Heating", "heat_dhw"]}))
    await _rb_or.async_arm(hass, entry, coord.effective_config, _ca_pa.ROW)
    back = _asyncio.ensure_future(_lc_sh.return_heating(entry, _ca_pa.state_for(coord), coord.arbiter_inputs()))
    await _asyncio.sleep(0.03)
    early = _lc_of(landed, slot)
    await _rb_or.async_restore(hass, entry, coord.effective_config, "mode_off")
    return early, await back, _lc_of(landed, slot)
_lc_got = _lc_run(_lc_mode_off())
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
with _lc_mock.patch.object(_lc_et, "END_WAIT_S", 0.03):
    _lc_got = _lc_run(_lc_waiting())
_lc_keys = {k for k in (*_rb_or._CONSUMERS, *_rb_or._RELEASES) if not k.startswith("t4400_")}  # less an earlier section's own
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
    out["boost lands"] = await _boost(lambda *a, **k: _asyncio.sleep(0), ["off", "on"])
    noted = []
    with _lc_mock.patch.object(_ca_pa.duty_ledger, "note_write", lambda *a, **k: noted.append(a[2:5])):
        await _lc_cut(hass, entry, coord)
    out["noted"] = noted
    return out
_lc_got = _lc_run(_lc_failing())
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
from collections import Counter  # noqa: E402
import json as _json  # noqa: E402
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
            await _ca_pa.supply_tick(held, held.wiring)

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
_wh_never, _wh_before = _as(_wh_run, ticks=30), _as(_wh_run, start=(15, 1), ticks=30)
_wh_calls = [(k, v) for _m, k, v in _wh_never[1]]
_wh_each = {(w, i): _wh_stale(_as(_wh_run, **{w: i})[1]) for w, count in (("at", 10), ("arm", 8)) for i in range(1, count + 1)}
_wh_twice = {i: _as(_wh_run, i, ticks=30) for i in range(1, 11)}
_wh_sets = {i: [(round(m), v) for m, k, v in r[0] if k == "mqtt:ecl110/displace/set"] for i, r in _wh_twice.items()}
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
_WH_ALL = {**_wh_want(0), "switch.hp": 1.0}
def _wh_back(call, **setup):
    """Outputs not on step 0's value at the end of step 2, which plans it again, where ``call`` of the run lasts to minute 30."""
    stood = {k: v for _m, k, v in _as(_wh_run, returns=True, jumps={call: 30}, ticks=45, **setup)[0]}
    return {k: stood[k] for k, v in _WH_ALL.items() if k in stood and stood[k] != v}
_WH_ARMS = {"both topics": {}, "set topic": {"ecl110_command_topic": ""}, "JSON topic": {"ecl110_displace_set_topic": ""},
            "topics, no entity": {"heat_curve_displace_entity": None}}
_wh_backs = {(name, i): _wh_back(i, **setup) for name, setup in _WH_ARMS.items()
             for i in (99, *range(10, 13 if setup else 21))}
_wh_rel = {(i, at): _as(_wh_run, at, release=i)[2] for i in range(1, 11) for at in (i, None)}
_wh_down = {(i, at): _as(_wh_run, at, release=i, unload=True)[2] for i in range(1, 11) for at in (i, None)}
_wh_gate = {case: [[(k, v) for _m, k, v in _as(_wh_run, at, case=case)[1]] for at in (None, *range(1, 11))]
            for case in ("experiment", "comfort", "stale")}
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
    return await _ca_pa.run_writers(held, lambda: inp, [_writer(a) for a in answers]), len(ran)
_wh_loops = [_as(_wh_loop, *args) for args in (
    ((None, None),), ((True, None),), ((None, True),), ((None, None), (1, 14)), ((None, None), (16,)), ((None, None), (1, 16)))]
from dataclasses import replace as _zr_replace  # noqa: E402
from unittest import mock as _zr_mock  # noqa: E402
from heatpump_optimizer import coordinator as _zr_cm  # noqa: E402
from heatpump_optimizer import early_cutoff as _zr_ec  # noqa: E402
from heatpump_optimizer import zone_groups as _zr_zg  # noqa: E402
from heatpump_optimizer.away import AwayState as _ZrAway  # noqa: E402
_ZR_NOW = datetime(2026, 1, 15, 12, 5, tzinfo=UTC)  # a Thursday
_ZR_WARM = (21.5, 21.5, 14.5)
_ZR_MARGIN = _zr_cm.pump_schedule.SPACE_PUMP_FLOOR_MARGIN_C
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
_zr_plan_floors = tuple(own.min_temp for own in _zr_ec.zone_configs(_zr_solved._solve_hubs(96, banded=True)[0]))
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
_zr_one = _zr_zg.ZoneGroupSpec("a", "House")
_zr_same = {room: [(c._guard_floor_hold(), _zr_pump(c), _zr_pin(c), _zr_cut(c, 21.6), _zr_cut(c, 21.4)) for c in (
    _zr_coord((), room=room), _zr_coord((_zr_one,), (room,), room=room))] for room in (18.9, 19.0, 19.2, 21.5)}
_zr_two = {(room, low): (c._guard_floor_hold(), _zr_cut(c, 22.0)) for room, low in ((21.5, 21.5), (21.5, 18.5), (18.5, 21.5), (21.5, 20.0))
           for c in [_zr_coord((), room=room, two_zone_mode="on")]
           for _set in [setattr(c._ctx._current_state, "upper_floor_temperature", room), setattr(c._ctx._current_state, "lower_floor_temperature", low)][:1]}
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
_zr_stats = [_zr_coord((_zr_replace(_ZR_CELLAR[0], sensor_entity="climate.cellar"), _ZR_CELLAR[1]), (15.9, 21.5)) for _ in range(2)]
_zr_stat = [_zr_heard(c, *(("climate.cellar", at) for at in temps)) for c, temps in zip(_zr_stats, ((16.6, 13.0, None, 99.0), (61.9, 55.4)))]
_zr_floor_cfg = {"two_zone_mode": "on", "upper_floor_heat_loss": 0.12, "lower_floor_heat_loss": 0.18}
_zr_house = [_zr_coord(groups, zones, **more) for groups, zones, more in (
    ((), None, {}), ((_zr_one,), (21.5,), {}), ((), None, _zr_floor_cfg), (_ZR_THREE, _ZR_WARM, _zr_floor_cfg))]
_zr_kw = [round(c._space_demand_kw(), 6) for c in _zr_house]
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
_zr_kinds = [(p.two_floors, p.several_zones, p.nzone_active) for p in (_zr_coord(g, **m)._ctx._thermal_params for g, m in (
    ((), {}), ((), _zr_floor_cfg), ((_zr_one,), {}), ((_zr_one,), _zr_floor_cfg), (_ZR_THREE, _zr_floor_cfg)))]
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
_ca_dt.freeze(None)
async def _zr_solved(_hass, _optimizer, inputs):
    """A plan that heats from its first step, in place of the solve."""
    return _r11ar_plan("ssssssss", inputs.start_time)
_zr_slots = tuple(_zr_replace(g, actuation_slot=_zr_zg.ZoneActuationSlot((f"climate.{g.group_id}",), (f"valve.{g.group_id}",), "climate"))
                  for g in _ZR_THREE)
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
_RF_BAD = [{"entity_id": "switch.p", "value": v} for v in ("abc", None, [], {}, float("nan"), float("inf"), "")] + [
    {"entity_id": "switch.p"}, {"value": 0.0}, {"entity_id": 7, "value": 0.0}, {}, "abc", [], float("nan")]
_rf_bad = {repr(v): _ca_run(_rf_stored(v)) for v in _RF_BAD}
import logging as _rf_logging  # noqa: E402
_rf_good = [_ca_run(_rf_stored(v)) for v in ({"entity_id": "switch.p", "value": 0.0}, {"entity_id": "switch.p", "value": 1.0}, None)]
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
                key = next(k for k in _rb_storage._DISK if entry.entry_id in k and "night_before" in str(_rb_storage._DISK[k]))
                doc = _rf_json.loads(_rb_storage._DISK[key])
                (doc.get("data") or doc)["night_before"].pop("silent")
                _rb_storage._DISK[key] = _rf_json.dumps(doc)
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
        docs = [str(v) for k, v in _rb_storage._DISK.items() if entry.entry_id in k and "night_before" in str(v)]
        if not docs or any('"silent"' in d for d in docs):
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
_rf_sil_null = {
    "a reload keeps the window's hold": _rf_silent_run("reload")[:2] == ("on", "on"),
    "no window: never written": all(_rf_silent_run("off", p, window=False)[:2] == (p, p) for p in ("off", "on")),
    "cooling": _rf_silent_run("off", cooling=True)[:2] == ("on", "off"),
    "an unread switch goes back not silent": _rf_silent_run("off", "unknown")[:2] == ("on", "off"),
    "an earlier release's record goes back not silent": _rf_silent_run("restart", legacy=True)[:2] == ("on", "off"),
}
async def _rf_busy(busy):
    """(whether the switch's write is held back while the row's restore is, or is not, in flight; what was kept)."""
    hass = _r11ar_hass()
    hass.states.set(_RF_SW, FakeState("off"))
    entry = FakeEntry(data={**_rb_cfg(), "heat_pump_capacity_limited_entity": _RF_SW}, entry_id=f"rf_y_{next(_R11AR_IDS)}")
    c = _r11ar_coord(hass, entry)
    if busy:
        (await _rf_or._armed_record(hass, entry)).busy.add(_rf_pa.ROW)
    back = await _rf_pa._held_back(c.arbiter_inputs(), entry, _rf_pa.state_for(c), "silent", _RF_SW, _R11AR_T0, False)
    return back, _rf_pa.state_for(c).night_before
_rf_by = [_ca_run(_rf_busy(b)) for b in (True, False)]
from harness import ha_stop_event  # noqa: E402
_RF_DOCS = _rf_pathlib.Path(__file__).resolve().parents[1] / "docs"
_rf_text = {n: " ".join((_RF_DOCS / n).read_text(encoding="utf-8").split()) for n in ("configuration.md", "heat-curve.md")}
_rf_promise = {n: len(_rf_re.findall(r"unload[^.;:()]*\([^)]*Home Assistant stopping|When Home Assistant is stopping,", t))
               for n, t in _rf_text.items()}
_RF_SAYS = {"configuration.md": "Home Assistant stopping or restarting leaves the pump with the last values",
            "heat-curve.md": "Home Assistant stopping or restarting writes nothing"}
_rf_says = {n: t.count(_RF_SAYS[n]) for n, t in _rf_text.items()}
from homeassistant.core import Context as _ps_Context  # noqa: E402
from heatpump_optimizer import duty_switch as _al_ds  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _AlConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _AlState  # noqa: E402
def _al_cfg(coord, **extra):
    coord._config = _AlConfig.from_mapping({**dict(coord._config), **extra})
    return coord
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
    coord._current_state = SimpleNamespace(
        outdoor_temperature=4.0, room_temperature=21.0, dhw_temperature=55.0 if tank is None else tank, dhw_start_hysteresis_k=hyst)
    rec = _al_ds.record_for(coord)
    rec.signal.tracker.settled = cls
    return coord, rec
def _al_step(coord, step, minute=1):
    """The hot water ``_effective`` serves at plan step ``step``, kW."""
    now = _FB_T0 + timedelta(minutes=15 * step + minute)
    return _ca_pa._effective(_al_ds.record_for(coord), _ca_boost.held_for(coord), coord.arbiter_inputs(), now).plan.dhw_power_schedule[step]
_BOTH_AL, _DHW_AL = "Heating + DHW", "DHW (Hot Water)"
def _al_walk(tanks, cls=None, steps=None, **kw):
    """Steps served as the tank reads ``tanks`` in turn, one pass a step."""
    coord, rec = _al_dhw(tank=tanks[0], dhw=[2.0] * 12, space=[0.0] * 12, cls=cls, **kw)
    out = []
    for i, tank in zip(steps or range(len(tanks)), tanks):
        coord.hass.states.get(_AL_TANK).state = str(tank)
        out.append(_al_step(coord, i) > 0.0)
    return out
_al_gaps = [_al_walk((42.0, 45.0), steps=(4, 4 + n), cls=False)[1] for n in (1, 2, 7)]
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
def _al_freq(tank):
    """The kW the frequency write, its published view and its watchdog read at a both step on a tank at ``tank``."""
    coord, _rec = _al_dhw(tank=tank, compressor_freq_entity="number.al_hz")
    coord.hass.states.set("number.al_hz", FakeState("50", attributes={"min": 20, "max": 120}))
    asked, struck = [], []
    coord._commanded_split = lambda: (1.5, 2.0)
    coord._commanded_power = lambda: 3.5
    coord._freq_mode = lambda: "control"
    coord._plan_is_stale = lambda: False
    coord._freq_entity_reading = lambda: (20.0, 20.0, 120.0, None)
    coord._freq_fallback, coord._measured_power, coord._pump_signals = False, None, SimpleNamespace(defrosting=None)
    learners_of(coord).freq_map = SimpleNamespace(recommend=lambda kw, lo, hi: asked.append(kw), summary=lambda lo, hi: {},
                                      evidence_exhausted=lambda kw, lo, hi: asked.append(kw))
    coord._freq_watchdog = SimpleNamespace(commanded=50.0, strikes=0, note_report=lambda hz, active: struck.append(active))
    _ca_dt.freeze(_FB_T0 + timedelta(minutes=16))
    try:
        _asyncio.run(Coord._command_frequency(coord))
        Coord._freq_view(coord)
        Coord._observe_frequency(coord)
        if tank == 45.0:
            coord._commanded_split = lambda: (0.0, 2.0)
            Coord._observe_frequency(coord)
    finally:
        _ca_dt.freeze(None)
    return asked, struck
_al_freqs = {tank: _al_freq(tank) for tank in (45.0, 40.0)}
def _al_flag(charge, cls=None, mode=_DHW_AL, observed=None):
    """The solve's charge flag with ``charge`` the arbiter's own reading, on a step planning hot water."""
    _coord, rec = _al_dhw(cls=cls)
    rec.charge, rec.run_open = charge, True
    cap = _ca_pa.pump_mode.capability(mode)
    got = _al_ds.solve_fields(rec, _AlState(), SimpleNamespace(mode=cap, mode_observed=cap.known), {"power": 1.5, "dhw_power": 2.0}, observed)
    return got["state"].dhw_charge_under_way, rec.solved_charge
_al_flags = {(charge, cls, mode): _al_flag(charge, cls, mode)
             for charge in (True, False) for cls in (None, False, True) for mode in _AL_OPTIONS}
def _al_count(tank, boosted=None):
    """The solve's ``compressor_running`` with the class unsettled on a hot-water-only step, ``boosted`` a channel boosted on it."""
    coord, rec = _al_dhw(tank=tank, space=(0.0,))
    _al_step(coord, 1)
    if boosted:
        _ca_boost.held_for(coord).until[boosted] = _FB_T0 + timedelta(hours=2)
        _al_step(coord, 1, minute=3)
    signals = SimpleNamespace(mode=_ca_pa.pump_mode.capability("Heating"), mode_observed=True)
    return _al_ds.solve_fields(rec, _AlState(), signals, {"power": 0.0, "dhw_power": 2.0})["compressor_running"]
_al_boosts = {(tank, ch): _al_count(tank, ch) for tank in (45.0, 40.0) for ch in (_ca_boost.CHANNEL_DHW, _ca_boost.CHANNEL_SPACE)}
def _al_boosted(tank):
    """The run and the charge after a pass, then after one a hot-water boost holds."""
    coord, rec = _al_dhw(tank=tank, mode=_BOTH_AL)
    _al_step(coord, 1)
    before = rec.run_open, rec.charge
    _ca_boost.held_for(coord).until[_ca_boost.CHANNEL_DHW] = _FB_T0 + timedelta(hours=2)
    _al_step(coord, 1, minute=3)
    return before, (rec.run_open, rec.charge)
_al_over = {tank: _al_boosted(tank) for tank in (None, 40.0, 45.0)}
from datetime import date as _s1a_date  # noqa: E402
from heatpump_optimizer import away as _s1a_away  # noqa: E402
from heatpump_optimizer.const import CONF_AWAY_PRESENCE_ENTITY as _S1A_PRESENCE  # noqa: E402
from dataclasses import dataclass as _s1a_dc  # noqa: E402
from heatpump_optimizer import pump_schedule as _r12a_ps  # noqa: E402
from heatpump_optimizer.const import SPACE_PUMP_FLOOR_MARGIN_C as _R12A_MARGIN  # noqa: E402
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
_TS_ENDS = {
    "no proven tank, or the plan overridden": {"allowed": False}, "no zone read": {"rails": []}, "outdoor unread": {"outdoor_c": None},
    "freezing": {"outdoor_c": -0.1}, "a zone near its floor": {"rails": [(24.0, 20.0), (22.0, 21.71)]},
    "the fired store unread": {"fired_c": None}, "the fired store over the line": {"fired_c": 67.01}}
_TS_STAYS = {"0 C outside": {"outdoor_c": 0.0}, "a zone at its margin": {"rails": [(24.0, 20.0), (22.0, 21.7)]},
             "the fired store at the line": {"fired_c": 67.0}, "a lower ceiling's own line": {"fired_c": 57.0, "ceiling_c": 60.0}}
_ts_ends = {k: (_ts_after(1, True, **v), _ts_after(1, False, True, **v), _ts_after(99, False, **v)) for k, v in _TS_ENDS.items()}
_ts_stays = {k: _ts_after(1, True, **v) for k, v in _TS_STAYS.items()}
_ts_cfg = _TS_Cfg(target_temp=21.0, min_temp=20.0, max_temp=24.0, comfort_temp_day=22.0, comfort_temp_night=20.5)
@_ts_safe
def _ts_band(back=None, active=True, now=_TS_T0, holidays=frozenset(), **fields):
    state = _ts_away.AwayState(active=active, target_temperature=16.0, return_time=None if back is None else now + timedelta(hours=back), hours_until_return=back)
    return _ts_away.delivered_band(_ts_replace(_ts_cfg, **fields), state, now, holidays)
_ts_edge = [_ts_band(active=False, now=datetime(2026, 3, 10, 0, m, tzinfo=UTC), holidays=frozenset({_ts_date(2026, 3, 11)}), holiday_comfort_day=23.0, holiday_comfort_night=23.0)[-1] for m in (0, 15)]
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
_ts_home_soon = _ts_away.AwayState(active=True, target_temperature=16.0, return_time=_TS_T0 + timedelta(hours=10), hours_until_return=10.0)
_ts_gone = _ts_replace(_ts_home_soon, return_time=None, hours_until_return=None)
_ts_between = {"states": {"sensor.indoor": FakeState("20.8", unit="°C")}, "max_temperature": 20.8}
_ts_trip = {k: _ts_play(f"away_{k}", away_state=v, **_ts_between) for k, v in (("home soon", _ts_home_soon), ("gone", _ts_gone))}
@_ts_safe
def _ts_follows(hour, displace=0.0, dt_hours=1.0, stamps=True):
    plan = SimpleNamespace(power_schedule=[0.0, 0.0, 0.0, 1.0, 0.0, 0.0], dhw_power_schedule=[0.0] * 6,
                           timestamps=[_TS_T0 + timedelta(hours=h) for h in range(6)] if stamps else [])
    return _ts_ps.space_pump_follows(plan, {"displace_value": displace}, _TS_T0 + timedelta(hours=hour), dt_hours, [(22.0, 20.0)], 5.0)[0]
_ts_steps = ([_ts_follows(h) for h in (-1, 0, 1, 2, 3, 3.9, 4, 9)], _ts_follows(3, stamps=False), _ts_follows(0.0, dt_hours=0.0),
             [_ts_follows(0, d) for d in (0.01, 0.011, -0.011)])
async def _ts_shut(held, racing=False):
    hass, coord = _ts_coord(f"shut_{held}_{racing}", plan=1.0 if held else 0.0)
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
def _ts_flows(name, readings, **extra):
    hass, coord = _ts_coord(name, **extra)
    out = []
    for value, minute in readings:
        hass.states.set("switch.circ", FakeState(value, last_updated=_TS_T0 + timedelta(minutes=minute)))
        _ts_circ.observe_flow(coord, hass, coord._ctx._config, coord._ctx._thermal_params)
        out.append(_ts_circ.flow_of(coord))
    return out
_TS_READS = [("on", 0), ("on", 0), ("off", 5), ("off", 5), ("off", 9), ("on", 12), ("on", 12), ("on", 15), ("unavailable", 20), ("unavailable", 20), ("on", 21), ("on", 21)]
_ts_asis = {k: _ts_flows(f"flows_{i}", _TS_READS, **v) for i, (k, v) in enumerate({
    "no pump entity": dict(space_circulation_pump_entity=None), "no throttling valve": dict(mixing_valve_mode="none"), "volume not entered": dict(buffer_tank_volume=None),
    "95 L": dict(buffer_tank_volume=95.0), "combi store": dict(combi_store='layered', dhw_enabled=True)}.items())}
async def _ts_asked(pump, tripped=False, **extra):
    hass, coord = _ts_coord(f"asked_{pump}_{tripped}_{len(extra)}", **extra)
    hass.states.set("switch.circ", FakeState(pump, last_updated=_TS_T0 - timedelta(hours=3)))
    for minutes in (0, 15):
        await _ts_pass(coord, minutes)
        hass.states.set("switch.circ", FakeState(pump, last_updated=_TS_T0 - timedelta(hours=3)))
    learners_of(coord).vent_cusum.tripped = tripped
    return coord._learning_frozen("indoor_temp_entity")
_ts_answers = [_ca_run(_ts_asked(*a, **k)) for a, k in ((("off",), {}), (("off", True), {}), (("on", True), {}), (("on",), {}), (("off",), dict(buffer_tank_volume=None)))]
async def _ts_let_go_stop(held, racing=False, reason="stop", supply=False):
    """Exercise off_restore.async_setup + circulation.async_setup (and async_let_go) together on stop or removal."""
    extra = {"heat_pump_switch_entity": "switch.hp"} if supply else {}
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
    orig_hook = _ts_or._BEFORE_STOP.get(_ts_circ.SPACE)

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
    elif case == "hook_raises" and orig_hook is not None:
        _ts_or._BEFORE_STOP[_ts_circ.SPACE] = boom_hook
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
        if orig_hook is not None:
            _ts_or._BEFORE_STOP[_ts_circ.SPACE] = orig_hook
    fast = elapsed < 0.05 if case == "inflight_alone_false" else elapsed < 0.6
    return ("COMPLETED", hass.states.get("switch.hp").state, rec.closing, sorted(rec.armed), fast)
_ts_hangs = {k: _ca_run(_ts_stop_hang(k)) for k in (
    "inflight_alone_false", "inflight_alone_true", "circ_on_hangs", "hook_raises")}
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
_sp_fine = [_sp_written(0.1, 35.0, d, last=34.0)[0] for d in (1.0, 1.05, 1.1, 2.5)]
_sp_hold = [_sp_written(1.0, 36.0, d, last=35.0)[0] for d in (2.5, 1.1, 0.75, 0.6)], [_sp_written(1.0, r, 2.5, last=35.0)[0] for r in (35.4, 37.0, 39.5, 39.6)], _sp_written(1.0, 36.0, 2.5, last=44.0)[0]
_sp_wait = timedelta(minutes=8)
_sp_up_end = [_sp_written(*a, last=35.0, **k)[0] for a, k in (((1.0, 36.0, 1.0), {}), ((1.0, 36.0, 1.0), {"hyst": 1.0}), ((0.1, 36.0, 1.0), {}), ((1.0, 41.0, 1.0), {}),
                                                                       ((1.0, 36.0, 1.0), {"waited": _sp_wait}), ((0.5, 36.0, 2.5), {"waited": _sp_wait}))]
_sp_up_base = (_sp_written(1.0, 35.9, 0.75, last=36.0, hyst=1.0)[0], _sp_written(0.1, 36.0, 0.75, last=36.0)[0],
               [_sp_written(st, 36.2, 2.5, last=36.0, hyst=1.0)[1].feedback.low for st in (1.0, 0.1)])
_sp_day = timedelta(days=1)
_sp_unread = [_sp_written(st, rd, 2.5, last=la, hyst=None, stopped=ago)[0] for st, rd, la, ago in (
    (0.5, 36.0, 35.5, None), (1.0, 36.0, 35.0, None), (2.0, 37.0, 36.0, None))] + [_sp_written(1.0, 36.0, 2.5, last=35.0, stopped=ago)[0] for ago in (
    None, timedelta(0), _sp_day - timedelta(seconds=1), _sp_day, timedelta(seconds=-1))]
_sp_aged = [_sp_written(1.0, 36.0, 2.5, last=35.0, age=s)[0] for s in (0, 120, 121, -121, 300)]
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
_sp_off_side = [_sp_written(1.0, 36.0, 2.5, offset=o, last=la, hyst=h)[0] for o, la, h in (
    (0.6, 35.0, 1.5), (0.0, 35.0, 1.5), (-0.6, 35.0, 1.5), (0.6, 34.0, 3.2), (0.6, 34.0, 3.0), (-0.6, 34.0, 2.0), (-0.6, 34.0, 1.8))]
_sp_live = dict(plan=0.5, load=8.0, bias=0.5, kw=0.53, hours=2.0, step=1.0)
_sp_cold = dict(plan=0.5, load=4.0, bias=0.5, kw=1.5, supply=33.0, hours=2.0, step=1.0)
_sp_home = dict(plan=0.5, load=8.0, step=1.0, sensor=1.0, stop_k=5.0, start_k=2.0, lift=5.0, low=0.5, hours=3.0)
_sp_loop = {n: _sc_loop(**{**base, **a}) for n, (base, a) in {
    "whole": (_sp_live, {}), "const": (_sp_live, {"const": True}), "fine": (_sp_live, {"step": 0.1, "sensor": 0.1}), "cold": (_sp_cold, {}),
    **{f"meter 0 at {m}": (_sp_live, {"dark": (m,)}) for m in (1, 10, 25, 40)}, "cold, meter 0 at 10": (_sp_cold, {"dark": (10,)}),
    "stopped": (_sp_live, {"stopped": True}), "reporting house, offset": (_sp_home, {"bias": 0.8}),
    "reporting house, offset, released": (_sp_home, {"bias": 0.8, "released": True}), "reporting house, offset, not read": (_sp_home, {"bias": 0.8, "hyst": False})}.items()}
_sp_seen = {n: (round(r["kw"], 2), max(x[3] for x in r["rows"]), round(r["starts"], 1)) for n, r in _sp_loop.items()}
_sp_near = {n: _sc_loop(**{**dict(plan=0.5, load=3.0, step=0.5, sensor=0.1, stop_k=2.0, start_k=2.0, low=0.5, pmin=1.05, kw=1.05, hours=4.0), **a}) for n, a in
            {"law": {}, "released": {"released": True}}.items()}
_sp_nears = {n: (r["starts"], round(r["kw"], 2)) for n, r in _sp_near.items()}
sys.exit(R.close("FEATURE CHECKS (ACTUATION SEAM)"))
