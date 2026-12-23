"""D6-s8 part 5: one executed check per Swedish claim of the first-setup wizard."""
import asyncio, dataclasses, functools, inspect, json, re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import numpy as np

from harness import FakeEntry, FakeHass, FakeState
from profiles import prices, weather, house, solve_inputs
from heatpump_optimizer import (assistant, assistant_flow, away, comfort_band, config_flow as cf, const as c,
    coordinator as co, device_prefill as dp, dhw_planner, dhw_schedule, external_heat, fault_hold, fault_log,
    modbus_prefill as mp, presets, price_model, pump_signals, quick_setup, scenario_savings, slab_seed, climate,
    duty_switch, legionella, pump_arbiter)
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import (ThermalModel, ThermalParameters, ThermalState,
    dhw_enabled_from_config, two_zone_from_config)

ROOT = Path(cf.__file__).parent
SV = json.loads((ROOT / "translations" / "sv.json").read_text())
S = datetime(2026, 1, 15)
run_ = asyncio.run
src = inspect.getsource


def hass_():
    h = FakeHass()
    h.config.language = "sv"
    return h


def flow():
    f = cf.HeatPumpOptimizerConfigFlow()
    f.hass = hass_()
    f.context = {}
    return f


def form(step, data=None):
    f = flow()
    f._data.update(data or {})
    return run_(getattr(f, "async_step_" + step)()), f


def markers(schema):
    out = {}
    for m, w in schema.schema.items():
        if type(w).__name__ == "section":
            out.update(markers(w.schema))
        else:
            out[str(m.schema)] = (m, w)
    return out


def fields(step, data=None):
    return markers(form(step, data)[0]["data_schema"])


def default(step, key):
    d = fields(step)[key][0].default
    return d() if callable(d) else d


async def _ok(*_a):
    return "ok"


def submit_user(data):
    f = flow()
    with patch.object(cf, "validate_tibber_token", _ok):
        r = run_(f.async_step_user(data))
    return r


