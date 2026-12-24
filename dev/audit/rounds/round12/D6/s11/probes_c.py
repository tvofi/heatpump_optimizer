"""D6-s11 list C: nb.json claims on entity pages, user step, pump writes and grid connection, driven against production.

Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_c.py [probe ...]
Expected: one `PROBE <name> <HOLDS|FAILS> <observed>` line per probe, 0 ERROR; tolerance 0.
Baseline: 3b7bae2f. Machine: 4-CPU Linux container.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main
import asyncio, inspect, json, math
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer import (config_flow as cf, const as C, coordinator as co, pump_arbiter as pa, pump_mode as pm,
    pump_signals as ps, supply_hold as sh, fault_hold as fh, fault_log as fl, frost_hold as fr, inputs as inp_m,
    flow_meter as fm, heat_energy as he, thermal_model as tm, freq_control as fq, duty_legs as dl, duty_switch as ds,
    power_guard as pg, slab_seed as ss, flow_anchor as fa, learning_freeze as lf, external_heat as eh,
    dhw_start as dst, setpoint_check as sc, valve_store as vs, topology, optimizer as om, payload, scenario_offer as so)
from heatpump_optimizer.entry_config import EntryConfig

NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
NB = json.load(open("custom_components/heatpump_optimizer/translations/nb.json"))


def src(obj):
    return inspect.getsource(obj)


def has(obj, *needles):
    s = " ".join(src(obj).split())
    return all(n in s for n in needles), "source:%s has %s" % (getattr(obj, "__name__", obj), [n in s for n in needles])


def rows(step):
    return {r.key: r for r in cf._OPTION_FIELDS if r.step == step}


def widget_cfg(key):
    w = next(r for r in cf._OPTION_FIELDS if r.key == key).widget
    c = getattr(w, "config", None)
    return dict(c) if c is not None else {}


def st(value, **kw):
    kw.setdefault("last_updated", datetime.now(timezone.utc))
    return FakeState(str(value), **kw)


def hass(**states):
    h = FakeHass()
    for k, v in states.items():
        h.states.set(k.replace("__", "."), v if isinstance(v, FakeState) else st(v))
    h.calls = []

    async def call(domain, service, data=None, **kw):
        h.calls.append((domain, service, data))
    h.services.async_call = call
    return h


def reader(h, cfg):
    return inp_m.InputReader(h, cfg)


MODE_OPTS = ["Cooling", "Heating", "DHW (Hot Water)", "Cooling + DHW", "Heating + DHW"]


def arb(cfg, states=None, mode="auto", result=None, dhw=45.0, outdoor=0.0, power=None, action=None, disinfect=False):
    h = hass(**(states or {}))
    params = tm.ThermalParameters.from_config(cfg)
    return NS(hass=h, config=cfg, params=params, mode=mode, plan=result, plan_stale=False, action=action or {},
              state=NS(dhw_temperature=dhw, outdoor_temperature=outdoor, room_temperature=20.0,
                       dhw_start_hysteresis_k=None, space_start_hysteresis_k=None),
              measured_power_kw=power, outdoor_c=outdoor, entry_released=False, disinfecting=disinfect,
              defrosting=None, draw=None, thermal=tm.ThermalModel(params), room_c=lambda: 20.0)


# ---------------- user step ----------------
@probe
def token_only_tibber():
    async def run(data):
        flow = cf.HeatPumpOptimizerConfigFlow()
        flow.hass = FakeHass()
        flow._reconfigure_entry = None
        flow._data = {}
        seen = {}
        flow.async_show_form = lambda **kw: seen.update(kw) or ("form", kw.get("errors"))

        async def after(f, submit):
            return "next"
        old = so.after_user_step
        so.after_user_step = after
        try:
            r = await flow.async_step_user(data)
        finally:
            so.after_user_step = old
        return r
    a = asyncio.run(run({"price_source": "entity", "price_entity": "sensor.np", "weather_entity": "weather.x"}))
    b = asyncio.run(run({"price_source": "tibber", "tibber_token": "", "weather_entity": "weather.x"}))
    c = asyncio.run(run({"price_source": "entity", "weather_entity": "weather.x"}))
    return a == "next" and b[1].get("tibber_token") == "tibber_token_required" and "price_entity" in c[1], f"entity-no-token={a} tibber-no-token={b[1]} entity-no-entity={c[1]}"


@probe
def next_screen_sensors():
    async def run(want):
        hit = []

        async def a():
            hit.append("user_sensors")

        async def b():
            hit.append("scenario")
        f = NS(_reconfigure_entry=None, _data={}, async_step_user_sensors=a, async_step_scenario_savings=b)
        await so.after_user_step(f, {C.CONF_SCENARIO_SAVINGS_ENABLED: want})
        return hit[0]
    off, on = asyncio.run(run(False)), asyncio.run(run(True))
    opt = [k for k in cf._user_sensors_fields(FakeHass()) if str(k)]
    return off == "user_sensors", f"default next={off} (scenario opted in: {on}); {len(opt)} pickers"


@probe
def experimental_disclaimer():
    lic = open("LICENSE").read().upper() if os.path.exists("LICENSE") else ""
    return 'AS IS' in lic and "WITHOUT WARRANTY" in lic, f"LICENSE 'AS IS'={'AS IS' in lic} 'WITHOUT WARRANTY'={'WITHOUT WARRANTY' in lic}"


@probe
def name_and_device():
    ok, o = has(cf.HeatPumpOptimizerConfigFlow._create_setup_entry, "title=self._data.get(CONF_NAME")
    d = src(co.HeatPumpOptimizerCoordinator.device_info.fget)
    fixed = 'name="Heat Pump Optimizer"' in d
    return ok and fixed, f"{o}; device name literal={fixed}"


@probe
def price_sources():
    from heatpump_optimizer import coordinator
    f = cf._user_credentials_fields()
    names = [str(k) for k in f]
    opts = list(C.PRICE_SOURCES)
    tib = [n for n in dir(coordinator) if n == "TIBBER_API_URL"]
    mod = "".join(open(f"custom_components/heatpump_optimizer/{x}").read() for x in ("coordinator.py", "price_model.py", "const.py", "config_flow.py"))
    return opts == ["tibber", "entity"] and "api.tibber.com" in mod and "raw_today" in mod and "raw_tomorrow" in mod, f"sources={opts} fields={names}"


@probe
def weather_fields_horizon():
    ok, o = has(co.HeatPumpOptimizerCoordinator._weather_series, 'entry.get("temperature")', 'entry.get("wind_speed")', 'entry.get("precipitation")')
    hz = om.OptimizationConfig().horizon_hours
    req = [str(k) for k in cf._user_credentials_fields() if type(k).__name__ == "Required"]
    return ok and hz == 24 and "weather_entity" in req, f"{o}; horizon_hours={hz}; required={req}"


@probe
def scenario_optional():
    f = src(cf.HeatPumpOptimizerConfigFlow.async_step_user)
    return "vol.Optional(CONF_SCENARIO_SAVINGS_ENABLED, default=False)" in f and "scenario" in src(so.after_user_step), "source: optional flag default False, extra step when set"


@probe
def sensors_all_optional():
    f = cf._user_sensors_fields(FakeHass())
    kinds = {type(k).__name__ for k in f}
    return kinds == {"Optional"}, f"{len(f)} fields, markers={kinds}"


# ---------------- core sensors ----------------
@probe
def indoor_fallback():
    bad = NS(ok=False, value=None)
    held = co.house_level(bad, [], None, False, NOW, 19.3)
    got = co.house_level(NS(ok=True, value=21.7), [], None, False, NOW, 19.3)
    return got == 21.7 and held == 19.3, f"with sensor={got} without={held} (model/held)"


@probe
def outdoor_sensor_wins():
    return has(co.HeatPumpOptimizerCoordinator._read_sensors if hasattr(co.HeatPumpOptimizerCoordinator, "_read_sensors") else co,
               "if outdoor.ok: state.outdoor_temperature = outdoor.value", "forecast_outdoor_now(")


@probe
def switch_off_idle():
    cfg = {"heat_pump_switch_entity": "switch.p", "frost_hold": True}
    held = NS(frost_holding=False, frost=None)
    out = fr.gate(held, lambda: arb(cfg, {"switch__p": "on"}, outdoor=10.0), False)
    ok, o = has(co.HeatPumpOptimizerCoordinator._write_supply, "pump_arbiter.write_supply(self, switch_entity, value, reason)")
    return out is False and ok, f"idle step off at +10 C -> write {out}; {o}"


@probe
def solar_sensor_now_only():
    s = " ".join(src(co).split())
    now_ok = "if solar.ok and (solar_value := solar.value) is not None: self._solar_radiation = solar_value state.solar_radiation = solar_value" in s
    ws = src(co.HeatPumpOptimizerCoordinator._weather_series)
    fallback_only = ws.count("self._solar_radiation]") + ws.count("[self._solar_radiation]")
    return now_ok and "_solar_radiation_forecast" in ws, f"source: current state from sensor={now_ok}; horizon from _solar_radiation_forecast/Open-Meteo (sensor repeated only with no weather forecast)"


@probe
def solar_sources():
    opts = list(C.SOLAR_SOURCES)
    om_src = open("custom_components/heatpump_optimizer/open_meteo.py").read()
    w = "solar_irradiance" in src(co)
    default = cf._default_location
    h = FakeHass(); h.config.latitude, h.config.longitude = 59.1, 18.2
    loc = default(h, {})
    from heatpump_optimizer import open_meteo as omt
    nokey = "api.open-meteo.com" in C.OPEN_METEO_FORECAST_URL and "apikey" not in om_src.lower().replace("\"api_key\"", "apikey")
    ok, o = has(co.HeatPumpOptimizerCoordinator, "self._open_meteo = None")
    return bool(opts) and nokey and w and loc == {"latitude": 59.1, "longitude": 18.2} and ok, f"sources={opts} default_loc={loc} no-key={nokey}; {o}"


@probe
def floor_return_seed():
    r, sig = 21.0, ps.PumpSignals()
    ok33, bad = ss.refusal(32.9, r, sig), ss.refusal(33.1, r, sig)
    model = tm.ThermalModel(tm.ThermalParameters())
    a = tm.ThermalState(room_temperature=21, slab_temperature=22)
    b = replace(a)
    ss.seed(model, a, 32.0, sig)
    ss.seed(model, b, 24.0, sig)
    got = []
    n = NS(report=lambda h, i, e, p: got.append(e))
    ss.judge(n, None, NS(ok=True, value=34.0, entity_id="sensor.r"), r, sig)
    return (C.DOMAIN and ss.SLAB_SEED_MAX_ABOVE_ROOM_K == 12 and ok33 is None and bad is not None and got == ["sensor.r"] and a.slab_temperature > b.slab_temperature), \
        f"bound={ss.SLAB_SEED_MAX_ABOVE_ROOM_K} 11.9K->{ok33} 12.1K->{bad} repair={got} slab(32C)={a.slab_temperature:.1f} slab(24C)={b.slab_temperature:.1f}"


@probe
def lower_floor_standin():
    ok, o = has(co, "if lower_floor.ok: state.lower_floor_temperature = lower_floor.value else: state.lower_floor_temperature = state.room_temperature")
    return ok, o


@probe
def legionella_reset_from_probe():
    from heatpump_optimizer import legionella as lg
    s = src(lg.LegionellaGuard.async_track) if hasattr(lg, "LegionellaGuard") else src(lg)
    ok = "elif dhw_temp < target - CREDIT_INSTANT_MARGIN_K" in s and "self.last_cycle" in src(lg)
    return ok and "self._legionella.async_observe(tank, reader)" in src(co), "source: any tank reading at the disinfection temperature credits the cycle (boost included)"


@probe
def buffer_learns_when_set():
    def run(mode):
        noted = []
        folded = []
        me = NS(_current_action={"power": 0.0}, _last_buffer_temp_sample=45.0, _last_buffer_sample_time=datetime.now(timezone.utc) - timedelta(hours=2),
                _buffer_heating_since_sample=False, _learning_frozen=lambda *a, **k: None, _buffer_cooling_rate=0.5,
                _buffer_cooling_bounds=lambda: (0.01, 3.0), _apply_buffer_cooling_rate=lambda r: folded.append(r),
                _buffer_cooling_samples=0, _thermal_params=NS(mixing_valve_mode=mode, buffer_room_temp=20.0),
                _spawn=lambda c: c.close(), _async_save_thermal_learning=lambda: asyncio.sleep(0), _learner_freezes=NS(note_freeze=lambda *a: noted.append(a)))
        old = co.fold_buffer_cooling
        co.fold_buffer_cooling = lambda *a, **k: folded.append("fold") or None
        try:
            asyncio.run(co.HeatPumpOptimizerCoordinator._async_learn_buffer_cooling(me, 44.0))
        finally:
            co.fold_buffer_cooling = old
        return len(folded)
    from heatpump_optimizer import mixing_valve as mv
    none = run(mv.MODE_NONE)
    thr = {m: run(m) for m in mv.THROTTLING_MODES}
    return none > 0 and all(v > 0 for v in thr.values()), f"folds: no valve={none}; with a throttling valve={thr}"


@probe
def wood_needs_hp_side():
    def disp(hp):
        d = eh.ExternalHeatDetector.__new__(eh.ExternalHeatDetector)
        d.state = eh.ExternalHeatState(active=True)
        d.config = NS(wood_tank_volume_l=500.0)
        d._prev_wood = None
        d._update_displacement(eh.ExternalHeatObservation(now=NOW, wood_top=60.0, wood_bottom=50.0, hp_tank_temp=hp, outlet_temp=50.0, space_demand_kw=3.0))
        return d.state.free_heat_kw
    with_p = disp(40.0)
    without = disp(None)
    ok, o = has(co, "hp_tank_temp=tank_levels(ctx._thermal_params.combi_tank_active, dhw, buffer,")
    return with_p > 0.0 and without == 0.0 and ok, f"free_heat with probe={with_p} without={without}; {o}"


# ---------------- pump slots ----------------
@probe
def mode_capabilities():
    t = {o: (pm.capability(o).space_heat, pm.capability(o).dhw) for o in MODE_OPTS}
    blank = pm.capability(None)
    ok = t["Cooling"][0] is False and t["DHW (Hot Water)"][0] is False and t["Heating"][1] is False and blank.space_heat and blank.dhw
    return ok, f"{t} blank={(blank.space_heat, blank.dhw)}"


@probe
def mode_read_only_unless_control():
    out = {}
    for duty in ("off", "observe"):
        cfg = {"heat_pump_mode_entity": "select.m", "no_cooling_circuit": True, "pump_duty_mode": duty}
        a = arb(cfg, {"select__m": st("Cooling", attributes={"options": MODE_OPTS})})
        held = pa.ArbiterState()
        entry = FakeEntry(data=cfg)
        wrote = asyncio.run(sh.return_heating(entry, held, a))
        out[duty] = (wrote, [(c[1], c[2].get("option")) for c in a.hass.calls])
    return not any(v[0] for v in out.values()), f"writes to the mode select with duty control off/observe and no_cooling_circuit on: {out}"


@probe
def return_heating_rules():
    cfg = {"heat_pump_mode_entity": "select.m", "no_cooling_circuit": True}
    res = {}
    for label, c, mode, ent in (("on", cfg, "auto", "select.m"), ("opt_off", cfg, "off", "select.m"),
                                ("sensor", {**cfg, "heat_pump_mode_entity": "sensor.m"}, "auto", "sensor.m")):
        a = arb(c, {ent.replace(".", "__"): st("Cooling", attributes={"options": MODE_OPTS})}, mode=mode)
        held = pa.ArbiterState()
        e = FakeEntry(data=c)
        t = datetime.now(timezone.utc)
        first = asyncio.run(sh.return_heating(e, held, a, now=t))
        again = asyncio.run(sh.return_heating(e, held, a, now=t + timedelta(minutes=4)))
        later = asyncio.run(sh.return_heating(e, held, a, now=t + timedelta(minutes=6)))
        res[label] = (first, again, later)
    ok = res["on"] == (True, False, True) and res["opt_off"] == (False,) * 3 and res["sensor"] == (False,) * 3
    off = src(sh.note_cooling)
    return ok and "if not EntryConfig.from_mapping(inp.config).no_cooling_circuit" in off and "issues.set_issue" in off, f"(0,4,6 min) {res}; repair raised when off and heat asked (source)"


@probe
def defrost_signal():
    cfg = {"heat_pump_defrost_entity": "binary_sensor.d"}
    s = ps.read(reader(hass(binary_sensor__d="on"), cfg))
    why = lf.reason(lf.Facts(defrosting=True), (), lf.Sample.PLANT)
    return s.defrosting is True and why == lf.REASON_DEFROSTING, f"defrosting={s.defrosting} learner freeze={why}"


@probe
def online_and_fault_freeze():
    cfg = {"heat_pump_online_entity": "binary_sensor.o", "heat_pump_fault_entity": "binary_sensor.f"}
    a = ps.read(reader(hass(binary_sensor__o="off"), cfg))
    b = ps.read(reader(hass(binary_sensor__f="on"), cfg))
    old = st("on", last_updated=datetime.now(timezone.utc) - timedelta(hours=2))
    c = ps.read(reader(hass(binary_sensor__f=old), cfg))
    return a.freeze_reason == "pump_offline" and b.freeze_reason == "pump_fault", f"offline->{a.freeze_reason} fault->{b.freeze_reason}; fault not re-reported for 2 h->{c.freeze_reason}"


@probe
def fault_hold_rules():
    cfg = {"heat_pump_fault_entity": "binary_sensor.f"}
    t = datetime.now(timezone.utc)
    res = {}
    for mins in (1, 9, 11):
        h = hass(binary_sensor__f=st("on", last_updated=t - timedelta(minutes=mins), last_reported=t))
        e = FakeEntry(data=cfg)
        res[mins] = fh.holding(e, h, cfg, off=False, now=t)
    h = hass(binary_sensor__f=st("on", last_updated=t - timedelta(minutes=30), last_reported=t))
    e = FakeEntry(data=cfg)
    a = NS(hass=h, config=cfg, mode="auto", entry_released=False)
    off_left = fh.gate(e, NS(), a, False)
    off_opt = fh.holding(FakeEntry(data=cfg), h, {**cfg, "fault_hold": False}, off=False, now=t)
    return res == {1: False, 9: False, 11: True} and off_left is None and off_opt is False and C.DEFAULT_FAULT_HOLD, f"hold by minutes on {res}; OFF while holding->{off_left}; option off->{off_opt}; default={C.DEFAULT_FAULT_HOLD}"


@probe
def fault_log_record():
    t = [fl.flag_text("binary_sensor.f", "on"), fl.flag_text("sensor.f", "26")]
    log = fl.Log(0)
    for i in range(201):
        fl.note(log, 2 * i, "E5")
        fl.note(log, 2 * i + 1, None)
    code = fl.code_text(["OK", "E5, P3"])
    ok = t[1] == ("bitmap", "0x001A") and len(log.episodes) == 200 and code == "E5, P3" and C.FAULT_TEXT_ENTITIES_MAX == 4
    return ok, f"flag={t} kept={len(log.episodes)} max_entities={C.FAULT_TEXT_ENTITIES_MAX} code={code}"


@probe
def fault_text_any_other_recorded():
    healthy = [fl.code_text([w]) for w in ("OK", "normal", "idle", "standby")]
    other = {w: fl.code_text([w]) for w in ("heating", "running", "active", "heat", "stopped", "none")}
    return healthy == [None] * 4 and all(other.values()), f"OK/normal/idle words healthy={healthy}; other texts recorded={other}"


@probe
def electric_heat_flags():
    cfg = {"heat_pump_backup_heater_entity": "binary_sensor.b", "heat_pump_dhw_booster_entity": "binary_sensor.d",
           "heat_pump_capacity_limited_entity": "binary_sensor.c"}
    h = hass(binary_sensor__b="on", binary_sensor__d="off", binary_sensor__c="off")
    a = ps.read_electric_heat(reader(h, cfg))
    h.states.set("binary_sensor.d", st("on"))
    b = ps.read_electric_heat(reader(h, cfg), ps.PumpSignals(electric_heat=a))
    lim = ps.PumpElectricHeat(capacity_limited=True)
    blocked = "compressor_draw_distorted" in src(co._cop_fold_blocked)
    recorded = "dhw_booster_started" in src(co)
    return a.compressor_draw_distorted and b.dhw_booster_started and lim.compressor_draw_distorted and not lim.resistive_heat and blocked and recorded, \
        f"backup distorts={a.compressor_draw_distorted} booster rising edge={b.dhw_booster_started} night distorts={lim.compressor_draw_distorted} resistive={lim.resistive_heat}"


@probe
def immersion_feedback():
    me = NS(_config=NS(immersion_feedback_enabled=True), _immersion_events=[(NOW - timedelta(days=i)).isoformat() for i in (1, 2, 3)])
    a = co.HeatPumpOptimizerCoordinator._immersion_dhw_margin(me, NOW)
    me._config.immersion_feedback_enabled = False
    b = co.HeatPumpOptimizerCoordinator._immersion_dhw_margin(me, NOW)
    return a > 0 and b == 0, f"margin with option={a} without={b}"


@probe
def duty_words():
    r = [pm.served_duty(x) for x in ("heating", "hot_water", "defrost", "no_request")]
    return r == ["space", "dhw", "defrost", "idle"], f"{r}"


@probe
def duty_charge_kept():
    ok, o = has(ds._kept_leg, "observed")
    s = src(ds._kept_leg)
    return ok and "rule.dhw_min" in s, "source: _kept_leg keeps a hot-water leg (observed duty and start) while younger than rule.dhw_min"


@probe
def curve_offset_priced_only_when_on():
    p = tm.ThermalParameters.from_config({C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s"})
    out = {}
    for on in (False, True):
        vals = []
        for bias in (0.0, 25.0):
            q = replace(p, flow_curve_cop=on, flow_curve_bias=bias, cop_flow_carnot=False)
            m = tm.ThermalModel(q)
            vals.append(round(m.compute_cop(-5.0), 9))
        out[on] = vals[0] != vals[1]
    return out == {False: False, True: True}, f"curve offset 0 vs 25 K changes the priced COP: option off={out[False]}, on={out[True]}"


@probe
def supply_vs_curve_recorded():
    s = src(fm.observe_water)
    b = "flow_curve_bias" in src(co)
    return b and "bias.observe_temps" in s, "source: supply read into the flow-bias holder; published as flow_curve_bias (priced only with flow_curve_cop)"


@probe
def return_not_floor():
    model = tm.ThermalModel(tm.ThermalParameters())
    a = tm.ThermalState(room_temperature=21, slab_temperature=22)
    b = replace(a)
    ss.seed(model, a, 32.0, ps.PumpSignals())
    ss.seed(model, b, 24.0, ps.PumpSignals())
    return a.slab_temperature > b.slab_temperature, f"slab seeded from the floor-return slot: 32 C->{a.slab_temperature:.1f} 24 C->{b.slab_temperature:.1f}"


# ---------------- set-points ----------------
def wcfg(unit, **kw):
    return {"space_setpoint_entity": "number.s", "space_setpoint_unit": unit, "pump_duty_mode": "control", **kw}


def nums(extra=None, lo=5, hi=70):
    return {"number__s": st(30, attributes={"min": lo, "max": hi, "step": 0.5, "unit_of_measurement": "°C"}), **(extra or {})}


def plan(space, dhw=0.0):
    return NS(power_schedule=[space] * 8, dhw_power_schedule=[dhw] * 8, optimal_setpoints=[21.5] * 8,
              timestamps=[NOW + timedelta(minutes=15 * i) for i in range(8)], duty_floor_kw=None)


@probe
def setpoint_units():
    r = {}
    for unit in ("flow", "return"):
        a = arb(wcfg(unit), nums(), result=plan(0.0))
        r[unit] = (pa._gate_c(a), pa._flow_target(a, None, NOW), pa._as_target(a.config, 55.0))
    ind = arb(wcfg("indoor"), nums(), result=plan(2.0))
    room = pa._space_target(ind, ind.plan, NOW, "space", boosted=False)
    ok = r["flow"][0] == 25 and r["return"][0] == 20 and r["flow"][2] - r["return"][2] == 5 and r["flow"][1] - r["return"][1] == 5 and room == 21.5
    return ok, f"(gate, hold, 55 as target) {r}; indoor writes planned room {room}"


@probe
def flow_lift_and_rungs():
    a = arb(wcfg("flow", heat_pump_return_temp_entity="sensor.hp"), nums({"sensor__hp": "30"}), result=plan(1.0))
    lift = tm.configured_flow_min_lift_k(a.config)
    order = list(fa.FLOW_INLET_KEYS)
    keys = [C.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, C.CONF_BUFFER_TANK_TEMP_ENTITY, C.CONF_FLOOR_RETURN_TEMP_ENTITY, C.CONF_VALVE_OUTLET_TEMP_ENTITY]
    pmin = a.params.min_electrical_power
    a.plan = plan(pmin)
    w = pa._flow_target(a, "space", NOW)
    return order == keys and fa.RETURN_SKIPPED_RUNG == keys[3] and abs(w - (30 + lift)) < 0.26 and lift == 5, f"rungs={order}; write at modulation floor={w} = inlet 30 + lift {lift}"


@probe
def flow_range_and_gate():
    lo, hi = cf.option_range(C.CONF_FLOW_HEAT_C)
    return (lo, C.FLOW_HEAT_C_MAX, pa.FLOW_GATE_C, pa.FLOW_GATE_C - pa.RETURN_SUPPLY_OFFSET_K) == (30, 70, 25, 20), f"flow_heat_c range=({lo},{hi}) gate flow={pa.FLOW_GATE_C} return={pa.FLOW_GATE_C - pa.RETURN_SUPPLY_OFFSET_K}"


@probe
def boost_ceiling():
    d = pa._boost_ceiling_c(arb(wcfg("flow"), nums(hi=65)))
    c = pa._boost_ceiling_c(arb(wcfg("flow", flow_heat_c=40), nums(hi=65)))
    over = pa._boost_ceiling_c(arb(wcfg("flow"), nums(hi=80)))
    return d == 65 and c == 40 and over is None, f"default ceiling->{d}; ceiling 40->{c}; entity max 80->{over}"


@probe
def full_power_ceiling():
    a = arb(wcfg("flow", heat_pump_return_temp_entity="sensor.hp"), nums({"sensor__hp": "30"}), result=plan(1.0))
    a.plan = plan(a.params.max_electrical_power)
    w = pa._flow_target(a, "space", NOW)
    return w == 55, f"write at full planned power={w}"


@probe
def feedback_off_inlet_plus_lift():
    a = arb(wcfg("flow", heat_pump_return_temp_entity="sensor.hp", space_setpoint_power_feedback=False), nums({"sensor__hp": "30"}), result=plan(1.0))
    p0, p1 = a.params.min_electrical_power, a.params.max_electrical_power
    out = {}
    for kw in (p0, (p0 + p1) / 2, p1):
        a.plan = plan(kw)
        out[round(kw, 2)] = pa._flow_target(a, "space", NOW)
    return all(abs(v - 35) < 0.26 for v in out.values()), f"feedback off, inlet 30 lift 5: written per planned kW {out} (inlet+lift=35)"


@probe
def feedback_rules():
    cfg = wcfg("flow", heat_pump_power_entity="sensor.p")
    a = arb(cfg, nums(), result=plan(1.0))
    held = NS(active=lambda *x: False)
    on = pa._feedback_on(a, "space", NOW, held)
    off = pa._feedback_on(arb(wcfg("flow"), nums(), result=plan(1.0)), "space", NOW, held)
    ind = pa._feedback_on(arb(wcfg("indoor", heat_pump_power_entity="sensor.p"), nums(), result=plan(1.0)), "space", NOW, held)
    return C.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK and pa.FEEDBACK_START_HOLD == timedelta(minutes=5) and pa.FEEDBACK_DEADBAND_SHARE == 0.1 and on and not off, \
        f"default={C.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK} hold={pa.FEEDBACK_START_HOLD} band={pa.FEEDBACK_DEADBAND_SHARE} with meter={on} no meter={off} (indoor gated by caller: {ind})"


@probe
def low_limit_only_feedback():
    cfg = wcfg("flow", space_setpoint_low_limit_entity="sensor.lo", space_setpoint_power_feedback=False, heat_pump_switch_entity="switch.p")
    a = arb(cfg, nums({"sensor__lo": "33"}))
    b = arb({k: v for k, v in cfg.items() if k != "space_setpoint_low_limit_entity"}, nums({"sensor__lo": "33"}))
    with_l, without = pa._hold_floor_c(a), pa._hold_floor_c(b)
    return with_l == without, f"feedback option off: frost-hold set-point with lower-limit sensor={with_l}, without={without}"


@probe
def low_limit_feedback_floor():
    ok, o = has(pa._feedback_bounds, "_setpoint_limits_c(inp)[0]", "max(v for v in lows if v is not None)")
    r = pa._setpoint_limits_c(arb(wcfg("flow", space_setpoint_low_limit_entity="sensor.lo"), nums({"sensor__lo": "33"})))
    return ok and r[0] == 33, f"limits={r}; {o}"


@probe
def high_limit_applies():
    base = wcfg("flow", heat_pump_return_temp_entity="sensor.hp")
    res = {}
    for lbl, extra, states in (("sensor", {"space_setpoint_high_limit_entity": "sensor.hi"}, {"sensor__hi": "45"}),
                               ("typed", {"space_setpoint_high_limit_c": 42}, {}),
                               ("both", {"space_setpoint_high_limit_entity": "sensor.hi", "space_setpoint_high_limit_c": 42}, {"sensor__hi": "45"}),
                               ("none", {}, {})):
        a = arb({**base, **extra}, nums({"sensor__hp": "30", **states}), result=plan(5.0))
        a.plan = plan(a.params.max_electrical_power)
        res[lbl] = (pa._flow_target(a, "space", NOW), pa._flow_target(a, "space", NOW, boosted=True))
    return res["sensor"][0] == 45 and res["typed"][0] == 42 and res["both"][0] == 42 and res["typed"][1] == 42 and res["none"][0] == 55, f"(heating, boosted) {res}"


@probe
def setpoint_read_only_off():
    from heatpump_optimizer import off_restore
    ok, o = has(sc._space, "read_setpoint(hass, entity_id) is not None")
    m = src(pa.apply)
    return ok and "if mode == DUTY_OFF:" in m and "mode != DUTY_CONTROL" in src(pa._arbitrate), f"{o}; arbiter writes only in control"


@probe
def setpoint_restore_and_control():
    ok, o = has(pa._arm_space, "off_restore.async_arm")
    return ok and "off_restore.register_consumer(CONSUMER, _restorer" in src(pa), f"{o}; restorer registered"


@probe
def unit_never_inferred():
    hits = []
    for f in os.listdir("custom_components/heatpump_optimizer"):
        if f.endswith(".py") and "CONF_SPACE_SETPOINT_UNIT:" in open("custom_components/heatpump_optimizer/" + f).read():
            hits.append(f)
    d = EntryConfig.from_mapping({"space_setpoint_entity": "number.water_target"}).space_setpoint_unit
    return d == "indoor" and set(hits) <= {"modbus_prefill.py", "device_prefill.py", "const.py", "store.py", "settings_index.py", "entry_config.py"}, f"default unit={d}; writers of the unit key={hits}"


# ---------------- frost ----------------
@probe
def frost_hold_rules():
    cfg = {"heat_pump_switch_entity": "switch.p"}

    def g(out, sw="on", held=None, c=cfg):
        held = held or NS(frost_holding=False, frost=None)
        return fr.gate(held, lambda: arb(c, {"switch__p": sw}, outdoor=out), False), held
    cold, h = g(0.0)
    off_reading = g(0.0, "off")[0]
    none = g(None)[0]
    still = g(2.5, held=h)[0]
    rel = g(3.0, held=h)[0]
    opted = g(0.0, c={**cfg, "frost_hold": False})[0]
    noswitch = g(0.0, c={})[0]
    ok = (cold, off_reading, none, still, rel, opted, noswitch) == (None, True, None, None, False, False, False)
    return ok and C.DEFAULT_FROST_HOLD and C.DEFAULT_FROST_HOLD_BELOW_C == 2 and fr.CLEAR_K == 1, f"0C={cold} 0C&off={off_reading} no reading={none} 2.5C after={still} 3C={rel} off-option={opted} no switch={noswitch} default below={C.DEFAULT_FROST_HOLD_BELOW_C}"


@probe
def frost_setpoint_and_freeze():
    a = arb(wcfg("indoor"), nums(lo=10, hi=30))
    low = pa._hold_floor_c(a)
    held = pa.ArbiterState()
    held.frost_holding = True
    a.measured_power_kw = None
    fr._note_run(held, a, NOW)
    return low == 10 and held.frost.ran_until is not None, f"hold set-point=entity min {low}; learners frozen until {held.frost.ran_until} with no meter"


# ---------------- page behaviour ----------------
@probe
def save_writes_through():
    ok, o = has(cf.HeatPumpOptimizerOptionsFlow._save_or_menu, "async_update_entry")
    return ok, o


@probe
def clear_stops_using():
    ok, o = has(cf._clear_absent, "None")
    s = [r.key for r in cf._OPTION_FIELDS if r.step == "entities" and r.required]
    return ok and s == ["weather_entity"], f"required on the entities page={s}; {o}"


@probe
def vat_surcharge():
    from heatpump_optimizer import price_model as pmod
    a = pmod.apply_price_adjustments([{"total": 2.0}], 1.25, 0.1)[0]["total"]
    b = pmod.apply_price_adjustments([{"total": 2.0}], C.DEFAULT_PRICE_VAT, 0.0)[0]["total"]
    return abs(a - 2.6) < 1e-9 and b == 2.0, f"2.0 * 1.25 + 0.1 -> {a}; default vat {C.DEFAULT_PRICE_VAT} -> {b}"


# ---------------- metering ----------------
@probe
def energy_alone_inert():
    used = []
    for f in os.listdir("custom_components/heatpump_optimizer"):
        if f.endswith(".py"):
            used += [f for _ in range(open("custom_components/heatpump_optimizer/" + f).read().count("._measured_energy"))]
    m = he.HeatEnergyMeter()
    for i, e in enumerate((10.0, 11.0, 12.0)):
        m.observe_counters(NOW + timedelta(hours=i), None, e, configured=False, cadence_h=1, bounds_h=(0.5, 2), max_heat_kw=10)
    dc = widget_cfg(C.CONF_ENERGY_ENTITY)
    return m.closed is None and m.refusal is None and "energy" in str(dc.get("filter")) and len(used) == 4, f"no heat counter: span={m.closed}; _measured_energy uses={len(used)} (init, read, span elec input, diagnostic publish); selector={dc.get('device_class')}"


@probe
def counter_span_divides():
    m = he.HeatEnergyMeter()
    for i, (q, e) in enumerate(((100, 10), (101, 10.3), (103, 11))):
        m.observe_counters(NOW + timedelta(minutes=55 * i), q, e, configured=True, cadence_h=0.5, bounds_h=(0.5, 2.0), max_heat_kw=20)
    c = m.closed
    ev = he.SpanEvidence(c, None, None, NOW, {}, (1.0, 0.0), he.Attribution(1, 0, False))
    r = he.span_heat(ev, 3.0)
    k = fm.read_heat_output_kw(reader(hass(sensor__t="4000"), {}), {"heat_pump_heat_energy_entity": "sensor.q", "heat_pump_thermal_power_entity": "sensor.t"})
    return c is not None and abs(r.heat_kw / r.elec_kw - c.heat_kwh / c.elec_kwh) < 1e-9 and k is None, f"span {c.hours:.2f} h heat {c.heat_kwh} elec {c.elec_kwh}; thermal power ignored when counter set->{k}"


@probe
def heat_split_by_mode():
    a = he.space_heat_kw(4.0, he.Attribution(0.5, 0.5, True), integrated=True)
    combo = he.observed_duty("HEATDHW", True)
    planned = he.space_heat_kw(4.0, he.attribution(None, (1.0, 1.0)), integrated=True)
    m = he.HeatEnergyMeter()
    m.tank_c = (None, None)
    unplanned = m.interval_space_heat_kw(4.0, (1.0, 0.0))
    m.tank_c = (45.0, 48.0)
    seen = m.interval_space_heat_kw(4.0, (1.0, 0.0))
    return a == 2.0 and combo is None and planned is None and unplanned is None, f"mode seen: {a} of 4; combined/no entity with planned DHW->{planned}; pump-own charge, plan space only, no tank probe->{unplanned} (tank rise 3 K->{seen})"


@probe
def power_units():
    r = [inp_m.normalize_power_kw(3000, "W"), inp_m.normalize_power_kw(3, "kW")]
    return r == [3.0, 3.0], f"{r}"


@probe
def meter_effects():
    a = tm.probe_install({})
    b = tm.probe_install({"heat_pump_power_entity": "s.p", "heat_pump_thermal_power_entity": "s.t"})
    ok = "self._measured_power" in src(co.HeatPumpOptimizerCoordinator._detect_immersion)
    return b.measured_power and b.measured_heat and b.cop_measured(False) and not a.measured_power and ok, f"power+heat: measured COP={b.cop_measured(False)}; immersion detector reads the meter={ok}"


@probe
def thermal_power_read():
    cfg = {"heat_pump_thermal_power_entity": "sensor.t", "flow_meter_entity": "sensor.f", "heat_pump_supply_temp_entity": "sensor.s", "heat_pump_return_temp_entity": "sensor.r"}
    w = fm.read_heat_output_kw(reader(hass(sensor__t=st(4000, unit="W")), cfg), cfg)
    k = fm.read_heat_output_kw(reader(hass(sensor__t=st(4, unit="kW")), cfg), cfg)
    return w == 4.0 and k == 4.0 and not tm.probe_install(cfg).flow_heat, f"W->{w} kW->{k}; flow sensor used={tm.probe_install(cfg).flow_heat}"


@probe
def heat_learners_read_measured():
    s = src(co._interval_measured_heat_kw)
    env = "heat_kw" in src(co.HeatPumpOptimizerCoordinator._fold_capacity_envelope)
    return "coord._flow_bias.heat_output_kw" in s and env, "source: house learner replays heat_output_kw; capacity envelope takes heat_kw"


@probe
def estimate_auto():
    f = lambda eid, src_="auto": tm.probe_install({"heat_pump_power_entity": eid, "heat_pump_thermal_power_entity": "sensor.heat", "heat_pump_power_source": src_}).cop_estimated
    r = (f("sensor.estimated_power_draw"), f("sensor.pump_power"), f("sensor.estimat_x", "meter"), f("sensor.pump_power", "estimate"))
    return r == (True, False, False, True), f"(auto 'estimat', auto other, forced meter, forced estimate)={r}"


@probe
def cop_estimate_not_measured():
    base = {"heat_pump_power_entity": "sensor.p", "heat_pump_thermal_power_entity": "sensor.heat"}
    m = tm.probe_install(base)
    e = tm.probe_install({**base, "heat_pump_thermal_power_source": "estimate"})
    ce = tm.probe_install({"heat_pump_cop_entity": "sensor.cop", "heat_pump_cop_source": "estimate", "heat_pump_power_entity": "sensor.p"})
    ok = m.cop_sample(4.0, False) is True and e.cop_sample(4.0, False) is False and ce.cop_sample(3.0, False) is False
    return ok, f"metered={m.cop_sample(4.0, False)} estimated heat={e.cop_sample(4.0, False)} estimated COP sensor={ce.cop_sample(3.0, False)} (False = trains, not graded)"


@probe
def dhw_seen_flag():
    base = {"heat_pump_power_entity": "sensor.p", "heat_pump_thermal_power_entity": "sensor.h"}
    a, b = tm.probe_install(base), tm.probe_install({**base, "heat_meter_sees_dhw": True})
    c = tm.probe_install({"heat_pump_cop_entity": "sensor.c", "heat_meter_sees_dhw": True})
    d = tm.probe_install({"heat_pump_cop_entity": "sensor.c"})
    return (not a.cop_measured(True)) and b.cop_measured(True) and c.cop_sees_dhw and not d.cop_sees_dhw and not C.DEFAULT_HEAT_METER_SEES_DHW, f"off: dhw measured={a.cop_measured(True)} on={b.cop_measured(True)}; COP flag follows: {c.cop_sees_dhw}/{d.cop_sees_dhw}"


@probe
def heat_precedence():
    f = {"flow_meter_entity": "s.f", "heat_pump_supply_temp_entity": "s.s", "heat_pump_return_temp_entity": "s.r"}
    a = tm.probe_install(f).flow_heat
    b = tm.probe_install({**f, "heat_pump_thermal_power_entity": "s.t"}).flow_heat
    c = tm.probe_install({**f, "heat_pump_heat_energy_entity": "s.q"}).flow_heat
    none = fm.read_heat_output_kw(None, {**f, "heat_pump_heat_energy_entity": "s.q", "heat_pump_thermal_power_entity": "s.t"})
    return a and not b and not c and none is None, f"flow only={a} +thermal={b} +counter={c}; counter beats thermal={none is None}"


@probe
def cop_sensor_rules():
    cfg = {"heat_pump_cop_entity": "sensor.c"}
    r = {v: fm.read_cop(reader(hass(sensor__c=str(v)), cfg), cfg) for v in (0.4, 0.5, 10, 10.1)}
    need = fm.cop_entity_needs_power(cfg, {})
    ok1 = fm.cop_entity_needs_power({**cfg, "heat_pump_power_entity": "s.p"}, {})
    ok2 = fm.cop_entity_needs_power({**cfg, "heat_pump_heat_energy_entity": "s.q"}, {})
    first = "observed_cop if install.cop_sensor else heat_kw" in src(co.HeatPumpOptimizerCoordinator._fold_cop_evidence)
    return r == {0.4: None, 0.5: 0.5, 10: 10.0, 10.1: None} and need and not ok1 and not ok2 and first, f"{r} alone->{need}; with power->{ok1} with counter->{ok2}; COP sensor answers alone={first}"


@probe
def house_power_peak():
    s = src(co.HeatPumpOptimizerCoordinator)
    ok = "house = self._measured_power if measured is None else measured" in s
    return ok, f"source: peak tracker takes the house meter, else the pump meter={ok}"


# ---------------- compressor ----------------
@probe
def freq_reading_rules():
    g = {"number.n": NS(state="50", attributes={"min": 30, "max": 90}), "number.bare": NS(state="50", attributes={}), "sensor.a": NS(state="44", attributes={})}.get
    a = fq.resolve_reading("number.n", None, g, 20, 120)
    b = fq.resolve_reading("number.n", "sensor.a", g, 20, 120)
    c = fq.resolve_reading(None, "sensor.a", g, 20, 120)
    d = fq.resolve_reading("number.bare", None, g, 20, 120)
    ok = a[:3] == (50.0, 30.0, 90.0) and b[0] == 44.0 and c[:3] == (44.0, 20.0, 120.0) and d[1:3] == (20.0, 120.0)
    return ok, f"number={a} +sensor={b} sensor only={c} bare number={d}"


@probe
def freq_map_range():
    m = fq.FrequencyMap()
    for hz in (25, 115):
        m.observe(hz, 2.0, 20, 120)
    n = C.FREQ_DECILES if hasattr(C, "FREQ_DECILES") else fq.FREQ_DECILES
    return sorted(m.buckets) == [0, n - 1], f"range 20-120: 25 Hz and 115 Hz fold into buckets {sorted(m.buckets)} of {n}"


@probe
def freq_control_rules():
    wd = fq.FrequencyWatchdog()
    wd.note_command(50)
    seq = [wd.note_report(80) for _ in range(4)]
    cfg = {"freq": C.DEFAULT_FREQ_CONTROL_MODE}

    def mode(number, sensor, conf):
        me = NS(_config=NS(compressor_freq_entity=number, compressor_freq_sensor=sensor, freq_control_mode=conf), _freq_fallback=False)
        return co.HeatPumpOptimizerCoordinator._freq_mode(me)
    modes = (mode("number.n", None, "observe"), mode(None, "sensor.a", "control"), mode("number.n", None, "control"))
    s = src(co.HeatPumpOptimizerCoordinator._command_frequency)
    wr = '"number", "set_value"' in s and "np.clip(target, hz_min, hz_max)" in s and fq.FREQ_WRITE_MIN_INTERVAL_S == 300
    return seq == [False, False, False, True] and modes == ("observe", "observe", "control") and wr and cfg["freq"] == "observe", f"grace+3 strikes {seq}; modes {modes}; 300 s clamp set_value={wr}; default={cfg['freq']}"


@probe
def flow_units_and_probes():
    u = sorted(C.FLOW_UNIT_TO_KG_S)
    need = fm.needs_probes({"flow_meter_entity": "s.f"}, {})
    want = {"l/min", "l/s", "m³/h", "kg/s"}
    have = {x.lower() for x in u}
    return want <= have and need == {"base": "flow_meter_needs_probes"}, f"units={u}; flow sensor without probes->{need}"


@probe
def house_meter_rules():
    n = fm.house_meter_refusal({"house_flow_meter_entity": "s.f"}, {})
    kept = fm.house_meter_page({"house_supply_temp_entity": "s.a"}, {})
    kept2 = fm.house_meter_page({"house_flow_meter_entity": "s.f", "house_supply_temp_entity": "s.a"}, {})
    pre = fm.house_probe_suggestions({"heat_pump_supply_temp_entity": "s.s", "heat_pump_return_temp_entity": "s.r"})
    return bool(n) and "house_supply_temp_entity" not in kept and "house_supply_temp_entity" in kept2 and pre["house_supply_temp_entity"] == "s.s", f"no probes->{n}; without flow sensor kept={kept}; prefill={pre}"


@probe
def house_heat_replaces_delivery():
    from heatpump_optimizer import mixing_valve as mv
    out = {}
    for mode in (mv.MODE_NONE,) + tuple(mv.THROTTLING_MODES):
        p = tm.ThermalParameters.from_config({C.CONF_MIXING_VALVE_MODE: mode, "two_zone_enabled": False, "buffer_tank_volume": 300})
        m = tm.ThermalModel(p)
        s = tm.ThermalState(room_temperature=20, slab_temperature=22, buffer_tank_temperature=40)
        a = m.simulate_step(s, 2.0, 0.0, dt_hours=0.5)
        b = m.simulate_step(s, 2.0, 0.0, dt_hours=0.5, house_heat_kw=12.0)
        out[mode] = round(max(abs(a.room_temperature - b.room_temperature), abs(a.slab_temperature - b.slab_temperature), abs(a.buffer_tank_temperature - b.buffer_tank_temperature)), 4)
    return all(v > 0 for v in out.values()), f"state change from a metered 12 kW house reading, by valve mode: {out}"


# ---------------- pump duty ----------------
@probe
def off_observe_never_write():
    ok, o = mode_read_only_unless_control()
    return ok, o


@probe
def observe_ledger_24h():
    from heatpump_optimizer import arbiter_record as ar, duty_ledger as du
    n = pa.ArbiterState().log.maxlen
    diag = "duty" in open("custom_components/heatpump_optimizer/diagnostics.py").read()
    return n * du.PLAN_STEP_MINUTES == 24 * 60 and diag, f"log holds {n} steps of {du.PLAN_STEP_MINUTES} min; diagnostics carries it={diag}"


@probe
def switch_still_planned():
    ok, o = has(co.HeatPumpOptimizerCoordinator._write_supply, "switch_entity and value is not None")
    return ok and "pump_duty_mode" not in src(co.HeatPumpOptimizerCoordinator._write_supply), o + "; not gated on duty mode"


@probe
def control_modes():
    cfg = wcfg("flow", heat_pump_mode_entity="select.m")
    a = arb(cfg, {**nums(), "select__m": st("Heating", attributes={"options": MODE_OPTS})}, result=plan(1.0))
    r = {d: pa._mode_for(a, d) for d in ("dhw", "space", "idle", "both", None)}
    ok = r == {"dhw": pm.MODE_DHW, "space": pm.MODE_HEAT, "idle": None, "both": pm.MODE_HEAT_DHW, None: pm.MODE_HEAT_DHW}
    return ok and dl.SPLIT_MIN_MINUTES == 5, f"{r} split min={dl.SPLIT_MIN_MINUTES}"


@probe
def control_setpoints():
    a = arb(wcfg("flow", dhw_setpoint_entity="number.d", dhw_setpoint=52, dhw_legionella_temperature=62),
            {**nums(), "number__d": st(45, attributes={"min": 20, "max": 70, "step": 1})}, result=plan(0.0))
    everyday, cycle = pa._dhw_target(a), tm.dhw_step_target_c(a.params, True, None)
    gate = pa._flow_target(a, "idle", NOW)
    hold = pa._flow_target(a, None, NOW)
    a.plan = plan(a.params.min_electrical_power)
    noin = pa._flow_target(a, "space", NOW)
    return everyday == 52 and cycle == 62 and gate == 25 and hold >= 35 and noin == 35, f"dhw everyday={everyday} cycle={cycle} non-heating={gate} not in charge={hold} floor with no inlet={noin}"


@probe
def single_duty_missing_lowers():
    opts = ["Cooling", "Cooling + DHW", "Heating + DHW"]
    r = {}
    for unit in ("flow", "return", "indoor"):
        cfg = wcfg(unit, heat_pump_mode_entity="select.m", dhw_setpoint_entity="number.d")
        a = arb(cfg, {**nums(), "select__m": st("Heating + DHW", attributes={"options": opts}), "number__d": st(48, attributes={"min": 20, "max": 70, "step": 1})}, result=plan(1.0))
        coord = FakeEntry(data=cfg)
        cp = pa.desired(coord, a, "space", NOW)
        a2 = pa.desired(coord, a, "dhw", NOW)
        r[unit] = (cp.dhw_setpoint, a2.space_setpoint)
    return r["flow"] == (30, 25) and r["return"] == (30, 20) and r["indoor"] == (30, 5), f"(dhw sp on space step, space sp on dhw step) {r}"


@probe
def dhw_lease():
    a = arb(wcfg("flow"), nums(), result=plan(0.0, 1.0))
    r = {}
    for out, room, mins in ((0, 20, 89), (0, 20, 91), (-15, 20, 29), (-15, 20, 31), (0, 25, 91)):
        a.state.outdoor_temperature, a.room_c = out, (lambda v=room: v)
        held = NS(dhw_since=NOW - timedelta(minutes=mins))
        r[(out, room, mins)] = pa._leased(a, held, "dhw", NOW)
    return [r[k] for k in r] == ["dhw", None, "dhw", None, "dhw"], f"(outdoor, room, minutes)->duty {r}; planned room 21.5"


@probe
def silent_switch():
    cfg = wcfg("flow", heat_pump_capacity_limited_entity="switch.n", quiet_silent_windows="12:00-14:00")
    a = arb(cfg, nums())
    coord = NS()
    old = pa.boost.held_for
    pa.boost.held_for = lambda c: NS(active=lambda *x: False)
    try:
        ins = pa._silent_target(coord, a, NOW)
        out = pa._silent_target(coord, a, NOW + timedelta(hours=5))
    finally:
        pa.boost.held_for = old
    b = pa._silent_target(coord, arb(wcfg("flow", heat_pump_capacity_limited_entity="binary_sensor.n", quiet_silent_windows="12:00-14:00"), nums()), NOW)
    return ins is True and out is False and b is None, f"inside={ins} outside={out} binary sensor={b}"


@probe
def hand_edit_rewritten_and_retry():
    ok, o = has(pa.hold, "del held.written[slot]", "if held.misses[slot] > 1")
    nh = src(pa._not_held)
    return ok and pa.RETRY_MINUTES == 5 and "ir.IssueSeverity.WARNING" in nh and "async_track_state_change_event" in src(pa._listen), f"{o}; retry={pa.RETRY_MINUTES} min; state listener"


@probe
def leg_minimum_rules():
    sp = np.array([0.0, 1.0, 0.0]); dh = np.array([1.0, 1.0, 1.0])
    base = dl.leg_ends(sp, dh, rule=dl.LegRule("dhw", None))
    short = dl.plan_legs(sp, dh, rule=dl.LegRule("dhw", None, heat_min=10.0))
    off = dl.plan_legs(sp, dh, rule=dl.LegRule("dhw", None, heat_min=0.0))
    lg = dl.plan_legs(np.array([2.0, 0.0]), np.array([1.0, 0.0]), rule=dl.LegRule("dhw", None, dhw_min=10.0))
    ok = [n for n, _ in short[1]] == ["dhw"] and [n for n, _ in off[1]] == ["dhw", "space"] and lg[0][0] == ("dhw", 10.0)
    return ok and C.DEFAULT_MODE_LEG_MIN_MINUTES == 10, f"heat_min 10 between dhw: {short[1]}; 0: {off[1]}; dhw_min 10: {lg[0]}"


@probe
def hysteresis_reading():
    r = lambda v, u: inp_m.read_temperature_delta_k(hass(sensor__h=st(v, unit=u)), "sensor.h")
    got = (r(3, "°C"), r(9, "°F"), r(3, "K"), r(21, "K"), r(20, "K"), inp_m.read_temperature_delta_k(hass(), None))
    lift = tm.start_flow_min_lift_k({}, 8.0), tm.start_flow_min_lift_k({}, None)
    return got == (3.0, 5.0, 3.0, None, 20.0, None) and lift == (8.0, 5.0), f"°C/°F/K/21/20/blank={got}; lift with 8 K hysteresis/blank={lift}"


@probe
def dhw_start_rules():
    p = tm.ThermalParameters.from_config({"dhw_tank_volume": 200, "dhw_setpoint": 52})
    s = NS(dhw_start_hysteresis_k=5.0, dhw_setpoint_grid=None)
    t = dst.dhw_start_temps(p, s, 4, None)
    plan_ = np.array([1.0, 0.0, 0.0, 0.0])
    warm = dst.startable_steps(np.array([0, 1.0, 0, 0]), np.array([50.0] * 4), t, False)
    none = [dst.dhw_start_temps(p, NS(dhw_start_hysteresis_k=v, dhw_setpoint_grid=None), 4, None) for v in (None, 0.0)]
    from heatpump_optimizer import duty_ledger as du
    ns = du._not_startable({"start_below": 47.0, "tank": 50.0})
    return t is not None and t[0] == 47 and not warm[1] and all(x is None for x in none) and ns, f"start below={None if t is None else t[0]}; 50 C tank startable={bool(warm[1])}; blank/0 -> {none}; ledger not-startable={ns}"


@probe
def dhw_min_warning():
    ok, o = has(sc._dhw_start, "floor > start", "ISSUE_DHW_START")
    return ok, o


# ---------------- grid connection ----------------
@probe
def main_fuse_rules():
    cfg = co.HeatPumpOptimizerCoordinator
    zero = EntryConfig.from_mapping({"main_fuse_amperes": 0}).fuse_kw()
    set_ = EntryConfig.from_mapping({"main_fuse_amperes": 16, "main_fuse_phases": 3}).fuse_kw()
    me = NS(_fuse_kw=lambda: None, _capacity_tariff=lambda: NS(enabled=False), _peak_tracker=None)
    head = cfg._power_headroom(me)
    adv = src(cfg._maybe_run_fuse_advisor)
    return zero is None and set_ and head == {"available": False} and "amps" in adv, f"0 A->{zero} 16 A x3->{set_}; headroom with 0 and no tariff={head}"


@probe
def fuse_guard_cap():
    ok, o = has(co.HeatPumpOptimizerCoordinator, "np.clip(fuse_kw - self._baseline_house_load(n), 0.0, None) if ctx._config.fuse_guard_enabled")
    me = NS(_measured_power=2.0, _measured_house_power=5.0)
    b = co.HeatPumpOptimizerCoordinator._baseline_house_load(me, 2)
    return ok and list(b) == [3.0, 3.0], f"rest of house={list(b)}; {o}"


@probe
def cap_breach_on_sensors():
    hits = {}
    for f in ("sensor.py", "binary_sensor.py", "climate.py", "payload.py", "narrative.py", "plan_slots.py", "www/heatpump-optimizer-card.js"):
        hits[f] = open("custom_components/heatpump_optimizer/" + f).read().count("power_cap_breach_c")
    pub = "power_cap_breach_c" in src(om.HeatPumpOptimizer._publish_breach_reports)
    return any(v for f, v in hits.items() if f in ("sensor.py", "binary_sensor.py", "climate.py")), f"the solve computes power_cap_breach_c={pub}; occurrences in entity modules/card: {hits}"


@probe
def peak_guard_rules():
    g = pg.GuardState(lever=True)
    t = datetime.now(timezone.utc)
    g.update(t, "w", 6.0, 6.2, 0.5, floor_hold=False)
    g.update(t + timedelta(seconds=20), "w", 6.0, 6.2, 0.5, floor_hold=False)
    a = g.suppressing
    g.update(t + timedelta(seconds=40), "w", 9.0, 6.2, 0.5, floor_hold=True)
    b = g.suppressing
    lever = (pg.has_lever({}), pg.has_lever({"heat_curve_displace_entity": "number.x"}), pg.has_lever({"dhw_tank_volume": 200, "dhw_temp_entity": "s.d"}))
    m = pg.GuardState(lever=True).dormant_reason(None)
    wide = 6.0 > 6.2 - 0.1
    return a and not b and lever[0] is False and lever[1] and lever[2] and m and not wide, f"6.0 kW vs threshold 6.2 margin 0.5 ->{a} (margin 0.1 would not: {wide}); floor releases->{not b}; lever {lever}; no meter: {m}"


@probe
def silent_window_grammar():
    from heatpump_optimizer import quiet_windows as qw, silent_mode as sm
    a = cf.dhw_spec_problem("22:00-06:00")
    from heatpump_optimizer.dhw_schedule import parse_windows
    t = NOW.replace(hour=23)
    x = sm.caps(t, 4, 0.25, parse_windows("22:00-06:00"), 0.5, 4.0)
    y = sm.caps(t, 4, 0.25, parse_windows(""), 0.5, 4.0)
    return a is None and x is not None and y is None, f"spec problem={a}; caps with window={x}; empty={y}"


if __name__ == "__main__":
    sys.exit(main())
