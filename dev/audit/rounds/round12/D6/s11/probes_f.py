"""Measures whether each nb.json service (action) name/field/description claim of unit list F holds in production.

Command (from the export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_f.py
Expected: one PROBE line per claim group, 0 ERROR; FAILS marks a false sentence.
Baseline: 3b7bae2f. Machine: 4-CPU Linux container.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main

import ast, asyncio, inspect, json, logging, re
from datetime import datetime, timedelta, timezone
logging.disable(logging.CRITICAL)

from harness import FakeHass, FakeEntry, FakeCoordinator, FakeState
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import Context
from heatpump_optimizer import (services as S, const as C, coordinator as CO, setup_slots, topology,
    quiet_windows as Q, optimizer as O, thermal_model as TM, presets, whatif, snapshots, entry_config as EC,
    wood_fuel, mixing_valve, away, assistant, assistant_flow, debugger, diagnosis, dhw_planner,
    dhw_schedule, solve_gate, off_restore, boost)

PKG = "custom_components/heatpump_optimizer"
NB = json.load(open(PKG + "/translations/nb.json"))
P = TM.ThermalParameters
BASE = {"name": "x", "tibber_token": "t", "weather_entity": "weather.w"}


def run(c):
    return asyncio.run(c)


def src(obj):
    return inspect.getsource(obj)


def setup(entries=1, data=None, coord=None, real=False, cfg=None):
    hass = FakeHass()
    S.async_register_services(hass)
    out = []
    for i in range(entries):
        e = FakeEntry(data={**BASE, **(data or {})}, entry_id=f"e{i}")
        e.state = ConfigEntryState.LOADED
        if real:
            e.runtime_data = CO.HeatPumpOptimizerCoordinator(hass, e)
        else:
            e.runtime_data = coord() if coord else FakeCoordinator(_config=dict(e.data), _thermal_params=P.from_config(e.data))
        hass.config_entries.entries.append(e)
        out.append(e)
    return hass, out


def call(hass, service, data, **kw):
    """Schema then handler; returns (response, None) or (None, error)."""
    async def go():
        try:
            return await hass.services.async_call(C.DOMAIN, service, data, **kw), None
        except Exception as e:  # noqa: BLE001
            return None, e
    return run(go())


def key(err):
    return getattr(err, "translation_key", None) or type(err).__name__ if err is not None else None


def admin_refuses(service, data):
    hass, _ = setup()
    hass.auth.add_user("u", is_admin=False)
    _, err = call(hass, service, data, context=Context(user_id="u"))
    return err is not None and type(err).__name__ == "Unauthorized"


# --------------------------------------------------------------- run_optimization
@probe
def run_opt_trigger():
    seen = []
    async def fake(coord):
        seen.append(coord); return None
    old = S.async_optimize_now; S.async_optimize_now = fake
    try:
        hass, es = setup(2)
        _, err = call(hass, "run_optimization", {})
    finally:
        S.async_optimize_now = old
    return len(seen) == 2 and err is None, f"service ran async_optimize_now for {len(seen)} entries"


@probe
def run_opt_pipeline():
    b = src(__import__("heatpump_optimizer.button", fromlist=["x"]))
    read = src(CO.HeatPumpOptimizerCoordinator._async_read_inputs)
    hz = O.OptimizationConfig().horizon_hours
    fixed = []
    class Co:
        mode = "comfort"; last_update_success = True
        async def async_run_optimization(self): fixed.append("solve"); return None
        async def async_refresh(self):
            # the real refresh in a fixed mode adopts the fixed action, not the plan
            fixed.append("refresh")
    run(solve_gate.async_optimize_now(Co()))
    upd = src(CO.HeatPumpOptimizerCoordinator._async_update_data)
    fixed_adopt = "elif self._mode in (MODE_COMFORT, MODE_BOOST, MODE_OFF):\n                boost.adopt_plan(self, self._fixed_mode_action())" in upd
    name_ok = NB["entity"]["button"]["optimize_now"]["name"] == "Optimaliser nå"
    facts = hz == 24 and "async_optimize_now" in b and "_fetch_tibber_prices" in read and "_fetch_weather_forecast" in read and name_ok
    act = CO.HeatPumpOptimizerCoordinator._fixed_mode_action
    class F:
        _mode = "off"; _ecl110_displace_min = -20; _ecl110_displace_max = 20
        class _thermal_model:
            class params: max_electrical_power = 3.0
        class _ctx:
            class _opt_config: target_temp = 21; min_temp = 17; max_temp = 23
        _ctx = _ctx
        def _get_current_price(self): return 1.0
    CO_ctx = CO._ctx_of
    row = act(F())
    ok = facts and not fixed_adopt
    return ok, (f"horizon {hz} h, button uses async_optimize_now, fetches prices+weather; BUT in comfort/boost/off the call order is {fixed} and "
                f"the refresh then adopts the fixed-mode action (source _async_update_data: {fixed_adopt}; off action heat_pump_on={row['heat_pump_on']}), so the computed plan is not actuated")


@probe
def run_opt_error():
    a = src(CO.HeatPumpOptimizerCoordinator.async_run_optimization)
    res = {}
    for reason in ("no_prices", "solve_failed"):
        async def fake(coord, r=reason): return r
        old = S.async_optimize_now; S.async_optimize_now = fake
        try:
            hass, _ = setup()
            _, err = call(hass, "run_optimization", {})
        finally:
            S.async_optimize_now = old
        res[reason] = key(err)
    ok = "if len(prices) < 4" in a and res == {"no_prices": "run_optimization_no_prices", "solve_failed": "run_optimization_solve_failed"}
    return ok, f"raises {res}; source threshold len(prices) < 4"


# --------------------------------------------------------------- set_mode
@probe
def set_mode_sets():
    hass, es = setup(2)
    _, err = call(hass, "set_mode", {"mode": "comfort"})
    modes = [e.runtime_data.mode for e in es]
    return err is None and modes == ["comfort"] * 2, f"modes after call {modes}"


@probe
def mode_list():
    opts = list(C.OPERATION_MODES)
    act = CO.HeatPumpOptimizerCoordinator._fixed_mode_action
    class F:
        _ecl110_displace_min = -20; _ecl110_displace_max = 20
        class _thermal_model:
            class params: max_electrical_power = 3.0
        class _ctx:
            class _opt_config: target_temp = 21; min_temp = 17; max_temp = 23
        def _get_current_price(self): return 1.0
    rows = {}
    for m in ("comfort", "boost", "off"):
        f = F(); f._mode = m; rows[m] = act(f)
    w = src(away)
    widen = C.ECONOMY_MIN_TEMP_WIDENING == 1.5 and C.ECONOMY_ABSOLUTE_FLOOR == 15.0 and \
        'config["min_temp"] = max(ECONOMY_ABSOLUTE_FLOOR, config["min_temp"] - by)' in w
    ok = (set(opts) == {"auto", "comfort", "economy", "boost", "off"} and widen
          and rows["comfort"]["setpoint"] == 21 and rows["comfort"]["space_reason"] == CO.REASON_COMFORT_MODE
          and rows["boost"]["power_normalized"] == 1.0 and rows["off"]["power"] == 0
          and "if new != MODE_OFF or old == MODE_OFF" in src(off_restore.async_mode_change)
          and "if not self._current_action or self._mode == MODE_OFF:\n            return" in src(CO.HeatPumpOptimizerCoordinator._apply_action))
    return ok, (f"modes {opts}; comfort setpoint=target, boost power_normalized {rows['boost']['power_normalized']}; economy widens floor "
                f"{C.ECONOMY_MIN_TEMP_WIDENING} K min {C.ECONOMY_ABSOLUTE_FLOOR}; off restores baseline and writes nothing")


# --------------------------------------------------------------- admin
ADMIN = {
    "set_thermal_parameters": {}, "assign_entity": {"key": "dhw_temp_entity", "entity_id": ""},
    "apply_topology": {"layout": "no_valve"}, "apply_schedule": {}, "restore_learned_snapshot": {},
    "reset_heat_loss_learners": {}, "debug_collect": {"action": "status"},
    "factory_reset": {"entry_id": "e0", "scope": "both"}, "export_tuning_brief": {}, "suggest_settings": {"answer": "x"},
}


@probe
def admin_only():
    got = {s: admin_refuses(s, d) for s, d in ADMIN.items()}
    return all(got.values()), f"non-admin refused: {sum(got.values())}/{len(got)}"


# --------------------------------------------------------------- set_thermal_parameters
def _stp(data, cfg=None, entries=1):
    hass, es = setup(entries, data=cfg, real=True)
    for e in es:
        e.runtime_data.async_request_refresh = _noop
    _, err = call(hass, "set_thermal_parameters", data)
    return err, es


async def _noop(*a, **k):
    return None


@probe
def stp_writes():
    err, es = _stp({"house_thermal_mass": 12.0, "house_heat_loss_coefficient": 0.2}, cfg={"two_zone_mode": "off"})
    c = es[0].runtime_data
    ok = err is None and c.thermal_params.room_thermal_mass == 12.0 and es[0].options["house_heat_loss_coefficient"] == 0.2
    return ok, f"err={key(err)} room_mass={c.thermal_params.room_thermal_mass} options={es[0].options}"


@probe
def stp_families():
    ks = {str(k) for k in S.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema}
    want = {"house_thermal_mass", "upper_floor_thermal_mass", "dhw_tank_volume", "wind_sensitivity_factor", "rain_heat_loss_multiplier"}
    return want <= ks, f"schema has one-zone, two-zone, DHW and weather keys ({len(ks)} fields)"


@probe
def stp_entry():
    r = {}
    for svc, data in (("set_thermal_parameters", {"window_area": 9.0}), ("assign_entity", {"key": "dhw_temp_entity", "entity_id": ""}),
                      ("apply_topology", {"layout": "no_valve"})):
        hass, es = setup(2, real=True)
        for e in es:
            e.runtime_data.async_request_refresh = _noop
        _, err = call(hass, svc, {**data, "entry_id": "e1"})
        r[svc] = (key(err), bool(es[0].options), bool(es[1].options))
    return all(v == (None, False, True) for v in r.values()), f"(error, e0 written, e1 written): {r}"


@probe
def house_fields_two_zone():
    two = {"two_zone_mode": "on"}
    a, _ = _stp({"house_thermal_mass": 9.0}, cfg=two)
    b, _ = _stp({"house_heat_loss_coefficient": 0.2}, cfg=two)
    c, es = _stp({"upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 9.0}, cfg=two)
    page = NB["options"]["step"]["thermal_model_zones"]
    z = page["sections"]["zones"]["data"]
    ok = key(a) == key(b) == "set_thermal_params_house_field_two_zone" and c is None and \
        {"upper_floor_heat_loss", "lower_floor_heat_loss"} <= set(z) and page["title"] == "Tosonemodell"
    return ok, f"mass:{key(a)} loss:{key(b)} floor masses:{key(c)}; page '{page['title']}' holds per-zone heat loss"


@probe
def mass_slower():
    out = []
    for m in (5.0, 20.0):
        p = P.from_config({"house_thermal_mass": m, "two_zone_mode": "off"})
        mdl = TM.ThermalModel(p)
        s = TM.ThermalState(room_temperature=21, slab_temperature=21, outdoor_temperature=-10)
        for _ in range(16):
            s = mdl.simulate_step(s, 0.0, -10.0, dt_hours=0.25)
        out.append(21 - s.room_temperature)
    return out[1] < out[0], f"4 h cool-down drop mass 5: {out[0]:.3f} K, mass 20: {out[1]:.3f} K"


@probe
def house_mass_guidance():
    d = presets.derive(presets.BuildingPreset(structure="timber_slab", heated_area_m2=100, upper_emitter="radiators",
                                              lower_emitter="radiators", two_zone=False))
    c = presets.derive(presets.BuildingPreset(structure="timber_crawlspace", heated_area_m2=100, lower_emitter="floor", two_zone=False))
    heavy_in_slab = d["slab_thermal_mass"] >= 5.5
    return heavy_in_slab, (f"radiator timber-on-slab 100 m2 preset: house_thermal_mass={d['house_thermal_mass']} (includes the 5.5 kWh/C heavy floor) "
                           f"slab_thermal_mass={d['slab_thermal_mass']} (radiator water); crawlspace house_mass={c['house_thermal_mass']}")


@probe
def mass_per_m2():
    v = [presets._STRUCTURE_MASS[s]["fast"] for s in ("timber_crawlspace", "timber_slab")]
    return v == [0.02, 0.02], f"timber fast mass per m2 {v}"


@probe
def loss_insulation():
    m = []
    for u in (0.1, 0.3):
        p = P.from_config({"house_heat_loss_coefficient": u, "two_zone_mode": "off"})
        m.append(TM.ThermalModel(p).effective_heat_loss_coefficient(p.heat_loss_coefficient))
    s = []
    for u in (0.1, 0.3):
        mdl = TM.ThermalModel(P.from_config({"house_heat_loss_coefficient": u, "two_zone_mode": "off"}))
        st = TM.ThermalState(room_temperature=21, slab_temperature=21, outdoor_temperature=-10)
        s.append(mdl.simulate_step(st, 0.0, -10.0, dt_hours=1.0).room_temperature)
    return abs(m[0] - 0.1) < 1e-9 and s[0] > s[1], f"UA kW/C taken as is {m}; room after 1 h {s}"


@probe
def slab_store():
    d = src(TM.ThermalModel.simulate_step)
    fl = presets.derive(presets.BuildingPreset(heated_area_m2=100, lower_emitter="floor", two_zone=False))
    rad = presets.derive(presets.BuildingPreset(heated_area_m2=100, lower_emitter="radiators", two_zone=False))
    out = []
    for k in (0.1, 1.0):
        mdl = TM.ThermalModel(P.from_config({"slab_heat_transfer": k, "two_zone_mode": "off"}))
        st = TM.ThermalState(room_temperature=20, slab_temperature=30, outdoor_temperature=0)
        out.append(30 - mdl.simulate_step(st, 0.0, 0.0, dt_hours=0.25).slab_temperature)
    ok = rad["slab_thermal_mass"] < fl["slab_thermal_mass"] / 10 and out[1] > out[0]
    return ok, f"slab mass floor {fl['slab_thermal_mass']} vs radiator {rad['slab_thermal_mass']}; store->room flow rises with transfer {out}"


@probe
def slab_fifth():
    r = presets._EMITTER_RADIATOR_TRANSFER_PER_M2 / presets._EMITTER_SLAB_TRANSFER_PER_M2
    a = presets.derive(presets.BuildingPreset(heated_area_m2=200, lower_emitter="floor", two_zone=False))["slab_heat_transfer"]
    b = presets.derive(presets.BuildingPreset(heated_area_m2=200, lower_emitter="radiators", two_zone=False))["slab_heat_transfer"]
    return abs(r - 0.2) < 1e-9 and abs(b / a - 0.2) < 1e-6, f"presets 200 m2 transfer floor {a} radiator {b}"


@probe
def cop_at_7():
    p = P.from_config({"heat_pump_cop_nominal": 4.0, "two_zone_mode": "off"})
    m = TM.ThermalModel(p)
    v = [m.compute_cop(t) for t in (-5.0, 7.0)]
    return p.cop_reference_temp == 7.0 and abs(v[1] - 4.0) < 0.15 and v[0] < v[1], f"ref temp {p.cop_reference_temp}; compute_cop(-5,7)={v}"


@probe
def zone_units():
    p = P.from_config({"two_zone_mode": "on", "upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 9.0})
    res = {}
    for k in (0.05, 1.5):
        mdl = TM.ThermalModel(P.from_config({"two_zone_mode": "on", "inter_zone_heat_transfer": k}))
        st = TM.ThermalState(room_temperature=24, upper_floor_temperature=24, lower_floor_temperature=18, slab_temperature=18, outdoor_temperature=18)
        n = mdl.simulate_step(st, 0.0, 18.0, dt_hours=0.25)
        res[k] = n.lower_floor_temperature - 18
    ok = p.upper_floor_thermal_mass == 4.0 and p.lower_floor_thermal_mass == 9.0 and res[1.5] > res[0.05]
    return ok, f"floor masses read as set; lower floor warms {res} from the upper one"


@probe
def radiator_split():
    res = {}
    for f in (0.0, 1.0):
        mdl = TM.ThermalModel(P.from_config({"two_zone_mode": "on", "radiator_power_fraction": f}))
        st = TM.ThermalState(room_temperature=21, upper_floor_temperature=21, lower_floor_temperature=21, slab_temperature=21, outdoor_temperature=21)
        n = mdl.simulate_step(st, 2.0, 21.0, dt_hours=0.25)
        res[f] = (round(n.upper_floor_temperature - 21, 4), round(n.slab_temperature - 21, 4))
    ok = res[0.0][0] < 0.05 * res[0.0][1] and abs(res[1.0][1]) < 1e-4 < res[1.0][0]
    return ok, f"(upper rise, slab rise) by fraction {res} (the 0.0 upper trace is inter-zone coupling)"


@probe
def window_solar():
    res = []
    for area, g in ((5, 0.5), (10, 0.5), (10, 1.0)):
        mdl = TM.ThermalModel(P.from_config({"window_area": area, "solar_heat_gain_coefficient": g, "two_zone_mode": "off"}))
        st = TM.ThermalState(room_temperature=21, slab_temperature=21, outdoor_temperature=21)
        res.append(mdl.simulate_step(st, 0.0, 21.0, solar_radiation=500.0, dt_hours=0.25).room_temperature
                   - mdl.simulate_step(st, 0.0, 21.0, solar_radiation=0.0, dt_hours=0.25).room_temperature)
    ok = res[0] > 0 and abs(res[1] / res[0] - 2) < 0.05 and abs(res[2] / res[1] - 2) < 0.05
    return ok, f"solar gain scales with area and SHGC {res}"


@probe
def dhw_volume():
    a = P.from_config({"dhw_tank_volume": 100}).dhw_tank_thermal_mass
    b = P.from_config({"dhw_tank_volume": 200}).dhw_tank_thermal_mass
    return abs(a - 100 * 4.186 / 3600) < 0.002 and abs(b - 2 * a) < 1e-9, f"tank mass 100 L = {a} kWh/C (litres of water)"


@probe
def dhw_setpoint():
    p = P.from_config({"dhw_setpoint": 52})
    return p.dhw_max_temp == 52, f"setpoint 52 -> everyday charge limit {p.dhw_max_temp}"


def _planner_src():
    return src(dhw_planner)


@probe
def dhw_min_in_frames():
    s = _planner_src()
    return "floor_temps = np.where(in_window, dhw_min_temp, idle_min_temp)" in s, "source: planner floor = min temp in window else idle min"


@probe
def dhw_consumption():
    a = P.from_config({"dhw_daily_consumption": 100}).dhw_daily_consumption
    s = src(TM)
    return a == 100 and "dhw_daily_consumption" in s, f"daily litres field = {a}"


@probe
def cooling_ref():
    ok = C.DHW_COOLING_REFERENCE_TANK_TEMP == 45 and C.DHW_COOLING_REFERENCE_AMBIENT_TEMP == 20 and C.DHW_COOLING_REFERENCE_DELTA == 25
    p = P.from_config({"dhw_cooling_rate": 0.5, "dhw_tank_volume": 200})
    ua = p.dhw_tank_ua if hasattr(p, "dhw_tank_ua") else None
    q = P.from_config({"buffer_cooling_rate": 2.0})
    return ok, f"reference tank 45, ambient 20, delta {C.DHW_COOLING_REFERENCE_DELTA} K for DHW and buffer"


@probe
def cooling_override():
    hass, es = setup(1, real=True)
    c = es[0].runtime_data
    c.async_request_refresh = _noop
    c._buffer_cooling_samples = 7
    c._dhw_learner.standby.samples = 7 if hasattr(c._dhw_learner.standby, "samples") else 7
    _, err = call(hass, "set_thermal_parameters", {"dhw_cooling_rate": 0.7, "buffer_cooling_rate": 3.0})
    st = c._dhw_learner.standby
    p = c.thermal_params
    ok = err is None and c._buffer_cooling_samples == 0 and p.buffer_cooling_rate == 3.0 and p.dhw_cooling_rate == 0.7
    return ok, f"err={key(err)} dhw_rate={p.dhw_cooling_rate} buffer_rate={p.buffer_cooling_rate} buffer_samples={c._buffer_cooling_samples} standby={vars(st) if hasattr(st,'__dict__') else st}"


@probe
def cooling_learned():
    s = src(CO)
    ok = "def _async_learn_buffer_cooling" in s and "def reset" in src(type(setup(1, real=True)[1][0].runtime_data._dhw_learner.standby)) \
        and "CONF_BUFFER_TANK_TEMP_ENTITY" in s and "_async_learn_buffer_cooling(" in s.replace("async def _async_learn_buffer_cooling(", "")
    return ok, "source: standby learners exist for both tanks and the buffer one is called from the sensor cycle"


@probe
def schedule_switch():
    on = P.from_config({"dhw_schedule_enabled": True, "dhw_windows": "06:00-08:00"})
    off = P.from_config({"dhw_schedule_enabled": False, "dhw_windows": "06:00-08:00"})
    return on.dhw_demand_windows == [(6.0, 8.0)] and off.dhw_demand_windows == [TM.FULL_DAY], f"on {on.dhw_demand_windows} off {off.dhw_demand_windows}"


@probe
def windows_format():
    a = dhw_schedule.parse_windows("06:00-08:30, 17:00-22:00")
    b = dhw_schedule.parse_windows("22:00-02:00")
    return len(a) == 2 and len(b) >= 1 and b[-1][1] == 24.0, f"two frames {a}; wrap {b}"


@probe
def windows_empty():
    err, es = _stp({"dhw_windows": ""}, cfg={"dhw_enabled": True, "dhw_windows": "06:00-08:00"})
    c = es[0].runtime_data
    reloaded = P.from_config({**es[0].data, **es[0].options})
    pl = c.thermal_params
    class M: pass
    planner = dhw_planner.DhwPlanner.__new__(dhw_planner.DhwPlanner)
    m = M(); m.params = reloaded; planner.model = m
    w, learned = dhw_planner.DhwPlanner._effective_dhw_windows(planner)
    return err is None and reloaded.dhw_windows == [] and learned, f"stored '{es[0].options.get('dhw_windows')}', reload windows {reloaded.dhw_windows}, planner windows {w} learned={learned}"


@probe
def windows_unparseable():
    err, es = _stp({"dhw_windows": "06-banana"}, cfg={"dhw_enabled": True})
    return str(key(err)).startswith("windows_") and not es[0].options, f"{key(err)}; options untouched {es[0].options}"


@probe
def idle_min():
    s = _planner_src()
    ok = "idle_min_temp = min(store.store_temp_for_tap(params.dhw_idle_min_temp), dhw_min_temp)" in s and \
        "floor_temps = np.where(in_window, dhw_min_temp, idle_min_temp)" in s
    return ok, "source: outside windows the planner floor is dhw_idle_min_temp (capped at the usable min)"


@probe
def legionella_cfg():
    p = P.from_config({"dhw_enabled": True, "dhw_legionella_enabled": True, "dhw_legionella_temperature": 65, "dhw_setpoint": 50})
    q = P.from_config({"dhw_enabled": True, "dhw_legionella_enabled": False, "dhw_setpoint": 50})
    sch = S.SERVICE_SCHEMA_SET_THERMAL_PARAMS
    rng = []
    for v in (54, 55, 70, 71):
        try:
            sch({"dhw_legionella_temperature": v}); rng.append(True)
        except Exception:
            rng.append(False)
    hi = P.from_config({"dhw_enabled": True, "dhw_setpoint": 75, "dhw_legionella_enabled": True, "dhw_legionella_temperature": 70})
    ok = p.dhw_cycle_temp == 65 and q.dhw_cycle_temp is None and rng == [False, True, True, False] and hi.dhw_hard_max_temp == 70
    return ok, f"cycle temp {p.dhw_cycle_temp} (off: {q.dhw_cycle_temp}); accepts 54/55/70/71 = {rng}; hard max at setpoint 75: {hi.dhw_hard_max_temp}"


@probe
def legionella_interval():
    s = src(dhw_planner)
    return "hours_remaining = interval_hours - float(hours_since)" in s and "deadline_step = int(np.floor(hours_remaining / dt))" in s, \
        "source: interval is a deadline; the cycle is placed before it"


@probe
def wind_factor():
    mdl = TM.ThermalModel(P.from_config({"wind_sensitivity_factor": 0.15}))
    a, b, c = (mdl.effective_heat_loss_coefficient(1.0, w, 0.0) for w in (0, 1, 4))
    return abs(b / a - 1.15) < 1e-9 and abs(c / a - 1.6) < 1e-9, f"UA at 0/1/4 m/s {a},{b},{c}"


@probe
def rain_factor():
    mdl = TM.ThermalModel(P.from_config({"rain_heat_loss_multiplier": 1.15}))
    v = {r: round(mdl.effective_heat_loss_coefficient(1.0, 0.0, r), 4) for r in (0.0, 0.1, 1.0, 2.0, 8.0)}
    return v == {0.0: 1.0, 0.1: 1.0, 1.0: 1.075, 2.0: 1.15, 8.0: 1.15}, f"{v}"


@probe
def ecl_tau():
    def sched(tau):
        p = P.from_config({"ecl110_pid_time_constant_hours": tau, "ecl110_displace_min": -10, "ecl110_displace_max": 5})
        o = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig())
        import numpy as np
        pw = np.array([0.0] * 40 + [p.max_electrical_power] * 56)
        return o._power_to_displace_schedule(pw, np.full(96, 5.0))
    a, b = sched(0.5), sched(4.0)
    ok = a[42] > b[42] and min(a + b) >= -10 and max(a + b) <= 5
    return ok, f"step after jump tau .5: {a[42]}, tau 4: {b[42]}; all within [-10,5]: {min(a+b)},{max(a+b)}"


@probe
def ecl_clamp():
    s = src(CO.HeatPumpOptimizerCoordinator.async_publish_ecl110_command)
    return "np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)" in s, "source: published displace clipped to [min,max]"


# --------------------------------------------------------------- quiet windows
@probe
def quiet_example():
    d = NB["services"]["set_thermal_parameters"]["fields"]["quiet_silent_windows"]["description"]
    ex = re.findall(r'"([^"]+)"', d) or re.findall(r"„([^“]+)“", d) or re.findall(r"«([^»]+)»", d)
    ok = bool(ex) and all(S._canonical_quiet_spec(x) for x in ex)
    return ok, f"examples {ex} parse in the DHW grammar"


def _cap(cfg, state=None, p_max=4.0):
    return Q.silent_cap_kw(cfg, (state or {}).get, p_max)


@probe
def silent_cap():
    st = {"sensor.p": FakeState("0.02", unit="kW")}
    cfg = {"silent_mode_power_fraction": 0.9, "heat_pump_power_entity": "sensor.p", "power_entity": "sensor.p",
           C.CONF_POWER_ENTITY: "sensor.p"}
    with_meter = _cap(cfg, st)
    without = _cap({"silent_mode_power_fraction": 0.9})
    return abs(with_meter - 3.6) < 1e-9, (f"fraction 0.9, nameplate 4 kW: no meter cap {without} kW; with a heat-pump power sensor reading 0.02 kW "
        f"(idle, no silent mode) cap {with_meter} kW -- the live power reading replaces the fraction (quiet_windows.measured_ceiling_kw)")


@probe
def silent_fraction():
    v = {f: _cap({"silent_mode_power_fraction": f}) for f in (0.2, 0.6, 0.8, 1.0)}
    ok = v == {0.2: 2.4, 0.6: 2.4, 0.8: 3.2, 1.0: None}
    return ok, f"cap kW at p_max 4 without any measurement: {v}"


@probe
def silent_omitted():
    a = Q.overridden_config({"silent_mode_power_fraction": 0.7}, {})
    b = Q.overridden_config({"silent_mode_power_fraction": 0.7}, {"silent_mode_power_fraction": 1.0})
    ok = a["silent_mode_power_fraction"] == 0.7 and _cap(b) is None
    return ok, f"omitted keeps {a['silent_mode_power_fraction']}; 1.0 caps {_cap(b)} (no meter)"


@probe
def silent_control():
    a = Q.silent_control_usable("switch.night"), Q.silent_control_usable("binary_sensor.night")
    iss = []
    for ent in ("switch.n", "binary_sensor.n"):
        iss.append(Q.silent_unenforceable({"quiet_silent_windows": "22:00-06:00", C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: ent}, {}.get))
    from heatpump_optimizer import setpoint_check
    s = src(setpoint_check)
    return a == (True, False) and iss == [False, True] and "silent_unenforceable(config, hass.states.get)" in s and "ISSUE_QUIET" in s, \
        f"usable switch/binary_sensor {a}; repair condition {iss}"


@probe
def quiet_empty_removes():
    r = {}
    for k in ("quiet_silent_windows", "quiet_off_windows"):
        err, es = _stp({k: ""}, cfg={k: "22:00-06:00"})
        act = Q.step_actions(datetime(2026, 1, 5, tzinfo=timezone.utc), 96, 0.25,
                             es[0].options.get(k) if k.endswith("silent_windows") and "silent" in k else None,
                             es[0].options.get(k) if "off" in k else None)
        r[k] = (key(err), es[0].options.get(k), act is None)
    return all(v == (None, "", True) for v in r.values()), f"(error, stored, no rows): {r}"


def _solve(off=None):
    import numpy as np
    from profiles import solve_inputs
    p = P.from_config({"two_zone_mode": "off", "dhw_enabled": True, "dhw_windows": "06:00-08:00"})
    o = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0))
    st = TM.ThermalState(room_temperature=21, slab_temperature=22, outdoor_temperature=-5, dhw_temperature=45, dhw_hours_since_legionella=20, buffer_tank_temperature=40)
    return o.optimize(inputs=solve_inputs(initial_state=st, prices=np.full(96, 1.0), outdoor_temps=np.full(96, -5.0),
                                          start_time=datetime(2026, 1, 5, tzinfo=timezone.utc), off_steps=off))


@probe
def off_nothing():
    import numpy as np
    off = np.zeros(96, dtype=bool); off[40:56] = True
    r = _solve(off); r0 = _solve(None)
    sp = sum(r.power_schedule[40:56]); d = sum(r.dhw_power_schedule[40:56])
    pre, pre0 = sum(r.power_schedule[24:40]), sum(r0.power_schedule[24:40])
    return sp < 1e-6 and d < 1e-6 and pre > pre0, f"power in off steps space {sp:.3f} dhw {d:.3f}; 4 h before: {pre:.2f} vs {pre0:.2f} without window"


@probe
def off_overlap():
    hass, es = setup(1, data={"dhw_enabled": True, "dhw_windows": "06:00-08:00"}, real=True)
    es[0].runtime_data.async_request_refresh = _noop
    _, a = call(hass, "set_thermal_parameters", {"quiet_off_windows": "07:00-09:00"})
    hass2, es2 = setup(1, data={"dhw_enabled": True, "dhw_windows": "06:00-08:00", "quiet_off_windows": "10:00-12:00"}, real=True)
    es2[0].runtime_data.async_request_refresh = _noop
    _, b = call(hass2, "set_thermal_parameters", {"dhw_windows": "10:00-11:00"})
    hass3, es3 = setup(1, data={"dhw_enabled": True, "quiet_off_windows": "10:00-12:00"}, real=True)
    _, c = call(hass3, "apply_schedule", {"dhw_windows": "10:00-11:00"})
    ok = key(a) is not None and b is not None and c is not None
    return ok, (f"setting an overlapping off window: {key(a)}; setting hot-water windows onto a stored off window: set_thermal_parameters "
                f"{key(b)} stored={es2[0].options.get('dhw_windows')}, apply_schedule {key(c)} stored={es3[0].options.get('dhw_windows')}")


# --------------------------------------------------------------- simulate_plan
class Sim(FakeCoordinator):
    async def async_simulate(self, o, steady=False):
        self.seen = o
        return self.reply


@probe
def sim_errors():
    r = {}
    for e in ("no_plan", "no_prices"):
        hass, es = setup(1, coord=lambda: Sim(reply={"error": e}, _config={}))
        _, err = call(hass, "simulate_plan", {})
        r[e] = key(err)
    s = src(whatif.scratch_copies)
    try:
        whatif.scratch_copies(O.OptimizationConfig(), P(), {"dhw_windows": "zz"}); r["windows"] = None
    except whatif.Refused as ex:
        hass, es = setup(1, coord=lambda: Sim(reply={"error": str(ex), **ex.detail}, _config={}))
        _, err = call(hass, "simulate_plan", {})
        r["windows"] = key(err)
    return all(r.values()) and r["no_plan"] == "simulate_plan_no_plan", f"{r}"


@probe
def sim_shadow():
    s = src(CO.HeatPumpOptimizerCoordinator.async_simulate) + src(whatif.scratch_copies)
    cfg = O.OptimizationConfig(); par = P()
    c2, p2 = whatif.scratch_copies(cfg, par, {"target_temp": 27.0, "dhw_setpoint": 61.0})
    ok = cfg.target_temp != 27.0 and c2.target_temp == 27.0 and par.dhw_setpoint != 61.0 and p2.dhw_setpoint == 61.0 and \
        "delta = simulated.predicted_cost - result.predicted_cost + wood_sek" in s and "async_update_entry" not in s
    return ok, "scratch copies leave live config untouched; cost_delta = simulated - live; no entry write"


@probe
def sim_rate():
    st = whatif.WhatIfState()
    now = datetime(2026, 1, 5, tzinfo=timezone.utc)
    st.last_at = now; st.answer = {"cost_delta": 1.5}
    a = whatif.limited_answer(st, now + timedelta(seconds=1))
    b = whatif.limited_answer(st, now + timedelta(seconds=C.SIMULATE_MIN_INTERVAL_SECONDS + 1))
    return a == {"cost_delta": 1.5, "rate_limited": True} and b is None, f"within {C.SIMULATE_MIN_INTERVAL_SECONDS}s {a}; after {b}"


@probe
def sim_fields():
    c, p = whatif.scratch_copies(O.OptimizationConfig(), P(), {"target_temp": 22, "min_temp": 18, "max_temp": 24, "comfort_weight": 3.0,
                                                              "dhw_setpoint": 58, "dhw_min_temperature": 44, "comfort_temp_day": 22.5, "comfort_temp_night": 18.5,
                                                              "day_start_hour": 5, "day_end_hour": 23})
    ok = (c.target_temp, c.min_temp, c.max_temp, c.comfort_weight, c.comfort_temp_day, c.comfort_temp_night, c.day_start_hour, c.day_end_hour,
          p.dhw_setpoint, p.dhw_min_temp) == (22.0, 18.0, 24.0, 3.0, 22.5, 18.5, 5, 23, 58.0, 44.0)
    return ok, "overrides land on the scratch config/params"


@probe
def day_night():
    cfg = O.OptimizationConfig(comfort_temp_day=22.0, comfort_temp_night=18.0, day_start_hour=7, day_end_hour=22)
    got = {h: cfg.get_comfort_temp(h) for h in (6, 7, 21, 22)}
    return got == {6: 18.0, 7: 22.0, 21: 22.0, 22: 18.0}, f"comfort temp by hour, day 7-22: {got}"


@probe
def sim_dhw_empty():
    c, p = whatif.scratch_copies(O.OptimizationConfig(), P.from_config({"dhw_windows": "06:00-08:00"}), {"dhw_windows": ""})
    class M: pass
    res = []
    for en in (True, False):
        p.dhw_schedule_enabled = en
        pl = dhw_planner.DhwPlanner.__new__(dhw_planner.DhwPlanner); m = M(); m.params = p; pl.model = m
        res.append(dhw_planner.DhwPlanner._effective_dhw_windows(pl))
    ok = p.dhw_windows == [] and res[0][1] is True and res[1] == ([TM.FULL_DAY], False)
    return ok, f"schedule on: {res[0]}; off: {res[1]}"


@probe
def wood_slots():
    t0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
    slots = [{"start": t0.isoformat(), "end": (t0 + timedelta(hours=2)).isoformat(), "liters": 100}]
    ov = {"wood_slots": slots, "wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 800, "wood_furnace_efficiency": 80}
    err, kw, sek = wood_fuel.simulate_wood_slots(ov, {}, 16, 0.25, t0)
    bad = wood_fuel.simulate_wood_slots({**ov, "wood_slots": [{"start": slots[0]["start"], "liters": 100}]}, {}, 16, 0.25, t0)
    want = 100 / 1000 * C.WOOD_KWH_M3["birch"]["packed"] * 0.8 if hasattr(C, "WOOD_KWH_M3") else 100 / 1000 * wood_fuel.WOOD_KWH_M3["birch"]["packed"] * 0.8
    got = sum(kw) * 0.25
    s = src(CO.HeatPumpOptimizerCoordinator._whatif_solve)
    ok = err is None and abs(got - want) < 1e-6 and abs(sek - 80.0) < 1e-9 and bad[0] == "invalid_wood_slots" and "async_update_entry" not in s
    return ok, f"kWh {got:.2f} (=efficiency %), cost {sek} SEK for 100 L at 800/m3; missing end refused {bad[0]}; no entry write"


@probe
def wood_choices():
    sch = S.SERVICE_SCHEMA_SIMULATE_PLAN
    def acc(d):
        try:
            sch(d); return True
        except Exception:
            return False
    r = [acc({"wood_type": v}) for v in ("birch", "pine", "mixed", "oak")] + [acc({"wood_packing": v}) for v in ("packed", "loose", "x")]
    return r == [True, True, True, False, True, True, False], f"{r}"


# --------------------------------------------------------------- assign_entity
def _assign(data, states=None):
    hass, es = setup()
    for k, v in (states or {}).items():
        hass.states.set(k, FakeState(v))
    res, err = call(hass, "assign_entity", data)
    return res, err, es[0]


@probe
def assign_basic():
    res, err, e = _assign({"key": "buffer_tank_temp_entity", "entity_id": "sensor.t"}, {"sensor.t": "40"})
    _, e2, c = _assign({"key": "buffer_tank_temp_entity", "entity_id": ""})
    return err is None and e.options["buffer_tank_temp_entity"] == "sensor.t" and e2 is None and c.options["buffer_tank_temp_entity"] is None, \
        f"assign stored {e.options}; empty stored {c.options}"


@probe
def assign_checks():
    _, a, _e = _assign({"key": "buffer_tank_temp_entity", "entity_id": "sensor.none"})
    _, b, _e2 = _assign({"key": "buffer_tank_temp_entity", "entity_id": "switch.x"}, {"switch.x": "on"})
    return key(a) == "assign_entity_missing" and key(b) == "assign_entity_wrong_domain", f"{key(a)}, {key(b)}"


@probe
def assign_card():
    js = "".join(open(os.path.join(PKG, "www", f), encoding="utf-8").read() for f in os.listdir(PKG + "/www") if f.endswith(".js"))
    init = src(__import__("heatpump_optimizer", fromlist=["x"]))
    cfg = src(__import__("heatpump_optimizer.config_flow", fromlist=["x"]))
    ok = 'callService("heatpump_optimizer", "assign_entity"' in js and "add_update_listener" in init and "async_reload" in init
    return ok, "card calls assign_entity; writes entry options; update listener reloads"


@probe
def manual_setpoint():
    _, err, e = _assign({"key": "mixing_valve_target_entity", "entity_id": "", "manual_setpoint": 21})
    _, _x, o = _assign({"key": "buffer_tank_temp_entity", "entity_id": "", "manual_setpoint": 21})
    p = P.from_config({"mixing_valve_target": 0.0, "max_temp": 23.0})
    s = src(CO.HeatPumpOptimizerCoordinator._update_current_state)
    ok = e.options.get("mixing_valve_target") == 21.0 and "mixing_valve_target" not in o.options and "if valve_target.ok" in s
    zero = "default_target = params.mixing_valve_target or params.comfort_ceiling" in src(O)
    return ok and zero and p.mixing_valve_target == 0.0, f"setpoint stored only for valve-target slot; live sensor reading overrides; solve uses target or comfort_ceiling: {zero}"


# --------------------------------------------------------------- apply_topology
def _topo(data, cfg=None):
    hass, es = setup(data=cfg)
    res, err = call(hass, "apply_topology", data)
    return res, err, es[0]


@probe
def topo_store():
    _, err, e = _topo({"layout": "no_valve", "positions": {sorted(topology.POSITION_PLACES)[0]: [1, 2]}})
    a = P.from_config({**BASE}); b = P.from_config({**BASE, C.CONF_TOPOLOGY_POSITIONS: {"outside": [5, 5]}})
    ok = err is None and e.options[C.CONF_TOPOLOGY_LAYOUT] == "no_valve" and list(e.options[C.CONF_TOPOLOGY_POSITIONS].values()) == [[1.0, 2.0]] and a == b
    return ok, f"stored {e.options}; positions leave ThermalParameters equal: {a == b}"


@probe
def topo_catalog():
    r = {}
    for lay in ("two_tank_4way", "single_tank_valve", "valve_upper_direct_slab"):
        _, err, e = _topo({"layout": lay})
        r[lay] = key(err)
    _, err, _e = _topo({"layout": "slab_shunt"})
    r["slab_shunt"] = key(err)
    return all(r.values()), f"refused on a bare install: {r}"


@probe
def topo_keys():
    k = [x for x, v in topology.LAYOUTS.items() if v.selectable]
    return {"two_tank_4way", "valve_upper_direct_slab"} <= set(k), f"selectable {k}"


@probe
def topo_dhw():
    _, e1, on = _topo({"layout": "no_valve", "dhw": True})
    _, e2, off = _topo({"layout": "no_valve", "dhw": False}, cfg={"dhw_tank_volume": 200})
    _, e3, omit = _topo({"layout": "no_valve"})
    ok = on.options["dhw_enabled"] is True and on.options["dhw_tank_volume"] == C.DEFAULT_DHW_TANK_VOLUME \
        and not P.from_config({**off.data, **off.options}).dhw_enabled and "dhw_enabled" not in omit.options
    return ok, f"on {on.options}; off disables tank; omitted leaves {omit.options}"


@probe
def topo_wood():
    _, e1, on = _topo({"layout": "no_valve", "wood": True})
    _, e2, off = _topo({"layout": "no_valve", "wood": False}, cfg={"wood_tank_top_entity": "sensor.w"})
    s = src(CO)
    ok = wood_fuel.wood_furnace_on({**on.data, **on.options}) and not wood_fuel.wood_furnace_on({**off.data, **off.options}) \
        and "enabled=wood_furnace_on(ctx._config) and ctx._config.external_heat_detection_enabled" in s
    return ok, "wood flag gates furnace; external-heat detection needs it (and its own option)"


@probe
def topo_plumbing():
    sch = S.SERVICE_SCHEMA_APPLY_TOPOLOGY
    acc = lambda d: (lambda: True)() if _ok(sch, d) else False
    r = [_ok(sch, {"layout": "no_valve", "tank_coupling": v}) for v in ("separate", "joined", "x")]
    r += [_ok(sch, {"layout": "no_valve", "pump_inlet": v}) for v in ("buffer_bottom", "joining_pipe")]
    r += [_ok(sch, {"layout": "no_valve", "dhw_exchanger": v}) for v in ("coil", "jacket")]
    return r == [True, True, False, True, True, True, True], f"accepted values {r}"


def _ok(sch, d):
    try:
        sch(d); return True
    except Exception:
        return False


@probe
def topo_exchanger():
    combi = P.from_config({"dhw_enabled": False})
    _, a, _e = _topo({"layout": "no_valve", "dhw_exchanger": "coil"}, cfg={"dhw_enabled": False})
    _, b, e = _topo({"layout": "no_valve", "dhw_exchanger": "coil"}, cfg={"dhw_enabled": True, "dhw_tank_volume": 200})
    _, c, o = _topo({"layout": "no_valve"}, cfg={"dhw_enabled": True, "dhw_exchanger": "jacket"})
    return key(a) == "apply_topology_exchanger_tank" and b is None and "dhw_exchanger" not in o.options, f"no tank: {key(a)}; separate tank: {key(b)}; omitted not written"


# --------------------------------------------------------------- manual plan
class Man(FakeCoordinator):
    async def async_apply_manual_plan(self, o):
        self.ov = o
        return {"expires_at": o.expires_at.isoformat()}
    async def async_clear_manual_plan(self):
        self.cleared = True


def _man(data, n=1):
    hass, es = setup(n, coord=lambda: Man(_config={}))
    res, err = call(hass, "apply_manual_plan", data)
    return res, err, es


@probe
def manual_expiry():
    _, err, es = _man({"space_slots": []}, 2)
    from homeassistant.util import dt as dtu
    d = [(e.runtime_data.ov.expires_at - dtu.now()).total_seconds() / 3600 for e in es]
    _, err2, es2 = _man({"space_slots": []})
    d2 = (es2[0].runtime_data.ov.expires_at - dtu.now()).total_seconds() / 3600
    ok = err is None and all(19.9 < x <= 20 for x in d + [d2]) and len(es) == 2 and C.MANUAL_PLAN_WINDOW_HOURS == 20 < O.OptimizationConfig().horizon_hours
    return ok, f"default expiry {d[0]:.3f} h for each of {len(d)} entries (no entry_id), restarted per call; horizon 24"


@probe
def manual_slots():
    now = datetime.now(timezone.utc) + timedelta(hours=1)
    slot = [{"start": now.isoformat(), "end": (now + timedelta(hours=1)).isoformat()}]
    _, e1, es = _man({"space_slots": slot})
    _, e2, es2 = _man({"dhw_slots": []})
    o, o2 = es[0].runtime_data.ov, es2[0].runtime_data.ov
    steps = [now + timedelta(minutes=15 * i) - timedelta(hours=1) for i in range(40)]
    from heatpump_optimizer.manual_plan import CHANNEL_SPACE, CHANNEL_DHW
    a = (o.channel_pins(CHANNEL_SPACE, steps), o.channel_pins(CHANNEL_DHW, steps))
    b = (o2.channel_pins(CHANNEL_SPACE, steps), o2.channel_pins(CHANNEL_DHW, steps))
    ok = e1 is None and e2 is None and sum(a[0]) == 4 and a[1] is None and b[0] is None and b[1] == [0.0] * 40
    return ok, f"space slot list: forced-on {sum(a[0])} steps, omitted dhw channel {a[1]}; dhw empty list: space {b[0]}, dhw forced-off steps {b[1].count(0.0)}"


@probe
def manual_safety():
    s = src(O.HeatPumpOptimizer._safety_release_steps)
    t = src(O)
    ok = "temp <= floor + 0.15" in s and "temp >= float(req[i]) - 0.5" in s and "self._safety_release_steps(" in t
    d = src(O.HeatPumpOptimizer._safety_release_steps)
    return ok and "due legionella" in d, "source: forced-off pins released on comfort floor breach or DHW requirement (usable min, due legionella cycle)"


@probe
def manual_clear():
    hass, es = setup(2, coord=lambda: Man(_config={}))
    res, err = call(hass, "clear_manual_plan", {})
    a = [getattr(e.runtime_data, "cleared", False) for e in es]
    hass, es = setup(2, coord=lambda: Man(_config={}))
    call(hass, "clear_manual_plan", {"entry_id": "e1"})
    b = [getattr(e.runtime_data, "cleared", False) for e in es]
    return err is None and a == [True, True] and b == [False, True], f"no id {a}; id e1 {b}"


@probe
def manual_entry():
    _, err, es = _man({"space_slots": [], "entry_id": "e1"}, 2)
    return err is None and not hasattr(es[0].runtime_data, "ov") and hasattr(es[1].runtime_data, "ov"), "entry_id restricts to e1"


@probe
def manual_vs_schedule():
    a = src(S.handle_apply_schedule); b = src(S.handle_apply_manual_plan)
    return "async_update_entry" in a and "async_apply_manual_plan" in b and "async_update_entry" not in b, "schedule writes options; manual plan stores slot pins"


# --------------------------------------------------------------- restore / reset / diagnose / debug
def _snap(ring, t, healthy=True, bias=0.0, **kw):
    ring.take(t, {}, {"temperature_bias": bias}, healthy, **kw)


@probe
def restore_choice():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    r = snapshots.SnapshotRing()
    _snap(r, t); _snap(r, t + timedelta(days=7), healthy=False); _snap(r, t + timedelta(days=14), bias=2.0)
    best = r.best_restore()
    weekly = snapshots.SNAPSHOT_INTERVAL_DAYS == 7
    pay = sorted(k for k in re.findall(r'"(\w+)": ', src(CO.HeatPumpOptimizerCoordinator._learner_snapshot_payloads)))
    return weekly and best is r.snapshots[0], f"picks the healthy, in-band one; weekly; payload learners {pay}"


@probe
def restore_all_learners():
    from heatpump_optimizer import duty_switch
    hass, es = setup(1, real=True)
    c = es[0].runtime_data
    c.async_request_refresh = _noop
    rec = duty_switch.record_for(c)
    drifted = duty_switch.DutySwitchLearner()
    pay = c._learner_snapshot_payloads()
    c._snapshot_ring.take(datetime(2026, 1, 1, tzinfo=timezone.utc), pay, {"temperature_bias": 0.0}, True)
    marker = object()
    rec.learner = drifted; drifted.directions[next(iter(drifted.directions))] = marker
    c._snapshot_store.async_wait_for_read = _noop
    ok = run(c.async_restore_learned_snapshot())
    kept = rec.learner is drifted and marker in rec.learner.directions.values()
    in_snap = [k for k in pay if "duty" in k]
    return ok and not kept and bool(in_snap), (f"restore returned {ok}; DutySwitchLearner (feeds the plan via duty_switch.planner_fields) is in the "
                                               f"snapshot payloads: {bool(in_snap)}; left as it was after restore: {kept}")


@probe
def restore_auto():
    s = src(snapshots.SnapshotRing)
    c = src(CO)
    ok = "return self.alarmed and self._drift_inputs_healthy" in s and "snap = self._snapshot_ring.best_restore()" in c
    return ok, "source: drift rollback takes best_restore only when inputs were healthy throughout"


@probe
def restore_continues():
    s = src(CO.HeatPumpOptimizerCoordinator.async_restore_learned_snapshot)
    return "_snapshot_ring.take(" in s, "source: restore applies the snapshot without first saving the current learned state (the factory reset does save one)"


class Rs(FakeCoordinator):
    async def async_restore_learned_snapshot(self):
        self.used = "snapshot"; return self.ok


@probe
def restore_fail():
    hass, es = setup(1, coord=lambda: Rs(ok=False, _config={}))
    _, err = call(hass, "restore_learned_snapshot", {})
    hass, es2 = setup(2, coord=lambda: Rs(ok=True, _config={}))
    res, err2 = call(hass, "restore_learned_snapshot", {})
    return key(err) == "restore_learned_snapshot_no_snapshot" and err2 is None and es[0].runtime_data.used == "snapshot" and len(es2) == 2 and res["restored"] == ["e0", "e1"], \
        f"none qualifies: {key(err)}; no entry_id restores {res}"


@probe
def restore_refit():
    s = src(CO.restart_advice)
    a = src(CO.async_adopt_heat_loss_refit)
    ok = "if ring is None or not ring.alarmed" in s and CO.REFIT_SETTLED_DAYS == 3 and '"house_heat_loss_scale": scale' in a
    sch = S.SERVICE_SCHEMA_RESTORE_SNAPSHOT({})
    return ok and sch["source"] == "snapshot", f"refit only while alarmed; settled days {CO.REFIT_SETTLED_DAYS}; default source {sch['source']}"


@probe
def restore_undo():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    r = snapshots.SnapshotRing()
    _snap(r, t)
    r.take(t + timedelta(days=1), {}, {}, False, {"scope": "both"})
    a = r.undo_target() is r.snapshots[-1]
    due_before = r.due(t + timedelta(days=7)); due_after = r.due(t + timedelta(days=8, seconds=1))
    r.take(t + timedelta(days=8, seconds=1), {}, {"temperature_bias": 0.0}, True)
    b = "before_reset" not in r.undo_target()
    data, opts = {"name": "n"}, {"window_area": 9, "dhw_temp_entity": "sensor.a"}
    undo = EC.undo_point("both", data, opts)
    after = EC.factory_settings(data, opts, two_zone=False, dhw=True, wood=False)
    moved = {**after[1], "dhw_temp_entity": "sensor.b"}
    back = EC.undone_settings(after[0], moved, undo)[1]
    ok = a and not due_before and due_after and b and back["window_area"] == 9 and back["dhw_temp_entity"] == "sensor.b"
    return ok, f"undo point wins until the next weekly snapshot; undone keeps current entity {back.get('dhw_temp_entity')} and restores window_area {back.get('window_area')}"


@probe
def factory_scope():
    data = {"name": "n"}
    opts = {"window_area": 9, "dhw_temp_entity": "sensor.a", "two_zone_mode": "on", C.CONF_MAIN_FUSE_A: 25, "price_source": "nordpool",
            "mixing_valve_mode": "smart_read", "upper_floor_emitter": "radiators", "dhw_enabled": True, "wood_furnace_enabled": False, "house_thermal_mass": 33}
    d, o = EC.factory_settings(data, opts, two_zone=True, dhw=True, wood=False)
    kept = {k for k in opts if k in o}
    dropped = sorted(set(opts) - kept)
    c = src(CO.async_factory_reset)
    ok = dropped == ["house_thermal_mass", "window_area"] and "_snapshot_ring.take(" in c and c.index("_snapshot_ring.take(") < c.index("_async_rewrite_entry(")
    return ok, f"dropped {dropped}; kept {sorted(kept)}; snapshot before rewrite"


@probe
def factory_one():
    hass, es = setup(2)
    seen = []
    async def fake(coord, scope):
        seen.append(scope); return True
    old = S.async_factory_reset; S.async_factory_reset = fake
    try:
        res, err = call(hass, "factory_reset", {"entry_id": "e1", "scope": "learners"})
        _, noid = call(hass, "factory_reset", {"scope": "learners"})
    finally:
        S.async_factory_reset = old
    return err is None and seen == ["learners"] and noid is not None and tuple(C.FACTORY_RESET_SCOPES) == ("settings", "learners", "both"), \
        f"one entry reset ({res}); without entry_id refused"


@probe
def factory_reload():
    s = src(CO._async_rewrite_entry)
    return "async_unload" in s and "async_setup" in s, "source: entry unloaded then set up again (setup replans)"


@probe
def reset_learners():
    hass, es = setup(2, real=True)
    refreshed = []
    for e in es:
        c = e.runtime_data
        async def rf(*a, **k): refreshed.append(1)
        c.async_request_refresh = rf
        c._apply_house_heat_loss_scale(1.3); c._apply_lower_floor_loss_ratio(1.2); c._house_heat_loss_samples = 9
        c._cw = c._comfort_learner.as_dict(); c._df = c._defrost.as_dict(); c._dl = c._dhw_learner.payload()
    res, err = call(hass, "reset_heat_loss_learners", {})
    c = es[0].runtime_data
    same = c._cw == c._comfort_learner.as_dict() and c._df == c._defrost.as_dict() and c._dl == c._dhw_learner.payload()
    ok = err is None and c._house_heat_loss_scale == 1.0 and c._lower_floor_loss_ratio == 1.0 and c._house_heat_loss_samples == 0 and same and len(refreshed) == 2
    return ok, f"scale {c._house_heat_loss_scale} ratio {c._lower_floor_loss_ratio}; comfort/defrost/DHW unchanged {same}; refresh per entry {len(refreshed)}; learners {res and res['learners']}"


@probe
def reset_choice():
    hass, es = setup(1, real=True)
    c = es[0].runtime_data
    c.async_request_refresh = _noop
    c._apply_house_heat_loss_scale(1.3); c._apply_lower_floor_loss_ratio(1.2)
    call(hass, "reset_heat_loss_learners", {"learners": ["lower_floor_loss_ratio"]})
    a = (c._house_heat_loss_scale, c._lower_floor_loss_ratio)
    res, _ = call(hass, "reset_heat_loss_learners", {"learners": []})
    return a == (1.3, 1.0) and res["learners"] == list(C.HEAT_LOSS_LEARNERS), f"ratio only: {a}; empty list: {res['learners']}"


@probe
def diag_swaps():
    s = src(diagnosis)
    keys = re.findall(r'"(measured_power|outdoor\w*|solar\w*)"', s)
    b = src(S.handle_diagnose_interval)
    sen = src(__import__("heatpump_optimizer.sensor", fromlist=["x"]).PredictionAccuracySensor)
    ok = "swapped = dict(planned)" in s and "swapped[key] = value" in s and '"unexplained"' in s and '"last_diagnosis"' in sen \
        and 'return {"diagnosis": reports}' in b and NB["entity"]["sensor"]["prediction_accuracy"]["name"] == "Prediksjonsnøyaktighet"
    return ok, f"one-input-at-a-time swaps, 'unexplained' residual, on PredictionAccuracy attributes; keys {sorted(set(keys))}"


@probe
def diag_entry():
    class D(FakeCoordinator):
        async def async_diagnose_interval(self): return {"x": 1}
    hass, es = setup(2, coord=lambda: D(_config={}))
    a, _ = call(hass, "diagnose_interval", {})
    b, _ = call(hass, "diagnose_interval", {"entry_id": "e1"})
    return list(a["diagnosis"]) == ["e0", "e1"] and list(b["diagnosis"]) == ["e1"], f"no id {list(a['diagnosis'])}; id {list(b['diagnosis'])}"


@probe
def debug_actions():
    s = src(debugger.async_command)
    st = src(debugger.DebugCollector.status)
    d = src(__import__("heatpump_optimizer.diagnostics", fromlist=["x"]))
    ok = debugger.DEBUG_ACTIONS == ("start", "stop", "status") and debugger.COLLECT_SPAN.days == 7 and "CONF_DEBUG_COLLECT: True" in s \
        and "collector.restart()" in s and "collector.finalize(" in s and '"rows"' in st and '"bytes"' in st and "collector" in d and "async_bundle" in d
    return ok, f"actions {debugger.DEBUG_ACTIONS}; span {debugger.COLLECT_SPAN.days} d; status rows+bytes; bundle in diagnostics"


@probe
def debug_entry():
    hass, es = setup(2)
    a, err = call(hass, "debug_collect", {"action": "status"})
    b, _ = call(hass, "debug_collect", {"action": "status", "entry_id": "e1"})
    return err is None and list(a["debug"]) == ["e0", "e1"] and list(b["debug"]) == ["e1"], f"no id {a}; id {list(b['debug'])}"


# --------------------------------------------------------------- assistant
def _brief_patch():
    class Cat:
        items = {}
    old = (S.assistant_runtime, S.settings_index.load_translations, S._entry_brief)
    async def lt(*a): return {}
    class Ctx:
        def in_force(self, e): return {}
    S.assistant_runtime = lambda: Ctx(); S.settings_index.load_translations = lt
    S._entry_brief = lambda *a: (Cat(), {"b": 1}, "prompt")
    return old


def _unpatch(old):
    S.assistant_runtime, S.settings_index.load_translations, S._entry_brief = old


@probe
def export_readonly():
    old = _brief_patch()
    try:
        hass, es = setup(1)
        res, err = call(hass, "export_tuning_brief", {})
        h2, e2 = setup(2)
        _, many = call(h2, "export_tuning_brief", {})
        r2, ok2 = call(h2, "export_tuning_brief", {"entry_id": "e1"})
    finally:
        _unpatch(old)
    s = src(assistant_flow.build_entry_brief) + src(S.handle_export_tuning_brief)
    ok = err is None and set(res) == {"entry_id", "brief", "prompt"} and not es[0].options and not hass.config_entries.updated \
        and "async_update_entry" not in s and "async_save" not in s and key(many) == "assistant_entry_id_required" and ok2 is None and r2["entry_id"] == "e1"
    return ok, f"returns brief+prompt, no writes; two entries without id: {key(many)}"


@probe
def redacted():
    f = src(assistant_flow.build_entry_brief)
    return "diagnostics.redacted_published_sections(hass, entry" in f, "source: the brief is built from diagnostics.redacted_published_sections"


@probe
def suggest_source():
    hass, es = setup(1)
    _, both = call(hass, "suggest_settings", {"answer": "x", "ai_task_entity": "ai_task.a"})
    _, none = call(hass, "suggest_settings", {})
    return key(both) == key(none) == "assistant_one_source", f"both: {key(both)}; neither: {key(none)}"


@probe
def suggest_stage():
    old = _brief_patch()
    parse = assistant.parse_tuning_answer
    class Par:
        error = None; refused = []; unchanged = []
        class I:
            key = "k"; value = 1; reason = ""; page = "p"
        accepted = [I()]
    assistant.parse_tuning_answer = lambda *a: Par()
    try:
        hass, es = setup(1)
        res, err = call(hass, "suggest_settings", {"answer": "{}", "stage": True})
    finally:
        assistant.parse_tuning_answer = parse; _unpatch(old)
    now = datetime.now(timezone.utc)
    first = assistant_flow._pop_staged_proposal(hass, "e0", now=now)
    second = assistant_flow._pop_staged_proposal(hass, "e0", now=now)
    assistant_flow.stage_proposal(hass, "e0", [], [], now=now - timedelta(seconds=301))
    late = assistant_flow._pop_staged_proposal(hass, "e0", now=now)
    cf = src(__import__("heatpump_optimizer.config_flow", fromlist=["x"]))
    ok = err is None and res["staged"] and first is not None and second is None and late is None and assistant.STAGING_TTL_SECONDS == 300 \
        and "if user_input is None and (staged := self._pop_staged()) is not None" in cf and not es[0].options
    return ok, f"staged, single use, expires after {assistant.STAGING_TTL_SECONDS}s, options flow opens review; options unwritten"


@probe
def suggest_parse():
    s = src(assistant.parse_tuning_answer)
    h = src(S.handle_suggest_settings)
    ok = assistant._MAX_SUGGESTIONS == 12 and "hpo-suggest/1" in src(assistant) and "async_update_entry" not in h
    cls = assistant.parse_tuning_answer('{"schema":"hpo-suggest/1","suggestions":%s}' % json.dumps([{"key": "a", "value": 1}] * 13),
                                        type("C", (), {"items": {}})(), {}, lambda c: ())
    return ok, f"max {assistant._MAX_SUGGESTIONS}; 13 items -> {cls.error}; handler writes no options"


@probe
def suggest_ai():
    h = src(S.handle_suggest_settings)
    return "async_answer_from_ai_task(hass, entity, prompt" in h, "source: AI Task entity is asked with the prompt"


@probe
def entry_restrict():
    class R(FakeCoordinator):
        async def async_reset_heat_loss_learners(self, learners=()): self.did = True
        async def async_restore_learned_snapshot(self): return True
    hass, es = setup(2, coord=lambda: R(_config={}))
    a, _ = call(hass, "reset_heat_loss_learners", {"entry_id": "e1"})
    b, _ = call(hass, "restore_learned_snapshot", {"entry_id": "e1"})
    old = _brief_patch()
    parse = assistant.parse_tuning_answer
    class Par:
        error = None; refused = []; unchanged = []; accepted = []
    assistant.parse_tuning_answer = lambda *x: Par()
    try:
        c, err = call(hass, "suggest_settings", {"answer": "{}", "entry_id": "e1"})
    finally:
        assistant.parse_tuning_answer = parse; _unpatch(old)
    got = (a["reset"], b["restored"], c and c["entry_id"])
    return got == (["e1"], ["e1"], "e1"), f"(reset, restored, suggest entry) = {got}"


if __name__ == "__main__":
    sys.exit(main())