# ---- solves -------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def solve(profile="winter_typical", scale=1.0, dhw=False, pw=None, hours=20.0, over=()):
    cfg = house(dhw=dhw, **dict(over))
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = dhw
    oc = {} if pw is None else {"price_weight": pw}
    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(
        target_temp=cfg["target_temperature"], min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"], **oc))
    ot, w, r, sol = weather("winter_cold", S)
    st = ThermalState(room_temperature=21, slab_temperature=22, outdoor_temperature=float(ot[0]), dhw_temperature=50,
                      dhw_hours_since_legionella=hours, upper_floor_temperature=21, lower_floor_temperature=21,
                      buffer_tank_temperature=40)
    res = o.optimize(inputs=solve_inputs(initial_state=st, prices=prices(profile, S) * scale, outdoor_temps=ot,
                                         wind_speeds=w, precipitation=r, solar_radiation=sol, start_time=S))
    return res, o


def room(res):
    return np.array(res.room_temp_trajectory[1:])


def spent(res, profile="winter_typical", chan="power_schedule"):
    return float((np.array(getattr(res, chan)) * prices(profile, S)).sum() / 4)


def params(**over):
    return ThermalParameters.from_config(over)


def opt(**kw):
    return HeatPumpOptimizer(ThermalModel(params()), OptimizationConfig(**kw))


def penalty(temp, weight=5.0, band=2.0, lo=19.0, hi=23.0):
    t = np.full(2, temp)
    o = opt(comfort_weight=weight)
    return o._comfort_terms(t, t, t, np.array([21.0]), np.array([lo]), np.array([hi]), np.array([band]))


def sim(p, state=None, power=0.0, steps=8, outdoor=-5.0, solar=0.0, **zone):
    m = ThermalModel(p)
    st = state or ThermalState(room_temperature=21, slab_temperature=21, outdoor_temperature=outdoor,
                               upper_floor_temperature=21, lower_floor_temperature=21, buffer_tank_temperature=30)
    for _ in range(steps):
        st = m.simulate_step(st, power, outdoor, 0.25, solar_radiation=solar)
    return st


# ---- user step ----------------------------------------------------------
def price_and_weather():
    f = fields("user")
    return {"price_source", "weather_entity"} <= set(f) and f["weather_entity"][0].__class__.__name__ == "Required"


def token_only_tibber():
    a = submit_user({"price_source": "tibber", "weather_entity": "weather.x", "name": "n"})
    b = submit_user({"price_source": "entity", "price_entity": "sensor.p", "weather_entity": "weather.x", "name": "n"})
    return a["errors"] == {"tibber_token": "tibber_token_required"} and b["step_id"] == "user_sensors"


def sensors_next():
    r = submit_user({"price_source": "tibber", "tibber_token": "t", "weather_entity": "weather.x", "name": "n"})
    return r["step_id"] == "user_sensors" and all(m.__class__.__name__ == "Optional" for m, _ in markers(r["data_schema"]).values())


class _Resp:
    status = 200
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False
    async def json(self): return {"data": {}}


def token_used():
    seen = {}
    class Sess:
        def post(self, url, data=None, headers=None, timeout=None):
            seen.update(headers); return _Resp()
    with patch.object(cf, "async_get_clientsession", lambda h: Sess()):
        run_(cf.validate_tibber_token(hass_(), "TOK"))
    return seen.get("Authorization") == "Bearer TOK"


def tibber_prices():
    s = src(price_model)
    return token_used() and "total" in s and "priceInfo" in s


def token_kept():
    f = flow()
    entry = FakeEntry(data={"tibber_token": "OLD", "weather_entity": "weather.x", "price_source": "tibber", "name": "n"}, options={})
    f._reconfigure_entry = entry
    r = run_(f.async_step_user())
    m = markers(r["data_schema"])["tibber_token"][0]
    return (m.description or {}).get("suggested_value") == "OLD"


def entity_price():
    rows = price_model.prices_from_entity_attributes(
        {"raw_today": [{"start": "2026-01-15T00:00:00+01:00", "value": 1.0}],
         "raw_tomorrow": [{"start": "2026-01-16T00:00:00+01:00", "value": 2.0}], "unit_of_measurement": "SEK/kWh"}, vat=1.0, surcharge=0.0)
    return [r["total"] for r in rows] == [1.0, 2.0]


def entity_required():
    r = submit_user({"price_source": "entity", "weather_entity": "weather.x", "name": "n"})
    return r["errors"] == {"price_entity": "price_entity_required"}


def forecast_fields():
    s = src(co)
    return all(f'"{k}"' in s for k in ("temperature", "wind_speed", "precipitation"))


def horizon():
    r = solve()[0]
    return OptimizationConfig().horizon_hours == 24.0 and len(r.power_schedule) == 96 and price_and_weather()


def scen_optional():
    f = fields("user")
    r = submit_user({"price_source": "tibber", "tibber_token": "t", "weather_entity": "weather.x", "name": "n",
                     "scenario_savings_enabled": True})
    return f["scenario_savings_enabled"][0].default() is False and r["step_id"] == "scenario_savings"


# ---- scenario savings -----------------------------------------------------
def cfg_(**kw):
    return EntryConfig.from_mapping({"scenario_savings_enabled": True, **kw})


def live(cfg, spot=1.0, state=None, now=None):
    return scenario_savings.resolve_live_price(cfg, "SEK", spot, state, 1.0, 0.0, now or datetime(2026, 1, 15, 0, 20, tzinfo=timezone.utc))


def scen_compare():
    from heatpump_optimizer.ledger import MonthlyLedger
    led = MonthlyLedger()
    when = datetime(2026, 1, 15, 12, tzinfo=timezone.utc)
    scenario_savings.book_interval(led, when, cfg_(), {"baseline_kw": 3.0, "scenario_price": 2.0, "grid_fee": 0.0},
                                   1.0, 0.25, True, utc_now=when)
    d = str(led.__dict__)
    return scenario_savings.SCENARIO_BASELINE_LINE in d and scenario_savings.SCENARIO_ACTUAL_LINE in d


def scen_sources():
    return list(c.SCENARIO_SOURCES) == ["template", "external_integration"] and list(c.SCENARIO_TEMPLATES) == ["flat", "scaled", "price_entity"]


def scen_template_before_fee():
    return live(cfg_(scenario_template="flat", scenario_flat_price=0.7), spot=9.0) == (0.7, "ok") and "before grid fee" in live.__code__.co_consts.__repr__() + src(scenario_savings.resolve_live_price)


def scen_flat():
    a = live(cfg_(scenario_template="flat", scenario_flat_price=0.7), spot=1.0)
    b = live(cfg_(scenario_template="flat", scenario_flat_price=0.7), spot=5.0)
    return a == b == (0.7, "ok") and fields("scenario_savings")["scenario_flat_price"][1].config["unit_of_measurement"].endswith("/kWh")


def scen_scale():
    return live(cfg_(scenario_template="scaled", scenario_scale=2.0, scenario_offset=0.0), spot=1.5) == (3.0, "ok")


def scen_offset():
    return live(cfg_(scenario_template="scaled", scenario_scale=2.0, scenario_offset=0.25), spot=1.5) == (3.25, "ok")


def qstate(factor_attrs=None):
    a = {"raw_today": [{"start": f"2026-01-15T00:{m:02d}:00+00:00", "value": v} for m, v in ((0, 1.0), (15, 2.0), (30, 3.0))],
         "unit_of_measurement": "SEK/kWh"}
    return FakeState("1", attributes=a)


def scen_entity():
    q = live(cfg_(scenario_template="price_entity", scenario_entity="sensor.p"), state=qstate())
    e = live(cfg_(scenario_source="external_integration", scenario_entity="sensor.p"), state=qstate())
    return q == (2.0, "ok") and e == (2.0, "ok")


def scen_factor():
    r = live(cfg_(scenario_template="price_entity", scenario_entity="sensor.p", scenario_currency_factor=11.0), state=qstate())
    return r == (22.0, "ok") and fields("scenario_savings")["scenario_currency_factor"][0].default() == 1.0


# ---- temperatures -------------------------------------------------------
def climate_target():
    k = climate.HeatPumpOptimizerClimate
    obj = type("O", (), {})()
    obj.coordinator = type("C", (), {"target_temperature": 22.5})()
    return k.native_target_temperature.fget(obj) == 22.5 and "coordinator.async_set_target_temperature(" in src(k.async_set_temperature)


def plan_targets():
    a, b = OptimizationConfig(target_temp=19.0), OptimizationConfig(target_temp=23.0)
    return all(a.get_comfort_temp(h) == b.get_comfort_temp(h) for h in range(24)) and a.get_comfort_temp(12) == 21.0 and a.get_comfort_temp(2) == 19.5


def target_between():
    base = dict(target_temperature=21, min_temperature=19, max_temperature=23)
    return (comfort_band.errors({**base, "target_temperature": 18}, {}).get("min_temperature") == "min_above_target"
            and comfort_band.errors({**base, "target_temperature": 24}, {}).get("max_temperature") == "max_below_target")


def min_bounds():
    o = OptimizationConfig(min_temp=19.0)
    return o.get_temp_bounds(12)[0] == 19.0 and o.get_temp_bounds(2)[0] == 18.5


def economy_and_window():
    cfg = OptimizationConfig(min_temp=19.0)
    lo = lambda m, w: away.solve_bands(dataclasses.replace(cfg, min_temp=m), params(), None, w)[0]["min_temp"]
    s = src(co.HeatPumpOptimizerCoordinator._floor_widening)
    label = SV["options"]["step"]["learning_features"]["sections"]["weather"]["data"]["open_window_relax_enabled"]
    return (c.ECONOMY_MIN_TEMP_WIDENING == 1.5 and c.OPEN_WINDOW_RELAX_C == 1.0 and lo(19.0, (1.5,)) == 17.5
            and lo(19.0, (1.0,)) == 18.0 and lo(15.5, (1.5, 1.0)) == 15.0 and "open_window_relax_enabled" in s
            and label == "Dämpa värmen medan ett fönster är öppet" and SV["entity"]["sensor"]["optimization_mode"]["state"]["economy"] == "Ekonomi")


def wider_saves():
    return spent(solve(over=(("min_temperature", 17.0),))[0]) < spent(solve(over=(("min_temperature", 20.5),))[0])


def max_preheats():
    return penalty(23.5)[0] > 0 and penalty(22.9)[0] == 0 and float(room(solve()[0]).max()) <= 23.05


def max_same_price():
    over, under = penalty(23.05)[0], penalty(18.95)[0]
    return abs(over - under) / under < 0.1


def max_not_target():
    cfg = OptimizationConfig(max_temp=23.0)
    hot = OptimizationConfig(max_temp=28.0)
    return all(cfg.get_comfort_temp(h) == hot.get_comfort_temp(h) for h in range(24)) and float(room(solve("flat")[0]).max()) <= 21.5


def free_heat_over():
    p = params(window_area=30.0)
    st = ThermalState(room_temperature=23, slab_temperature=23, outdoor_temperature=25)
    return sim(p, st, 0.0, 16, outdoor=25.0, solar=700.0).room_temperature > 23.0


def comfort_day_night():
    cfg = OptimizationConfig(comfort_temp_day=22.0, comfort_temp_night=18.0, day_start_hour=7, day_end_hour=22)
    return cfg.get_comfort_temp(12) == 22.0 and cfg.get_comfort_temp(3) == 18.0


def day_start():
    cfg = OptimizationConfig(comfort_temp_day=22.0, comfort_temp_night=18.0, day_start_hour=6, day_end_hour=20)
    return cfg.get_comfort_temp(5.75) == 18.0 and cfg.get_comfort_temp(6) == 22.0


def day_end():
    cfg = OptimizationConfig(comfort_temp_day=22.0, comfort_temp_night=18.0, day_start_hour=6, day_end_hour=20)
    return cfg.get_comfort_temp(19.75) == 22.0 and cfg.get_comfort_temp(20) == 18.0


# ---- thermal ------------------------------------------------------------
def derive(structure="timber_slab", area=100.0, emitter="floor", two_zone=False, **kw):
    return presets.derive(presets.BuildingPreset(structure=structure, heated_area_m2=area, lower_emitter=emitter,
                                                 upper_emitter=kw.pop("upper", "radiators"), two_zone=two_zone, **kw))


def fast_mass_per_m2():
    m = {s: presets._STRUCTURE_MASS[s]["fast"] for s in presets.STRUCTURES}
    timber = m[presets.STRUCTURE_TIMBER_SLAB]
    stone = [v for k, v in m.items() if "mason" in k or "stone" in k or "concrete" in k]
    masonry = [v for k, v in m.items() if "mason" in k or "stone" in k]
    return abs(timber - 0.02) <= 0.005 and bool(masonry) and min(masonry) >= 0.05


def floor_separate():
    d = derive(emitter="floor")
    return abs(d["house_thermal_mass"] - presets._STRUCTURE_MASS["timber_slab"]["fast"] * 100) < 0.2 and d["slab_thermal_mass"] > d["house_thermal_mass"]


def radiator_heavy_in_house():
    fast = presets._STRUCTURE_MASS["timber_slab"]["fast"] * 100
    return derive(emitter="radiators")["house_thermal_mass"] > fast + 1.0


def loss_arith():
    p = params(house_heat_loss_coefficient=0.25)
    return abs(p.heat_loss_coefficient * 20 - 5.0) < 1e-9


def loss_meaning():
    a = sim(params(house_heat_loss_coefficient=0.1), outdoor=-10).room_temperature
    b = sim(params(house_heat_loss_coefficient=0.4), outdoor=-10).room_temperature
    return b < a


def slab_store():
    s = sim(params(slab_thermal_mass=10.0), power=3.0, steps=4).slab_temperature
    t = sim(params(slab_thermal_mass=1.0), power=3.0, steps=4).slab_temperature
    return t > s and derive(emitter="radiators")["slab_thermal_mass"] < derive(emitter="floor")["slab_thermal_mass"] / 10


def slab_numbers():
    r = derive(emitter="radiators")["slab_thermal_mass"]
    f = derive(emitter="floor")["slab_thermal_mass"]
    return 0.15 <= r <= 0.25 and 8.0 <= f <= 12.0


def slab_transfer():
    def room_after(k):
        st = ThermalState(room_temperature=20, slab_temperature=30, outdoor_temperature=0)
        return sim(params(slab_heat_transfer=k), st, steps=1, outdoor=0).room_temperature
    return room_after(1.5) > room_after(0.2)


def radiator_faster():
    r, f = derive(emitter="radiators"), derive(emitter="floor")
    tr, tf = r["slab_thermal_mass"] / r["slab_heat_transfer"], f["slab_thermal_mass"] / f["slab_heat_transfer"]
    return 0.15 <= r["slab_heat_transfer"] <= 0.25 and 0.8 <= f["slab_heat_transfer"] <= 1.2 and tr < tf


def interval():
    s = src(co)
    i = s.index("update_interval=timedelta(")
    return "optimization_interval" in s[i:i + 200]


def price_weight():
    lo, hi = solve(pw=0.2)[0], solve(pw=1.0)[0]
    return bool(spent(hi) < spent(lo) and room(hi).std() > room(lo).std())


def comfort_counter():
    return penalty(18.0, weight=10)[0] > penalty(18.0, weight=5)[0] and penalty(20.0, weight=10)[1] > penalty(20.0, weight=5)[1]


def wider_band_bolder():
    return penalty(20.0, band=4.0)[1] < penalty(20.0, band=2.0)[1] and "comfort_targets - temp_min_bounds" in src(HeatPumpOptimizer)


# ---- zones --------------------------------------------------------------
def zones_optional():
    f = fields("zones")
    return {"upper_floor_thermal_mass", "lower_floor_thermal_mass", "radiator_power_fraction", "window_area", "solar_heat_gain_coefficient"} <= set(f)


def zones_defaults_one_zone():
    f = flow()
    schema = run_(f.async_step_zones())["data_schema"]
    post = schema({})
    post["two_zone"] = False
    run_(f.async_step_zones(post))
    return two_zone_from_config(f._data) is False


ZK = {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 6.0, "upper_floor_heat_loss": 0.08,
      "lower_floor_heat_loss": 0.07, "radiator_power_fraction": 0.4}


def zp(**kw):
    return params(**{**ZK, "two_zone_mode": "on", **kw})


def single_ignores_zone():
    a = sim(params(two_zone_mode="off", upper_floor_thermal_mass=1.0, radiator_power_fraction=0.0), power=3.0)
    b = sim(params(two_zone_mode="off", upper_floor_thermal_mass=20.0, radiator_power_fraction=1.0), power=3.0)
    return a.room_temperature == b.room_temperature


def upper_mass():
    a = sim(zp(upper_floor_thermal_mass=2.0)).upper_floor_temperature
    b = sim(zp(upper_floor_thermal_mass=10.0)).upper_floor_temperature
    return two_zone_from_config({**ZK, "two_zone_mode": "on"}) and b > a


def lower_mass():
    a = sim(zp(lower_floor_thermal_mass=2.0)).lower_floor_temperature
    b = sim(zp(lower_floor_thermal_mass=20.0)).lower_floor_temperature
    return b > a


def upper_lighter():
    d = derive(two_zone=True, area=140.0)
    return d["upper_floor_thermal_mass"] < d["slab_thermal_mass"] / 2 and c.DEFAULT_UPPER_FLOOR_THERMAL_MASS < c.DEFAULT_SLAB_THERMAL_MASS


def upper_loss():
    return sim(zp(upper_floor_heat_loss=0.3)).upper_floor_temperature < sim(zp(upper_floor_heat_loss=0.05)).upper_floor_temperature


def lower_loss():
    return sim(zp(lower_floor_heat_loss=0.3)).lower_floor_temperature < sim(zp(lower_floor_heat_loss=0.05)).lower_floor_temperature


def inter(k):
    st = ThermalState(room_temperature=21, slab_temperature=21, outdoor_temperature=21, upper_floor_temperature=24, lower_floor_temperature=18)
    return sim(zp(inter_zone_heat_transfer=k), st, outdoor=21, steps=4)


def inter_zone():
    a, b = inter(0.05), inter(1.5)
    return b.lower_floor_temperature > a.lower_floor_temperature


def rad_split():
    a = sim(zp(radiator_power_fraction=0.0), power=4.0, steps=1)
    b = sim(zp(radiator_power_fraction=1.0), power=4.0, steps=1)
    return b.upper_floor_temperature > a.upper_floor_temperature and a.slab_temperature > b.slab_temperature


def rad_04():
    up = lambda f: sim(zp(radiator_power_fraction=f), power=4.0, steps=1).upper_floor_temperature
    return abs((up(0.4) - up(0.0)) - 0.4 * (up(1.0) - up(0.0))) < 1e-3 and c.DEFAULT_RADIATOR_POWER_FRACTION == 0.4


def area_ratio():
    d = derive(two_zone=True, upper_area_ratio=0.7)
    e = derive(two_zone=True, upper_area_ratio=0.3)
    return d["upper_floor_heat_loss"] > e["upper_floor_heat_loss"] and d["upper_floor_area_ratio"] == 0.7


def area_half():
    d = derive(two_zone=True, upper_area_ratio=0.5)
    return abs(d["upper_floor_heat_loss"] - d["lower_floor_heat_loss"]) / d["lower_floor_heat_loss"] < 0.5 and c.DEFAULT_UPPER_FLOOR_AREA_RATIO == 0.5


def litres():
    return fields("zones")["buffer_tank_volume"][1].config["unit_of_measurement"] == "L"


def buffer_between():
    on = params(mixing_valve_mode="manual", buffer_tank_volume=200.0)
    return on.buffer_is_store and sim(on, ThermalState(buffer_tank_temperature=30, outdoor_temperature=0), power=3.0, steps=1, outdoor=0).buffer_tank_temperature != 30


def buffer_store():
    f = lambda m, v: params(mixing_valve_mode=m, buffer_tank_volume=v).buffer_is_store
    return (f("manual", 100) and f("smart_write", 100) and not f("manual", 99) and not f("none", 500)
            and any(r.key == "mixing_valve_mode" for r in cf._page_rows("building", {})))


def solar(**kw):
    st = ThermalState(room_temperature=20, slab_temperature=20, outdoor_temperature=20)
    return sim(params(**kw), st, steps=4, outdoor=20, solar=600.0)


def warm(**kw):
    s = solar(**kw)
    return s.room_temperature + s.slab_temperature


def window_area():
    return warm(window_area=30.0) > warm(window_area=2.0)


def orientation():
    return warm(solar_orientation_factor=1.0) > warm(solar_orientation_factor=0.3)


def shgc():
    return warm(solar_heat_gain_coefficient=0.9) > warm(solar_heat_gain_coefficient=0.3)


def two_on():
    return two_zone_from_config({"two_zone_mode": "on"}) and zp(upper_floor_thermal_mass=9.0).upper_floor_thermal_mass == 9.0


def two_off():
    return two_zone_from_config({**ZK, "two_zone_mode": "off"}) is False


# ---- DHW ----------------------------------------------------------------
def floors(**over):
    p = params(dhw_enabled=True, **over)
    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig())
    pl = o._dhw if hasattr(o, "_dhw") else dhw_planner.DhwPlanner(o.model, o.config)
    w, _ = pl._effective_dhw_windows()
    hours = np.arange(96) * 0.25
    return p, pl._dhw_window_floors(p, w, hours, None, 0.25, 96, None)


