"""D6 s10 chunk 1 probes: Finnish config-flow text against production."""
import asyncio
import inspect
import math
import types
from datetime import datetime, timezone

import numpy as np

from custom_components.heatpump_optimizer import (
    away, comfort_band, config_flow as cf, const, coordinator, dhw_planner, external_heat,
    fault_hold, fault_log, legionella, optimizer, presets, price_model, pump_arbiter,
    pump_mode, pump_signals, quick_setup, scenario_savings, slab_seed, supply_hold,
    thermal_model as tm, climate, dhw_schedule, open_meteo,
)

src = inspect.getsource
PROBES = {}


def probe(fn):
    PROBES[fn.__name__] = fn
    return fn


def _hass():
    return types.SimpleNamespace(
        config=types.SimpleNamespace(latitude=60.1, longitude=25.2, language="en", currency="EUR", components=set()),
        states=types.SimpleNamespace(get=lambda e: None, keys=lambda: [], async_all=lambda *a: []),
        data={}, services=types.SimpleNamespace(has_service=lambda *a: False, async_services=lambda: {}),
        config_entries=types.SimpleNamespace(async_entries=lambda *a: []))


_CACHE = {}


def _step(step, data=None, submit=None):
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass = _hass()
    flow._data.update(data or {})
    res = asyncio.run(getattr(flow, "async_step_" + step)(submit))
    return flow, res


def _fields(step):
    """{key: marker} of the schema one setup step renders, sections flattened."""
    if step not in _CACHE:
        out = {}
        for marker, val in _step(step)[1]["data_schema"].schema.items():
            inner = getattr(val, "schema", None)
            if hasattr(inner, "schema"):
                out.update({str(m): (m, v) for m, v in inner.schema.items()})
            else:
                out[str(marker)] = (marker, val)
        _CACHE[step] = out
    return _CACHE[step]


def _has(step, *keys):
    got = _fields(step)
    missing = [k for k in keys if k not in got]
    return not missing, f"{step}: missing={missing}"


def _unit(step, key):
    return _fields(step)[key][1].config.get("unit_of_measurement")


def P(**kw):
    return tm.ThermalParameters(**kw)


@probe
def c1_title_setup():
    f, r = _step("user")
    return r["step_id"] == "user" and const.DOMAIN == "heatpump_optimizer", "setup step user"


@probe
def c1_user_fields():
    ok, s = _has("user", "name", "price_source", "tibber_token", "price_entity", "weather_entity", "scenario_savings_enabled")
    w = _fields("user")["weather_entity"][0]
    return ok and type(w).__name__ == "Required", s + f" weather={type(w).__name__}"


@probe
def c1_token_only_tibber():
    async def go(sub):
        f = cf.HeatPumpOptimizerConfigFlow()
        f.hass = _hass()
        return await f.async_step_user(sub)
    r = asyncio.run(go({"price_source": "tibber", "name": "x", "weather_entity": "weather.a"}))
    e = asyncio.run(go({"price_source": "entity", "name": "x", "weather_entity": "weather.a"}))
    a, b = r.get("errors"), e.get("errors")
    return a == {"tibber_token": "tibber_token_required"} and b == {"price_entity": "price_entity_required"}, f"{a} {b}"


@probe
def c1_optional_sensors_next():
    s = src(cf.scenario_offer.after_user_step)
    got = _fields("user_sensors")
    opt = all(type(m).__name__ == "Optional" for m, _ in got.values())
    return "async_step_user_sensors" in s and opt, f"all optional={opt} n={len(got)}"


@probe
def c1_entry_title():
    f = cf.HeatPumpOptimizerConfigFlow()
    f.hass = _hass()
    f._data = {"name": "My pump"}
    t = f._create_setup_entry()["title"]
    return t == "My pump", f"title={t}"


@probe
def c1_device_name():
    from custom_components.heatpump_optimizer.entity import HeatPumpOptimizerEntity as E
    s = src(coordinator.HeatPumpOptimizerCoordinator.device_info.fget)
    return 'name="Heat Pump Optimizer"' in s and E._attr_has_entity_name, "fixed device name"


@probe
def c1_price_sources():
    s = src(cf.validate_tibber_token)
    st = types.SimpleNamespace(state="1", attributes={
        "raw_today": [{"start": "2026-01-01T00:00:00+00:00", "value": 1.0}],
        "raw_tomorrow": [{"start": "2026-01-02T00:00:00+00:00", "value": 2.0}]})
    rows = price_model.prices_from_entity_state(st)
    ok = isinstance(rows, list) and len(rows) == 2 and "token" in s
    return ok and set(const.PRICE_SOURCES) == {"tibber", "entity"}, f"rows={len(rows)} sources={const.PRICE_SOURCES}"


@probe
def c1_weather_terms():
    s = src(coordinator.HeatPumpOptimizerCoordinator._get_weather_forecast_arrays) if hasattr(coordinator.HeatPumpOptimizerCoordinator, "_get_weather_forecast_arrays") else src(coordinator)
    ok = all(f'entry.get("{k}")' in s for k in ("temperature", "wind_speed", "precipitation"))
    return ok, "forecast reads temperature, wind_speed, precipitation"


