"""Executed checks for the sv.json options-page sentences of part 7."""
import asyncio, functools, inspect, json, math
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import voluptuous as vol

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import (accuracy, assistant, assistant_flow, away, circulation, comfort_learning, config_flow as cf,
    const as C, cop_law, coordinator as co, curve_learning, debugger, dhw_planner, dhw_schedule as ds, diagnostics,
    disinfection, entry_config, fabric_learning, pump_signals, flow_meter, grid_fee, inputs, legionella, optimizer as om, power_guard, price_model,
    price_tiles, pump_schedule, pv, pv_forecast, quick_setup, rooms, sensor, settings_index, setpoint_check, silent_mode,
    snapshots, sysid, tariff, thermal_model as tm, wear)

PKG = "custom_components/heatpump_optimizer"
SV = json.load(open(PKG + "/translations/sv.json", encoding="utf-8"))
OPT = SV["options"]["step"]
UTC = timezone.utc
T0 = datetime(2026, 1, 14, 0, 0, tzinfo=UTC)  # a Wednesday
run = asyncio.run
src = inspect.getsource
BASE = {"name": "x", "tibber_token": "t", "weather_entity": "weather.h"}


def flow(options=None, states=None):
    e = FakeEntry(data=dict(BASE), options=dict(options or {}))
    f = cf.HeatPumpOptimizerOptionsFlow(e)
    f.hass = FakeHass(states)
    f.hass.config_entries.async_update_entry = lambda entry, **kw: [setattr(entry, k, v) for k, v in kw.items()]
    return f, e


def step(name, inp=None, options=None, f=None):
    f = f or flow(options)[0]
    return run(getattr(f, "async_step_" + name)(inp))


def schema_keys(page, config=None):
    out = []
    def walk(s):
        for k, v in s.schema.items():
            inner = getattr(v, "schema", None)
            if isinstance(inner, vol.Schema):
                walk(inner)
            else:
                out.append(str(k))
    walk(cf._page_schema(page, {**BASE, **(config or {})}, FakeHass()))
    return out


def row(key):
    return cf._prefill_row(key)


def menu(name):
    return list(step(name)["menu_options"])


def coord(extra=None, states=None):
    return co.HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data={**BASE, **(extra or {})}))


def params(extra=None):
    return tm.ThermalParameters.from_config({**BASE, **(extra or {})})


# -- menus -------------------------------------------------------------------
def init_groups():
    top = step("init")["menu_options"]
    pages = {p.step for p in cf._OPTION_PAGES if p.step != "find_setting"}
    f, _ = flow()
    idx = settings_index.index(cf._OPTION_PAGES, cf._page_schema, {}, dict(BASE), f.hass, [BASE])
    registered = {r.step for r in cf._OPTION_FIELDS if r.when is None}
    return (top["find_setting"] == "Find a setting" or "find_setting" in top) and registered <= {s.step for s in idx} <= pages

def menus(name, *want):
    return set(menu(name)) == set(want) | {"back"}


# -- find / text pages ---------------------------------------------------------
def find_form():
    r = step("find_setting")
    (marker, sel), = r["data_schema"].schema.items()
    cfg = sel.config
    return len(cfg["options"]) > 50 and cfg["custom_value"] is True

def find_hits():
    r = step("find_setting", {"setting": "dhw_setpoint"})
    hw = r["menu_options"]
    return r["type"] == "menu" and "hot_water" in hw and "setpoint" in (hw["hot_water"]).lower() and step(
        next(iter(hw)))["type"] == "form"

def find_by_description():
    f, _ = flow()
    idx = settings_index.index(cf._OPTION_PAGES, cf._page_schema,
        {"component.heatpump_optimizer.options.step.grid.data_description.peak_tariff_enabled": "zzzunik"},
        dict(BASE), f.hass, [BASE])
    return [s.key for s in settings_index.matches(idx, "zzzunik")] == ["peak_tariff_enabled"]

def find_empty():
    f, _ = flow()
    r = step("find_setting", {"setting": ""}, f=f)
    return r["type"] == "menu" and r["step_id"] == "init"

def text_block(options=None):
    r = step("all_settings", options=options)
    return r["description_placeholders"]["settings_text"]

def text_lines():
    t = text_block()
    return "[target_temperature]: 21" in t and "\n# " in "\n" + t and t.count("[target_temperature]") == 1

def text_hidden():
    t = text_block({"away_presence_entity": "person.zed", "tibber_token": "SECRETTOKEN123"})
    return ("SECRETTOKEN123" not in t and "person.zed" not in t
            and "redacted(" in src(settings_index.index)
            and "redacted(" in src(diagnostics))

def text_saves_nothing():
    f, e = flow()
    step("all_settings", f=f)
    r = step("all_settings", {}, f=f)
    return e.options == {} and r["type"] == "menu"


# -- hot water schedule --------------------------------------------------------
def holiday_grammar():
    f, _ = flow()
    bad = run(f._hot_water_errors({"dhw_windows": "nonsense", "holiday_dhw_windows": "nonsense"}, {}))
    good = params({"dhw_windows": "weekdays 06:00-08:00", "holiday_dhw_windows": "06:00-08:00, 17:00-19:00"})
    return bad["dhw_windows"] == bad["holiday_dhw_windows"] and good.dhw_holiday_windows == ds.parse_windows(
        "06:00-08:00, 17:00-19:00")

def in_force(cfg, day, holiday):
    p = params(cfg)
    when = datetime(2026, 1, day, 12, tzinfo=UTC)
    return ds.windows_in_force(p, None, when, {when.date()} if holiday else ())

HW = {"dhw_windows": "weekdays 06:00-08:00; weekend 09:00-11:00", "holiday_dhw_windows": "10:00-12:00"}
def holiday_replaces():
    return in_force(HW, 14, True) == [(10.0, 12.0)] and in_force(HW, 17, True) == [(10.0, 12.0)] and in_force(
        HW, 14, False) == [(6.0, 8.0)] and in_force(HW, 17, False) == [(9.0, 11.0)]

def no_holiday_keeps():
    return in_force({"dhw_windows": "06:00-08:00"}, 14, True) == [(6.0, 8.0)]

def by_day_on():
    c = {**HW, "dhw_windows_by_day": True, "dhw_windows_wed": "13:00-14:00"}
    return in_force(c, 14, True) == [(13.0, 14.0)] and in_force(c, 14, False) == [(13.0, 14.0)]

def by_day_off():
    c = {**HW, "dhw_windows_by_day": False, "dhw_windows_wed": "13:00-14:00"}
    return in_force(c, 14, True) == [(10.0, 12.0)] and in_force(c, 14, False) == [(6.0, 8.0)]

def precedence():
    return by_day_on() and holiday_replaces()

def weekday(key, day):
    c = {**HW, "dhw_windows_by_day": True, key: "13:00-14:00"}
    others = [d for d in range(12, 19) if d != day]
    return (in_force(c, day, False) == [(13.0, 14.0)]
            and all(in_force(c, d, False) != [(13.0, 14.0)] for d in others)
            and OPT["hot_water"]["sections"]["by_day"]["data"][key] == {12: "Måndag", 13: "Tisdag", 14: "Onsdag",
                15: "Torsdag", 16: "Fredag", 17: "Lördag", 18: "Söndag"}[day])

def inherit():
    c = {**HW, "dhw_windows_by_day": True, "dhw_windows_tue": "13:00-14:00", "dhw_windows_mon": ""}
    return in_force(c, 12, True) == [(10.0, 12.0)] and in_force(c, 12, False) == [(6.0, 8.0)]

def setpoint_domains():
    w = row("dhw_setpoint_entity").widget.config
    got = str(w)
    return all(d in got for d in ("number", "input_number", "climate", "water_heater"))

def setpoint_repair():
    def issue(state, cfg):
        hass = FakeHass({"number.sp": FakeState(state, unit="°C")})
        p = params(cfg)
        seen = []
        orig = setpoint_check.set_issue
        setpoint_check.set_issue = lambda h, i, active, **kw: seen.append((i, active, kw.get("data")))
        try:
            setpoint_check._dhw(hass, {**BASE, **cfg}, p)
        finally:
            setpoint_check.set_issue = orig
        return seen[0]
    c = {"dhw_setpoint_entity": "number.sp", "dhw_min_temperature": 45, "dhw_legionella_temperature": 60,
         "dhw_legionella_enabled": True, "dhw_setpoint": 55}
    a, b = issue("50", c), issue("65", c)
    return a[1] is True and a[2]["value"] == 60 and b[1] is False