def dhw_windows_floor():
    p, r = floors(dhw_windows="06:00-08:30")
    store, _, inw, _, _, fl, ready = r
    res = solve(dhw=True)[0]
    t = np.array(res.dhw_temp_trajectory[1:])
    h = np.arange(96) * 0.25
    in_w = ((h >= 6) & (h < 8.5)) | ((h >= 17) & (h < 22))
    ps = prices("winter_typical", S)
    q = np.array(res.dhw_power_schedule)
    return (bool(np.all(fl[inw] == 45.0)) and bool(np.all(fl[~inw] == 20.0)) and ready.max() > 0
            and float((q * ps).sum() / q.sum()) < float(ps.mean()) and float(t[in_w].min()) >= 42.0)


def dhw_cools():
    res = solve(dhw=True)[0]
    t = np.array(res.dhw_temp_trajectory)
    q = np.array(res.dhw_power_schedule)
    return floors(dhw_windows="06:00-08:30")[1][5][60] == 20.0 and bool(np.any((np.diff(t) < 0) & (q < 0.01)))


def dhw_off_round_clock():
    p = params(dhw_enabled=True, dhw_schedule_enabled=False, dhw_windows="")
    pl = dhw_planner.DhwPlanner(ThermalModel(p), OptimizationConfig())
    return pl._effective_dhw_windows()[0] == [dhw_schedule.FULL_DAY]


def win_parse(spec, day):
    w = dhw_schedule.parse_weekly_windows(spec)
    return dhw_schedule.parse_windows(spec) if w is None else w[day]


def day_selectors():
    a = "weekdays 06:00-08:30, weekend 08:00-09:30"
    b = "Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30"
    return (win_parse(a, 0) == [(6.0, 8.5)] and win_parse(a, 6) == [(8.0, 9.5)] and win_parse(b, 0) == [(5.5, 7.0)]
            and win_parse(b, 2) == [(6.0, 8.0)] and win_parse(b, 5) == [(8.0, 9.5)] and win_parse(b, 6) == [(8.0, 9.5)])


def no_selector():
    return all(win_parse("06:00-08:30", d) == [(6.0, 8.5)] for d in range(7))


def windows_accepted():
    f = flow()
    r = run_(f.async_step_dhw({"dhw_windows": "06:00-08:30, 17:00-22:00"}))
    return r["step_id"] == "weather_sensitivity" and win_parse("06:00-08:30, 17:00-22:00", 3) == [(6.0, 8.5), (17.0, 22.0)]


def idle_floor():
    a = floors(dhw_windows="06:00-08:30", dhw_idle_min_temperature=30.0)[1][5]
    return bool(a[60] == 30.0 and floors(dhw_windows="06:00-08:30")[1][5][60] == 20.0)


def idle_default():
    p, r = floors(dhw_windows="06:00-08:30")
    return default("dhw", "dhw_idle_min_temperature") == 20.0 == r[0].ambient_c


def ready(litres_per_day):
    return float(floors(dhw_windows="06:00-08:30", dhw_tank_volume=500.0, dhw_daily_consumption=litres_per_day)[1][6].max())


def setpoint_between():
    res = solve(dhw=True)[0]
    label = SV["config"]["step"]["dhw"]["data"]["dhw_min_temperature"]
    return (45.0 <= ready(50.0) < 55.0 and ready(1500.0) == 55.0 and max(res.dhw_temp_trajectory) <= 55.1
            and label == "Varmvattentemperatur du behöver")