@probe
def c1_horizon24():
    v = optimizer.OptimizationConfig().horizon_hours
    return v == 24.0, f"horizon_hours={v}"


@probe
def c1_scenario_fields():
    keys = [r.key for r in cf._OPTION_FIELDS if r.step == "scenario_savings"]
    want = ["scenario_savings_enabled", "scenario_source", "scenario_template", "scenario_flat_price",
            "scenario_scale", "scenario_offset", "scenario_entity", "scenario_currency_factor"]
    return set(want) <= set(keys), f"{keys}"


@probe
def c1_scenario_math():
    E = lambda **kw: types.SimpleNamespace(**{**dict(scenario_source="template", scenario_template=const.SCENARIO_TEMPLATE_SCALED,
        scenario_scale=2.0, scenario_offset=0.5, scenario_flat_price=1.25), **kw})
    a = scenario_savings._resolve_template_price(E(), 1.0)[0]
    b = scenario_savings._resolve_template_price(E(scenario_template=const.SCENARIO_TEMPLATE_FLAT), 9.0)[0]
    f0 = scenario_savings._analytical_formula(E(scenario_template=const.SCENARIO_TEMPLATE_FLAT), 0.1)
    fac = "* factor" in src(scenario_savings._resolve_entity_price)
    d = const.DEFAULT_SCENARIO_CURRENCY_FACTOR
    return a == 2.5 and b == 1.25 and fac and d == 1.0 and abs(f0[1] - 1.35) < 1e-9, f"scaled={a} flat={b} fee_added={f0} factor={d}"


@probe
def c1_scenario_sources():
    s = src(scenario_savings.resolve_live_price)
    ok = set(const.SCENARIO_SOURCES) == {"template", "external_integration"} and set(const.SCENARIO_TEMPLATES) == {"flat", "scaled", "price_entity"}
    return ok and "SCENARIO_TEMPLATE_ENTITY" in s, f"{const.SCENARIO_SOURCES} {const.SCENARIO_TEMPLATES}"


@probe
def c1_temp_fields():
    return _has("temperature", "target_temperature", "min_temperature", "max_temperature", "comfort_temp_day",
                "comfort_temp_night", "day_start_hour", "day_end_hour")


@probe
def c1_wider_gap():
    # a lower floor / higher ceiling widens the solve's band
    a = optimizer.OptimizationConfig(min_temp=19.0, max_temp=23.0).get_temp_bounds(12)
    b = optimizer.OptimizationConfig(min_temp=17.0, max_temp=23.0).get_temp_bounds(12)
    return b[1] - b[0] > a[1] - a[0], f"{a} {b}"


@probe
def c1_climate_target():
    s = src(climate)
    w = src(coordinator.HeatPumpOptimizerCoordinator.async_set_target_temperature)
    ok = "self.coordinator.target_temperature" in s and "async_set_target_temperature(float(temp))" in s and "CONF_TARGET_TEMP" in w
    return ok, "climate shows and sets the target (CONF_TARGET_TEMP)"


@probe
def c1_aims_comfort():
    c = optimizer.OptimizationConfig(target_temp=30.0, comfort_temp_day=21.0, comfort_temp_night=19.0, max_temp=23.0)
    d, n = c.get_comfort_temp(12), c.get_comfort_temp(2)
    return (d, n) == (21.0, 19.0), f"day={d} night={n}; target ignored, max not a target"


@probe
def c1_target_in_band():
    a = comfort_band.errors({"target_temperature": 18.0, "min_temperature": 19.0}, {})
    b = comfort_band.errors({"target_temperature": 24.0, "max_temperature": 23.0}, {})
    return bool(a) and bool(b), f"{a} {b}"


@probe
def c1_night_floor():
    c = optimizer.OptimizationConfig(min_temp=19.0)
    d, n = c.get_temp_bounds(12)[0], c.get_temp_bounds(2)[0]
    return d == 19.0 and n == 18.5, f"day floor={d} night floor={n}"


@probe
def c1_floor_never_below_15():
    """Claim: Economy lowers by 1.5 K, window by 1 K, never below 15 degC."""
    opt = optimizer.OptimizationConfig(min_temp=16.0)
    cfg, _ = away.solve_bands(opt, P(), None, (const.ECONOMY_MIN_TEMP_WIDENING,))
    night = optimizer.OptimizationConfig(min_temp=cfg["min_temp"]).get_temp_bounds(2)[0]
    return night >= const.ECONOMY_ABSOLUTE_FLOOR, (
        f"min 16 + Economy: day floor={cfg['min_temp']} night floor={night} (< 15); "
        f"E={const.ECONOMY_MIN_TEMP_WIDENING} W={const.OPEN_WINDOW_RELAX_C}")


def _pen(temp):
    o = optimizer.HeatPumpOptimizer.__new__(optimizer.HeatPumpOptimizer)
    o.config = optimizer.OptimizationConfig()
    o.model = types.SimpleNamespace(params=P(two_zone_enabled=False))
    t = np.array([[21.0, temp]])
    p, _ = o._comfort_terms_batch(t, t, t, np.array([21.0]), np.array([19.0]), np.array([23.0]), np.array([4.0]))
    return float(p[0])