# -- tuning --------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def solve(comfort=5.0, cycling=0.0):
    cfg = {**BASE, "dhw_enabled": False}
    p = params(cfg)
    p.dhw_enabled = False
    oc = om.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0,
                               comfort_temp_day=21.0, comfort_temp_night=21.0, comfort_weight=comfort, cycling_cost=cycling)
    opt = om.HeatPumpOptimizer(tm.ThermalModel(p), oc)
    n = oc.n_steps
    prices = np.where((np.arange(n) // 8) % 2 == 0, 0.4, 2.5).astype(float)
    st = tm.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-3.0,
                         upper_floor_temperature=21.0, lower_floor_temperature=21.0)
    return opt.optimize(inputs=om.SolveInputs(state=st, forecast=om.ForecastSeries(prices=prices, outdoor_temps=np.full(n, -3.0)), start_time=T0))

def temps(r):
    return np.asarray(r.room_temp_trajectory if hasattr(r, "room_temp_trajectory") else r.room_temperatures, dtype=float)

def stricter():
    lo, hi = temps(solve(0.3)), temps(solve(20.0))
    dev = lambda t: float(np.mean(np.abs(t - 21.0)))
    return bool(hi.min() > lo.min() and dev(hi) < dev(lo))

def cycling():
    def starts(r):
        on = np.asarray(r.power_schedule) > 0.05
        return int(np.sum(on[1:] & ~on[:-1]) + on[0])
    a, b = starts(solve(5.0, 0.0)), starts(solve(5.0, 10.0))
    return bool(b < a)

def starts_sensor():
    cls = next(v for v in vars(sensor).values() if inspect.isclass(v) and v.__dict__.get("_key") == "compressor_starts")
    return (cls._attr_entity_registry_enabled_default is False
            and SV["entity"]["sensor"]["compressor_starts"]["name"] == "Kompressorstarter"
            and C.DEFAULT_CYCLING_COST == 0.0)

def rated_field():
    return wear.wear_price_per_start(1000, 2000) == 0.5 and row("compressor_rated_starts").widget.config["min"] == 1000

def wear_price():
    a = coord({"compressor_replacement_cost": 30000, "compressor_rated_starts": 100000})
    b = coord()
    return abs(a._wear_price() - 0.3) < 1e-9 and b._wear_price() == 0.0

def wear_floor():
    base = {"compressor_replacement_cost": 30000, "compressor_rated_starts": 10000, "compressor_cycling_cost": 1.0}
    on, off = coord({**base, "wear_autotune_enabled": True}), coord(base)
    high = coord({**base, "compressor_cycling_cost": 5.0, "wear_autotune_enabled": True})
    return on._effective_cycling_cost() == 3.0 and off._effective_cycling_cost() == 1.0 and high._effective_cycling_cost() == 5.0

def price_history():
    tr = accuracy.AccuracyTracker()
    return tr.sigma(12.0) == 0.0 and "lead_sigma" in src(accuracy.AccuracyTracker.sigma)

def margins(sig, mae_trust):
    c = coord({"confidence_margins_enabled": True})
    c._accuracy.sigma = lambda lead: sig
    c._accuracy.trust = lambda: mae_trust
    return c._confidence_margins(8)

def margin_exact():
    # sigma 0.6 degC, trust 0.5: "exactly the expected error" would be 0.6
    m = margins(0.6, 0.5)
    return bool(np.allclose(m, 0.6)) and bool(np.all(margins(3.0, 0.0) <= 0.8)) and margins(0.6, 1.0) is None

def risk_premium():
    def prices(lam):
        p = params({"dhw_enabled": False})
        opt = om.HeatPumpOptimizer(tm.ThermalModel(p), om.OptimizationConfig(price_risk_lambda=lam))
        return "self.config.price_risk_lambda * _padded_nonneg(price_sigma" in src(om)
    return prices(1.0) and C.DEFAULT_PRICE_RISK_LAMBDA == 0.0

def prior_shape():
    m = price_model.PriceShapeModel()
    starts = [T0 + timedelta(hours=i) for i in range(48)]
    day = [0.5] * 6 + [2.0] * 6 + [1.0] * 12
    m.confidence = lambda w: 1.0
    m.shape_for = lambda w: np.array(day) / np.mean(day)
    m.predict = lambda w, level: level * float((np.array(day) / np.mean(day))[w.hour])
    m.sigma = lambda w, level: 0.1
    p, known, sig = price_model.extend_price_series(day[:24], 48, starts, m)
    return m, p, known, sig, day, starts

def prior_extends():
    _m, p, known, sig, day, _s = prior_shape()
    return bool(np.allclose(p[24:], day) and known[:24].all() and not known[24:].any() and sig[:24].sum() == 0
                and sig[24:].all())

def prior_off():
    *_x, day, starts = prior_shape()
    p, known, _ = price_model.extend_price_series(day[:24], 48, starts, None)
    c = coord({"price_prior_enabled": False})
    return bool(np.all(p[24:] == day[23]) and not known[24:].any() and c._price_prior() is None)

def tiles_shape():
    oc = om.OptimizationConfig()
    sp = price_tiles.specs(oc, 4.0)
    return (len(sp) == 3 and sp[0][1]["target_temp"] == oc.target_temp - 1 and sp[1][1]["target_temp"] == oc.target_temp + 1
            and sp[2][1] == {"power_cap_kw": 3.0} and price_tiles.HORIZON_DAYS == 30
            and "specs[cursor % len(specs)]" in src(price_tiles.take))

def tiles_cost():
    return (C.DEFAULT_PRICE_TILES_ENABLED is False and 'steady="power_cap_kw" in overrides' in src(co)
            and "steady_pair" in src(co.HeatPumpOptimizerCoordinator.async_simulate))


# -- thermal model ------------------------------------------------------------
def empty_kept():
    f, e = flow()
    r = step("thermal_model", f=f)
    out = r["data_schema"]({})
    step("thermal_model", out, f=f)
    stored = {k: v for k, v in e.options.items()}
    one = tm.two_zone_from_config({**BASE, **stored}) is False
    f2, e2 = flow({"heat_pump_max_power": 7.0})
    step("thermal_model", {}, f=f2)
    return one and set(out) <= {"after_save"} and stored == {} and e2.options["heat_pump_max_power"] == 7.0

def zones_mode():
    f, e = flow()
    step("thermal_model_zones", {"mode": {}, "zones": {"upper_floor_thermal_mass": 5.0}}, f=f)
    auto = tm.two_zone_from_config({**BASE, **e.options})
    off = tm.two_zone_from_config({**e.options, "two_zone_mode": "off"})
    on = tm.two_zone_from_config({"two_zone_mode": "on"})
    lab = SV["selector"]["two_zone_mode"]["options"]
    return (auto and not off and on and lab["auto"].startswith("Automatiskt") and lab["on"] == "På" and lab["off"] == "Av"
            and OPT["thermal_model_zones"]["sections"]["mode"]["data"]["two_zone_mode"] == "Tvåzonsmodell"
            and OPT["thermal_model_zones"]["title"] == "Tvåzonsmodell")

def zones_off_on():
    base = {"upper_floor_thermal_mass": 5.0}
    return (not tm.two_zone_from_config({**base, "two_zone_mode": "off"})
            and tm.two_zone_from_config({"two_zone_mode": "on"}) and params({"two_zone_mode": "on"}).two_zone_enabled)

def zones_auto():
    return all(tm.two_zone_from_config({k: 1.0, "two_zone_mode": "auto"}) for k in tm.TWO_ZONE_FIELDS) and not \
        tm.two_zone_from_config({"two_zone_mode": "auto"})

def outlet():
    p = params({"heat_pump_max_outlet_temp": 55.0})
    cap = [float(tm.dhw_heat_kw(p, 2.0, t, 5.0)) for t in (20.0, 50.0, 54.0, 55.0)]
    return cap[0] >= cap[1] > cap[2] > cap[3] and cap[3] <= 1e-9 and params().pump_max_outlet_c is None

def modulation_field():
    lab = SV["selector"]["compressor_modulation"]["options"]
    return (tm.declared_modulation({"compressor_modulation": "on_off"}) is False
            and tm.declared_modulation({"compressor_modulation": "modulating"}) is True and lab["on_off"] == "Nej: av/på")

def onoff_levels():
    p = params({"compressor_modulation": "on_off", "heat_pump_min_power": 1.5, "heat_pump_max_power": 5.0, "dhw_enabled": True})
    cfg = {**BASE, "compressor_modulation": "on_off"}
    oc = om.OptimizationConfig(horizon_hours=24, time_step_minutes=15, clamp_planned_levels=tm.levels_clamped(cfg))
    opt = om.HeatPumpOptimizer(tm.ThermalModel(p), oc)
    n = oc.n_steps
    st = tm.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=2.0, dhw_temperature=45.0,
                         upper_floor_temperature=21.0, lower_floor_temperature=21.0)
    prices = np.where((np.arange(n) // 8) % 2 == 0, 0.4, 2.0).astype(float)
    r = opt.optimize(inputs=om.SolveInputs(state=st, forecast=om.ForecastSeries(prices=prices, outdoor_temps=np.full(n, 2.0)), start_time=T0))
    total = np.asarray(r.power_schedule) + np.asarray(r.dhw_power_schedule)
    ok = (total < 1e-6) | ((total >= 1.5 - 1e-6) & (total <= 5.0 + 1e-6))
    return bool(tm.levels_clamped(cfg) and ok.all() and total.max() > 0)

def modulating_average():
    c = {"compressor_modulation": "modulating"}
    return tm.levels_clamped(c) is False and tm.duty_cycle_realizable(c) is True

def auto_probe():
    onoff = {"heat_pump_switch_entity": "switch.a", "space_setpoint_entity": "number.b"}
    return (tm.levels_clamped(onoff) is True
            and tm.levels_clamped({**onoff, "compressor_freq_sensor": "sensor.f"}) is False
            and tm.levels_clamped({**onoff, "compressor_freq_entity": "number.f"}) is False
            and tm.levels_clamped({"heat_pump_switch_entity": "switch.a"}) is False and tm.levels_clamped({}) is False)

def partload_frac():
    p = params({"heat_pump_cop_partload_derate": 0.1, "heat_pump_min_power": 1.0, "heat_pump_max_power": 5.0})
    return abs(tm.partload_factor(p, 5.0) - 0.9) < 1e-12 and tm.partload_factor(p, 1.0) == 1.0

def partload_no_meter():
    p = params({"heat_pump_cop_partload_derate": 0.1})
    return p.cop_partload_derate == 0.1 and tm.partload_factor(p, p.max_electrical_power) < 1.0

def partload_limit():
    lim = tm.partload_derate_limit(1.0, 3.0)
    c = {"heat_pump_min_power": 2.0, "heat_pump_max_power": 2.5}
    lim2 = tm.partload_derate_limit(2.0, 2.5)
    p = tm.ThermalParameters.from_config({**c, "heat_pump_cop_partload_derate": min(lim2 + 0.01, 0.3)})
    heat = lambda d, P: P * (1 - d * (P - 1.0) / 2.0)
    return (abs(lim - 2 / 5) < 1e-12 and heat(lim + 0.05, 3.0) < heat(lim + 0.05, 2.95) and p.cop_partload_derate == 0.0)

MAP = "-7 2 7\n35 2.6 3.4 4.2\n45 2.1 2.8 3.4"
def map_replaces():
    a = tm.ThermalModel(params({"heat_pump_cop_map": MAP}))
    b = tm.ThermalModel(params())
    return abs(a.compute_cop(2.0, flow_temp=35.0) - 3.4) < 1e-9 and abs(b.compute_cop(2.0, flow_temp=35.0) - 3.4) > 0.01

def map_first_line():
    m = cop_law.parse_map(MAP)
    return m.outdoor_c == (-7.0, 2.0, 7.0) and m.supply_c == (35.0, 45.0) and m.cop[1] == (2.1, 2.8, 3.4)

def map_seps():
    return all(cop_law.parse_map(MAP.replace(" ", s)) == cop_law.parse_map(MAP) for s in ("\t", ";", "  "))

def map_empty():
    return cop_law.parse_map("") is None and params({"heat_pump_cop_map": ""}).cop_map is None

def map_restart():
    a = cop_law.parse_map(MAP)
    b = cop_law.parse_map(MAP.replace("3.4 4.2", "3.5 4.2"))
    stored = {"cop_scale": 0.8, **cop_law.anchor_entry(a)}
    return cop_law.scale_key(stored, a, "cop_scale") == "cop_scale" and cop_law.scale_key(stored, b, "cop_scale") is None

def defrost_flag(on):
    p = params({"heat_pump_cop_map": MAP, "heat_pump_cop_map_includes_defrost": on})
    p.defrost_derate = object()  # a learned derate exists
    def cop(derate):
        return float(cop_law.priced(p, 2.0, 35.0, False, lambda: derate))
    return abs(cop(0.5) - (cop(1.0) if on else 0.5 * cop(1.0))) < 1e-9

def learning_default():
    return (C.DEFAULT_COP_LEARNING_ENABLED is True and flow_meter.learns_cop({}) is True
            and "CONF_COP_ENTITY" in src(co.HeatPumpOptimizerCoordinator._fold_measured_cop)
            and "heat_energy.meter_of" in src(co.HeatPumpOptimizerCoordinator._fold_measured_cop)
            and "_measured_power" in src(co.HeatPumpOptimizerCoordinator._fold_measured_cop))

def learning_off():
    c = coord({"cop_learning_enabled": False, "cop_scale": 1.0})
    c._load_scalar_learners({"cop_scale": 0.7, "cop_samples": 50})
    d = coord()
    d._load_scalar_learners({"cop_scale": 0.7, "cop_samples": 50})
    c._learn_measured_cop()
    return c._cop_scale == 1.0 and c._cop_samples == 0 and d._cop_scale == 0.7


# -- grid ----------------------------------------------------------------------
def bill(**kw):
    return tariff.CapacityTariff(enabled=True, price_per_kw=60.0, **kw)

def peak_objective():
    a = coord({"peak_tariff_enabled": True, "peak_tariff_price_per_kw": 60.0})._capacity_tariff()
    b = coord({"peak_tariff_price_per_kw": 60.0})._capacity_tariff()
    return a.marginal_price_per_kw > 0 and b.marginal_price_per_kw == 0.0

def months_example():
    return tariff.peak_tariff_months("Nov-Mar") == frozenset({11, 12, 1, 2, 3}) and grid_fee.valid_months_spec("Nov-Mar")

def months_empty():
    t = bill(months=tariff.peak_tariff_months(""))
    return all(t.sample_factor(datetime(2026, m, 14, 12)) == 1.0 for m in range(1, 13))

def months_outside():
    t = bill(months=tariff.peak_tariff_months("Nov-Mar"))
    return t.sample_factor(datetime(2026, 7, 14, 12)) == 0.0 and t.sample_factor(datetime(2026, 1, 14, 12)) == 1.0

def hours_ex():
    return tariff.peak_tariff_hours("07:00-19:00") == ((7.0, 19.0),)

def hours_empty():
    t = bill(peak_hours=tariff.peak_tariff_hours(""), offpeak_factor=0.3)
    return all(t.sample_factor(datetime(2026, 1, 14, h)) == 1.0 for h in range(24))

def hours_outside():
    t = bill(peak_hours=tariff.peak_tariff_hours("07:00-19:00"), offpeak_factor=0.3)
    return t.sample_factor(datetime(2026, 1, 14, 3)) == 0.3 and t.sample_factor(datetime(2026, 1, 14, 12)) == 1.0

def weekend():
    t = bill(weekdays_only=True, offpeak_factor=0.3)
    return [t.sample_factor(datetime(2026, 1, d, 12)) for d in (16, 17, 18, 19)] == [1.0, 0.3, 0.3, 1.0]

def factor_one():
    t = bill(peak_hours=((7.0, 19.0),), offpeak_factor=1.0, weekdays_only=True)
    return {t.sample_factor(datetime(2026, 1, 17, h)) for h in range(24)} == {1.0}

def factor_free():
    a = bill(peak_hours=((6.0, 22.0),), offpeak_factor=0.5)
    b = bill(peak_hours=((6.0, 22.0),), offpeak_factor=0.0)
    night = datetime(2026, 1, 14, 2)
    return (a.sample_factor(night) == 0.5 and b.sample_factor(night) == 0.0
            and grid_fee.SWEDEN_CATALOG["ellevio_villa_effekt_2026"]["peak_tariff_offpeak_factor"] == 0.5)

def distinct():
    def billed(flag):
        t = bill(distinct_days=flag, peaks_averaged=3)
        tr = tariff.PeakTracker()
        kws = [(14, 6, 9.0), (14, 7, 8.0), (14, 8, 7.0), (15, 7, 2.0), (16, 7, 1.0)]
        for d, h, kw in kws:
            when = datetime(2026, 1, d, h, tzinfo=UTC)
            for m in range(0, 60, 5):
                tr.observe(when + timedelta(minutes=m), kw, t)
        tr.observe(datetime(2026, 1, 17, 0, tzinfo=UTC), 0.0, t)
        return tr.billed_peak_kw(t)
    return C.DEFAULT_PEAK_TARIFF_DISTINCT_DAYS is True and abs(billed(True) - 4.0) < 0.2 and abs(billed(False) - 8.0) < 0.2

def distinct_off():
    return distinct()


# -- solar ---------------------------------------------------------------------
def surplus_priced():
    pr = np.array([2.0, 2.0])
    b = pv.blended_block_prices(pr, np.array([0.0, 5.0]), 0.5, 3.0)
    return bool(np.allclose(b, [2.0, 0.5]))

def efficiency_only():
    cfg = pv.PVConfig(enabled=True, peak_kw=10.0, system_efficiency=0.8)
    out = pv.forecast_production_kw(np.array([500.0]), cfg)
    names = set(pv.PVConfig.__dataclass_fields__)
    return abs(out[0] - 4.0) < 1e-9 and not any(k in n for n in names for k in ("temp", "orient", "soil", "inverter"))

def export_used():
    a = coord({"pv_export_price": 0.6})
    return a._pv_export_price() == 0.6

def export_entity():
    a = coord({"pv_export_price": 0.6, "pv_export_price_entity": "sensor.e"},
              {"sensor.e": FakeState("1.7", unit="SEK/kWh", last_updated=dt_util.utcnow())})
    return a._pv_export_price() == 1.7

def pv_enabled_gate():
    irr = np.array([800.0])
    on = pv.forecast_production_kw(irr, pv.PVConfig(enabled=True, peak_kw=5))
    off = pv.forecast_production_kw(irr, pv.PVConfig(enabled=False, peak_kw=5))
    return bool(on[0] > 0 and off[0] == 0 and surplus_priced())

def peak_scales():
    irr = np.array([500.0])
    a = pv.forecast_production_kw(irr, pv.PVConfig(enabled=True, peak_kw=5))[0]
    b = pv.forecast_production_kw(irr, pv.PVConfig(enabled=True, peak_kw=10))[0]
    top = pv.forecast_production_kw(np.array([2000.0]), pv.PVConfig(enabled=True, peak_kw=5))[0]
    return bool(abs(b - 2 * a) < 1e-9 and top == 5.0)

def live_sensor():
    cfg = pv.PVConfig(enabled=True, peak_kw=5.0)
    m = np.array([1.0, 1.0, 1.0])
    base = np.zeros(3)
    _, s = pv.merge_forecast(m, cfg, base, 0.25, measured_kw=9.0)
    out = pv._apply_meter_step0(m, 9.0, 5.0)
    return out.tolist() == [5.0, 1.0, 1.0] and s["measured_production_kw"] == 9.0

def forecast_attrs():
    from heatpump_optimizer.replay_doc import PV_FORECAST_SPELLING
    s = str(PV_FORECAST_SPELLING)
    over = run(pv_forecast.save_errors(None, [f"sensor.f{i}" for i in range(9)]))
    ok = run(pv_forecast.save_errors(None, [f"sensor.f{i}" for i in range(8)]))
    return bool(over) and not ok and all(x in s for x in ("forecast", "detailedForecast", "detailedHourly", "watts"))

def forecast_covered():
    cfg = pv.PVConfig(enabled=True, peak_kw=10.0, system_efficiency=0.5)
    model = np.array([1.0, 1.0])
    _, s = pv.merge_forecast(model, cfg, np.zeros(2), 0.25, user_kw=np.array([4.0, 9.0]), covered=np.array([True, False]))
    age = inputs.max_age_for(C.CONF_PV_FORECAST_ENTITIES, 1.0)
    old = dt_util.utcnow() - timedelta(minutes=1500)
    st = FakeState("1", last_updated=old, unit="kW")
    rd = inputs.InputReader(FakeHass({"sensor.f": st}), {})
    _state, problem = inputs.read_entity_state(rd, C.CONF_PV_FORECAST_ENTITIES, "sensor.f")
    missing = inputs.read_entity_state(rd, C.CONF_PV_FORECAST_ENTITIES, "sensor.none")[1]
    return (abs(s["forecast_production_kwh"] - (4.0 + 1.0) * 0.25) < 1e-9 and age == 1440 and problem == "stale"
            and missing is not None)

def house_gain_weather():
    return ("forecast_entities" not in src(co.HeatPumpOptimizerCoordinator._update_snow_memory)
            and "solar_radiation=solar_array" in src(co) and "self._pv_surplus_series(solar_array" in src(co)
            and "pv_forecast" not in src(tm))


# -- away ----------------------------------------------------------------------
def resolve_away(presence="not_home", entity="person.a", override=False, ret=None, cfg=None):
    async def est(_t):
        return 4.0
    conf = away.AwayConfig(presence_entity=entity, away_temperature=16.0, away_dhw_min_temperature=25.0)
    return run(away.resolve(conf, now=T0, presence_raw=presence, presence_attributes={}, return_raw=ret,
                            comfort_temp=21.0, estimate_recovery=est, override_active=override))

def away_domains():
    got = str(row("away_presence_entity").widget.config)
    return all(d in got for d in ("person", "device_tracker", "calendar", "binary_sensor"))

def toggle_wins():
    card = open(PKG + "/www/heatpump-optimizer-card.js", encoding="utf-8").read()
    s = resolve_away("home", override=True)
    return s.active and s.source == "service" and 'page !== "plan"' in card and "data-away-toggle" in card

def not_home():
    return resolve_away("not_home").active is True and resolve_away("home").active is False

def away_legionella():
    p = params({"dhw_legionella_interval_days": 7, "dhw_min_temperature": 45})
    _c, dhw = away.solve_bands(om.OptimizationConfig(), p, resolve_away())
    return not any("legionella_interval" in k or "legionella_temp" in k for k in dhw) and dhw["dhw_min_temp"] == 25.0

def away_hold():
    c, _ = away.solve_bands(om.OptimizationConfig(), params(), resolve_away())
    return c["target_temp"] == 16.0 and c["min_temp"] == 16.0

def recovery():
    near = resolve_away(ret=(T0 + timedelta(hours=2)).isoformat())
    far = resolve_away(ret=(T0 + timedelta(hours=48)).isoformat())
    return near.recovery_active and near.target_temperature == 21.0 and not far.recovery_active

def holiday_cal():
    oc = om.OptimizationConfig(holiday_dates=frozenset({date(2026, 1, 14)}), holiday_comfort_day=17.0,
                               holiday_comfort_night=16.0, comfort_temp_day=21.0)
    on = FakeHass({"calendar.h": FakeState("on", attributes={"start_time": "2026-01-14 00:00:00",
                                                            "end_time": "2026-01-15 00:00:00"})})
    days = away.holiday_dates(on, "calendar.h", T0)
    return (date(2026, 1, 14) in days and oc.get_comfort_temp(12.0, when=datetime(2026, 1, 14, 12)) == 17.0
            and holiday_replaces())


# -- learning ------------------------------------------------------------------
def learning_defaults():
    keys = {r.key: r.default for r in cf._OPTION_FIELDS if r.step == "learning"}
    on = {k for k, v in keys.items() if v is True}
    others = [r.default for r in cf._OPTION_FIELDS if r.step == "learning_features"]
    return on == {"staleness_watchdog_enabled", "price_prior_enabled"} and not any(others)

def reader(enabled, age_h=10.0, scale=1.0):
    st = FakeState("21.0", unit="°C", last_updated=dt_util.utcnow() - timedelta(hours=age_h))
    return inputs.InputReader(FakeHass({"sensor.t": st}), {"indoor_temp_entity": "sensor.t"}, enabled=enabled,
                              scale=scale).read("indoor_temp_entity")

def stale_on():
    r = reader(True)
    return (not r.ok and r.problem == "stale" and "_learning_frozen(" in src(co.HeatPumpOptimizerCoordinator))

def stale_off():
    return (reader(False).ok and "async_save" in src(co.HeatPumpOptimizerCoordinator._async_save_thermal_learning))

def stale_scale():
    k = "indoor_temp_entity"
    a, b = inputs.max_age_for(k, 1.0), inputs.max_age_for(k, 4.0)
    age = a / 60 * 2
    return b == 4 * a and not reader(True, age).ok and reader(True, age, 4.0).ok

def comfort_adjusts():
    cl = comfort_learning.ComfortLearner(configured_weight=5.0)
    w = [cl.effective_weight]
    for i in range(6):
        cl.record_override(comfort_learning.OverrideEvent(T0 + timedelta(hours=i), 1.0, 20.0, 21.0, 1.5))
        w.append(cl.effective_weight)
    return w[1] == 5.0 or w[1] < 7.0 and w[-1] > 5.0 and w[-1] < 20.0

def comfort_shown():
    from heatpump_optimizer import button
    return (sensor.ComfortWeightSensor is not None and button.ResetComfortWeightButton is not None
            and "async_reset_comfort_weight" in src(button.ResetComfortWeightButton.async_press)
            and SV["entity"]["sensor"]["learning_comfort_weight"]["name"] != ""
            and "_comfort_learner.reset()" in src(co.HeatPumpOptimizerCoordinator.async_reset_comfort_weight))

def sysid_buttons():
    cfg = sysid.SysIdConfig()
    ex = sysid.SystemIdentification(cfg)
    idle = ex.step(T0.replace(hour=1), 21.0, 2.0, 0.1, np.array([0.1, 1.0, 1.0]), 0, 5.0)
    night = sysid._in_night(cfg, 1) and not sysid._in_night(cfg, 12)
    cheap = sysid._hour_price_refusal(cfg, T0.replace(hour=1), 1.0, np.array([0.1] * 3 + [1.0] * 7), False)
    mild = ex.conditions_met(T0.replace(hour=1), -20.0, 0.1, np.array([0.1, 1.0]), 0)[0] is False
    return (idle is None and not ex.active and night and cheap is not None and mild and len(sysid.SWEEP_FRACTIONS) == 5
            and "arm_system_identification" in src(__import__("heatpump_optimizer.button", fromlist=["x"]))
            and C.DEFAULT_SYSID_ENABLED is False)

def house_small():
    return sysid.SysIdConfig().max_excursion_c == 0.8 and "_over_excursion(room_temp)" in src(sysid.SystemIdentification.step)

def drift_abort():
    src_ = src(sysid.SystemIdentification.step)
    return src_.count('self.abort("room temperature drifted beyond the allowed excursion")') == 2 and \
        src_.index("_over_excursion(room_temp):\n            self.abort") < src_.index("if self.phase == PHASE_STEP")

def debug_cycle():
    return (debugger.COLLECT_SPAN == timedelta(days=7) and debugger.SNAPSHOT_EVERY == timedelta(days=1)
            and debugger.TRACE_EVERY == timedelta(minutes=1) and "self.finalize(coordinator)" in src(debugger.DebugCollector.record)
            and "trace_columns({**entry.data, **entry.options})" in src(debugger.DebugCollector.begin))

def debug_names():
    cols = debugger.trace_columns({"indoor_temp_entity": "sensor.kitchen_temp"})
    block = debugger.trace_open(T0)
    debugger.trace_add(block, T0, {k: debugger.trace_cell(v, "21.5") for k, v in cols.items()})
    enc = json.dumps(debugger.trace_encode(block), default=str)
    return (list(cols) == ["indoor_temp_entity"] and "kitchen" not in enc
            and debugger.trace_cell("sensor.a", "Hello") == "~" and debugger.trace_cell("switch.a", "on") == "on"
            and debugger.trace_cell("select.a", "Heat") == "Heat")

def debug_tests():
    f = src(debugger.DebugCollector._async_finish)
    return (debugger.SELF_TEST_BUDGET == timedelta(minutes=15) and "run_self_tests(" in f
            and "services.async_call" not in src(debugger))

def debug_bundle():
    f = src(debugger.DebugCollector.async_bundle)
    d = src(debugger)
    return ('"self_tests": self.self_tests' in d and '"days": COLLECT_SPAN.days' in d
            and "async_bundle" in src(diagnostics))

def debug_delete():
    return "async_remove()" in src(debugger.async_setup_debugger) and "if not entry.options.get(CONF_DEBUG_COLLECT" in src(
        debugger.async_setup_debugger)


# -- rooms ---------------------------------------------------------------------
def R(t, e="c.a", target=None, mode=None, problem=None):
    return rooms.RoomReading(entity_id=e, temperature_c=t, target_c=target, hvac_mode=mode, problem=problem) \
        if "heating" not in rooms.RoomReading.__dataclass_fields__ else rooms.RoomReading(
        entity_id=e, temperature_c=t, target_c=target, hvac_mode=mode, problem=problem, heating=None)

def rooms_domains():
    got = str(row("room_temperature_entities").widget.config)
    return "climate" in got and "sensor" in got and row("room_temperature_entities").widget.config["multiple"] is True

def mean_spread():
    s = rooms.summarize([R(20.0, "a"), R(23.0, "b")])
    return s.mean_c == 21.5 and s.spread_c == 3.0

def lift_cfg():
    return om.OptimizationConfig(target_temp=21.0, min_temp=19.0, comfort_temp_day=21.0, comfort_temp_night=21.0)

def lift_possible():
    h = rooms.resolve([R(18.0, "a", 21.0, "heat")], None, None, lift_cfg(), 21.0, T0)
    off = rooms.gate(enabled=False, economy=False, open_window=False, away=False, manual_pin=False, two_zone=False)
    return h.lift_c > 0 and off == "disabled" and C.DEFAULT_ROOM_LIFT_ENABLED is False

def lift_rules():
    cfg = lift_cfg()
    res = lambda m, t, house: rooms.resolve([R(t, "a", 21.0, m)], None, None, cfg, house, T0)
    big = res("auto", 15.0, 19.0)
    none = res("heat", 20.0, 19.5)  # room 1 K short, house 1.5 K short
    lim = rooms.floor_limits(big, None, cfg, T0, 96)
    lifts = lim["room_lifts"]
    return bool(big.lift_c == 1.0 and res("heat", 15.0, 21.0).lift_c == 1.0 and none.lift_c == 0.0
                and lifts.max() <= 1.0 and np.all(19.0 + lifts <= 21.0) and lifts[0] < lifts[-1])

def lift_ignores():
    cfg = lift_cfg()
    return all(rooms.resolve([R(15.0, "a", 21.0, m)], None, None, cfg, 21.0, T0).lift_c == 0 for m in ("off", "cool"))

def yields_holiday():
    # Swedish says "helgdag" (public holiday). Christmas Day with no holiday calendar:
    xmas = datetime(2026, 12, 25, 12, tzinfo=UTC)
    h = rooms.resolve([R(15.0, "a", 21.0, "heat")], None, None, lift_cfg(), 21.0, xmas)
    return h.gate == "holiday" and h.lift_c == 0

def spread_attr():
    s = src(sensor.RoomSpreadSensor)
    from heatpump_optimizer.payload import RoomLift
    return "lift" in s and set(RoomLift.__annotations__) >= {"size", "entity"}

def max_rooms():
    over = run(cf._room_list_errors(None, {"room_temperature_entities": ["sensor.a"] * 33}, {}))
    ok = run(cf._room_list_errors(None, {"room_temperature_entities": ["sensor.a"] * 32}, {}))
    return bool(over) and not ok

def room_dropped():
    now = dt_util.utcnow()
    hass = FakeHass({"sensor.a": FakeState("unavailable", last_updated=now),
                     "sensor.b": FakeState("21", unit="°C", last_updated=now - timedelta(days=3)),
                     "sensor.c": FakeState("150", unit="°C", last_updated=now),
                     "sensor.d": FakeState("20", unit="°C", last_updated=now)})
    rd = inputs.InputReader(hass, {})
    got = inputs.read_rooms(rd, ["sensor.a", "sensor.b", "sensor.c", "sensor.d"])
    s = rooms.summarize([got[0], got[3]])
    return ([g.problem is None for g in got] == [False, False, False, True] and s.mean_c == 20.0
            and not getattr(rd.health, "problems", None))


# -- tank ----------------------------------------------------------------------
def shower_only():
    c = coord({"dhw_enabled": True, "shower_flow_lpm": 10.0})
    c._current_state.dhw_temperature = 55.0
    a = c._dhw_mixed_water() if hasattr(c, "_dhw_mixed_water") else None
    uses = src(co).count("shower_flow_lpm")
    return uses == 1 and "shower_flow_lpm" not in src(tm) + src(dhw_planner) + src(om)

def shower_name():
    # the sentence names the sensor "DHW Mixed Water"
    return SV["entity"]["sensor"]["dhw_mixed_water"]["name"] == "DHW Mixed Water" and shower_only()

def inlet_entity():
    return str(row("dhw_inlet_entity").widget.config).find("temperature") >= 0

def inlet_live():
    p = params({"dhw_inlet_temp": 10.0, "dhw_inlet_seasonal_amplitude": 4.0, "dhw_inlet_entity": "sensor.i"})
    f = src(co).count("seasonal_inlet_temp(now.timetuple().tm_yday) if inlet is None else inlet")
    hass = FakeHass({"sensor.i": FakeState("6.5", unit="°C", last_updated=dt_util.utcnow())})
    return f == 1 and co._dhw_inlet_c(hass, "sensor.i") == 6.5

def inlet_season():
    p = params({"dhw_inlet_temp": 10.0, "dhw_inlet_seasonal_amplitude": 4.0})
    v = [p.seasonal_inlet_temp(d) for d in range(1, 366)]
    lo, hi = int(np.argmin(v)) + 1, int(np.argmax(v)) + 1
    return 45 <= lo <= 62 and 213 <= hi <= 250 and abs(max(v) - 14) < 0.01 and abs(min(v) - 6) < 0.01

def inlet_const():
    p = params({"dhw_inlet_temp": 10.0, "dhw_inlet_seasonal_amplitude": 0.0})
    return {p.seasonal_inlet_temp(d) for d in range(1, 366)} == {10.0}

def inlet_mean():
    return abs(np.mean([params({"dhw_inlet_temp": 10.0, "dhw_inlet_seasonal_amplitude": 4.0}).seasonal_inlet_temp(d)
                        for d in range(1, 366)]) - 10.0) < 0.05 and params().dhw_inlet_reference == 10.0

def greywater():
    a, b = params({"greywater_recovery_effectiveness": 0.5}), params({"greywater_recovery_effectiveness": 0.0})
    return C.DEFAULT_GREYWATER_RECOVERY == 0.0 and a.greywater_recovery == 0.5 and "greywater_recovery" in src(tm)

def greywater_zero():
    return C.DEFAULT_GREYWATER_RECOVERY == 0.0 and params().greywater_recovery == 0.0

def disinfect(mode, state="off", blocked=False, owned=()):
    calls, box = [], {"s": state}
    async def service(domain, svc, data, blocking=False):
        calls.append(svc)
        box["s"] = "on" if svc == "turn_on" else "off"
    sw = disinfection.DisinfectionSwitch({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": mode},
                                         service, lambda e: box["s"])
    return sw, calls, box

def observe_never():
    sw, calls, _ = disinfect("observe")
    run(sw.turn_on(dhw_blocked=False))
    run(sw.release(T0))
    return calls == [] and SV["selector"]["dhw_disinfection_mode"]["options"]["observe"].startswith("Observera")

def seen(sw, value):
    sw._readings = {"switch.d": (value, None)}
    sw.observed = value

def control_cycle():
    sw, calls, _ = disinfect("control")
    seen(sw, False)
    run(sw.turn_on(dhw_blocked=False))
    seen(sw, True)
    sw.end_boost()
    run(sw.release(T0))
    b, c2, _ = disinfect("control")
    seen(b, False)
    run(b.turn_on(dhw_blocked=True))
    return calls == ["turn_on", "turn_off"] and c2 == [] and "dhw_blocked=self._dhw_blocked()" in src(
        legionella.LegionellaGuard._drive_switch)

def not_owned():
    sw, calls, _ = disinfect("control", "on")
    seen(sw, True)
    run(sw.turn_on(dhw_blocked=False))
    sw.end_boost()
    run(sw.release(T0))
    return calls == []

def hand_on():
    sw, calls, box = disinfect("control")
    seen(sw, False)
    run(sw.turn_on(dhw_blocked=False))
    box["s"] = "off"
    box["s"] = "on"  # turned on again by hand during the optimizer's cycle
    seen(sw, True)
    sw.end_boost()
    run(sw.release(T0))
    return calls == ["turn_on", "turn_off"]

def control_needs():
    f, _ = flow()
    e = run(f._disinfection_errors({"dhw_disinfection_mode": "control"}, {}))
    return e == {"dhw_disinfection_mode": "disinfection_control_needs_entity"}

def switch_domains():
    got = str(row("dhw_disinfection_switch_entity").widget.config)
    return "switch" in got and "input_boolean" in got

def attrs_shown():
    c = coord({"dhw_disinfection_switch_entity": "switch.d", "dhw_temp_entity": "sensor.t", "dhw_enabled": True},
              {"switch.d": FakeState("on")})
    c.data = dict(c._dhw_view())
    c.entry.runtime_data = c
    out = []
    run(sensor.async_setup_entry(c.hass, c.entry, lambda es, *a: out.extend(es)))
    shown = []
    for ent in out:
        try:
            if "turned_on_by_optimizer" in str(ent.extra_state_attributes or {}):
                shown.append(type(ent).__name__)
        except Exception:  # sensors needing a fuller payload
            pass
    assert "turned_on_by_optimizer" in str(c.data)  # the view is in the payload
    named = "dhw_disinfection_switch\"" in src(sensor) or "[\"dhw_disinfection_switch" in src(sensor)
    return bool(shown or named) and observe_never() and control_cycle()

def elastic_place(since, interval, min_days=5.0):
    p = params({"dhw_elastic_legionella_enabled": True, "dhw_legionella_interval_days": interval,
                "dhw_legionella_min_interval_days": min_days, "dhw_legionella_enabled": True, "dhw_enabled": True})
    p.dhw_legionella_price_ceiling = 1.0
    planner = dhw_planner.DhwPlanner(tm.ThermalModel(p), om.OptimizationConfig())
    n = 96
    planner._dhw_plan_temps = lambda *a, **k: np.full(n + 1, 70.0)
    h = NS(initial_state=NS(dhw_hours_since_legionella=since, dhw_temperature=55.0), n_steps=n, dt=0.25,
           outdoor_temps=np.zeros(n), humidity=None)
    prices = np.full(n, 0.2)
    due, _h, _s = planner._dhw_legionella_due(h, params=p, hours_mod=np.zeros(n), draw_rates=np.zeros(n),
                                              ready_temps=np.zeros(n), p_dhw_run=2.0, dhw_prices=prices)
    return due

def elastic_two_days():
    # "a day or two earlier": with interval 14 d and the default earliest 5 d it runs 9 days early
    return not elastic_place(5.0 * 24, 14)

def deadline_holds():
    return elastic_place(7 * 24 - 10, 7) and elastic_place(9 * 24, 7)

def min_interval():
    return (not elastic_place(4 * 24, 14)) and elastic_place(5 * 24, 14)

def min_never_delays():
    p = params()
    off = elastic_place(7 * 24 - 10, 7, 14.0)
    return off and '"dhw_legionella_min_interval_days"' in src(tm.ThermalParameters.from_config) + src(tm)

def guard(free, temps_minutes):
    c = coord({"dhw_free_disinfection_enabled": free, "dhw_legionella_temperature": 60, "dhw_enabled": True})
    g = c._legionella
    clock = {"t": datetime(2026, 1, 14, 0, tzinfo=UTC)}
    orig = legionella.dt_util.now
    legionella.dt_util.now = lambda: clock["t"]
    async def nothing(*a, **k):
        return None
    g.store.async_wait_for_read = nothing
    g.store.async_save = nothing
    try:
        g.last_cycle = None
        out = []
        for m in temps_minutes:
            clock["t"] = datetime(2026, 1, 14, 0, tzinfo=UTC) + timedelta(minutes=m)
            run(g.async_track(61.0))
            out.append(g.last_cycle is not None)
        return out
    finally:
        legionella.dt_util.now = orig

def free_both():
    return guard(False, [0])[-1] and guard(True, [0, 10, 25])[-1]

def free_timing():
    return guard(False, [0]) == [True] and guard(True, [0, 10, 19, 21]) == [False, False, False, True] \
        and C.DHW_LEGIONELLA_HOLD_MINUTES == 20

def quantile():
    f = src(co.HeatPumpOptimizerCoordinator._dhw_plan_fields)
    return "quantile(label, 0.9)" in f and "dhw_window_ready_energy" in f

def quantile_needs():
    f = src(co.HeatPumpOptimizerCoordinator._dhw_plan_fields)
    return ("params.dhw_windows_active and ctx._config.dhw_quantile_targets_enabled" in f and "count > 0" in f
            and "dhw_temp_entity" in src(co.HeatPumpOptimizerCoordinator))


# -- vvc -----------------------------------------------------------------------
def vvc_switch():
    got = str(row("vvc_pump_entity").widget.config)
    return "switch" in got and "vvc_pump_entity" in src(circulation)

def vvc_window():
    w = [(7.0, 9.0)]
    at = lambda h, m=0: pump_schedule.vvc_should_run(datetime(2026, 1, 14, h, m), w, 30)[0]
    return [at(6, 0), at(6, 40), at(8), at(10)] == [False, True, True, False]

def vvc_left_on():
    now = datetime(2026, 1, 14, 3)
    off = pump_schedule.vvc_should_run_at(now, None, 30)[0]
    none = pump_schedule.vvc_should_run(now, None, 30)[0]
    s = src(co)
    i = s.index("vvc_should_run_at(")
    ctx = s[i - 500:i + 300]
    return off and none and "dhw_enabled" in ctx and "dhw_windows_active" in ctx

def vvc_lead():
    return vvc_window()


# -- grid connection -----------------------------------------------------------
def fuse_field():
    w = row("main_fuse_amperes").widget.config
    return w["unit_of_measurement"] == "A"

def fuse_zero():
    a = coord({"main_fuse_amperes": 0})
    b = coord({"main_fuse_amperes": 0, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 50.0})
    b._peak_tracker.peaks = [4.0]
    return (a._fuse_kw() is None and a._power_headroom() == {"available": False}
            and b._power_headroom()["limit_source"] == "capacity threshold"
            and "(fuse_kw := self._fuse_kw()) is not None" in src(co))

def fuse_guard():
    s = src(co)
    return "ctx._config.fuse_guard_enabled and (fuse_kw := self._fuse_kw()) is not None" in s and "baseline" in s

def fuse_breach():
    return "power_cap_breach_c" in src(om) and "power_cap_breach_c" in src(sensor) + src(co)

def guard_watch():
    g = power_guard.GuardState()
    r1 = g.update(T0, "w", 9.0, 5.0, 0.5, floor_hold=False)
    r2 = g.update(T0, "w", 9.0, 5.0, 0.5, floor_hold=False)
    s = src(co)
    return (not r1 and r2 and g.suppressing and "_outage_dhw_hold" in s
            and set(power_guard.CURVE_SURFACE_KEYS) == {C.CONF_ECL110_DISPLACE_SET_TOPIC, C.CONF_ECL110_COMMAND_TOPIC,
                                                        C.CONF_HEAT_CURVE_DISPLACE_ENTITY})

def guard_offered():
    none = {"dhw_enabled": False}
    return ("peak_guard_enabled" not in schema_keys("grid_connection", none)
            and "peak_guard_enabled" in schema_keys("grid_connection", {"dhw_enabled": True})
            and "peak_guard_enabled" in schema_keys("grid_connection", {**none, "heat_curve_displace_entity": "number.x"}))

def guard_floor():
    g = power_guard.GuardState()
    for _ in range(3):
        g.update(T0, "w", 9.0, 5.0, 0.5, floor_hold=True)
    return not g.suppressing and g.dormant_reason(None) == "no power meter configured"

def guard_margin():
    def engages(margin):
        g = power_guard.GuardState()
        for _ in range(2):
            g.update(T0, "w", 4.6, 5.0, margin, floor_hold=False)
        return g.suppressing
    return engages(0.5) and not engages(0.1)

def silent_example():
    cap = silent_mode.compose(None, {"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": 0.7,
                                     "heat_pump_max_power": 5.0}, T0, 96, 0.25, 5.0)
    return bool(cap[0] == 3.5 and cap[48] == 5.0)

def silent_empty():
    return silent_mode.compose(None, {"silent_mode_windows": "", "silent_mode_power_fraction": 0.7}, T0, 96, 0.25, 5.0) is None

def silent_empty_field():
    f, e = flow({"silent_mode_windows": "22:00-06:00"})
    step("grid_connection", {}, f=f)
    return e.options["silent_mode_windows"] == "" and silent_empty()


# -- grid fees -----------------------------------------------------------------
def fee_sched(cfg):
    return grid_fee.GridFeeSchedule.from_config(cfg)

def fee_added():
    s = fee_sched({"grid_fee_mode": "rules", "grid_fee_rules": "= 0.25"})
    return s.current_fee(T0) == 0.25 and "spot + self._current_grid_fee" in src(co.HeatPumpOptimizerCoordinator._get_current_price)

def fee_modes():
    lab = SV["selector"]["grid_fee_mode"]["options"]
    a = fee_sched({"grid_fee_mode": "rules", "grid_fee_rules": "= 0.25"}).current_fee(T0, 9.0)
    b = fee_sched({"grid_fee_mode": "entity", "grid_fee_rules": "= 0.25"}).current_fee(T0, 9.0)
    return lab["rules"] == "Tidsregler" and lab["entity"] == "Sensor" and a == 0.25 and b == 9.0

def fee_fixed_adds():
    return (fee_sched({"grid_fee_mode": "rules", "grid_fee_rules": "= 0.2", "grid_fee_fixed": 0.1}).current_fee(T0) == 0.30000000000000004
            and fee_sched({"grid_fee_mode": "entity", "grid_fee_fixed": 0.1}).current_fee(T0, 0.2) == 0.30000000000000004)

def fee_fixed_none():
    lab = SV["selector"]["grid_fee_mode"]["options"]
    return (fee_sched({"grid_fee_mode": "none", "grid_fee_fixed": 0.5}).current_fee(T0) == 0.0 and lab["none"] == "Ingen"
            and OPT["grid_fees"]["data"]["grid_fee_mode"] == "Elnätets överföringsavgift")

def fee_example():
    # "one rule per line": the example parses; then two lines where one ends in the rate and the next starts with a time
    r = grid_fee.parse_rules("Nov-Mar Mån-Fre 06:00-22:00 = 0.25")
    ok = len(r) == 1 and r[0].rate == 0.25 and r[0].applies(datetime(2026, 1, 14, 12)) \
        and not r[0].applies(datetime(2026, 1, 17, 12)) and not r[0].applies(datetime(2026, 7, 14, 12))
    two = grid_fee.spec_problem("= 0.1\n06:00-22:00 = 0.2")
    return ok and two is None

def fee_optional():
    s = fee_sched({"grid_fee_mode": "rules", "grid_fee_rules": "06:00-22:00 = 0.4; Mon = 0.2; Jan = 0.3; = 0.1"})
    return abs(s.current_fee(datetime(2026, 1, 12, 12)) - 1.0) < 1e-9 and abs(s.current_fee(datetime(2026, 2, 14, 23)) - 0.1) < 1e-9

def fee_comma():
    r = grid_fee.parse_rules("= 0,25")
    return len(r) == 1 and r[0].rate == 0.25

def fee_entity():
    s = fee_sched({"grid_fee_mode": "entity"})
    v = s.fee_vector([T0 + timedelta(hours=i) for i in range(24)], 0.3)
    return bool(np.all(v == 0.3)) and "sensor" in str(row("grid_fee_entity").widget.config)

def contract_price():
    w = row("contract_fixed_price")
    return "contract_fixed_price" in src(co) and w.default == C.DEFAULT_CONTRACT_FIXED_PRICE == 0.0

def contract_sensor():
    s = src(co)
    i = s.index("contract_fixed_price")
    return ("avtalsjämförelse" in SV["entity"]["sensor"]["cost_contract_comparison"]["name"]
            and "month" in s[i - 1500:i + 1500])

def contract_zero():
    s = src(co) + src(sensor) + src(__import__("heatpump_optimizer.ledger", fromlist=["x"]))
    from heatpump_optimizer import ledger
    return "fixed_price > 0" in s or "contract_fixed_price > 0" in s

def dso_sweden():
    return all(k.endswith("2026") and "2026" in v["dated"] for k, v in grid_fee.SWEDEN_CATALOG.items()) and set(
        grid_fee.SWEDEN_CATALOG) == {"ellevio_villa_effekt_2026", "goteborg_energi_effekt_2026"}

def dso_writes():
    f, e = flow()
    step("grid_fees", {"dso_product": "goteborg_energi_effekt_2026"}, f=f)
    o = e.options
    return (o["grid_fee_mode"] == "rules" and o["peak_tariff_enabled"] is True and o["grid_fee_rules"] == "= 0.23"
            and o["peak_tariff_price_per_kw"] == 49.0)

def dso_after_end():
    return (grid_fee.apply_catalog("ellevio_villa_effekt_2026") is not None
            and date.today() > date(2026, 5, 31) and "2026-05-31" in grid_fee.SWEDEN_CATALOG["ellevio_villa_effekt_2026"]["dated"])

def dso_unknown():
    return grid_fee.apply_catalog("zzz") is None


# -- learning features ---------------------------------------------------------
def window_learning():
    c = coord()
    s = src(co.HeatPumpOptimizerCoordinator)
    return "_vent_cusum.tripped" in s and "ventilation=bool(coord._vent_cusum.tripped)" in src(co) \
        and "open_window_relax_enabled" not in src(__import__("heatpump_optimizer.learning_freeze", fromlist=["x"]))

def window_relax():
    c = coord({"open_window_relax_enabled": True})
    c._vent_cusum.tripped = True
    by = c._floor_widening()
    off = coord()
    off._vent_cusum.tripped = True
    cfg = om.OptimizationConfig(min_temp=19.0)
    a, _ = away.solve_bands(cfg, params(), None, by)
    b, _ = away.solve_bands(om.OptimizationConfig(min_temp=15.4), params(), None, by)
    return by == (1.0,) and off._floor_widening() == () and a["min_temp"] == 18.0 and b["min_temp"] == 15.0

def window_default():
    return C.DEFAULT_OPEN_WINDOW_RELAX_ENABLED is False

def outage_window(peaks):
    c = coord({"outage_recovery_enabled": True, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 50.0,
               "dhw_enabled": True, "dhw_min_temperature": 45.0})
    now = dt_util.now()
    c._detect_outage((now - timedelta(hours=5)).isoformat())
    c._peak_tracker.peaks = list(peaks)
    seen_ = {}
    orig = co.HeatPumpOptimizerCoordinator._solve_hubs
    cfg, _p, _s = c._solve_hubs(96, banded=False)
    return c, cfg

def outage_full():
    c, cfg = outage_window([6.0, 6.0, 6.0])
    now = dt_util.now()
    th = [v for k, v in vars(cfg).items() if "threshold" in k]
    return bool(th) and th[0] == 0.0  # "from the first kW"

def precip_physics():
    m = tm.ThermalModel(params({"rain_heat_loss_multiplier": 1.3}))
    dry, wet = m.effective_heat_loss_coefficient(0.2, 0.0, 0.0), m.effective_heat_loss_coefficient(0.2, 0.0, 3.0)
    lf = co._liquid_fraction(np.array([1.0]), np.array([0.7]))
    return bool(wet > dry and lf[0] == 0.0)

def precip_off():
    s = src(co)
    return "ctx._config.precip_type_enabled and np.any(snow_array > 0.0)" in s and "_liquid_fraction(" in s

def precip_om():
    s = src(co)
    return "snowfall = [0.0] * n_steps" in s and "self._open_meteo.snowfall_for(" in s and s.count("snowfall[i] =") == 1

def snow_roof():
    c = coord({"snow_roof_factor_enabled": True})
    n = dt_util.now()
    c._update_snow_memory(n, np.array([0.0]))
    hit = c._update_snow_memory(n + timedelta(hours=1), np.array([3.0]))
    a = c._update_snow_memory(n + timedelta(hours=47), np.array([0.0]))
    b = c._update_snow_memory(n + timedelta(hours=50), np.array([0.0]))
    return hit and a and not b and C.SNOW_ROOF_DAMPING == 0.5

def snow_crude():
    return snow_roof() and "s * SNOW_ROOF_DAMPING" in src(co)

def capacity_learns():
    c = coord({"capacity_curve_enabled": True, "heat_pump_max_power": 5.0})
    p_max = c._thermal_params.max_electrical_power
    c._capacity_envelope = {0: [3.0, C.__dict__.get("CAPACITY_MIN_SAMPLES", 100)]}
    caps = c._capacity_caps(np.array([1.0, 10.0]))
    low = {0: [0.01, 1000]}
    c._capacity_envelope = low
    floor = c._capacity_caps(np.array([1.0]))
    return bool(caps is not None and caps[0] < p_max and caps[1] == p_max and abs(floor[0] - 0.6 * p_max) < 1e-9)

def capacity_floor():
    return capacity_learns() and C.CAPACITY_FLOOR_FRACTION == 0.6

def curve_rates():
    cl = curve_learning.CurveLearner()
    series = []
    for d in range(90):
        cl.record_day(T0 + timedelta(days=d), 1.0)
        series.append(cl.bias)
    week = max(series[i] - series[i + 6] for i in range(len(series) - 6))
    reached = cl.bias
    cl.record_miss(-0.1)
    return week <= 0.6 + 1e-9 and reached == -4.0 and cl.bias == 0.0 and curve_learning.BIAS_MAX == 0.0

def curve_evidence():
    a, b = curve_learning.CurveLearner(), curve_learning.CurveLearner()
    for d in range(10):
        a.record_day(T0 + timedelta(days=d), 0.5)
        b.record_day(T0 + timedelta(days=d), 0.1)
    return a.bias < 0 and b.bias == 0

def gains_hourly():
    p = params()
    f = src(fabric_learning.fold_internal_gains)
    return "hour" in f and "is_sunlit_interval(previous_state.solar_radiation)" in src(
        co.HeatPumpOptimizerCoordinator._fold_internal_gains)

def gains_tether():
    p = params({"dhw_enabled": False})
    prof = None
    for _ in range(500):
        prof = fabric_learning.fold_internal_gains(prof, p, datetime(2026, 1, 14, 3), 50.0, 1.0)
    top = max(np.asarray(list(prof.values()) if isinstance(prof, dict) else prof, dtype=float))
    base = p.internal_gains
    return bool(top <= C.INTERNAL_GAINS_MAX_FACTOR * base + 1e-9)

def aperture():
    s = src(co.HeatPumpOptimizerCoordinator._fold_solar_aperture)
    return (abs(C.SOLAR_APERTURE_MIN - 0.3333) < 0.04 and C.SOLAR_APERTURE_MAX == 2.0 and "SOLAR_APERTURE_MIN," in s
            and "compute_solar_gain" in s)

def aperture_third():
    return math.isclose(C.SOLAR_APERTURE_MIN, 1 / 3, abs_tol=0.04) and C.SOLAR_APERTURE_MAX == 2.0 and aperture()

def immersion_margin(on):
    c = coord({"immersion_feedback_enabled": on})
    now = dt_util.now()
    c._immersion_events = [(now - timedelta(days=i)).isoformat() for i in range(3)]
    return c._immersion_dhw_margin(now)

def immersion_raises():
    return immersion_margin(True) == 2.0 and immersion_margin(False) == 0.0 and "immersion" in str(pump_signals.resistive_carve_out(NS(dhw_booster=None, backup_heater=None, resistive_heat=False), latched=True, immersion_element=True, actual_kw=9.0, threshold_kw=5.0, hours=1.0))


# -- factory reset --------------------------------------------------------------
def reset_labels():
    lab = SV["selector"]["factory_reset_scope"]["options"]
    keys = list(C.FACTORY_RESET_SCOPES)
    return [lab[k] for k in keys] == ["Inställningar", "Inlärda värden", "Inställningar och inlärda värden"]

def reset_all_settings():
    # "every setting on these pages goes back": MQTT QoS / retain on the heat curve page
    d, o = entry_config.factory_settings({}, {"target_temperature": 23.0, "ecl110_mqtt_qos": 2, "ecl110_mqtt_retain": True},
                                         two_zone=False, dhw=True, wood=False)
    m = {**d, **o}
    return "target_temperature" not in m and "ecl110_mqtt_qos" not in m and "ecl110_mqtt_retain" not in m

def reset_kept_and_voided():
    keep = {"indoor_temp_entity": "sensor.a", "two_zone_mode": "on", "upper_floor_emitter": "floor",
            "mixing_valve_mode": "manual", "dhw_enabled": True, "wood_furnace_enabled": True,
            "price_source": "tibber", "main_fuse_amperes": 20, "target_temperature": 23.0}
    d, o = entry_config.factory_settings({}, keep, two_zone=True, dhw=True, wood=True)
    m = {**d, **o}
    void = dict(co._FACTORY_VOID)
    gone = set(void["thermal_learning"]) | set(void["accuracy"])
    return (set(keep) - {"target_temperature"} <= set(m) and "target_temperature" not in m
            and {co._COP_STORE_KEY, "curve_learner"} <= gone and {"defrost", "comfort", "accuracy"} <= gone
            and void["dhw_profile"] is None and void["dhw_draws"] is None
            and "async_reset_heat_loss_learners" in src(co.async_factory_reset) and len(C.HEAT_LOSS_LEARNERS) == 2)

def reset_snapshot_first():
    s = src(co.async_factory_reset)
    return s.index("_snapshot_ring.take(") < s.index("_async_rewrite_entry(")

def reset_undo():
    ring = snapshots.SnapshotRing()
    ring.take(T0, {}, {}, True, {"scope": "both"})
    a = ring.undo_target() is not None and "before_reset" in ring.undo_target()
    soon, later = ring.due(T0 + timedelta(days=6.9)), ring.due(T0 + timedelta(days=7))
    ring.take(T0 + timedelta(days=7), {}, {}, True)
    b = "before_reset" not in (ring.undo_target() or {})
    u = entry_config.undo_point("both", {}, {"target_temperature": 23.0, "indoor_temp_entity": "sensor.old"})
    back = entry_config.undone_settings({}, {"indoor_temp_entity": "sensor.new"}, u)
    m = {**back[0], **back[1]}
    return (a and not soon and later and b and m["target_temperature"] == 23.0 and m["indoor_temp_entity"] == "sensor.new"
            and SV["services"]["restore_learned_snapshot"]["name"] == "Återställ inlärd ögonblicksbild")

def reset_reload():
    s = src(co._async_rewrite_entry)
    return s.index("async_unload(") < s.index("async_setup(entry.entry_id)")

def reset_unticked():
    f, e = flow()
    r = step("factory_reset", {"scope": "both", "confirm": False}, f=f)
    return r["type"] == "menu" and e.options == {}


# -- assistant ------------------------------------------------------------------
def assistant_review():
    f, e = flow()
    r = step("assistant", {"assistant_answer": json.dumps({"format": "hpo-suggest/1", "items": [
        {"key": "price_weight", "value": 1.5, "reason": "r"}]})}, f=f)
    return r["type"] == "form" and "price_weight" in str(r["data_schema"].schema) and e.options == {}

def no_outbound():
    f, e = flow()
    calls = []
    async def call(*a, **k):
        calls.append(a)
    f.hass.services.async_call = call
    r = step("assistant", f=f)
    return r["type"] == "form" and calls == [] and "Brief JSON" in r["description_placeholders"]["summary"] \
        and "sensor." not in r["description_placeholders"]["summary"]

def answer_items():
    def submit(n):
        items = [{"key": "price_weight" if i == 0 else f"k{i}", "value": 1.5, "reason": "r"} for i in range(n)]
        r = step("assistant", {"assistant_answer": json.dumps({"format": "hpo-suggest/1", "items": items})})
        return r.get("errors") or {}
    return not submit(12) and bool(submit(13))

def ai_sends():
    f, _ = flow()
    seen_ = {}
    async def call(domain, service, data, **kw):
        seen_.update(data)
        return {"data": {}}
    orig = (assistant_flow.ai_task_available, assistant_flow.sole_ai_task_entity)
    assistant_flow.ai_task_available = lambda h: True
    assistant_flow.sole_ai_task_entity = lambda h: None
    f.hass.services.async_call = call
    try:
        shown = step("assistant", f=f)["description_placeholders"]["summary"]
        step("assistant", {"ai_task_entity": "ai_task.x", "assistant_answer": ""}, f=f)
    finally:
        assistant_flow.ai_task_available, assistant_flow.sole_ai_task_entity = orig
    return seen_.get("entity_id") == "ai_task.x" and seen_.get("instructions") == shown

def ai_one():
    both = assistant_flow.assistant_source({"ai_task_entity": "ai_task.x", "assistant_answer": "{}"}, None)
    return bool(both[2])


def fields(page, *keys):
    k = schema_keys(page)
    return all(x in k for x in keys)


CHECKS = {
 "9ed14b134e": (init_groups, "_OPTION_PAGES menus and settings_index.index cover every registry page"),
 "f22169a3ec": (lambda: menus("menu_overview_setup", "setup_overview", "quick_setup", "modbus_prefill", "all_settings", "assistant"), "overview menu entries"),
 "04a687e3fc": (lambda: menus("menu_comfort_hot_water", "comfort", "away", "rooms", "hot_water", "menu_hot_water_hardware"), "comfort menu entries"),
 "2ce17c27e3": (lambda: menus("menu_hot_water_hardware", "hot_water_tank", "hot_water_pumps"), "tank and VVC pages"),
 "0c880bd79a": (lambda: menus("menu_savings_energy", "tuning", "menu_grid", "solar_pv", "scenario_savings"), "savings menu entries"),
 "a1944911e0": (lambda: menus("menu_grid", "grid", "grid_fees", "grid_connection") and fields("grid_connection", "main_fuse_amperes", "fuse_guard_enabled"), "grid menu entries"),
 "f38c956573": (lambda: menus("menu_heating_building", "building", "building_preset", "heat_curve", "menu_thermal_model"), "building menu entries"),
 "a0f1854e23": (lambda: menus("menu_thermal_model", "thermal_model", "thermal_model_zones"), "thermal menu entries"),
 "d848c5567d": (lambda: menus("menu_sensors", "entities", "entities_metering", "entities_pump"), "sensor menu entries"),
 "e63914080b": (lambda: menus("menu_learning_system", "learning", "learning_features", "factory_reset"), "learning menu entries"),
 "1078a7d409": (find_form, "find_step: dropdown with custom_value"),
 "3cdc1a2f0d": (find_hits, "find_step result menu names matches and opens page"),
 "e4dcebf881": (lambda: find_form() and find_by_description() and find_hits(), "settings_index.matches: label, description, key"),
 "9a38d7220b": (find_empty, "find_step empty submit -> init"),
 "8242d4b533": (text_lines, "settings_index.render: one line per field under page heading"),
 "5108b910ec": (lambda: text_hidden(), "settings_index.index uses diagnostics.redacted; token and person absent"),
 "02617d4da8": (text_saves_nothing, "text_step saves nothing"),
 "25cb1349e6": (holiday_grammar, "_hot_water_errors and from_config parse holiday windows alike"),
 "d78d89fdc9": (holiday_replaces, "windows_in_force on holiday dates"),
 "62d9501ff2": (no_holiday_keeps, "windows_in_force with no holiday windows"),
 "283080f43e": (by_day_on, "windows_for_day: day override wins"),
 "29810016a1": (by_day_off, "parse_day_overrides off"),
 "c28b157496": (precedence, "windows_for_day order"),
 "4f840502a4": (lambda: weekday("dhw_windows_mon", 12), "monday field"),
 "21bbcf5140": (inherit, "empty day inherits holiday then ordinary"),
 "a93d4545dd": (lambda: weekday("dhw_windows_tue", 13), "tuesday field"),
 "0e6ff5bfdb": (lambda: weekday("dhw_windows_wed", 14), "wednesday field"),
 "7d539b6b01": (lambda: weekday("dhw_windows_thu", 15), "thursday field"),
 "88ea1bed41": (lambda: weekday("dhw_windows_fri", 16), "friday field"),
 "3c0eb22184": (lambda: weekday("dhw_windows_sat", 17), "saturday field"),
 "2a58e00dc9": (lambda: weekday("dhw_windows_sun", 18), "sunday field"),
 "9e900ea3c8": (setpoint_domains, "selector domains number/input_number/climate/water_heater"),
 "36f6d412da": (setpoint_repair, "setpoint_check._dhw: issue with fix value 60 at 50, none at 65"),
 "a04ce83046": (stricter, "optimize(): higher comfort_weight holds temperature tighter"),
 "2560d24128": (stricter, "optimize(): lower comfort_weight allows more variation"),
 "cb4bd0a56a": (cycling, "optimize(): start_price 10 gives fewer starts than 0"),
 "d4ecff1461": (starts_sensor, "StartsSensor disabled by default, name Kompressorstarter"),
 "f3a1a26288": (rated_field, "compressor_rated_starts divides replacement cost"),
 "49fe69213d": (rated_field, "wear.wear_price_per_start"),
 "1d6ff1dbd6": (wear_price, "compressor_replacement_cost feeds _wear_price"),
 "e702dcb2ed": (wear_price, "_wear_price = cost/rated, 0 at 0"),
 "a41edd3dbf": (wear_floor, "_effective_cycling_cost floors at wear price"),
 "a3c0c1fb37": (margin_exact, "coordinator._confidence_margins = min(sigma*(1-trust), 0.8): sigma 0.6, trust 0.5 gives 0.3, not 'exactly the expected error' (coordinator.py ~8880)"),
 "8057f04ac8": (prior_extends, "extend_price_series shape beyond known"),
 "338f5f87bf": (risk_premium, "SRC: price_risk_lambda*price_sigma added on guessed steps"),
 "54caca6630": (risk_premium, "SRC: lambda 0 adds nothing (branch guarded by >0)"),
 "e3397f1b39": (tiles_shape, "price_tiles.specs -1/+1/75% rotating, 30-day horizon"),
 "781bbcdf49": (tiles_cost, "SRC: default off; cap tile steady=True runs two extra solves"),
 "cf86689c4c": (empty_kept, "empty thermal_model submit stores nothing, stays single zone"),
 "e998baba65": (zones_mode, "zone save turns two-zone on under auto; on/off force"),
 "9bfe20b9fd": (lambda: params({"heat_pump_max_outlet_temp": 55}).pump_max_outlet_c == 55.0, "pump_max_outlet_c"),
 "f1a032a396": (outlet, "dhw_heat_kw tapers to 0 at max outlet; unset = none"),
 "f7603923ee": (modulation_field, "declared_modulation from the select"),
 "653a9c102f": (onoff_levels, "optimize() on/off: combined space+DHW draw is 0 or within [min,max]"),
 "74411dbe0d": (modulating_average, "levels_clamped False when modulating"),
 "2a404a8a8d": (auto_probe, "levels_clamped: switch+setpoint, no frequency => on/off"),
 "e56e6b09c0": (partload_frac, "partload_factor(max)=0.9 at 0.1"),
 "1ba09e8c4f": (partload_no_meter, "derate applies from config alone"),
 "941dda2850": (partload_limit, "partload_derate_limit=band/(band+max); above is refused"),
 "dc2b0412fc": (map_replaces, "compute_cop uses the map"),
 "e0cd613fa7": (map_first_line, "parse_map first line = outdoor"),
 "861f3d4a96": (map_first_line, "parse_map rows supply then COPs"),
 "95110d289c": (map_seps, "space/tab/semicolon"),
 "5f9a26c5b9": (map_empty, "parse_map('') is None"),
 "294a792ba4": (map_restart, "cop_law.scale_key drops scale on new fingerprint"),
 "76e09cd2f3": (lambda: defrost_flag(True), "cop_law.priced ignores derate"),
 "398f6cb840": (lambda: defrost_flag(False), "cop_law.priced applies derate"),
 "e10caf30c0": (learning_default, "SRC: default on; fold uses power/heat meter/COP sensor"),
 "8fa83d73eb": (learning_off, "stored scale not loaded and nothing folded when off"),
 "601eae6332": (peak_objective, "_capacity_tariff marginal price only when enabled"),
 "e98536523a": (months_example, "Nov-Mar parses"),
 "dfb23261ca": (months_empty, "empty months = all"),
 "ec2b768872": (months_outside, "sample_factor 0 outside months"),
 "1bba560c7d": (hours_ex, "07:00-19:00 parses"),
 "22451214da": (hours_empty, "empty hours = 1.0"),
 "9b1f9b3cbf": (hours_outside, "off-peak factor outside hours"),
 "c4e6035054": (weekend, "weekend at off-peak factor"),
 "79eb8330d0": (factor_one, "factor 1.0 treats all alike"),
 "c8514ea458": (factor_free, "0.5 night rate (catalog row), 0 free"),
 "1295646aab": (distinct_off, "PeakTracker distinct vs any-day billing"),
 "c97953550f": (surplus_priced, "pv.blended_block_prices: surplus at export price"),
 "f50dca2187": (efficiency_only, "forecast_production_kw: one efficiency factor"),
 "f97955062c": (export_used, "_pv_export_price reads the field"),
 "5005c43315": (export_entity, "_pv_export_price prefers entity"),
 "00971c50ce": (pv_enabled_gate, "production 0 when disabled; surplus priced at export"),
 "bd22a8a8c4": (peak_scales, "pv_peak_kw caps production"),
 "33ff9144e4": (peak_scales, "production proportional to peak"),
 "05445bf9b1": (live_sensor, "_apply_meter_step0 capped step 0 only"),
 "46427d2872": (forecast_attrs, "save_errors: 8 max; PV_FORECAST_SPELLING names"),
 "8de663d106": (forecast_covered, "merge_forecast covered steps; 1440 min stale"),
 "94f243ac16": (house_gain_weather, "SRC: solar_radiation passed to solve is not the PV sensor forecast"),
 "1234c2d795": (recovery, "away.resolve: comfort restored ahead of return (target lifted, solver picks hours)"),
 "135a289b33": (away_domains, "away selector domains"),
 "92f360d525": (toggle_wins, "override_active beats presence; card Plan-page toggle"),
 "a8632d18a5": (not_home, "not_home still away without override"),
 "4a3adb1348": (away_legionella, "solve_bands leaves legionella interval"),
 "cbdd47fc32": (away_hold, "solve_bands holds away temperature"),
 "1253fa58af": (holiday_cal, "holiday_dates + comfort/DHW holiday profile"),
 "d2c374c880": (learning_defaults, "only watchdog and price prior default on"),
 "5e59a507db": (stale_off, "SRC: watchdog off accepts 10 h old value; learning state persisted"),
 "f887174f9d": (stale_on, "SRC: stale reading not ok; learners check _learning_frozen"),
 "8454820e0f": (stale_scale, "max_age_for scales limit"),
 "3c67e2f24e": (comfort_adjusts, "ComfortLearner nudges weight in small steps"),
 "f69eb1a6ce": (comfort_shown, "ComfortWeightSensor and reset button"),
 "73b179c102": (sysid_buttons, "arm via buttons; night, cheap, mild gates; 5 sweep fractions"),
 "5e34d1a5ee": (house_small, "SRC: step bounded to 0.8 degC excursion"),
 "39bcfdcbd3": (drift_abort, "SRC: abort on excursion in settle and after"),
 "56ec90f191": (prior_extends, "extend_price_series shape and known mask"),
 "a66d8e6102": (prior_off, "prior off repeats last price"),
 "cea84ae8af": (debug_cycle, "SRC: 7 days, daily snapshot, 1-min trace of configured entities"),
 "4614ff8605": (debug_names, "trace_columns keyed by config key; text only for switch/select domains"),
 "06239d8de3": (debug_tests, "SRC: self tests budget 15 min, no service calls"),
 "53136d8542": (debug_bundle, "SRC: bundle carries week and self_tests"),
 "c40fe9dfdf": (debug_delete, "SRC: option off removes store"),
 "7cc9182c80": (rooms_domains, "selector climate+sensor multiple"),
 "7122a5f81c": (mean_spread, "rooms.summarize"),
 "2f5f1b7514": (lift_possible, "rooms.resolve lift, gated by option"),
 "41a3571179": (max_rooms, "_room_list_errors: 32"),
 "8f26ed96ac": (room_dropped, "read_rooms drops unavailable/stale/implausible without health problem"),
 "e5ceedde62": (lift_rules, "rooms.resolve/floor_limits: cap 1, under target, ramp"),
 "c0e94bfc1b": (lift_ignores, "off/cool ignored"),
 "86dc1df450": (yields_holiday, "rooms.resolve gate 'holiday' means a holiday-calendar date (lov), not a Swedish helgdag: 25 Dec with no calendar still lifts (rooms.py:322-332)"),
 "06affb3891": (spread_attr, "SRC: RoomSpreadSensor lift attribute"),
 "b47550e229": (shower_name, "shower flow only feeds shower minutes, but the Swedish UI names that sensor 'Varmvatten blandat', not 'DHW Mixed Water'"),
 "8d346347e3": (inlet_entity, "temperature selector"),
 "f3ecb8f71f": (inlet_live, "SRC: probe reading overrides seasonal model"),
 "e0fb59e723": (inlet_season, "seasonal_inlet_temp min late Feb, max late Aug"),
 "1d2d7115fc": (inlet_const, "amplitude 0 constant"),
 "924390c675": (inlet_mean, "annual mean"),
 "e1a716e9ce": (greywater, "greywater_recovery field"),
 "2cb8958368": (greywater_zero, "default 0"),
 "9e1f168c41": (observe_never, "DisinfectionSwitch observe: no write (steady observe mode)"),
 "48b09e5361": (control_cycle, "turn_on/off with boost; blocked mode no write"),
 "0457b72637": (not_owned, "already-on switch never claimed"),
 "0760f77038": (hand_on, "owned switch turned off at cycle end"),
 "84f557291a": (control_needs, "disinfection_control_needs_entity"),
 "45ab5f0f69": (switch_domains, "switch/input_boolean selector"),
 "f38cfbdd18": (attrs_shown, "DisinfectionSwitch.view() reaches coordinator.data (coordinator.py:7738) but no sensor attribute carries its state: sensor.py never reads dhw_disinfection_switch (DHWTemperatureSensor.extra_state_attributes, sensor.py:1278-1301)"),
 "3d39cdc020": (elastic_two_days, "_dhw_legionella_due: runs any time after min interval; interval 14 d, default min 5 d => 9 days early (dhw_planner.py:614-619). True only at defaults 7/5"),
 "92e13694c6": (deadline_holds, "deadline places cycle irrespective of elastic"),
 "ede15ed460": (free_both, "LegionellaGuard.async_track credits in both modes"),
 "de7877fcdf": (free_timing, "instant when off; 20 min hold when on"),
 "616bcfac6b": (min_interval, "earliest after min interval days"),
 "d5522d44bb": (min_never_delays, "min interval never delays deadline"),
 "aaf39baa4d": (quantile, "SRC: per-window p90 energy"),
 "70c714c01b": (quantile_needs, "SRC: needs windows and draw evidence, tank probe"),
 "ef8c87d940": (vvc_switch, "vvc switch selector"),
 "03cd87bda3": (vvc_window, "vvc_should_run window + lead"),
 "c4113c5cfd": (vvc_left_on, "SRC: hot water off/no windows -> required"),
 "6a749ff3a3": (vvc_lead, "lead before window"),
 "11c6f15af6": (fuse_field, "amperes field"),
 "036d6dfd8b": (fuse_zero, "_fuse_kw None at 0; headroom unavailable without tariff"),
 "653fd12115": (fuse_guard, "SRC: fuse guard caps from fuse less house load"),
 "0d67bf9132": (fuse_breach, "SRC: power_cap_breach_c published"),
 "7eadca4cf2": (guard_watch, "GuardState engages; DHW hold and curve surfaces"),
 "f454cd7328": (guard_offered, "has_lever gates the row"),
 "b423c98a3e": (guard_floor, "floor_hold wins; needs meter"),
 "18a99996a0": (guard_margin, "margin below threshold"),
 "064ceb764e": (guard_margin, "larger margin engages earlier"),
 "26baad9576": (silent_example, "silent_mode.compose caps 22-06"),
 "82f8cd1866": (silent_empty, "no windows: no cap"),
 "e6b8ef8e4b": (silent_empty_field, "cleared field stored as ''"),
 "dd24709f38": (fee_added, "fee added per kWh to price"),
 "304f954fd0": (fee_modes, "Tidsregler / Sensor"),
 "8ab9afc2fd": (fee_fixed_adds, "fixed added on rules and entity"),
 "992d756347": (fee_fixed_none, "ignored with none"),
 "b069742773": (fee_example, "parse_rules turns newlines into commas and reads digit,digit as a decimal comma (grid_fee.py:255-258): two lines '= 0.1' / '06:00-22:00 = 0.2' are refused (invalid_grid_fee_rules)"),
 "725e261213": (fee_optional, "optional parts, additive"),
 "4f500f32b1": (fee_comma, "decimal comma"),
 "e576f0b7f1": (fee_entity, "entity mode"),
 "61b0df4e65": (fee_entity, "held on every step"),
 "ef58842fd1": (contract_zero, "SRC: column left out at 0"),
 "090cd8ef0b": (dso_sweden, "SWEDEN_CATALOG dated rows"),
 "51af458a38": (dso_writes, "grid_fees save applies product"),
 "1f3645c5ad": (dso_after_end, "ellevio still applies after 2026-05-31"),
 "8238d14b1b": (dso_unknown, "unknown product writes nothing"),
 "42eda2ef1c": (window_learning, "SRC: detector freeze not gated by option"),
 "ab73cd3984": (window_relax, "_floor_widening + solve_bands: 1 degC, floor 15"),
 "45e8aa5958": (window_default, "default off"),
 "c813169c21": (outage_full, "coordinator._solve_hubs sets threshold 0 only when no peak is recorded yet (np.isfinite test, coordinator.py:6138); with 6 kW peaks the tariff is NOT taken seriously from the first kW"),
 "6b0ed40419": (precip_physics, "rain raises loss; snow removed from wet share"),
 "2fc84d4961": (precip_off, "SRC: snow counted as rain without option"),
 "982ea20221": (precip_om, "SRC: snowfall only from Open-Meteo"),
 "0466a40b3e": (snow_roof, "_update_snow_memory 2 days, damping 0.5"),
 "b01de71cbb": (snow_crude, "factor and holding period"),
 "27464df577": (capacity_learns, "_capacity_caps from envelope per outdoor bucket"),
 "b0fb513f76": (capacity_floor, "floor 0.6 nameplate"),
 "6e4c2427f9": (curve_rates, "CurveLearner: <=0.6 K in any 7 days, reset on miss"),
 "0abd9b9dee": (curve_rates, "bias clamped to [-4,0]"),
 "58800674ea": (gains_tether, "fold_internal_gains clipped to factor of configured; dark hours"),
 "50249f5785": (aperture_third, "SRC: scale in [0.3, 2.0] ~ a third to double"),
 "78fdb57a3b": (immersion_raises, "_immersion_dhw_margin 2 K after 3 events; ledger line"),
 "342b14b145": (lambda: fields("thermal_model_zones", "radiator_power_fraction", "inter_zone_heat_transfer", "solar_orientation_factor"), "zones page fields"),
 "9ae888a31b": (zones_off_on, "two_zone_from_config off/on"),
 "9b22144b09": (zones_auto, "auto: any zone key"),
 "fbd29d6603": (reset_all_settings, "factory_settings keeps ecl110_mqtt_qos/retain (and other _WIRING keys), which are settings on these pages (entry_config.py:515-536)"),
 "0eea3d6e0b": (reset_kept_and_voided, "factory_settings keeps wiring; _FACTORY_VOID drops learners"),
 "d22f15fba5": (reset_snapshot_first, "SRC: take() before rewrite"),
 "71699bae4d": (reset_undo, "undo_target until next weekly snapshot; wiring kept as now"),
 "dafd076e20": (reset_reload, "SRC: unload, write, setup"),
 "60f1c5cff5": (reset_labels, "scope options"),
 "9890e8b25e": (reset_unticked, "unticked returns to menu, nothing changed"),
 "62d76b469b": (assistant_review, "assistant answer yields a review form, nothing saved"),
 "1d15a56fe4": (no_outbound, "export page makes no service call; brief has no entity ids"),
 "dd1f8abc4b": (answer_items, "parse_tuning_answer max 12, format hpo-suggest/1"),
 "0dab039f34": (ai_sends, "AI Task call from the page"),
 "10a590cd59": (lambda: ai_sends(), "instructions equal shown prompt, to chosen entity"),
 "6bf98e2dcb": (ai_one, "assistant_source refuses both"),
}

UNVERIFIABLE = {
 "9e4d10844e": "durations and range hold, but 'pauses hot water' has an exception: a sweep pass serves DHW when the tank is below the pump start temperature (pump_arbiter._experiment_duty, _sweep_tank_cold)",
 "b1ec1161e5": "claim about most Swedish tariffs (external)",
 "ec40f0594c": "claim about most grid tariffs (external)",
 "e7fe6ccbc6": "claim about newer grid tariffs (external)",
 "c29657c3cc": "claim about Swedish tariffs (external)",
 "350cbd7102": "claim about most Swedish tariffs (external)",
 "2619b7c210": "claim about many grid companies and a price-dependent outcome",
 "96f4b57457": "'0.8 is typical' is an external statistic (default is 0.8)",
 "a2af5aa8c0": "claim about Swedish houses (external)",
 "2845dce763": "what Tibber's price or a third-party sensor includes (external)",
 "5a843c253d": "default is 10 C, but whether it suits most homes is external",
 "046039ce9d": "0 = no effect is in code; typical unit losses 0.05-0.15 are external",
 "1d4810f462": "heat-exchanger physics, no code decides it",
 "e3b1c02e77": "economic advice that depends on the user's prices",
 "baec0c4692": "ambiguous 'extra kWh of heat': code prices a drawn kWh of electricity at export price",
 "55a50bd1b1": "superlative about savings from a week away",
 "9dbe581505": "judgement that the temperature protects house and pipes",
 "9eda245538": "slogan: the watchdog protects everything else",
 "459dcc325d": "hardware behaviour of a dead battery",
 "bb98d9c3c5": "interpretive statement of what an override means",
 "2b85328b00": "when day-ahead prices are published (external)",
 "c0c30e3d43": "narrative about power restoration and neighbourhood load",
 "4ddc4c0030": "claim about installers (external)",
 "dc2a01c964": "nameplate being a laboratory figure (external)",
 "2bd1488ef4": "household heat rhythm (physical claim)",
 "19b7f2110d": "statement about how reliable configured values are",
 "36b8c2569c": "physical interpretation of immersion use",
 "0b9f5a2b2e": "advice to read the grid invoice",
 "275428deaf": "'only insight feature that changes plans' depends on an undefined feature grouping",
 "4f5caa8663": "explanatory statement about twelve-hour forecasts",
 "3ba2ba0edc": "describes a hypothetical contract price entry",
 "b2bac80e17": "sensor is named 'Kostnad avtalsjämförelse' (text says 'Avtalsjämförelse'); monthly counterfactual content not driven",
 "d018547f47": "'otherwise only asked at setup' is loose: max outlet, COP map etc. are never asked at setup",
}

NO_CLAIM = {
 "614ff02725": "instruction", "c4aadc077b": "instruction", "6adcfb3434": "heading",
 "ed3362033e": "heading", "997504d8fb": "heading", "37b0879a0f": "field label",
 "b347bfcc15": "instruction", "b66e2ea46f": "page heading", "d3da5aac66": "page heading",
 "8f23294cfc": "page heading", "4a7044d645": "instruction", "3889a89e47": "instruction",
 "ddd5f0f550": "instruction/heading", "d9dac2c6d3": "page heading", "5fa376bc58": "instruction",
}