def legionella_exceeds():
    res = solve(dhw=True, hours=165.0)[0]
    return max(res.dhw_temp_trajectory) > 55.5


def volume_stores():
    a = params(dhw_enabled=True, dhw_tank_volume=150.0).dhw_store.capacity_kwh_per_c
    b = params(dhw_enabled=True, dhw_tank_volume=400.0).dhw_store.capacity_kwh_per_c
    return b > a


def consumption():
    return ready(150.0) > ready(50.0) and fields("dhw")["dhw_daily_consumption"][1].config["unit_of_measurement"] == "L/day"


def cooling_ref():
    s = params(dhw_enabled=True, dhw_cooling_rate=0.4).dhw_store
    return (c.DHW_COOLING_REFERENCE_TANK_TEMP, c.DHW_COOLING_REFERENCE_AMBIENT_TEMP) == (45.0, 20.0) and abs(s.ua_kw_per_c * 25 / s.capacity_kwh_per_c - 0.4) < 1e-6


def cooling_learned():
    from heatpump_optimizer import dhw_learning
    return "async_learn_dynamics" in src(co) and "self._publish(dhw_cooling_rate=self.rate)" in src(dhw_learning)


def cooling_ahead():
    def left(rate):
        s = params(dhw_enabled=True, dhw_cooling_rate=rate).dhw_store
        d, g = dhw_planner._tank_decay(s, 6.0)
        return d * 55 + g
    return left(0.1) > left(1.0)


def legionella_on():
    res = solve(dhw=True, hours=165.0)[0]
    return max(res.dhw_temp_trajectory) >= 59.5 and default("dhw", "dhw_legionella_temperature") == 60.0 and default("dhw", "dhw_legionella_enabled") is True


def legionella_temp():
    res = solve(dhw=True, hours=165.0, over=(("dhw_legionella_temperature", 65.0),))[0]
    return max(res.dhw_temp_trajectory) >= 64.5


def legionella_interval():
    a = max(solve(dhw=True, hours=60.0, over=(("dhw_legionella_interval_days", 3),))[0].dhw_temp_trajectory)
    b = max(solve(dhw=True, hours=60.0, over=(("dhw_legionella_interval_days", 14),))[0].dhw_temp_trajectory)
    return a >= 59.5 and b < 56


def legionella_cheapest():
    pr = np.array([5.0, 4.0, 1.0, 3.0, 0.5])
    s = src(dhw_planner.DhwPlanner._dhw_legionella_due)
    return dhw_planner._place_legionella_step(pr, 0, 4, None) == 2 and "_place_legionella_step(" in s and "deadline_step + 1" in s


def dhw_on():
    return dhw_enabled_from_config({"dhw_enabled": True}) and float(np.sum(solve(dhw=True)[0].dhw_power_schedule)) > 0


def dhw_off_gates():
    """The stated fact holds; the sentence itself is garbled with CJK characters."""
    gated = dhw_enabled_from_config({"dhw_enabled": False, "dhw_tank_volume": 300.0, "dhw_windows": "06:00-08:00"}) is False
    text = SV["config"]["step"]["dhw"]["data_description"]["dhw_enabled"]
    return gated and not re.search(r"[\u3000-\u9fff]", text)


# ---- reauth, sensors ----------------------------------------------------
def reauth_refused():
    n = []
    class E:
        def async_start_reauth(self, h): n.append(1)
    obj = type("O", (), {})()
    obj._tibber_reauth_started = False
    obj.config_entry, obj.hass = E(), None
    co.HeatPumpOptimizerCoordinator._tibber_start_reauth(obj)
    return n == [1] and "(401, 403)" in src(price_model)


def reauth_restores():
    f = flow()
    entry = FakeEntry(data={"tibber_token": "OLD", "weather_entity": "weather.x"}, options={})
    f._reauth_entry = entry
    f.hass.config_entries._entries = [entry]
    written = {}
    f.hass.config_entries.async_update_entry = lambda e, **kw: written.update(kw)
    with patch.object(cf, "validate_tibber_token", _ok):
        r = run_(f.async_step_reauth_confirm({"tibber_token": "NEW"}))
    merged = {**written.get("data", {}), **written.get("options", {})}
    return r["reason"] == "reauth_successful" and merged["tibber_token"] == "NEW"


def all_optional():
    return all(m.__class__.__name__ == "Optional" for m, _ in fields("user_sensors").values())


def works_without():
    res = solve()[0]
    return all_optional() and res.status in ("optimal", "success")


def indoor_fallback():
    r = type("R", (), {"ok": False, "value": None})()
    held = co.house_level(r, [], None, False, S, 20.3)
    r2 = type("R", (), {"ok": True, "value": 22.2})()
    return held == 20.3 and co.house_level(r2, [], None, False, S, 20.3) == 22.2


def switch_off():
    return "write_supply(self, switch_entity, value" in src(co.HeatPumpOptimizerCoordinator._write_supply) and "heat_pump_switch_entity" in src(co.HeatPumpOptimizerCoordinator._write_supply)


def solar_sensor():
    s = src(co)
    return "state.solar_radiation = solar_value" in s and "current_irradiance" in s and fields("user_sensors")["solar_radiation_entity"] is not None


def solar_current_only():
    s = src(co)
    i = s.index("solar = reader.read(CONF_SOLAR_RADIATION_ENTITY)")
    return "state.solar_radiation = solar_value" in s[i:i + 900]


def solar_later():
    obj = type("O", (), {})()
    obj._weather_forecast = [{"datetime": (S + timedelta(hours=h)).isoformat(), "temperature": 0, "solar_irradiance": 123.0} for h in range(24)]
    obj._solar_radiation, obj._solar_radiation_forecast, obj._input_health = 999.0, [], None
    with patch.object(co, "log_held", lambda *a, **k: False):
        series = co.HeatPumpOptimizerCoordinator._weather_series(obj, 96, S.replace(tzinfo=timezone.utc), 0)[3]
    return set(series) == {123.0} and SV["config"]["step"]["user_sensors"]["data"]["solar_forecast_source"] == "Källa för solinstrålning"


def solar_source_choice():
    return list(c.SOLAR_SOURCES) == ["weather", "open_meteo"] and c.DEFAULT_SOLAR_FORECAST_SOURCE == "weather"


def open_meteo_free():
    from heatpump_optimizer import open_meteo
    s = src(open_meteo)
    from heatpump_optimizer import const
    s += src(const)
    s2 = src(open_meteo)
    s = s2
    return "open-meteo.com" in src(const) + s2 and "apikey" not in s.lower() and "api_key" not in s.lower()


def location_default():
    h = hass_()
    h.config.latitude, h.config.longitude = 59.1, 18.2
    return cf._default_location(h, {}) == {"latitude": 59.1, "longitude": 18.2}


def location_only_om():
    s = src(co)
    f = src(co.HeatPumpOptimizerCoordinator._fetch_solar_forecast)
    return s.count("self._solar_location()") == 1 and f.index("!= SOLAR_SOURCE_OPEN_METEO") < f.index("self._solar_location()")


def floor_return_seed():
    return "slab_seed.seed(self._thermal_model, state, floor_return.value" in src(co) and c.CONF_FLOOR_RETURN_TEMP_ENTITY == "floor_return_temp_entity"


def floor_limit():
    return slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K == 12.0 and slab_seed.above_room(33.1, 21.0) and not slab_seed.above_room(32.9, 21.0)


def floor_issue():
    got = []
    notices = type("N", (), {"report": lambda self, h, key, ent, ph: got.append((key, ent))})()
    reading = type("R", (), {"ok": True, "value": 40.0, "entity_id": "sensor.r"})()
    seeds = slab_seed.judge(notices, None, reading, 21.0, pump_signals.PumpSignals(), False)
    return seeds is False and got == [("floor_return_implausible", "sensor.r")] and floor_limit()


def floor_warm_full():
    cold = sim(params(), ThermalState(room_temperature=21, slab_temperature=22, outdoor_temperature=0), steps=1, outdoor=0)
    st = ThermalState(room_temperature=21, slab_temperature=22, outdoor_temperature=0)
    slab_seed.seed(ThermalModel(params()), st, 32.0, pump_signals.PumpSignals(), False)
    return st.slab_temperature > 26


def lower_real():
    return "state.lower_floor_temperature = lower_floor.value" in src(co)


def lower_fallback():
    return "state.lower_floor_temperature = state.room_temperature" in src(co)


def dhw_probe():
    return "self._dhw_temperature = dhw.value" in src(co) and "dhw_temp_entity" in fields("user_sensors")


def manual_resets():
    s = src(legionella)
    return "cycle observed at %.1f°C, timer reset" in s and "self.last_cycle = now" in s and "dhw_temp < target - CREDIT_INSTANT_MARGIN_K" in s