@probe
def c1_max_priced_like_min():
    under, over = _pen(18.0), _pen(24.0)
    return math.isclose(under, over), f"1 K under floor costs {under}, 1 K over ceiling costs {over}"


@probe
def c1_free_heat_overshoots():
    m = tm.ThermalModel(P())
    st = tm.ThermalState(room_temperature=23.0, slab_temperature=23.0, outdoor_temperature=23.0, solar_radiation=800.0)
    new = m.simulate_step(st, 0.0, 23.0, 0.0, 0.0, 800.0, 1.0)
    return new.room_temperature > 23.0, f"room after 1 h at zero power, 800 W/m2: {new.room_temperature:.2f}"


@probe
def c1_day_hours():
    c = optimizer.OptimizationConfig(day_start_hour=7, day_end_hour=22, comfort_temp_day=21, comfort_temp_night=19)
    v = [c.get_comfort_temp(h) for h in (6, 7, 21, 22)]
    return v == [19, 21, 21, 19], f"{v}"


@probe
def c1_building_menu():
    r = _step("building")[1]
    return set(r["menu_options"]) == {"building_describe", "thermal"}, f"{r['menu_options']}"


@probe
def c1_questionnaire():
    return _has("building_describe", "building_structure", "building_era", "building_foundation", "heated_area_m2",
                "upper_floor_emitter", "lower_floor_emitter")


def _d(**kw):
    return presets.derive(presets.BuildingPreset(**kw))