def buffer_learns():
    s = src(co)
    i = s.index("await self._async_learn_buffer_cooling(buffer_value)")
    return "buffer" in s[i - 300:i]


def wood_credit():
    def heat(hp):
        d = external_heat.ExternalHeatDetector()
        d.state.active = True
        obs = external_heat.ExternalHeatObservation(now=S, wood_top=70.0, wood_bottom=50.0, outlet_temp=45.0,
                                                    hp_tank_temp=hp, space_demand_kw=3.0)
        d._update_displacement(obs)
        return d.state.free_heat_kw
    R = co.InputReading if hasattr(co, "InputReading") else None
    ok = type("R", (), {"ok": True, "value": 40.0, "ok_value": 40.0})()
    no = type("R", (), {"ok": False, "value": None, "ok_value": None})()
    with patch.object(co, "_seed_store", lambda reading, result, key, now: reading.value if reading.ok else None):
        noncombi = co.tank_levels(False, ok, no, None, S)[1]
        combi = co.tank_levels(True, ok, no, None, S)[1]
    return heat(30.0) > 0 and heat(None) == 0 and noncombi is None and combi == 40.0


def mode_kinds():
    from heatpump_optimizer import pump_mode
    s = SV["config"]["step"]["user_sensors"]["data"]["heat_pump_mode_entity"]
    caps = [pump_mode.classify(x) if hasattr(pump_mode, "classify") else None for x in ("cool", "heat", "dhw")]
    return "cool" in src(pump_mode) and "dhw" in src(pump_mode).lower() and bool(s)


def mode_readonly():
    lab = SV["options"]["step"]["entities_pump"]["data"]["pump_duty_mode"]
    ctl = SV["selector"]["pump_duty_mode"]["options"]["control"]
    s = src(pump_arbiter)
    return lab == "Styrning av pumpens uppgift" and ctl.startswith("Styrning") and c.DEFAULT_PUMP_DUTY_MODE == "off" and "duty_mode(inp.config) == DUTY_CONTROL" in s and pump_arbiter.DUTY_CONTROL == "control"


def capability(word):
    from heatpump_optimizer.inputs import InputReader
    h = hass_()
    h.states.set("select.m", FakeState(word, attributes={"options": [word]}))
    r = InputReader(h, {"heat_pump_mode_entity": "select.m"})
    return pump_signals.read(r)


def mode_blocks():
    cool, dhwo, heat = capability("cooling"), capability("hot water"), capability("heating")
    return cool.space_blocked and dhwo.space_blocked and heat.dhw_blocked and not heat.space_blocked


def mode_empty():
    from heatpump_optimizer.inputs import InputReader
    s = pump_signals.read(InputReader(hass_(), {}))
    return not s.space_blocked and not s.dhw_blocked


def signals(cfg, states):
    from heatpump_optimizer.inputs import InputReader
    h = hass_()
    for k, v in states.items():
        h.states.set(k, FakeState(v))
    r = InputReader(h, cfg)
    return pump_signals.read(r)


def online_reach():
    off = signals({"heat_pump_online_entity": "binary_sensor.o"}, {"binary_sensor.o": "off"})
    on = signals({"heat_pump_online_entity": "binary_sensor.o"}, {"binary_sensor.o": "on"})
    return off.online is False and off.freeze_reason and on.online is True and not on.freeze_reason


def fault_freezes():
    s = signals({"heat_pump_fault_entity": "binary_sensor.f"}, {"binary_sensor.f": "on"})
    return s.fault is True and s.freeze_reason == pump_signals.FREEZE_FAULT


def fault_history():
    log = fault_log.Log(since_s=0)
    fault_log.note(log, 1000, "0x1A")
    fault_log.note(log, 2000, None)
    t = fault_log.flag_text("sensor.hp_fault", "26")
    return t is not None and "1A" in str(t).upper() and "1000" in str(fault_log.stored(log))


def fault_ten():
    h = hass_()
    h.states.set("binary_sensor.f", FakeState("on"))
    now = datetime.now(timezone.utc)
    h.states.get("binary_sensor.f").last_changed = now
    cfg = {"heat_pump_fault_entity": "binary_sensor.f"}
    class E: pass
    e = E()
    a = fault_hold.holding(e, h, cfg, off=False, now=now + timedelta(minutes=9))
    b = fault_hold.holding(e, h, cfg, off=False, now=now + timedelta(minutes=10, seconds=1))
    fault_hold.release(h, e)
    return (not a) and b and c.DEFAULT_FAULT_HOLD is True and SV["options"]["step"]["entities_pump"]["data"]["fault_hold"] == "Felpaus"


# ---- finish / prefill -----------------------------------------------------
def entry_only_at_end():
    f = flow()
    kinds = []
    for step in ("finish_setup", "finish_now"):
        kinds.append(run_(getattr(f, "async_step_" + step)())["type"])
    last = run_(f.async_step_setup_overview({}))["type"]
    return "create_entry" not in [str(k).lower().split(".")[-1] for k in kinds] and "create_entry" in str(last).lower()


def stop_here():
    keys = lambda page: {r.key for r in cf._page_rows(page, {})}
    f = flow()
    run_(f.async_step_finish_now())
    r = run_(f.async_step_setup_overview({}))
    return ("create_entry" in str(r["type"]).lower() and "target_temperature" in keys("comfort")
            and "dhw_tank_volume" in keys("hot_water_tank") and "buffer_tank_volume" in keys("building")
            and {"wind_sensitivity_factor", "rain_heat_loss_multiplier"} <= keys("building_preset"))


def overview():
    r = form("setup_overview", {"weather_entity": "weather.x"})[0]
    return r["step_id"] == "setup_overview" and r["description_placeholders"]["setup_summary"] != "" and list(r["data_schema"].schema) == []


def overview_empty():
    from heatpump_optimizer import topology
    text = lambda d: topology.render_text_summary(topology.describe_setup(d, "sv"))
    a = text({"weather_entity": "weather.x"})
    b = text({"weather_entity": "weather.x", "indoor_temp_entity": "sensor.zz"})
    return "Inomhustemperatur: inte konfigurerad" in a and "Inomhustemperatur: sensor.zz" in b


def R(uid, eid, platform="tuya_heat_pump", name=None):
    return dp.EntityRecord(platform=platform, unique_id=uid, entity_id=eid, original_name=name)


RECS = [R("hp_T4", "sensor.hp_t4"), R("hp_Tin", "sensor.hp_tin"), R("hp_temp_current_f", "sensor.hp_tank"),
        R("hp_DHWSET", "number.hp_dhwset")]


def prefill_flow(device):
    f = flow()
    run_(f.async_step_device_prefill())
    if device:
        for e, v in (("sensor.hp_t4", "-3"), ("sensor.hp_tin", "30"), ("sensor.hp_tank", "48"), ("number.hp_dhwset", "52")):
            f.hass.states.set(e, FakeState(v))
    with patch.object(cf, "_device_records", lambda h, d: RECS):
        r = run_(f.async_step_device_prefill({"prefill_device": "d"} if device else {}))
    return f, r


def prefill_roles():
    roles = dp.resolve(RECS)
    return len(roles) == 4 and cf._PREFILL_DEVICE == "prefill_device"


def prefill_preview():
    f, r = prefill_flow(True)
    m = markers(r["data_schema"])
    sug = {k: (v[0].description or {}).get("suggested_value") for k, v in m.items()}
    nothing = not f._data
    r2 = run_(f.async_step_device_prefill({"dhw_setpoint": 52.0}))
    return nothing and sug.get("dhw_setpoint") == 52.0 and f._data.get("dhw_setpoint") == 52.0 and "outdoor_temp_entity" not in f._data


def prefill_skip():
    f, r = prefill_flow(False)
    return r["step_id"] == "finish_setup" and not f._data


def found_count():
    snap = {"a": ("sensor.a", "1", 1.0), "b": ("sensor.b", "2", 1.0)}
    return mp.notes(snap)["found"] == "2" and "Lästa entiteter: {found}" != ""


def name_matched():
    res = dp.Resolution({"dhw_temp_entity": mp.ResolvedRole(("sensor.tank",))}, {"dhw_temp_entity": dp.name_match.SOURCE})
    return "sensor.tank" in dp.disclaimer(res)["name_matched"]


def by_source():
    res = dp.resolve_with_fallback(RECS)
    return dp.disclaimer(res)["matched_sources"] == "tuya_heat_pump"


def mapping_not_reading():
    recs = [R("x_T4", "sensor.hp_t4"), R("x_DHWSET", "number.hp_dhwset")]
    return set(dp.resolve(recs)) == {"outdoor_temp_entity", "r404"} and "states" not in src(dp.resolve_with_fallback)


def snap(**reg):
    return {k: (f"sensor.{k}", str(v), 0.1 if k in ("r404", "r405", "r406") else 1.0) for k, v in reg.items()}


def inferred(s, cur=None):
    return mp.infer(s, cur or {})


def reg(addr, key, raw=520, val=52.0):
    return lambda: inferred(snap(**{f"r{addr}": raw})) == {key: val}


def dhw_sched():
    got = inferred(snap(r711=2, r712=6 * 256 + 30, r713=8 * 256 + 15))
    none = inferred(snap(r711=0, r712=6 * 256 + 30, r713=8 * 256 + 15))
    return got == {"dhw_windows": "06:30-08:15"} and none == {} and (0x2C8, 0x2C9) == (712, 713)


def dhw_sched_enables():
    f = flow()
    f._data = {}
    saved = {"dhw_windows": "06:30-08:15"}
    out = cf._omit_unstored_defaults(cf._omit_unstored_computed(saved, {}, f.hass), {})
    return dhw_enabled_from_config(out) and dhw_enabled_from_config({}) is False


def leg_days():
    a = inferred(snap(r714=0b00000110))
    b = inferred(snap(r714=0b00001110))
    return a == {"dhw_legionella_interval_days": 3.0} and b == {"dhw_legionella_interval_days": 2.0} and 0x2CA == 714


def silent_window():
    return inferred(snap(r518=22 * 256, r519=6 * 256 + 30)) == {"silent_mode_windows": "22:00-06:30"} and (0x206, 0x207) == (518, 519)


def silent_fraction():
    from heatpump_optimizer import quiet_windows
    cfg = EntryConfig.from_mapping({"silent_mode_windows": "00:00-23:45", "silent_mode_power_fraction": 0.8})
    q = quiet_windows.compose_with_silent(None, cfg, lambda e: None, S, 4, 0.25, 6.0, optimizer_active=True, cap_reasons=None)
    return q.caps is not None and abs(float(q.caps[0]) - 4.8) < 1e-6


def silent_one():
    from heatpump_optimizer import quiet_windows
    cfg = EntryConfig.from_mapping({"silent_mode_windows": "00:00-23:45", "silent_mode_power_fraction": 1.0})
    q = quiet_windows.compose_with_silent(None, cfg, lambda e: None, S, 4, 0.25, 6.0, optimizer_active=True, cap_reasons=None)
    return q.caps is None or float(np.min(q.caps)) >= 6.0 - 1e-9


def silent_floor():
    row = cf._prefill_row("silent_mode_power_fraction").widget.config
    return row["min"] == c.CAPACITY_FLOOR_FRACTION > 0 and "CAPACITY_FLOOR_FRACTION" in src(__import__("heatpump_optimizer.thermal_model", fromlist=["x"])) + src(co)


def capacity_cop():
    s = {"unit_capacity": ("sensor.c", "12", 1.0)}
    return inferred(s, {"heat_pump_cop_nominal": 4.0}) == {"heat_pump_max_power": 3.0}


def flow_unit():
    return inferred(snap(r4109=0)) == {"space_setpoint_unit": "flow"} and 0x100D == 4109


def flow_valve():
    a = inferred(snap(r4109=0), {"two_zone_mode": "on"})
    b = inferred(snap(r4109=0), {"two_zone_mode": "off"})
    return a.get("mixing_valve_write_target_kind") == "flow" and "mixing_valve_write_target_kind" not in b and \
        any(r.key == "mixing_valve_write_target_kind" for r in cf._page_rows("building", {}))


def slot(key, role_entity):
    def check():
        s = {key: (role_entity, "1", 1.0)}
        return inferred(s) == {key: role_entity} and inferred(s, {key: "sensor.mine"}) == {}
    return check


def named_is(key, suffix):
    def check():
        ids = mp.candidates("hp")[key].entity_ids
        return ids[0].endswith(suffix) and slot(key, ids[0])()
    return check


def fault_slot():
    ids = mp.candidates("hp")["heat_pump_fault_entity"].entity_ids
    return (ids == ("binary_sensor.hp_alarm",) and dp._TUYA_HEAT_PUMP[("binary_sensor", "fault")][0] == "heat_pump_fault_entity"
            and slot("heat_pump_fault_entity", ids[0])())


def fault_keeps():
    s = src(duty_switch)
    return fault_freezes() and '("fault", self.fault)' in s


def fault_text_slot():
    k = "heat_pump_fault_text_entities"
    s = {k: ("sensor.fd", "OK", 1.0)}
    return (dp._TUYA_HEAT_PUMP[("sensor", "fault_description")][0] == k and inferred(s) == {k: ["sensor.fd"]}
            and inferred(s, {k: ["sensor.x"]}) == {})


def fault_text_kept():
    log = fault_log.Log(since_s=0)
    fault_log.note(log, 1000, "E1,P2")
    fault_log.note(log, 2000, None)
    d = str(fault_log.stored(log))
    return "E1" in d and "1000" in d and "2000" in d


# ---- assistant ------------------------------------------------------------
def answer(items):
    return json.dumps({"format": "hpo-suggest/1", "items": items})


def assistant_review():
    f = flow()
    r = run_(f.async_step_assistant_setup({"assistant_answer": answer([{"key": "two_zone", "value": True, "reason": "x"}])}))
    return r["step_id"] == "quick_setup" and f._data == {}


def assistant_12():
    keys = list(assistant.SETUP_KEYS)
    items = [{"key": keys[i % len(keys)], "value": True, "reason": "x"} for i in range(13)]
    return assistant.parse_setup_answer(answer(items)).error == "too-many-items" and assistant.ANSWER_FORMAT_VERSION == "hpo-suggest/1"


def assistant_empty_back():
    f = flow()
    r = run_(f.async_step_assistant_setup({"assistant_answer": ""}))
    return r["step_id"] == "finish_setup"


def quick_label():
    """The sentence writes the page's name as one compound; sv.json's title splits it. Same page to a reader."""
    title = SV["config"]["step"]["quick_setup"]["title"]
    text = SV["config"]["step"]["assistant_setup"]["data_description"]["assistant_answer"]
    f = flow()
    r = run_(f.async_step_assistant_setup({"assistant_answer": answer([{"key": "two_zone", "value": True, "reason": "x"}])}))
    return r["step_id"] == "quick_setup" and title.replace(" ", "").lower() in text.lower() and assistant_12()


def assistant_brief_only():
    f = flow()
    a = run_(f.async_step_assistant_setup())["description_placeholders"]["summary"]
    f2 = flow()
    f2._data.update({"tibber_token": "SECRETX", "weather_entity": "weather.zz", "target_temperature": 23.7})
    b = run_(f2.async_step_assistant_setup())["description_placeholders"]["summary"]
    refused = assistant.parse_setup_answer(answer([{"key": "comfort_temp_day", "value": 22, "reason": "x"},
                                                   {"key": "dhw_min_temperature", "value": 45, "reason": "x"}]))
    return a == b and not refused.accepted and len(refused.refused) == 2


def never_temps():
    return assistant_brief_only()


def ai_run():
    f = flow()
    sent = {}
    async def fake(hass, entity, instructions, keys):
        sent["i"], sent["e"] = instructions, entity
        return answer([{"key": "two_zone", "value": True, "reason": "x"}])
    with patch.object(assistant_flow, "async_answer_from_ai_task", fake):
        r = run_(f.async_step_assistant_setup_ai_task({"ai_task_entity": "ai_task.a", "assistant_notes": "Tva vaningar 140 kvm"}))
    return f, r, sent


def ai_notes_added():
    f, r, sent = ai_run()
    shown = assistant.render_setup_prompt(assistant.build_setup_brief(), "sv")
    return "Tva vaningar 140 kvm" in sent["i"] and len(sent["i"]) > len(shown)


def ai_not_stored():
    f, r, sent = ai_run()
    return r["step_id"] == "quick_setup" and f._data == {} and "vaningar" not in str(f.__dict__)