@probe
def c1_answers_derive():
    f, _ = _step("building_describe", submit={"building_structure": "masonry", "building_era": "pre_1960",
        "building_foundation": "none", "heated_area_m2": 140, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"})
    got = f._data.get("house_thermal_mass")
    learns = hasattr(coordinator, "fold_house_heat_loss_step")
    return got == _d(structure="masonry", era="pre_1960")["house_thermal_mass"] and learns, f"house_thermal_mass={got}, learners present={learns}"


@probe
def c1_heavy_mass():
    a, b = _d(structure="timber_crawlspace"), _d(structure="masonry")
    s = lambda d: d["house_thermal_mass"] + d["slab_thermal_mass"]
    return s(b) > s(a), f"timber={s(a)} masonry={s(b)}"


@probe
def c1_era_loss():
    v = [_d(era=e)["house_heat_loss_coefficient"] for e in presets.ERAS]
    return v == sorted(v, reverse=True) and len(set(v)) == 5, f"{v}"


@probe
def c1_foundation():
    n, c, b = (_d(foundation=x) for x in ("none", "crawlspace", "heated_basement"))
    L = "house_heat_loss_coefficient"
    return c[L] > n[L] and b[L] > n[L] and b["slab_thermal_mass"] > n["slab_thermal_mass"], f"loss {n[L]} {c[L]} {b[L]}"


@probe
def c1_area_scales():
    a, b = _d(heated_area_m2=100), _d(heated_area_m2=200)
    r = {k: b[k] / a[k] for k in ("house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer")}
    return all(abs(v - 2) < 0.02 for v in r.values()), f"{r}"


@probe
def c1_emitters():
    f, r = presets._EMITTER_RESPONSE_HOURS["floor"], presets._EMITTER_RESPONSE_HOURS["radiators"]
    one_u = _d(upper_emitter="floor") == _d(upper_emitter="radiators")
    two_u = _d(two_zone=True, upper_emitter="floor") != _d(two_zone=True, upper_emitter="radiators")
    s, rad = _d(lower_emitter="floor"), _d(lower_emitter="radiators")
    ok = r < 1 <= f and one_u and two_u and s["slab_thermal_mass"] > 10 * rad["slab_thermal_mass"]
    return ok, f"response h floor={f} rad={r}; single-zone ignores upper={one_u}; two-zone uses={two_u}"


@probe
def c1_nameplate():
    ok, s = _has("building_extras", "heat_pump_cop_nominal", "heat_pump_max_power", "heat_pump_min_power")
    u = (_unit("building_extras", "heat_pump_max_power"), _unit("building_extras", "heat_pump_min_power"))
    return ok and len(_fields("building_extras")) == 3 and u == ("kW", "kW"), s + f" units={u}"


@probe
def c1_extras_in_options():
    keys = {r.key for r in cf._OPTION_FIELDS}
    want = {"house_thermal_mass", "slab_thermal_mass", "price_weight", "comfort_weight", "optimization_interval",
            "window_area", "solar_heat_gain_coefficient", "upper_floor_thermal_mass"}
    return want <= keys, f"missing={want - keys}"


@probe
def c1_max_power_cap():
    s = src(optimizer.HeatPumpOptimizer._build_space_power_caps)
    return "p_max = self.model.params.max_electrical_power" in s, "plan power ceiling = max_electrical_power (electric)"


@probe
def c1_thermal_fields():
    ok, s = _has("thermal", "house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass",
                 "slab_heat_transfer", "optimization_interval", "price_weight", "comfort_weight")
    u = [_unit("thermal", k) for k in ("house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer")]
    return ok and u == ["kWh/°C", "kW/°C", "kWh/°C", "kW/°C"], s + f" {u}"


@probe
def c1_mass_figures():
    t, m = _d(heated_area_m2=100), _d(heated_area_m2=100, structure="masonry")
    a, b = t["house_thermal_mass"] / 100, m["house_thermal_mass"] / 100
    return abs(a - 0.02) < 1e-6 and b >= 0.05, f"per m2 timber={a} masonry={b}"


@probe
def c1_slow_mass_placement():
    fl = _d(heated_area_m2=100)
    ra = _d(heated_area_m2=100, lower_emitter="radiators")
    ok = fl["house_thermal_mass"] == 2.0 and fl["slab_thermal_mass"] == 10.0 and ra["house_thermal_mass"] == 7.5 and ra["slab_thermal_mass"] == 0.2
    return ok, f"floor={fl['house_thermal_mass']}/{fl['slab_thermal_mass']} rad={ra['house_thermal_mass']}/{ra['slab_thermal_mass']}"


@probe
def c1_loss_kw():
    m = tm.ThermalModel(P(heat_loss_coefficient=0.25, room_thermal_mass=10))

    def room(out):
        st = tm.ThermalState(room_temperature=20.0, slab_temperature=20.0, outdoor_temperature=out)
        return m.simulate_step(st, 0.0, out, 0.0, 0.0, 0.0, 0.01).room_temperature

    kw = (room(20.0) - room(0.0)) * 10 / 0.01  # outdoor 20 vs 0: gains cancel
    return abs(kw - 5.0) < 0.1, f"extra loss={kw:.2f} kW at 20 K"


@probe
def c1_slab_transfer():
    fl = _d(heated_area_m2=100)
    ra = _d(heated_area_m2=100, lower_emitter="radiators")
    f, r = fl["slab_heat_transfer"], ra["slab_heat_transfer"]
    tf, tr = fl["slab_thermal_mass"] / f, ra["slab_thermal_mass"] / r
    m = []
    for k in (0.3, 1.5):
        st = tm.ThermalState(room_temperature=20.0, slab_temperature=25.0, outdoor_temperature=20.0)
        m.append(tm.ThermalModel(P(slab_heat_transfer=k)).simulate_step(st, 0.0, 20.0, 0, 0, 0, 0.25).slab_temperature)
    return r == 0.2 and f == 1.0 and tr < tf and m[1] < m[0], f"floor={f} rad={r} tau={tf}/{tr} h slab after={m}"


@probe
def c1_interval():
    s = src(coordinator.HeatPumpOptimizerCoordinator.__init__)
    return "minutes=config.optimization_interval" in s, "coordinator update_interval = optimization_interval"


@probe
def c1_price_weight():
    s = src(optimizer)
    return "weight = self.config.price_weight" in s and "float(energy_cost_of(drawn)) * self.config.price_weight" in s, "energy cost multiplied by price_weight"


@probe
def c1_comfort_range():
    s = src(optimizer.HeatPumpOptimizer._comfort_terms_batch)
    ok = "(deviation / comfort_band) ** 2" in s
    b = "comfort_band = " in src(optimizer)
    return ok and b, "pull is (deviation/comfort_band)^2, so a wider band weakens it"


@probe
def c1_zone_fields():
    ok, s = _has("zones", "two_zone", "upper_floor_thermal_mass", "lower_floor_thermal_mass", "upper_floor_heat_loss",
                 "lower_floor_heat_loss", "inter_zone_heat_transfer", "radiator_power_fraction", "upper_floor_area_ratio",
                 "buffer_tank_volume", "window_area", "solar_orientation_factor", "solar_heat_gain_coefficient")
    u = [_unit("zones", k) for k in ("upper_floor_thermal_mass", "lower_floor_thermal_mass", "upper_floor_heat_loss",
                                    "lower_floor_heat_loss", "inter_zone_heat_transfer")]
    return ok and u == ["kWh/°C", "kWh/°C", "kW/°C", "kW/°C", "kW/°C"], s + f" {u}"


def _two(state_kw=None, power=0.0, out=20.0, sun=0.0, **kw):
    m = tm.ThermalModel(P(two_zone_enabled=True, **kw))
    st = tm.ThermalState(room_temperature=20, slab_temperature=20, outdoor_temperature=out,
                         upper_floor_temperature=20, lower_floor_temperature=20)
    for k, v in (state_kw or {}).items():
        setattr(st, k, v)
    return m.simulate_step(st, power, out, 0.0, 0.0, sun, 0.25)


@probe
def c1_zone_model():
    hot = {"upper_floor_temperature": 24}
    a = _two(hot, out=0.0, upper_floor_thermal_mass=2).upper_floor_temperature
    b = _two(hot, out=0.0, upper_floor_thermal_mass=10).upper_floor_temperature
    l0 = _two(hot, inter_zone_transfer=0.1).lower_floor_temperature
    l1 = _two(hot, inter_zone_transfer=2.0).lower_floor_temperature
    u0 = _two(out=0.0, upper_floor_heat_loss=0.05).upper_floor_temperature
    u1 = _two(out=0.0, upper_floor_heat_loss=0.5).upper_floor_temperature
    d0 = _two(out=0.0, lower_floor_heat_loss=0.05).lower_floor_temperature
    d1 = _two(out=0.0, lower_floor_heat_loss=0.5).lower_floor_temperature
    one = lambda v: tm.ThermalModel(P(upper_floor_thermal_mass=v)).simulate_step(
        tm.ThermalState(), 1.0, 0.0, 0, 0, 0, 0.25).room_temperature
    ok = a < b and l1 > l0 and u1 < u0 and d1 < d0 and one(2) == one(20)
    ok = ok and const.DEFAULT_UPPER_FLOOR_THERMAL_MASS < const.DEFAULT_LOWER_FLOOR_THERMAL_MASS
    return ok, f"mass {a:.3f}<{b:.3f}; interzone {l0:.3f}<{l1:.3f}; loss u {u1:.3f}<{u0:.3f} l {d1:.3f}<{d0:.3f}; one-zone ignores={one(2)==one(20)}"


@probe
def c1_radiator_fraction():
    a = _two(power=3.0, radiator_power_fraction=0.0)
    b = _two(power=3.0, radiator_power_fraction=1.0)
    c = _two(power=3.0, radiator_power_fraction=0.4)
    base = _two(power=0.0)
    du = lambda s: s.upper_floor_temperature - base.upper_floor_temperature
    ds = lambda s: s.slab_temperature - base.slab_temperature
    share = du(c) / du(b)
    ok = abs(du(a)) < 1e-3 and abs(ds(b)) < 1e-3 and ds(a) > 0 and abs(share - 0.4) < 0.02
    return ok, f"f=0 upper {du(a):.4f} slab {ds(a):.4f}; f=1 upper {du(b):.4f} slab {ds(b):.4f}; share@0.4={share:.3f}"


@probe
def c1_area_ratio():
    d = _d(two_zone=True, upper_area_ratio=0.5)
    e = _d(two_zone=True, upper_area_ratio=0.25)
    return d["upper_floor_heat_loss"] == d["lower_floor_heat_loss"] and e["upper_floor_heat_loss"] < e["lower_floor_heat_loss"], "ratio is the upstairs share"


@probe
def c1_buffer_store():
    f = lambda vol, mode: P(buffer_tank_volume=vol, mixing_valve_mode=mode)
    src_ = src(tm)
    ok = "mixing_valve.is_throttling(self.mixing_valve_mode)\n            and self.buffer_tank_volume >= BUFFER_STORE_MIN_VOLUME" in src_
    return ok and const.BUFFER_STORE_MIN_VOLUME == 100.0 and f(100, "none").buffer_tank_volume == 100, f"store iff throttling and volume>={const.BUFFER_STORE_MIN_VOLUME} L"


@probe
def c1_solar():
    g = lambda **kw: tm.ThermalModel(P(**kw)).compute_solar_gain(500.0)
    base = g(window_area=10, solar_orientation_factor=1.0, solar_heat_gain_coefficient=0.5)
    ok = abs(base - 2.5) < 1e-9 and g(window_area=20, solar_orientation_factor=1.0, solar_heat_gain_coefficient=0.5) > base \
        and g(window_area=10, solar_orientation_factor=0.5, solar_heat_gain_coefficient=0.5) < base \
        and g(window_area=10, solar_orientation_factor=1.0, solar_heat_gain_coefficient=0.7) > base
    return ok, f"gain at 500 W/m2, 10 m2, 1.0, 0.5 = {base} kW"


@probe
def c1_two_zone_toggle():
    on = _step("zones", submit={"two_zone": True, "upper_floor_thermal_mass": 3})[0]._data
    off = _step("zones", submit={"two_zone": False, "upper_floor_thermal_mass": 3})[0]._data
    a, b = tm.two_zone_from_config(on), tm.two_zone_from_config(off)
    return a is True and b is False, f"on->{a} off->{b}"


@probe
def c1_dhw_fields():
    return _has("dhw", "dhw_enabled", "dhw_tank_volume", "dhw_setpoint", "dhw_min_temperature", "dhw_daily_consumption",
                "dhw_cooling_rate", "dhw_schedule_enabled", "dhw_windows", "dhw_idle_min_temperature",
                "dhw_legionella_enabled", "dhw_legionella_temperature", "dhw_legionella_interval_days")


def _floors(**kw):
    m = tm.ThermalModel(P(dhw_enabled=True, **kw))
    cls = [c for c in vars(optimizer).values() if inspect.isclass(c) and hasattr(c, "_dhw_window_floors")][0]
    o = cls.__new__(cls)
    o.model = m
    p = m.params
    windows = p.dhw_demand_windows
    hrs = np.arange(0, 24, 0.25)
    out = o._dhw_window_floors(p, windows, hrs, None, 0.25, len(hrs), None)
    return hrs, out[2], out[5], out[6]


@probe
def c1_dhw_windows_floor():
    w = dhw_schedule.parse_windows("06:00-08:00")
    hrs, inw, fl, ready = _floors(dhw_windows=w, dhw_min_temp=45, dhw_idle_min_temp=20, dhw_setpoint=55)
    r = ready[ready > 0]
    a = set(fl[inw].tolist()) == {45.0} and set(fl[~inw].tolist()) == {20.0}
    ok = a and len(r) == 1 and 45 <= r[0] <= 55 and int(np.argmax(ready)) == 23
    _, inw2, fl2, _ = _floors(dhw_windows=w, dhw_schedule_enabled=False, dhw_min_temp=45)
    return ok and bool(inw2.all()) and set(fl2.tolist()) == {45.0}, f"in/out floors ok={a} ready={r} schedule off all-day={bool(inw2.all())}"


@probe
def c1_dhw_day_spec():
    a = dhw_schedule.parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30")
    b = dhw_schedule.parse_weekly_windows("Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30")
    c = dhw_schedule.parse_windows("06:00-08:30")
    d = dhw_schedule.parse_weekly_windows("06:00-08:30")
    every = d is None or all(x == c for x in d)
    ok = a and len(a) == 7 and a[0] != a[6] and b and b[0] != b[1] and b[5] == b[6] and every
    return bool(ok), f"weekday!=weekend, Mo!=Tu, Sa==Su; plain every day={every}"


@probe
def c1_dhw_defaults():
    ok = const.DEFAULT_DHW_IDLE_MIN_TEMP == 20.0 == const.DEFAULT_TANK_ROOM_TEMP
    return ok, f"idle={const.DEFAULT_DHW_IDLE_MIN_TEMP} tank room={const.DEFAULT_TANK_ROOM_TEMP}"


@probe
def c1_legionella_above_limit():
    p = P(dhw_enabled=True, dhw_setpoint=55.0, dhw_legionella_temp=60.0, dhw_legionella_interval_days=7.0)
    return p.dhw_cycle_temp == 60.0 and p.dhw_hard_max_temp == 60.0, f"cycle={p.dhw_cycle_temp} limit=55"


@probe
def c1_tank_scale():
    a, b = P(dhw_tank_volume=100), P(dhw_tank_volume=300)
    d0, d1 = P(dhw_daily_consumption=100).dhw_draw_power, P(dhw_daily_consumption=200).dhw_draw_power
    return b.dhw_tank_thermal_mass > a.dhw_tank_thermal_mass and d1 > d0, f"C {a.dhw_tank_thermal_mass:.3f}/{b.dhw_tank_thermal_mass:.3f} draw {d0:.3f}/{d1:.3f}"


@probe
def c1_cooling_ref():
    p = P(dhw_cooling_rate=0.5, dhw_tank_volume=200)
    ua, c = p.dhw_tank_heat_loss_coefficient, p.dhw_tank_thermal_mass
    ok = abs(ua * (45 - 20) / c - 0.5) < 1e-9
    q = P(dhw_cooling_rate=0.2, dhw_tank_volume=200).dhw_tank_heat_loss_coefficient
    learns = "async_learn_dynamics" in src(coordinator)
    return ok and q < ua and learns, f"rate*C/(45-20)=UA ok={ok}; learns={learns}"


@probe
def c1_legionella_schedule():
    d = (const.DEFAULT_DHW_LEGIONELLA_ENABLED, const.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS)
    i = dhw_planner._place_legionella_step(np.array([5.0, 1.0, 3.0, 0.5]), 0, 3, None)
    s = src(dhw_planner)
    return i == 1 and "params.dhw_legionella_temp" in s and "deadline_step" in s, f"cheapest before deadline idx={i} defaults={d}"


@probe
def c1_dhw_enabled():
    off = tm.ThermalParameters.from_config({"dhw_enabled": False, "dhw_tank_volume": 200})
    on = tm.ThermalParameters.from_config({"dhw_enabled": True})
    untouched = _step("dhw")[1]["data_schema"].schema
    sv = next(k.description["suggested_value"] for k in untouched if str(k) == "dhw_enabled")
    return off.dhw_enabled is False and on.dhw_enabled and sv is False, f"off->{off.dhw_enabled} on->{on.dhw_enabled} suggested={sv}"


@probe
def c1_weather_fields():
    return _has("weather_sensitivity", "wind_sensitivity_factor", "rain_heat_loss_multiplier")


@probe
def c1_wind_rain():
    def room(wind=0.0, rain=0.0, **kw):
        m = tm.ThermalModel(P(**kw))
        st = tm.ThermalState(room_temperature=20, slab_temperature=20, outdoor_temperature=0)
        return m.simulate_step(st, 0.0, 0.0, wind, rain, 0.0, 0.25).room_temperature
    a, b = room(), room(wind=10.0)
    c = room(wind=10.0, wind_sensitivity=0.1)
    n, r = room(rain=0.0), room(rain=5.0)
    one = room(rain=5.0, rain_heat_loss_multiplier=1.0)
    return b < a and c < b and r < n and abs(one - n) < 1e-12, f"wind {a:.4f}>{b:.4f}>{c:.4f}; rain {n:.4f}>{r:.4f}; x1.0 {one:.4f}"


@probe
def c1_reauth():
    s = src(coordinator)
    f, r = _step("reauth_confirm")
    ok = "ConfigEntryAuthFailed(" in s and "async_start_reauth" in s and "tibber_token" in {str(k) for k in r["data_schema"].schema}
    return ok, "auth failure -> reauth_confirm asking tibber_token"


@probe
def c1_sensor_fields():
    return _has("user_sensors", "indoor_temp_entity", "outdoor_temp_entity", "heat_pump_switch_entity",
                "solar_radiation_entity", "solar_forecast_source", "solar_location", "floor_return_temp_entity",
                "lower_floor_temp_entity", "dhw_temp_entity", "buffer_tank_temp_entity", "heat_pump_mode_entity",
                "heat_pump_defrost_entity", "heat_pump_online_entity", "heat_pump_fault_entity")


@probe
def c1_sections():
    r = _step("user_sensors")[1]["data_schema"].schema
    g = [str(k) for k in r]
    return g == ["indoor", "solar", "plant"], f"{g}"


@probe
def c1_indoor_read():
    s = src(coordinator.house_level)
    return "indoor.ok" in s and "_open_loop_plan_value" in s, "no indoor reading -> the model's own planned value"


@probe
def c1_switch_off():
    s = src(pump_arbiter.step_supply)
    w = src(coordinator.HeatPumpOptimizerCoordinator._write_supply)
    return "plan_step_runs" in s and "heat_pump_switch_entity" in w, "switch written from plan step's run flag"


@probe
def c1_solar_sensor():
    s = src(coordinator)
    a = "solar = reader.read(CONF_SOLAR_RADIATION_ENTITY)" in s and "state.solar_radiation = solar_value" in s
    b = "irradiance = finite_float(self._solar_radiation_forecast[idx], 0.0)" in s
    u = tm.ThermalModel(P(window_area=1, solar_orientation_factor=1, solar_heat_gain_coefficient=1)).compute_solar_gain(1000)
    return a and b and abs(u - 1.0) < 1e-9, f"sensor->current state (W/m2, 1000->{u} kW/m2); horizon from forecast source"


@probe
def c1_solar_source():
    ok, _ = _has("user_sensors", "solar_forecast_source", "solar_location")
    loc = next(k for k in _fields("user_sensors") if k == "solar_location")
    d = cf._default_location(_hass(), {})
    a = "open_meteo" in const.SOLAR_FORECAST_SOURCES if hasattr(const, "SOLAR_FORECAST_SOURCES") else const.SOLAR_SOURCE_OPEN_METEO == "open_meteo"
    url = const.OPEN_METEO_FORECAST_URL
    nokey = "apikey" not in src(open_meteo).lower()
    gate = [l.strip() for l in src(coordinator).splitlines() if "SOLAR_SOURCE_OPEN_METEO" in l]
    return ok and d == {"latitude": 60.1, "longitude": 25.2} and a and url.startswith("https://api.open-meteo.com") and nokey and len(gate) >= 2, f"default={d} url={url} nokey={nokey} gate={gate}"


@probe
def c1_floor_return():
    a, b = slab_seed.above_room(33.1, 21.0), slab_seed.above_room(32.9, 21.0)
    s = src(slab_seed.judge)
    seeded = tm.ThermalModel(P()).update_slab_from_return_temp(tm.ThermalState(slab_temperature=20), 28.0).slab_temperature
    ok = a and not b and "ISSUE_FLOOR_RETURN_IMPLAUSIBLE" in s and slab_seed.ISSUE_FLOOR_RETURN_IMPLAUSIBLE and seeded > 20
    return bool(ok) and slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K == 12.0, f"bound={slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K} K, seeds slab={seeded:.1f}"


@probe
def c1_lower_floor():
    s = src(coordinator)
    return "state.lower_floor_temperature = state.room_temperature" in s, "no lower sensor -> main room value"


@probe
def c1_dhw_probe_credit():
    s = src(legionella)
    t = src(legionella)
    return "await self.async_track(dhw_temp)" in s and "elif dhw_temp < target - CREDIT_INSTANT_MARGIN_K" in t, "any probe reading at target resets the timer"


@probe
def c1_buffer_probe():
    s = src(coordinator.HeatPumpOptimizerCoordinator._update_external_heat_detection)
    ext = src(external_heat)
    learn = hasattr(coordinator.HeatPumpOptimizerCoordinator, "_async_learn_buffer_cooling")
    R = lambda v: types.SimpleNamespace(ok=v is not None, value=v, ok_value=v)
    lv = coordinator.tank_levels(False, R(50.0), R(None), None, datetime.now(timezone.utc))
    ok = "hp_tank_temp=tank_levels(" in s and "or obs.hp_tank_temp is None" in ext and learn and lv[1] is None
    return ok, f"non-combi without buffer probe: hp level={lv[1]}; learns buffer cooling={learn}"


@probe
def c1_mode_modes():
    c = {m: pump_mode.MODES[m] for m in pump_mode.MODES}
    cool, dhw, heat = c["cool"], c["DHW"], c["heat"]
    none = pump_mode.capability(None)
    ok = set(c) == {"cool", "heat", "DHW", "COOLDHW", "HEATDHW"} and not cool.space_heat and not dhw.space_heat and not heat.dhw and none.space_heat and none.dhw
    return ok, f"modes={list(c)} empty->space {none.space_heat} dhw {none.dhw}"


@probe
def c1_mode_readonly():
    s = src(pump_arbiter._controls)
    lead = src(pump_arbiter._lead_mode)
    return "duty_mode(inp.config) == DUTY_CONTROL" in s and "duty_mode(coord.arbiter_inputs().config) != DUTY_CONTROL" in lead and const.DEFAULT_PUMP_DUTY_MODE == "off", "mode written only under duty control"


@probe
def c1_signal_polarity():
    s = src(pump_signals)
    ok = "if online is False:\n        freeze = FREEZE_OFFLINE" in s and "elif fault is True:\n        freeze = FREEZE_FAULT" in s
    return ok and "defrost_reading.flag if defrost_reading.ok else None" in s, "online False/fault True freeze learning; defrost flag as is"


@probe
def c1_fault_hold():
    ok = fault_hold.FAULT_HOLD_AFTER.total_seconds() == 600 and const.DEFAULT_FAULT_HOLD is True
    return ok, f"after={fault_hold.FAULT_HOLD_AFTER} default={const.DEFAULT_FAULT_HOLD}"


@probe
def c1_fault_log():
    E = types.SimpleNamespace
    a = fault_log.sources(E(heat_pump_fault_text_entities=[], heat_pump_fault_entity="sensor.f"))
    t = fault_log.flag_text("sensor.f", "26")
    return a == ("flag", ["sensor.f"]) and t[1] == "0x001A" and "diagnostics_view" in src(fault_log), f"{a} {t}"


@probe
def c1_finish_menu():
    r = _step("finish_setup")[1]
    k = list(r["menu_options"])
    return k == ["quick_setup", "assistant_setup", "temperature", "finish_now"] and "assistant_setup_ai_task" in src(cf.HeatPumpOptimizerConfigFlow.async_step_finish_setup), f"{k}"


@probe
def c1_create_on_finish():
    s = src(cf.HeatPumpOptimizerConfigFlow)
    f, r = _step("finish_now")
    ok = r["type"] != "create_entry" and s.count("self.async_create_entry(") == 1
    return ok, f"finish_now shows {r.get('step_id')}; single create_entry site"


@probe
def c1_later_in_options():
    keys = {r.key for r in cf._OPTION_FIELDS}
    want = {"min_temperature", "dhw_setpoint", "wind_sensitivity_factor", "building_preset_enabled"}
    return want <= keys, f"missing={want - keys}"


@probe
def c1_quick_fields():
    return _has("quick_setup", "two_zone", "buffer_tank", "dhw_tank", "wood_furnace", "wood_buffer_tank",
                "wood_tank_top_entity", "wood_tank_bottom_entity", "building_structure")


@probe
def c1_quick_next():
    f, r = _step("quick_setup", submit={"two_zone": True, "buffer_tank": True})
    g, r2 = _step("device_prefill", submit={})
    ok = r.get("step_id") == "device_prefill" and r2.get("step_id") == "finish_setup"
    return ok, f"next={r.get('step_id')} empty device->{r2.get('step_id')}"


@probe
def c1_quick_derive():
    a = quick_setup.derive({"two_zone": True, "buffer_tank": True})
    b = quick_setup.derive({"two_zone": False})
    ok = a["two_zone_mode"] == "on" and tm.two_zone_from_config(b) is False and a["buffer_tank_volume"] >= 100
    return ok, f"two={a['two_zone_mode']} buffer={a['buffer_tank_volume']}"


@probe
def c1_mode_written_without_control():
    """Claim: the mode entity is read only unless Pump duty control is Control."""
    calls = []

    async def call(domain, service, data, **kw):
        calls.append((domain, service, data["option"]))

    state = types.SimpleNamespace(state="cool", attributes={"options": ["cool", "heat"]})
    hass = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda e: state),
                                 services=types.SimpleNamespace(async_call=call))
    inp = types.SimpleNamespace(hass=hass, mode=const.MODE_AUTO, entry_released=False,
        config={"heat_pump_mode_entity": "select.pump_mode", "no_cooling_circuit": True, "pump_duty_mode": "off"})
    held = types.SimpleNamespace(cooling_returned=None, return_unheld=False)
    real = supply_hold.fault_hold.consult
    supply_hold.fault_hold.consult = lambda *a: False
    try:
        asyncio.run(supply_hold.return_heating(object(), held, inp, datetime.now(timezone.utc)))
    finally:
        supply_hold.fault_hold.consult = real
    return not calls, f"duty control off, no_cooling_circuit on: service calls={calls}"