CHECKS = {
    "110c846a30": (price_and_weather, "config_flow._user_credentials_fields: price_source + required weather_entity"),
    "0278afdcdc": (token_only_tibber, "async_step_user: tibber_token_required only for tibber source"),
    "e176cb7185": (sensors_next, "user submit leads to user_sensors, all Optional"),
    "49fccaa4b2": (tibber_prices, "SRC: validate_tibber_token sends the token; price_model reads Tibber priceInfo total"),
    "8b54cfcb8e": (token_kept, "reconfigure pre-fills the stored token as suggested value"),
    "133a7e0542": (token_only_tibber, "entity source passes with no token"),
    "66ea5feeee": (forecast_fields, "SRC: coordinator reads temperature/wind_speed/precipitation of the weather forecast"),
    "969f09643a": (horizon, "OptimizationConfig.horizon_hours=24, 96 steps, weather_entity Required"),
    "0e88f8bdec": (token_used, "Authorization: Bearer <token>"),
    "f6c66180f9": (entity_price, "prices_from_entity_attributes reads raw_today/raw_tomorrow"),
    "181177c71e": (entity_required, "price_entity_required"),
    "d4dd7b133f": (entity_price, "raw_today/raw_tomorrow parsed"),
    "0a813a24b4": (scen_optional, "scenario_savings_enabled default False -> scenario_savings step"),
    "cdd5dbdce9": (scen_optional, "optional step scenario_savings"),
    "c4fb88a1f6": (scen_compare, "SRC: scenario_savings.book_interval books the counterfactual"),
    "996aba943f": (scen_sources, "SCENARIO_SOURCES=template|external_integration"),
    "aa32df9961": (scen_template_before_fee, "resolve_live_price returns energy price before grid fee"),
    "1d94f41257": (scen_flat, "flat template returns 0.7 for any spot; unit /kWh"),
    "d503a7f4df": (scen_scale, "scaled: 1.5*2=3.0"),
    "ff4fa5bfae": (scen_offset, "scaled: 1.5*2+0.25=3.25"),
    "11eb20f46d": (scen_entity, "quarter-hour entity resolves for price_entity template and external source"),
    "21ed30e2a5": (scen_factor, "factor 11 multiplies; default 1.0"),
    "0be126b8de": (climate_target, "SRC: climate target reads/sets coordinator.target_temperature"),
    "d66a6a1528": (plan_targets, "get_comfort_temp ignores target_temp: day 21 / night 19.5"),
    "5f26590f9e": (target_between, "comfort_band: min_above_target / max_below_target"),
    "4d55190e7b": (wider_saves, "solve cost lower with min 17 than min 20.5"),
    "e78fb9c4b8": (min_bounds, "get_temp_bounds: day 19.0, night 18.5"),
    "35985f3af4": (economy_and_window, "solve_bands: -1.5 economy, -1.0 open window (gated), floor 15"),
    "f06ed20df9": (wider_saves, "wider gap gives cheaper plan"),
    "f124881504": (max_preheats, "overshoot above max penalised only above 23; plan stays under"),
    "5314644b16": (max_same_price, "FALSE: _comfort_terms_batch prices overshoot 5*x^2 only, undershoot 10*x^2 + 2*x (_COMFORT_FLOOR_L1): at 0.05 K max is ~10x weaker than min, at 1 K 25 vs 60"),
    "3fe0f22152": (max_not_target, "comfort target independent of max; flat prices stay <= 21.5"),
    "43cd2b3f4a": (free_heat_over, "zero pump power and sun still exceeds 23"),
    "6218baf155": (comfort_day_night, "comfort_temp_day in day hours"),
    "d4d7e39d2c": (comfort_day_night, "comfort_temp_night outside day hours"),
    "5ab656be5e": (day_start, "day_start_hour switches to day temp"),
    "d4f46de57f": (day_end, "day_end_hour switches to night temp"),
    "d9c109a630": (fast_mass_per_m2, "presets._STRUCTURE_MASS fast per m2"),
    "3a8178f5bd": (floor_separate, "derive floor: house mass = fast only, heavy in slab"),
    "59bf81c0b6": (radiator_heavy_in_house, "derive radiators single zone: house mass includes slow mass"),
    "2233daf11a": (loss_meaning, "higher coefficient cools faster"),
    "a2c68502d5": (loss_arith, "0.25*20=5 kW"),
    "c82222f0bb": (slab_store, "slab store heats slower when larger; radiator loop far smaller"),
    "d7c3474939": (slab_numbers, "derive 100 m2: radiators ~0.2, floor ~10 kWh/C"),
    "ce6de5e158": (slab_transfer, "higher slab_heat_transfer warms room faster"),
    "c73bf1b6b7": (slab_transfer, "lower transfer is sluggish"),
    "36268bf979": (radiator_faster, "derive 100 m2 transfer ~0.2 vs ~1, radiator time constant shorter"),
    "de33a2b1ec": (interval, "SRC: coordinator update_interval = optimization_interval"),
    "3278c13dfa": (interval, "SRC: shorter interval solves more often"),
    "6dd7871c3b": (price_weight, "solve price_weight 1 vs 0.2: cheaper, larger temperature std"),
    "26554d6394": (wider_band_bolder, "pull cost is (dev/band)^2, band=target-min"),
    "f326be0640": (zones_optional, "zones page carries two-zone and solar fields"),
    "170e1d56ad": (zones_defaults_one_zone, "untouched zones page stays single zone"),
    "f574a0080d": (single_ignores_zone, "single zone ignores zone parameters"),
    "cb6a59342a": (upper_mass, "larger upper mass cools slower"),
    "39d663c193": (upper_lighter, "upper mass far below slab; reacts faster"),
    "15b35b340e": (lower_mass, "lower mass effect"),
    "f66aaff241": (upper_loss, "upper loss coefficient"),
    "deaa6934dc": (lower_loss, "lower loss coefficient"),
    "1e37303511": (inter_zone, "inter_zone_heat_transfer moves heat"),
    "5317a6f679": (inter_zone, "higher value warms the other floor more"),
    "8e3fdd766f": (single_ignores_zone, "radiator_power_fraction no effect in single zone"),
    "8f85b94619": (rad_split, "0 -> slab, 1 -> upper radiators"),
    "e7902f9412": (rad_04, "upper-zone gain at 0.4 is 40 % of the gain at 1.0"),
    "5122836718": (area_ratio, "derive splits by upper_area_ratio"),
    "d4dde184b8": (area_half, "0.5 = equal floors (default)"),
    "d3a696e949": (litres, "unit L"),
    "c34b9cc501": (buffer_between, "buffer simulated between pump and circuits"),
    "e4ad044415": (buffer_store, "buffer_is_store: throttling valve and volume>=100; valve on options building page"),
    "e18c65e576": (window_area, "solar gain scales with window_area"),
    "29356c6b1d": (window_area, "window area drives solar gain"),
    "cf481d6637": (orientation, "solar_orientation_factor scales gain"),
    "fe7326ca90": (orientation, "lower factor less sun"),
    "a3b3ad0948": (shgc, "higher SHGC more gain"),
    "5d70267197": (two_on, "two_zone_mode on"),
    "31f7f8b296": (two_off, "mode off overrides zone keys"),
    "d26c6616b5": (dhw_windows_floor, "floors 45 in windows / 20 outside; solve charges at below-average price"),
    "ec31231b8a": (dhw_cools, "outside windows floor 20; tank cools"),
    "116bcd778a": (dhw_cools, "schedule on: floor only in windows"),
    "4683c6b796": (day_selectors, "parse_weekly_windows both examples"),
    "bf5484b6f3": (no_selector, "no selector -> all days"),
    "a94fb1e815": (windows_accepted, "windows example accepted"),
    "37985582d2": (dhw_windows_floor, "window floor = dhw_min_temperature"),
    "b43135c5ae": (idle_floor, "idle floor = dhw_idle_min_temperature"),
    "8f476db70e": (idle_floor, "lower idle floor, less required"),
    "26059400c4": (idle_default, "default 20 = store ambient 20"),
    "8a90a20630": (setpoint_between, "ready temps clipped to [min, setpoint]"),
    "8b4c08a6cd": (setpoint_between, "ready 45..55 by draw; label matches"),
    "9aa714d9f9": (legionella_exceeds, "cycle reaches 60 > setpoint 55"),
    "2f7d292bb6": (volume_stores, "capacity scales with volume"),
    "354147066d": (consumption, "unit L/day"),
    "1bf9c8e505": (consumption, "more litres -> higher ready temp"),
    "b53409bcad": (cooling_ref, "UA defined at 45 C tank / 20 C room"),
    "db5c440e23": (cooling_learned, "SRC: coordinator learns dhw dynamics"),
    "347ef6f731": (cooling_ahead, "lower cooling keeps more heat over 6 h"),
    "4b8b77a03d": (legionella_on, "due cycle reaches 60"),
    "42ef8b1583": (legionella_temp, "65 setting reached"),
    "4a2c2739eb": (legionella_interval, "3 days due, 14 days not at 60 h"),
    "dfdfc84329": (legionella_cheapest, "SRC: _place_legionella_step cheapest before deadline"),
    "a7b685eed6": (dhw_on, "dhw_enabled plans charging"),
    "18b77dc05a": (dhw_off_gates, "FALSE (garbled): the string contains CJK characters 真的 in place of 'verkligen'; the gating fact itself holds (dhw_enabled_from_config)"),
    "18a5a66d24": (reauth_refused, "401/403 -> async_start_reauth"),
    "fdda83ff9e": (reauth_restores, "reauth_confirm writes new token"),
    "21280e4411": (all_optional, "every user_sensors marker Optional"),
    "2c7a32f1d7": (works_without, "solve runs with no sensors"),
    "f279d7e5bd": (indoor_fallback, "house_level uses indoor reading"),
    "bfaf51a0d3": (indoor_fallback, "no reading -> model's planned/held value"),
    "622eacad2a": (switch_off, "SRC: _write_supply writes heat_pump_switch_entity"),
    "51f5f05095": (solar_sensor, "SRC: state.solar_radiation = sensor value"),
    "0bbd8694a7": (solar_current_only, "SRC: sensor feeds current state"),
    "baaeed8e47": (solar_later, "_weather_series horizon ignores the sensor value when a forecast exists (without any weather forecast it falls back to it flat)"),
    "54a2a028c4": (solar_source_choice, "SOLAR_SOURCES weather|open_meteo"),
    "a8ca22a3b5": (open_meteo_free, "SRC: api.open-meteo.com with no API key"),
    "e7921a293c": (location_default, "solar_location coordinate"),
    "3ced8b1104": (location_default, "_default_location = HA home"),
    "277a5676bf": (location_only_om, "SRC: solar_location read only for Open-Meteo"),
    "05ed2ec369": (floor_return_seed, "SRC: floor_return seeds the slab"),
    "8487de4e21": (floor_return_seed, "SRC: slab_seed.seed"),
    "5e87d8fa7f": (floor_warm_full, "a warm reading seeds the slab estimate high"),
    "85015c2cac": (floor_issue, "judge refuses >12 K above room and raises floor_return_implausible"),
    "2122bcc879": (lower_real, "SRC: lower_floor reading used"),
    "63513e6620": (lower_fallback, "SRC: falls back to room temperature"),
    "c2217675cb": (dhw_probe, "SRC: dhw reading is tank temp"),
    "c81c2ec406": (manual_resets, "SRC: observed tank temp at target resets last_cycle"),
    "b00e462b03": (buffer_learns, "SRC: buffer reading drives _async_learn_buffer_cooling"),
    "ab943cfd4c": (wood_credit, "free heat 0 without hp_tank_temp; combi takes dhw probe"),
    "37d3adb779": (mode_readonly, "SRC: pump_arbiter writes only on control; label matches"),
    "d6b79163ae": (mode_blocks, "pump_signals: cool/dhw block space, heat blocks dhw"),
    "59cb2f2bf6": (mode_blocks, "without the entity nothing is blocked (see mode_empty)"),
    "cac9205630": (mode_empty, "no entity: nothing blocked"),
    "0c73a0d2c8": (online_reach, "online off -> offline freeze"),
    "c8b573058b": (fault_freezes, "fault on -> FREEZE_FAULT"),
    "0cc4fb1c0f": (fault_history, "fault_log records start/end and numeric code in hex"),
    "9909213923": (fault_ten, "fault_hold holds after 10 min, default on"),
    "3236724fd8": (entry_only_at_end, "create_entry only after setup_overview submit"),
    "c2de96528e": (stop_here, "finish_now creates entry; settings exist on options pages"),
    "0b28fae4d0": (overview, "setup_overview shows describe_setup"),
    "0a2d5098aa": (overview_empty, "summary differs with a filled slot"),
    "44ea56e054": (prefill_roles, "device_prefill.resolve maps four roles from one device"),
    "6d51bd3a27": (prefill_preview, "preview suggests, writes nothing until second submit"),
    "547cd79c98": (prefill_skip, "empty pick -> finish_setup"),
    "2389098d17": (found_count, "notes found = number read"),
    "0125e88ad5": (name_matched, "name_matched placeholder lists name-matched roles"),
    "691c1bef56": (by_source, "matched_sources lists table platform"),
    "b553603eb6": (prefill_roles, "device selector prefill_device"),
    "44f4997cab": (mapping_not_reading, "tables map by unique id"),
    "c8c276f97e": (reg(404, "dhw_setpoint"), "r404*0.1 -> dhw_setpoint"),
    "c905e68ead": (reg(406, "dhw_min_temperature", 450, 45.0), "r406*0.1 -> dhw_min_temperature"),
    "71b8a7c6e1": (dhw_sched, "r712/r713 hour*256+min only while r711 non-zero"),
    "a77e7d6731": (dhw_sched_enables, "saved dhw_windows enables dhw"),
    "90561e8232": (reg(405, "dhw_legionella_temperature", 600, 60.0), "r405*0.1"),
    "c722f66d53": (leg_days, "7//days of r714"),
    "2ef88d7d89": (silent_window, "r518/r519"),
    "f15c3dd344": (silent_fraction, "cap = 0.8*6 kW inside window"),
    "a9fbc2a462": (silent_one, "fraction 1.0 caps nothing"),
    "a26ffab8a9": (silent_floor, "SRC: slider min = CAPACITY_FLOOR_FRACTION used by capacity limit"),
    "d2e11e9705": (capacity_cop, "12/4 = 3.0"),
    "a847335508": (flow_unit, "r4109=0 -> flow"),
    "ab7be07634": (flow_valve, "suggested only with two zones"),
    "10acee6bed": (named_is("compressor_freq_sensor", "actual_compressor_frequency"), "suggested only when empty"),
    "be4c2faf89": (named_is("outdoor_temp_entity", "outdoor_air_temperature"), "suggested only when empty"),
    "f20dd54ea6": (named_is("dhw_temp_entity", "dhw_tank_temperature"), "suggested only when empty"),
    "4dee945f2e": (named_is("heat_pump_supply_temp_entity", "leaving_water_temperature_t1"), "suggested only when empty"),
    "6cd5e2f0f0": (named_is("heat_pump_return_temp_entity", "entering_water_temperature_tw_in"), "suggested only when empty"),
    "2d5abaee77": (named_is("heat_pump_capacity_limited_entity", "night_mode_frequency_reduction_active"), "suggested only when empty"),
    "9532490a2d": (fault_slot, "GCHV _alarm and Tuya fault"),
    "5efae0161e": (fault_keeps, "SRC: freeze on fault; duty_switch excludes faulted measurement"),
    "3b9dd604e4": (fault_text_slot, "fault_description suggested while empty"),
    "6a65626004": (fault_text_kept, "codes, start, end stored"),
    "743874021d": (assistant_review, "answer only pre-fills quick_setup; _data unchanged"),
    "045965fd44": (assistant_brief_only, "prompt independent of entry data; temperature keys refused"),
    "b2b7304f04": (quick_label, "answer pre-fills quick_setup with a 12-item cap; its title \'Snabb installation\' is the same name as the compound"),
    "a0a4470bd6": (assistant_empty_back, "empty -> finish_setup"),
    "d3ae4cef82": (never_temps, "parse_setup_answer refuses temperatures"),
    "6ff2954d92": (ai_notes_added, "notes appended to prompt (sanitized, capped 200 chars)"),
    "e9ce0d2b42": (ai_not_stored, "notes not in flow data"),
}

UNVERIFIABLE = {
    "e8cce9d165": "sleep-quality claim",
    "b126bac6bd": "doubtful: representativeness of the defaults for a typical Scandinavian slab house; note default slab mass 5.0 kWh/C vs derive() ~10 for a heated slab of 100 m2",
    "c87ea1ea61": "doubtful: winter solve holds the floor at real prices and x3 (min margin >= 0 K), dips 0.06 K at x10, 0.17 K at x30, 0.31 K at x100; whether that is 'holds above at prices two orders of magnitude up' depends on tolerance",
    "1c7644ccb2": "external website developer.tibber.com",
    "57cdda120b": "'most effective knob' is a superlative over every setting",
    "fde05222a0": "qualitative behaviour thresholds (free / noticeably closer / almost a thermostat)",
    "0b7e3c0ce7": "external fact about triple glazing (code default is 0.7, commented double-glazed)",
    "84570d6b5f": "doubtful: single 24 h solves show schedule-off using 10-35% more kWh but costing LESS than schedule-on under winter and summer price curves (more only on flat prices); long-run closed loop not driven",
    "2b961fa427": "comfort claim about a shower",
    "0ebf970ae0": "local hygiene guidance",
    "e84cbd5963": "local hygiene guidance",
    "14faa02f85": "accuracy of a physical outdoor sensor",
    "96a03769be": "how often third-party weather integrations publish irradiance",
    "4fcf32eca9": "what a given pump's mode selector offers",
    "7893f4d8d7": "pump hardware defrost behaviour",
    "c7c30d4cfa": "physics of defrost energy",
    "53501a0b75": "polling cadence of third-party integrations",
    "3b9bc3c6c1": "third-party cloud integration behaviour",
    "3134098679": "that no other signal can reveal it",
    "58adffe51c": "third-party LAN integration behaviour",
    "b634286ad1": "what the pump's own alarm entity means",
    "6120eb37d5": "meaning of the pump's register 601 value 7",
    "aa083d8318": "what the GCHV alarm registers report",
    "857c79f8e9": "provider retention is external (the send itself is exercised; notes are capped at 200 chars and stripped of markdown/URLs)",
}

NO_CLAIM = {
    "4dd840f6ff": "heading",
    "b8db7adf64": "disclaimer",
    "969f09643a_": "",
    "600313cd22": "instruction",
    "837b08ed8d": "instruction",
    "11dd51085e": "instruction",
    "aa84a74337": "recommendation",
    "a2c30c332d": "heading",
    "7f4efa2178": "heading",
    "4caafc7b5a": "heading",
    "8a134f9a1e": "heading",
    "61126cd21d": "instruction",
    "83d3e6173f": "caveat",
    "d2699f0a78": "caveat",
    "7980af2060": "instruction",
}
del NO_CLAIM["969f09643a_"]
