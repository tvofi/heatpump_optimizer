"""Executed checks of the sv.json service descriptions (part 6)."""
import asyncio, copy, dataclasses, inspect, json, logging, math, types
from datetime import datetime, timedelta, UTC
from pathlib import Path

import numpy as np
import voluptuous as vol
from harness import FakeBus, FakeHass, FakeState, FakeEntry, ha_setup_entry
import heatpump_optimizer as integ
from heatpump_optimizer import (accuracy, assistant, assistant_flow, away, boost, comfort_band, const, coordinator as co,
    config_flow, debugger, diagnosis, entry_config, manual_plan, mixing_valve, off_restore, optimizer as opt_mod, presets,
    process_plant, quiet_windows, services, setup_slots, snapshots, thermal_model as tm, topology, valve_store, whatif, wood_fuel)
from homeassistant.util import dt as dt_util
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

logging.disable(logging.CRITICAL)
PKG = Path(inspect.getfile(integ)).parent
SV = json.loads((PKG / "translations/sv.json").read_text(encoding="utf-8"))
CARD = (PKG / "www/heatpump-optimizer-card.js").read_text(encoding="utf-8")
LOOP = asyncio.new_event_loop()
run = LOOP.run_until_complete
P = tm.ThermalParameters
T0 = datetime(2026, 1, 12, 12, 0, tzinfo=UTC)
H = timedelta(hours=1)


def memo(fn):
    box = {}
    def get(*a):
        if a not in box:
            box[a] = fn(*a)
        return box[a]
    return get


class Bus(FakeBus):
    def async_fire(self, *args, **kwargs):
        return None


class Hass(FakeHass):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.bus = Bus()

    def async_create_task(self, coro, name=None, eager_start=True):
        return asyncio.get_running_loop().create_task(coro)


class Entry(FakeEntry):
    listeners = ()
    def add_update_listener(self, listener):
        self.listeners = (*self.listeners, listener)
        return lambda: None


def make(extra=None, states=None, entry_id="e1", prices=True):
    """A real coordinator on a FakeHass, set up through async_setup_entry."""
    async def go():
        h = Hass()
        h.states.set("sensor.indoor", FakeState("21"))
        h.states.set("sensor.outdoor", FakeState("-5"))
        day = dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0)
        if prices:
            h.states.set("sensor.prices", FakeState("1", attributes={"raw_today": [
                {"start": (day + timedelta(hours=i)).isoformat(), "value": 0.3 + 0.5 * (i % 6)} for i in range(72)]}))
        for k, v in (states or {}).items():
            h.states.set(k, v)
        e = Entry(data={"price_source": "entity", "price_entity": "sensor.prices",
                        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
                        const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 200,
                        **(extra or {})}, entry_id=entry_id)
        assert await ha_setup_entry(integ, h, e)
        return h, e, e.runtime_data
    return run(go())


shared = memo(lambda: make())


def call(h, name, data=None):
    return run(h.services.async_call(const.DOMAIN, name, data or {}, blocking=True))


def refused(h, name, data):
    """The translation key / "schema" of a refusal, else None."""
    try:
        call(h, name, data)
    except (ServiceValidationError, HomeAssistantError) as err:
        return getattr(err, "translation_key", None) or "error"
    except vol.Invalid:
        return "schema"
    return None


def light(extra=None, entry_id="l1"):
    """Services registered over an entry with no coordinator (entry-writing handlers)."""
    h = Hass()
    services.async_register_services(h)
    e = Entry(data={const.CONF_DHW_ENABLED: True, **(extra or {})}, entry_id=entry_id)
    e.state = services.ConfigEntryState.LOADED
    e.runtime_data = types.SimpleNamespace()
    h.config_entries.entries.append(e)
    return h, e


ADMIN = memo(lambda: _admin())
def _admin():
    h = Hass()
    services.async_register_services(h)
    ha = __import__("homeassistant.helpers.service", fromlist=["x"])
    return {n for n, f in h.services.async_services()[const.DOMAIN].items() if getattr(f, "func", None) is ha._async_admin_handler}


def admin(name):
    return lambda: name in ADMIN()


def reloads_on_write():
    h, e, c = shared()
    assert e.listeners
    e2 = Entry(data=e.data, options={**e.options, "name": "x"}, entry_id=e.entry_id)
    e2.runtime_data = c
    before = len(h.config_entries.reloaded)
    run(e.listeners[0](h, e2))
    return len(h.config_entries.reloaded) == before + 1


def card_calls(service):
    return f'"{service}"' in CARD or f"'{service}'" in CARD or f".{service}" in CARD


# ---------------------------------------------------------------- run_optimization
def _manual_run():
    h, e, c = shared()
    names = ["_fetch_tibber_prices", "_fetch_weather_forecast", "_apply_action"]
    seen = []
    saved = {}
    for n in names:
        saved[n] = getattr(c, n)
        def wrap(n=n):
            async def f(*a, **k):
                seen.append(n)
                return await saved[n](*a, **k)
            return f
        setattr(c, n, wrap())
    data_before = c.data
    before = c._optimization_result
    call(h, "run_optimization")
    for n in names:
        setattr(c, n, saved[n])
    res = c._optimization_result
    assert res is not before and c.data is not data_before, "no new plan"
    return (len(res.power_schedule) * 0.25 == 24 and "_apply_action" in seen and "_fetch_weather_forecast" in seen
            and "_fetch_tibber_prices" in seen
            and "async_optimize_now" in inspect.getsource(__import__("heatpump_optimizer.button", fromlist=["x"]))
            and SV["entity"]["button"]["optimize_now"]["name"] == "Optimera nu")


manual_run = memo(lambda: _manual_run())


def cheapest_plan():
    h, e, c = shared()
    call(h, "run_optimization")
    r = SIM_LOW()
    # True only if no other comfort weight gives a cheaper 24 h schedule than the default plan.
    return r["simulated_cost"] >= r["baseline_cost"] - 0.01


def run_fails():
    h, e, c = make(entry_id="np")
    c._forecast_arrays = lambda now: types.SimpleNamespace(prices=[1, 2, 3])
    a = refused(h, "run_optimization", {})
    h2, e2, c2 = make(entry_id="sf")
    real = co._await_optimize
    async def boom(*x, **k):
        raise RuntimeError("x")
    co._await_optimize = boom
    try:
        b = refused(h2, "run_optimization", {})
    finally:
        co._await_optimize = real
    return a == "run_optimization_no_prices" and b == "run_optimization_solve_failed"


# ---------------------------------------------------------------- away
def away_h():
    h, e, c = shared()
    call(h, "set_away", {"active": False})
    return h, c


FUT = lambda: (dt_util.now() + timedelta(days=3)).replace(microsecond=0).isoformat()


def away_on_off():
    h, c = away_h()
    call(h, "set_away", {"active": True, "return_time": FUT()})
    a = c._away_state.override_active and c._away_state.override_return_iso
    call(h, "set_away", {"return_time": ""})
    b = c._away_state.override_return_iso is None and c._away_state.override_active
    call(h, "set_away", {"active": False})
    return bool(a) and b and not c._away_state.override_active and card_calls("set_away")


def away_needs_field():
    h, c = away_h()
    return refused(h, "set_away", {}) == "schema"


def away_off_clears():
    h, c = away_h()
    call(h, "set_away", {"active": True, "return_time": FUT()})
    call(h, "set_away", {"active": False})
    return c._away_state.override_return_iso is None


def away_omit_active():
    h, c = away_h()
    out = []
    for on in (True, False):
        call(h, "set_away", {"active": on})
        call(h, "set_away", {"return_time": FUT()})
        out.append(c._away_state.override_active is on)
    return all(out)


def away_omit_time():
    h, c = away_h()
    t = FUT()
    call(h, "set_away", {"active": True, "return_time": t})
    kept = c._away_state.override_return_iso
    call(h, "set_away", {"active": True})
    return kept is not None and c._away_state.override_return_iso == kept


def away_time_while_off():
    h, c = away_h()
    call(h, "set_away", {"return_time": FUT()})
    return c._away_state.override_return_iso is not None and not c._away_state.override_active


# ---------------------------------------------------------------- boost / block
def held():
    h, e, c = shared()
    s = boost.held_for(c)
    for ch in boost.CHANNELS:
        s.drop(ch)
    return h, c, s


def mins(s, ch, block=False):
    return s.length_of(ch, block=block).total_seconds() / 60


def boost_verbs():
    h, c, s = held()
    call(h, "set_boost", {"channel": "space", "duration": 60})
    a = mins(s, "space") == 60
    call(h, "set_boost", {"channel": "space", "extend": 30})
    b = mins(s, "space") == 90
    call(h, "set_boost", {"channel": "space", "active": False})
    call(h, "set_boost", {"channel": "dhw", "duration": 60})
    return a and b and "space" not in s.until and "dhw" in s.until


def boost_default():
    h, c, s = held()
    call(h, "set_boost", {"channel": "dhw"})
    from heatpump_optimizer import switch
    h2, c2, s2 = held()
    run(switch.BoostDhwSwitch(c2, c2.entry).async_turn_on())
    return mins(s2, "dhw") == 120 and boost.BOOST_HOURS == 2


def boost_cap():
    h, c, s = held()
    call(h, "set_boost", {"channel": "space", "duration": 480})
    call(h, "set_boost", {"channel": "space", "extend": 480})
    return mins(s, "space") == 480 and refused(h, "set_boost", {"channel": "space", "duration": 481}) == "boost_invalid_duration"


def channels():
    h, c, s = held()
    ok = boost.CHANNELS == ("dhw", "space")
    call(h, "set_boost", {"channel": "dhw"})
    a = set(s.until) == {"dhw"}
    call(h, "set_boost", {"channel": "space"})
    return ok and a and "space" in s.until and refused(h, "set_boost", {"channel": "cooling"}) == "schema"


def all_needs_block():
    h, c, s = held()
    r = refused(h, "set_boost", {"channel": "all"}) == "boost_all_needs_block"
    call(h, "set_boost", {"channel": "all", "block": True})
    return r and set(s.blocked) == {"dhw", "space"}


def two_entries():
    h = Hass()
    services.async_register_services(h)
    def add(i):
        h2, e, c = make(entry_id=i)
        return e, c
    e1, c1 = add("m1")
    e2, c2 = add("m2")
    h.config_entries.entries += [e1, e2]
    return h, c1, c2


TWO = memo(two_entries)


def boost_entry():
    h, c1, c2 = TWO()
    for c in (c1, c2):
        boost.held_for(c).drop("space")
    call(h, "set_boost", {"channel": "space", "entry_id": "m1"})
    one = "space" in boost.held_for(c1).until and "space" not in boost.held_for(c2).until
    boost.held_for(c1).drop("space")
    call(h, "set_boost", {"channel": "space"})
    return one and all("space" in boost.held_for(c).until for c in (c1, c2))


def boost_onoff():
    h, c, s = held()
    call(h, "set_boost", {"channel": "space"})
    a = "space" in s.until
    call(h, "set_boost", {"channel": "space", "active": False})
    return a and "space" not in s.until


def boost_range():
    h, c, s = held()
    ok = all(refused(h, "set_boost", {"channel": "space", "duration": d}) == "boost_invalid_duration" for d in (14, 481))
    for d in (15, 480):
        call(h, "set_boost", {"channel": "space", "duration": d})
        end = s.until["space"]
        ok = ok and mins(s, "space") == d and abs((end - dt_util.now()).total_seconds() / 60 - d) < 1
    return ok


def boost_restart():
    h, c, s = held()
    call(h, "set_boost", {"channel": "space", "duration": 120})
    s.until["space"] -= timedelta(minutes=60)
    call(h, "set_boost", {"channel": "space", "duration": 120})
    return abs((s.until["space"] - dt_util.now()).total_seconds() / 60 - 120) < 1 and mins(s, "space") == 120


def not_both():
    h, c, s = held()
    return refused(h, "set_boost", {"channel": "space", "duration": 60, "extend": 60}) == "schema"


def block_zero():
    h, c, s = held()
    call(h, "set_boost", {"channel": "space", "block": True})
    call(h, "set_boost", {"channel": "dhw", "block": True})
    action = {"power": 3.0, "dhw_power": 2.0, "dhw_heating_active": True, "heat_pump_on": True}
    boost.overlay(action, s, max_power=5, max_temp=23, ecl_max=10)
    return action["power"] == 0 and action["dhw_power"] == 0


def block_lengths():
    h, c, s = held()
    call(h, "set_boost", {"channel": "space", "block": True})
    one = mins(s, "space", True) == 120 and "dhw" not in s.blocked
    single = refused(h, "set_boost", {"channel": "space", "block": True, "duration": 60}) == "block_length_needs_all"
    call(h, "set_boost", {"channel": "all", "block": True, "duration": 240})
    both = mins(s, "space", True) == 240 == mins(s, "dhw", True)
    call(h, "set_boost", {"channel": "all", "block": True, "extend": 60})
    ext = mins(s, "space", True) == 300 == mins(s, "dhw", True)
    rng = all(refused(h, "set_boost", {"channel": "all", "block": True, "duration": d}) == "boost_invalid_duration" for d in (14, 481))
    cooling = boost.supply_link(s, None, cooling=True, switch_on=True, now=dt_util.now()) is False
    return one and single and both and ext and rng and cooling


def block_clear():
    h, c, s = held()
    call(h, "set_boost", {"channel": "all", "block": True})
    a = len(s.blocked) == 2
    call(h, "set_boost", {"channel": "all", "block": True, "active": False})
    return a and not s.blocked


def extend_semantics():
    h, c, s = held()
    call(h, "set_boost", {"channel": "space", "duration": 60})
    start = s.started("space")
    call(h, "set_boost", {"channel": "space", "extend": 45})
    a = mins(s, "space") == 105 and abs((s.started("space") - start).total_seconds()) < 1
    call(h, "set_boost", {"channel": "dhw", "extend": 45})
    b = mins(s, "dhw") == 45
    rng = all(refused(h, "set_boost", {"channel": "space", "extend": d}) == "boost_invalid_duration" for d in (14, 481))
    return a and b and rng


# ---------------------------------------------------------------- set_mode
def set_mode_sets():
    h, e, c = shared()
    call(h, "set_mode", {"mode": "comfort"})
    a = c.mode == "comfort"
    call(h, "set_mode", {"mode": "auto"})
    return a and c.mode == "auto"


def modes_list():
    h, e, c = shared()
    assert set(const.OPERATION_MODES) == {"auto", "comfort", "economy", "boost", "off"}
    rows = {}
    name = next(n for n, f in inspect.getmembers(co.HeatPumpOptimizerCoordinator, inspect.isfunction) if "MODE_COMFORT: {" in inspect.getsource(f))
    for m in ("comfort", "boost", "off"):
        c._mode = m
        rows[m] = getattr(c, name)()
    c._mode = "auto"; a = c._floor_widening()
    c._mode = "economy"; b = c._floor_widening()
    c._mode = "auto"
    pmax = c._thermal_model.params.max_electrical_power
    cfg = c._ctx._opt_config
    bands = away.solve_bands(dataclasses.replace(cfg, min_temp=16.0), c._ctx._thermal_params, c._away_state, (1.5,))[0]
    default = away.solve_bands(cfg, c._ctx._thermal_params, c._away_state, (1.5,))[0]
    return (rows["comfort"]["setpoint"] == cfg.target_temp and rows["comfort"]["price"] is not None
            and rows["boost"]["power"] == pmax and rows["off"]["power"] == 0
            and a == () and b == (1.5,) and const.ECONOMY_MIN_TEMP_WIDENING == 1.5
            and abs(cfg.min_temp - default["min_temp"] - 1.5) < 1e-9 and bands["min_temp"] == 15.0
            and "async_restore" in inspect.getsource(off_restore.async_mode_change))


# ---------------------------------------------------------------- set_thermal_parameters
def tp_updates():
    h, e, c = shared()
    call(h, "set_thermal_parameters", {"window_area": 17.0})
    return c._thermal_params.window_area == 17.0 and e.options["window_area"] == 17.0


def tp_affects_model():
    m = tm.ThermalModel(P())
    st = tm.ThermalState()
    a = m.simulate_step(st, 1.0, -5.0, dt_hours=1.0).room_temperature
    b = tm.ThermalModel(dataclasses.replace(P(), heat_loss_coefficient=P().heat_loss_coefficient * 3)).simulate_step(st, 1.0, -5.0, dt_hours=1.0).room_temperature
    return a != b and tp_updates()


def tp_supports():
    keys = {str(k) for k in services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema}
    return {"house_thermal_mass", "upper_floor_thermal_mass", "lower_floor_thermal_mass", "dhw_tank_volume",
            "wind_sensitivity_factor", "rain_heat_loss_multiplier"} <= keys


def cool(field, value, **kw):
    p = dataclasses.replace(P(), two_zone_enabled=False, **{field: value}, **kw)
    s = tm.ThermalState(room_temperature=21, slab_temperature=21, outdoor_temperature=-10)
    return tm.ThermalModel(p).simulate_step(s, 0.0, -10.0, dt_hours=1.0).room_temperature


def house_mass_slower():
    f = next(f.name for f in dataclasses.fields(P) if f.name in ("house_thermal_mass", "room_thermal_mass"))
    return cool(f, 20.0) > cool(f, 5.0)


def loss_lower_better():
    f = next(f.name for f in dataclasses.fields(P) if f.name in ("heat_loss_coefficient", "house_heat_loss_coefficient"))
    return cool(f, 0.1) > cool(f, 0.4)


def timber_002():
    keys = []
    for st in ("timber_crawlspace", "timber_slab"):
        d = presets.derive(presets.BuildingPreset(structure=st, heated_area_m2=100, lower_emitter="floor"))
        keys.append(d["house_thermal_mass"])
    heavy = presets.derive(presets.BuildingPreset(structure="timber_slab", heated_area_m2=100))
    light_ = presets.derive(presets.BuildingPreset(structure="timber_crawlspace", heated_area_m2=100))
    return keys == [2.0, 2.0] and heavy["slab_thermal_mass"] > light_["slab_thermal_mass"]


def slab_smaller_radiator():
    f = presets.derive(presets.BuildingPreset(lower_emitter="floor", heated_area_m2=100))
    r = presets.derive(presets.BuildingPreset(lower_emitter="radiators", heated_area_m2=100))
    return r["slab_thermal_mass"] < f["slab_thermal_mass"] / 5 and tp_slab_used()


def tp_slab_used():
    h, e, c = shared()
    call(h, "set_thermal_parameters", {"slab_thermal_mass": 7.5, "slab_heat_transfer": 0.9})
    return c._thermal_params.slab_thermal_mass == 7.5 and c._thermal_params.slab_heat_transfer == 0.9


def transfer_fifth():
    f = presets.derive(presets.BuildingPreset(lower_emitter="floor", heated_area_m2=100))
    r = presets.derive(presets.BuildingPreset(lower_emitter="radiators", heated_area_m2=100))
    return abs(r["slab_heat_transfer"] / f["slab_heat_transfer"] - 0.2) < 1e-9


def cop_at_7():
    m = tm.ThermalModel(dataclasses.replace(P(), cop_nominal=3.7))
    return abs(m.compute_cop(7.0) - 3.7) < 0.05


ZONES = memo(lambda: make({"two_zone_mode": "on"}, entry_id="z"))


def zone_mass(upper):
    def f():
        h, e, c = ZONES()
        key = "upper_floor_thermal_mass" if upper else "lower_floor_thermal_mass"
        call(h, "set_thermal_parameters", {key: 9.5})
        p = c._thermal_params
        s = tm.ThermalState(upper_floor_temperature=21, lower_floor_temperature=21, room_temperature=21, slab_temperature=21,
                            outdoor_temperature=-10, buffer_tank_temperature=21)
        def t(v):
            n = tm.ThermalModel(dataclasses.replace(p, **{key: v})).simulate_step(s, 0.0, -10.0, dt_hours=1.0)
            return n.upper_floor_temperature if upper else n.lower_floor_temperature
        return getattr(p, key) == 9.5 and t(20.0) > t(3.0)
    return f


def two_zone_model(**kw):
    return dataclasses.replace(P(), two_zone_enabled=True, **kw)


def inter_zone():
    s = tm.ThermalState(upper_floor_temperature=25, lower_floor_temperature=19, room_temperature=25, slab_temperature=19,
                        outdoor_temperature=5, buffer_tank_temperature=21)
    def gap(k):
        n = tm.ThermalModel(two_zone_model(inter_zone_transfer=k)).simulate_step(s, 0.0, 5.0, dt_hours=0.25)
        return n.upper_floor_temperature - n.lower_floor_temperature
    return gap(2.0) < gap(0.1)


def open_plan():
    # "higher for open plans": higher coefficient couples the floors (same driven model)
    return inter_zone()


def radiator_fraction(frac_one):
    s = tm.ThermalState(upper_floor_temperature=20, lower_floor_temperature=20, room_temperature=20, slab_temperature=20,
                        outdoor_temperature=5, buffer_tank_temperature=20)
    def go(frac, power):
        n = tm.ThermalModel(two_zone_model(radiator_power_fraction=frac)).simulate_step(s, power, 5.0, dt_hours=0.25)
        return n.upper_floor_temperature, n.slab_temperature
    up0 = go(0.0, 2.0)[0] - go(0.0, 0.0)[0]
    slab0 = go(0.0, 2.0)[1] - go(0.0, 0.0)[1]
    up1 = go(1.0, 2.0)[0] - go(1.0, 0.0)[0]
    slab1 = go(1.0, 2.0)[1] - go(1.0, 0.0)[1]
    return abs(up0) < 1e-6 and slab0 > 0 and up1 > 0 and abs(slab1) < 1e-6


def solar_area():
    g = lambda a: tm.ThermalModel(dataclasses.replace(P(), window_area=a)).compute_solar_gain(500)
    return g(20) > 0 and abs(g(20) - 2 * g(10)) < 1e-9


def solar_fraction():
    g = lambda a: tm.ThermalModel(dataclasses.replace(P(), solar_heat_gain_coefficient=a)).compute_solar_gain(500)
    return abs(g(0.8) - 2 * g(0.4)) < 1e-9


def tank_litres():
    c = lambda v: dataclasses.replace(P(), dhw_tank_volume=v).dhw_store.capacity_kwh_per_c
    return abs(c(200) - 200 * 4.186 / 3600) < 0.01


def dhw_setpoint_target():
    h, e, c = shared()
    call(h, "set_thermal_parameters", {"dhw_setpoint": 52})
    return c._thermal_params.dhw_setpoint == 52 and c._thermal_params.dhw_max_temp == 52


def planner(params):
    o = opt_mod.HeatPumpOptimizer(tm.ThermalModel(params), opt_mod.OptimizationConfig())
    return opt_mod.DhwPlanner(o.model, o.config, o._pv_surplus, o._price_known)


def floors(params, windows):
    opt = planner(params)
    hours = np.arange(96) * 0.25
    return opt._dhw_window_floors(params, windows, hours, None, 0.25, 96, None)


def floor_array(out):
    return out[5]  # (store, in_window, raw draws, planner draws, floor temps, ready temps)


def min_in_window():
    p = dataclasses.replace(P(), dhw_min_temp=47.0, dhw_idle_min_temp=20.0)
    f = floor_array(floors(p, [(6.0, 8.0)]))
    return abs(f[28] - p.dhw_store.store_temp_for_tap(47.0)) < 1e-9 and f[48] < f[28]


def idle_min():
    p = dataclasses.replace(P(), dhw_min_temp=47.0, dhw_idle_min_temp=23.0)
    f = floor_array(floors(p, [(6.0, 8.0)]))
    return abs(f[48] - p.dhw_store.store_temp_for_tap(23.0)) < 1e-9


def daily_consumption():
    a = dataclasses.replace(P(), dhw_daily_consumption=100.0)
    b = dataclasses.replace(P(), dhw_daily_consumption=200.0)
    hours = np.arange(96) * 0.25
    x = float(np.sum(tm.ThermalModel(a).dhw_draw_rates(hours))) * 0.25
    y = float(np.sum(tm.ThermalModel(b).dhw_draw_rates(hours))) * 0.25
    return x > 0 and abs(y / x - 2) < 1e-6


def dhw_cooling():
    p = dataclasses.replace(P(), dhw_cooling_rate=0.6, dhw_tank_volume=200.0)
    m = tm.ThermalModel(p)
    st = m.simulate_dhw_step(45.0, 0.0, 3.0, 1.0, draw_power=0.0)
    return abs((45.0 - float(st)) - 0.6) < 0.02 and const.DHW_COOLING_REFERENCE_TANK_TEMP == 45 and const.DHW_COOLING_REFERENCE_AMBIENT_TEMP == 20


def dhw_cooling_seed():
    h, e, c = shared()
    c._dhw_learner.standby.samples = 9
    call(h, "set_thermal_parameters", {"dhw_cooling_rate": 0.7})
    s = c._dhw_learner.standby
    rate = s.rate
    ok = abs(float(rate) - 0.7) < 1e-9 and s.samples == 0
    run(s.async_learn(45.0, 44.8, 1.0))
    return ok and s.samples == 1 and s.rate != 0.7


def buffer_rate():
    p = dataclasses.replace(P(), buffer_cooling_rate=2.0)
    return (abs(p.buffer_tank_heat_loss_coefficient * 25.0 / p.buffer_tank_thermal_mass - 2.0) < 1e-6
            and const.DHW_COOLING_REFERENCE_DELTA == 25)


BUF = memo(lambda: make({const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf"}, entry_id="buf", states={"sensor.buf": FakeState("45")}))


def buffer_seed():
    h, e, c = BUF()
    c._current_action = {"power": 0.0}
    c._buffer_heating_since_sample = False
    c._last_buffer_temp_sample, c._last_buffer_sample_time = 45.0, dt_util.now() - H
    n = c._buffer_cooling_samples
    run(c._async_learn_buffer_cooling(44.0))
    learned = c._buffer_cooling_samples == n + 1
    c._buffer_cooling_samples = 7
    call(h, "set_thermal_parameters", {"buffer_cooling_rate": 2.0})
    return learned and c._thermal_params.buffer_cooling_rate == 2.0 and c._buffer_cooling_samples == 0


def eff_windows(params):
    return planner(params)._effective_dhw_windows()


def schedule_on():
    p = dataclasses.replace(P(), dhw_schedule_enabled=True, dhw_windows=[(6.0, 8.0)])
    w, learned = eff_windows(p)
    f = floor_array(floors(p, w))
    return w == [(6.0, 8.0)] and not learned and f[48] < f[28]


def schedule_off():
    p = dataclasses.replace(P(), dhw_schedule_enabled=False, dhw_windows=[(6.0, 8.0)])
    w, _ = eff_windows(p)
    f = floor_array(floors(p, w))
    return w == [(0.0, 24.0)] and f.min() == f.max()


def windows_csv():
    h, e, c = shared()
    call(h, "set_thermal_parameters", {"dhw_windows": "06:00-08:30, 17:00-22:00"})
    return c._thermal_params.dhw_windows == [(6.0, 8.5), (17.0, 22.0)]


def windows_wrap():
    w = services.parse_windows("22:00-02:00")
    return co.hour_in_windows(23, w) if hasattr(co, "hour_in_windows") else boost.hour_in_windows(23, w) and boost.hour_in_windows(1, w) and not boost.hour_in_windows(12, w)


def windows_empty_learned():
    h, e, c = shared()
    call(h, "set_thermal_parameters", {"dhw_windows": ""})
    p = c._thermal_params
    w, learned = eff_windows(dataclasses.replace(p, dhw_schedule_enabled=True))
    return p.dhw_windows == [] and learned is True


def windows_bad():
    h, e, c = shared()
    before = c._thermal_params.dhw_windows
    r = refused(h, "set_thermal_parameters", {"dhw_windows": "25:00-xx"})
    return bool(r) and r.startswith("windows_") and c._thermal_params.dhw_windows == before


def legionella_heats():
    on = dataclasses.replace(P(), dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_legionella_interval_days=7.0)
    off = dataclasses.replace(on, dhw_legionella_enabled=False)
    return due(on, 160.0) is True and due(off, 160.0) is False


def due(params, since):
    opt = planner(params)
    n = 96
    h = types.SimpleNamespace(initial_state=tm.ThermalState(dhw_temperature=50, dhw_hours_since_legionella=since),
                              n_steps=n, dt=0.25, outdoor_temps=np.full(n, 0.0), humidity=None)
    d = opt._dhw_legionella_due(h, params=params, hours_mod=np.arange(n) * 0.25 % 24, draw_rates=np.zeros(n),
                                ready_temps=np.zeros(n), p_dhw_run=3.0, dhw_prices=1.0 + np.arange(n)[::-1] * 0.01)
    return d[0]


def legionella_interval():
    p = dataclasses.replace(P(), dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_legionella_interval_days=7.0)
    opt = planner(p)
    n = 96
    since = 7 * 24 - 12.0
    h = types.SimpleNamespace(initial_state=tm.ThermalState(dhw_temperature=50, dhw_hours_since_legionella=since),
                              n_steps=n, dt=0.25, outdoor_temps=np.full(n, 0.0), humidity=None)
    d = opt._dhw_legionella_due(h, params=p, hours_mod=np.arange(n) * 0.25 % 24, draw_rates=np.zeros(n),
                                ready_temps=np.zeros(n), p_dhw_run=3.0, dhw_prices=1.0 + np.arange(n)[::-1] * 0.01)
    return d[0] is True and d[2] * 0.25 <= 12.0


def legionella_70():
    s = services.SERVICE_SCHEMA_SET_THERMAL_PARAMS
    def ok(v):
        try:
            s({"dhw_legionella_temperature": v}); return True
        except vol.Invalid:
            return False
    p = dataclasses.replace(P(), dhw_legionella_enabled=True, dhw_legionella_temp=75.0, dhw_setpoint=75.0)
    return ok(55) and ok(70) and not ok(54) and not ok(71) and p.dhw_hard_max_temp == 70 and p.dhw_max_temp == 70


def loss(wind=0.0, rain=0.0):
    return tm.ThermalModel(dataclasses.replace(P(), wind_sensitivity=0.15, rain_heat_loss_multiplier=1.15)).effective_heat_loss_coefficient(1.0, wind, rain)


def wind15():
    return abs(loss(1) - 1.15) < 1e-9 and abs(loss(2) - 1.30) < 1e-9


def rain_full():
    return (abs(loss(rain=2) - 1.15) < 1e-9 and abs(loss(rain=8) - 1.15) < 1e-9 and abs(loss(rain=1) - 1.075) < 1e-9
            and loss(rain=0.1) == 1.0)


def pid_speed():
    def step(tau):
        m = tm.ThermalModel(dataclasses.replace(P(), ecl110_pid_time_constant_hours=tau))
        return m.update_ecl110_displace_state(tm.ThermalState(), 10.0, 0.25).ecl110_effective_displace
    return step(0.5) > step(4.0) > 0


def displace_min():
    h, e, c = shared()
    call(h, "set_thermal_parameters", {"ecl110_displace_min": -7, "ecl110_displace_max": 9})
    st = c._thermal_model.update_ecl110_displace_state(tm.ThermalState(), -30.0, 10.0)
    return st.ecl110_displace_command == -7 and c._ecl110_displace_min == -7


def displace_max():
    h, e, c = shared()
    call(h, "set_thermal_parameters", {"ecl110_displace_min": -7, "ecl110_displace_max": 9})
    st = c._thermal_model.update_ecl110_displace_state(tm.ThermalState(), 30.0, 10.0)
    return st.ecl110_displace_command == 9 and c._ecl110_displace_max == 9


SIL = {const.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00", "heat_pump_capacity_limited_entity": "switch.silent",
       const.CONF_SILENT_MODE_FRACTION: 0.7}
NIGHT = datetime(2026, 1, 12, 23, 0, tzinfo=UTC)


def caps(cfg, states=None, pmax=5.0):
    get = (states or {}).get
    return quiet_windows.compose(None, cfg, get, NIGHT, 4, 0.25, pmax).caps


def silent_grammar():
    h, e, c = shared()
    r = refused(h, "set_thermal_parameters", {"quiet_silent_windows": "weekend 22:00-06:00"})
    ok = r is None and e.options["quiet_silent_windows"] == "weekend 00:00-06:00, weekend 22:00-24:00"
    bad = refused(h, "set_thermal_parameters", {"quiet_silent_windows": "zz"})
    call(h, "set_thermal_parameters", {"quiet_silent_windows": ""})
    return ok and bool(bad) and bad.startswith("windows_")


def silent_cap_claim():
    """ "the pump's measured silent-mode ceiling": the code takes the power entity's live reading."""
    cfg = {**SIL, const.CONF_POWER_ENTITY: "sensor.p"}
    daytime = {"sensor.p": FakeState("4.4", unit="kW")}  # ordinary running draw, silent mode not engaged
    got = caps(cfg, daytime)
    return not (got is not None and abs(float(got[0]) - 4.4) < 1e-9)


def silent_cap_structure():
    """control gating, fraction fallback and repair notice (the parts that do hold)."""
    no_control = {k: v for k, v in SIL.items() if k != "heat_pump_capacity_limited_entity"}
    return (abs(caps(SIL)[0] - 3.5) < 1e-9 and caps(no_control) is None
            and quiet_windows.silent_unenforceable(no_control) and not quiet_windows.silent_unenforceable(SIL))


def silent_long():
    assert silent_cap_structure()
    return silent_cap_claim()


def silent_fraction():
    assert abs(caps({**SIL, const.CONF_SILENT_MODE_FRACTION: 0.3})[0] - 3.0) < 1e-9
    assert abs(caps({**SIL, const.CONF_SILENT_MODE_FRACTION: 0.8})[0] - 4.0) < 1e-9
    return silent_cap_claim()


def silent_one():
    return caps({**SIL, const.CONF_SILENT_MODE_FRACTION: 1.0}) is None


def silent_one_replaces():
    h, e = light({const.CONF_SILENT_MODE_FRACTION: 0.7})
    call(h, "apply_schedule", {"silent_mode_power_fraction": 1.0})
    a = e.options[const.CONF_SILENT_MODE_FRACTION] == 1.0
    h, e = light()
    e.options[const.CONF_SILENT_MODE_FRACTION] = 0.7
    call(h, "apply_schedule", {"comfort_temp_day": 21})
    return a and e.options[const.CONF_SILENT_MODE_FRACTION] == 0.7 and silent_one()


def silent_one_simulate():
    cfg = {**SIL}
    return (quiet_windows.overridden_config(cfg, {"silent_mode_power_fraction": 1.0})["silent_mode_power_fraction"] == 1.0
            and quiet_windows.overridden_config(cfg, {})["silent_mode_power_fraction"] == 0.7 and silent_one())


def silent_empty():
    return (quiet_windows.step_actions(NIGHT, 4, 0.25, "", "") is None and
            quiet_empty("quiet_silent_windows"))


def quiet_empty(key):
    h, e, c = shared()
    call(h, "set_thermal_parameters", {key: "02:00-03:00"})
    a = e.options[key] != ""
    call(h, "set_thermal_parameters", {key: ""})
    return a and e.options[key] == "" and c.effective_config.get(key) in ("", None)


OFFRUN = memo(lambda: _offrun())
def _offrun():
    h, e, c = make(entry_id="off")
    base = c._optimization_result
    start = (dt_util.now() + timedelta(hours=8)).replace(minute=0, second=0, microsecond=0)
    spec = f"{start:%H}:00-{start + timedelta(hours=4):%H}:00"
    call(h, "set_thermal_parameters", {"quiet_off_windows": spec, "dhw_windows": f"{start - timedelta(hours=3):%H}:00-{start - timedelta(hours=2):%H}:00"})
    call(h, "run_optimization")
    res = c._optimization_result
    inside = [i for i, t in enumerate(res.timestamps) if start <= (t if isinstance(t, datetime) else datetime.fromisoformat(t)) < start + timedelta(hours=4)]
    return res, inside


def off_nothing():
    res, inside = OFFRUN()
    return len(inside) == 16 and max(res.power_schedule[i] for i in inside) < 1e-6 and max(res.dhw_power_schedule[i] for i in inside) < 1e-6


def off_example():
    services.parse_weekly_windows("weekend 23:00-07:00")
    h, e, c = shared()
    r = refused(h, "set_thermal_parameters", {"quiet_off_windows": "weekend 23:00-07:00", "dhw_windows": "12:00-13:00"})
    call(h, "set_thermal_parameters", {"quiet_off_windows": ""})
    return r is None


def off_preheats():
    """Flat price: more energy before the off window than the same plan without the window."""
    h, e, c = make(entry_id="pre")
    real = co._await_optimize
    seen = {}
    async def spy(hass, optimizer, inputs, *a, **k):
        seen["o"], seen["i"] = optimizer, inputs
        return await real(hass, optimizer, inputs, *a, **k)
    co._await_optimize = spy
    try:
        h.states.set("sensor.prices", FakeState("1", attributes={"raw_today": [
            {"start": (dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(hours=i)).isoformat(), "value": 1.0} for i in range(72)]}))
        call(h, "run_optimization")
        base = c._optimization_result.power_schedule
        a = (dt_util.now() + timedelta(hours=8)).replace(minute=0, second=0, microsecond=0)
        call(h, "set_thermal_parameters", {"quiet_off_windows": f"{a:%H}:00-{a + timedelta(hours=6):%H}:00"})
        call(h, "run_optimization")
        new = c._optimization_result.power_schedule
        mask = seen["i"].limits.off_steps
    finally:
        co._await_optimize = real
    first = int(np.argmax(mask))
    return sum(new[:first]) > sum(base[:first]) + 0.5


def off_overlap():
    h, e, c = shared()
    r = refused(h, "set_thermal_parameters", {"quiet_off_windows": "06:00-07:00", "dhw_windows": "06:30-08:00"})
    return bool(r) and r.startswith("quiet_windows_overlap")


def off_empty():
    return quiet_empty("quiet_off_windows")


def tp_entry_id():
    h, c1, c2 = TWO()
    call(h, "set_thermal_parameters", {"window_area": 21.0, "entry_id": "m1"})
    a = c1._thermal_params.window_area == 21.0 and c2._thermal_params.window_area != 21.0
    call(h, "set_thermal_parameters", {"window_area": 22.0})
    return a and c2._thermal_params.window_area == 22.0


# ---------------------------------------------------------------- simulate_plan
def sim(data):
    h, e, c = shared()
    whatif.state_for(c).last_at = None
    return call(h, "simulate_plan", data)["results"][e.entry_id]


SIM_LOW = memo(lambda: sim({"comfort_weight": 0.1}))
SIM_24 = memo(lambda: _sim_24())
def _sim_24():
    h, e, c = shared()
    before = (c._optimization_result, dict(e.options), c._ctx._opt_config.target_temp)
    r = sim({"target_temp": 24})
    same = before[0] is c._optimization_result and before[1] == e.options and before[2] == c._ctx._opt_config.target_temp
    return r, same, before[0].predicted_cost


def sim_isolated():
    r, same, _ = SIM_24()
    return r["overrides"] == {"target_temp": 24.0} and same


def sim_delta():
    r, _, live = SIM_24()
    return abs(r["cost_delta"] - (r["simulated_cost"] - r["baseline_cost"])) < 0.02 and abs(r["baseline_cost"] - live) < 0.02


def sim_rate():
    h, e, c = shared()
    real = dt_util.now()
    dt_util.freeze(real)  # both calls at one instant: the limit is a wall-clock interval from the first solve's start
    try:
        a = sim({"target_temp": 23})
        b = call(h, "simulate_plan", {"target_temp": 18})["results"][e.entry_id]
    finally:
        dt_util.freeze(None)
    return card_calls("simulate_plan") and b["rate_limited"] is True and b["overrides"] == a["overrides"]


def sim_errors():
    h, e, c = shared()
    whatif.state_for(c).last_at = None
    saved = c._optimization_result
    c._optimization_result = None
    a = refused(h, "simulate_plan", {})
    c._optimization_result = saved
    real = c._forecast_arrays
    c._forecast_arrays = lambda now: types.SimpleNamespace(prices=[1, 2, 3])
    b = refused(h, "simulate_plan", {})
    c._forecast_arrays = real
    d = refused(h, "simulate_plan", {"dhw_windows": "zz"})
    return a == "simulate_plan_no_plan" and b == "simulate_plan_no_prices" and str(d).startswith("windows_")


def scratch(over):
    cfg = opt_mod.OptimizationConfig()
    return whatif.scratch_copies(cfg, P(), over)


def sim_field(key, value):
    def f():
        cfg, params = opt_mod.OptimizationConfig(), P()
        c2, p2 = whatif.scratch_copies(cfg, params, {key: value})
        attr = {"dhw_min_temperature": "dhw_min_temp"}.get(key, key)
        hit = [getattr(o, attr) for o in (c2, p2) if hasattr(o, attr)]
        services.SERVICE_SCHEMA_SIMULATE_PLAN({key: value})
        assert hit, (key, attr)
        return all(v == value for v in hit)
    return f


def day_pair():
    cfg = opt_mod.OptimizationConfig()
    c2, _ = whatif.scratch_copies(cfg, P(), {"comfort_temp_day": 22.5, "comfort_temp_night": 17.5, "day_start_hour": 9, "day_end_hour": 20})
    return c2, c2


def day_temp():
    c2, o = day_pair(); return o.get_comfort_temp(12) == 22.5
def night_temp():
    c2, o = day_pair(); return o.get_comfort_temp(2) == 17.5 and o.get_comfort_temp(22) == 17.5
def day_start():
    c2, o = day_pair(); return o.get_comfort_temp(8.9) == 17.5 and o.get_comfort_temp(9) == 22.5
def day_end():
    c2, o = day_pair(); return o.get_comfort_temp(19.9) == 22.5 and o.get_comfort_temp(20) == 17.5


def weight_dir():
    lo = SIM_LOW(); hi = sim({"comfort_weight": 20})
    return hi["simulated_cost"] >= lo["simulated_cost"] - 1e-9 and hi["simulated_cost"] != lo["simulated_cost"]


def sim_windows_example():
    _, p = scratch({"dhw_windows": "06:00-08:30, 17:00-22:00"})
    return p.dhw_windows == [(6.0, 8.5), (17.0, 22.0)]


def sim_windows_empty():
    _, p = scratch({"dhw_windows": ""})
    a = p.dhw_windows == []
    _, learned = eff_windows(dataclasses.replace(p, dhw_schedule_enabled=True))
    w, _ = eff_windows(dataclasses.replace(p, dhw_schedule_enabled=False))
    return a and learned and w == [(0.0, 24.0)]


def wood_over(extra=None, liters=20):
    now = datetime(2026, 1, 12, 12, 0, tzinfo=UTC)
    ov = {"wood_slots": [{"start": now.isoformat(), "end": (now + H).isoformat(), "liters": liters}],
          "wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 800.0, "wood_furnace_efficiency": 75.0, **(extra or {})}
    return wood_fuel.simulate_wood_slots(ov, {}, 16, 0.25, now)


def wood_list():
    services.SERVICE_SCHEMA_SIMULATE_PLAN({"wood_slots": [{"start": "a", "end": "b", "liters": 1}]})
    err, kw, sek = wood_over()
    err2, kw2, _ = wood_over(liters=40)
    return err is None and sum(kw) > 0 and abs(sum(kw2) - 2 * sum(kw)) < 1e-6


def wood_shadow():
    h, e, c = shared()
    before = (dict(e.data), dict(e.options))
    a = dt_util.now() + H
    try:
        sim({"wood_slots": [{"start": a.isoformat(), "end": (a + H).isoformat(), "liters": 20}],
             "wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 800, "wood_furnace_efficiency": 75})
    except HomeAssistantError:
        return False
    return (e.data, e.options) == before


def wood_type():
    return const.WOOD_TYPES == ("birch", "pine", "mixed") and sum(wood_over()[1]) != sum(wood_over({"wood_type": "pine"})[1])
def wood_pack():
    return const.WOOD_PACKINGS == ("packed", "loose") and sum(wood_over()[1]) > sum(wood_over({"wood_packing": "loose"})[1])
def wood_price():
    return abs(wood_over({"wood_price_sek_m3": 1000.0})[2] - 20.0) < 1e-6
def wood_eff():
    return abs(sum(wood_over({"wood_furnace_efficiency": 80.0})[1]) / sum(wood_over({"wood_furnace_efficiency": 40.0})[1]) - 2) < 1e-6


# ---------------------------------------------------------------- assign_entity
def assign_base(data, extra=None):
    h, e = light(extra)
    h.states.set("sensor.t", FakeState("20"))
    h.states.set("switch.s", FakeState("on"))
    r = refused(h, "assign_entity", data)
    return r, e


def assign_set_clear():
    r, e = assign_base({"key": "buffer_tank_temp_entity", "entity_id": "sensor.t"})
    a = r is None and e.options["buffer_tank_temp_entity"] == "sensor.t"
    r, e = assign_base({"key": "buffer_tank_temp_entity", "entity_id": ""})
    return a and r is None and e.options["buffer_tank_temp_entity"] is None and card_calls("assign_entity")


def assign_card():
    return card_calls("assign_entity") and assign_set_clear()


def assign_key():
    keys = setup_slots.ASSIGNABLE_KEYS
    r, e = assign_base({"key": "nonsense", "entity_id": "sensor.t"})
    return "buffer_tank_temp_entity" in keys and r == "schema"


def assign_validate():
    a = assign_base({"key": "buffer_tank_temp_entity", "entity_id": "sensor.nope"})[0]
    b = assign_base({"key": "buffer_tank_temp_entity", "entity_id": "switch.s"})[0]
    return a == "assign_entity_missing" and b == "assign_entity_wrong_domain"


def assign_all():
    h, e = light()
    e2 = Entry(data=dict(e.data), entry_id="l2"); e2.state = e.state; e2.runtime_data = e.runtime_data
    h.config_entries.entries.append(e2)
    h.states.set("sensor.t", FakeState("20"))
    call(h, "assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "sensor.t"})
    return all(x.options.get("buffer_tank_temp_entity") == "sensor.t" for x in (e, e2))


def valve_command(stored):
    """The room target the coordinator commands for a stored manual target, with no target sensor assigned."""
    h, e, c = BUF()
    h.states.set("number.valve", FakeState("20"))
    sent = []

    class Valve:
        problem = None
        async def command(self, target, arm, problem):
            sent.append(target)
            return False

    before = c._ctx
    c._ctx = dataclasses.replace(before, _config=entry_config.EntryConfig.from_mapping(
        {**before._config, "mixing_valve_write_entity": "number.valve"}),
        _thermal_params=dataclasses.replace(before._thermal_params, mixing_valve_mode=mixing_valve.MODE_SMART_WRITE,
                                            mixing_valve_target=float(stored)))
    real, c._valve_target = c._valve_target, Valve()
    try:
        c._current_action = {}
        run(c._command_valve_target())
    finally:
        c._ctx, c._valve_target = before, real
    return sent


def valve_setpoint():
    r, e = assign_base({"key": const.CONF_MIXING_VALVE_TARGET_ENTITY, "entity_id": "", "manual_setpoint": 21.5})
    ok = r is None and e.options[const.CONF_MIXING_VALVE_TARGET] == 21.5
    return ok and P.from_config(e.options).mixing_valve_target == 21.5 and valve_command(21.5) == [21.5]


def valve_zero():
    h, e, c = BUF()
    top = c._ctx._opt_config.max_temp
    return valve_command(0.0) == [top]


def valve_ignored():
    r, e = assign_base({"key": "buffer_tank_temp_entity", "entity_id": "sensor.t", "manual_setpoint": 21.5})
    return r is None and const.CONF_MIXING_VALVE_TARGET not in e.options


# ---------------------------------------------------------------- apply_topology
def layouts_selectable():
    return sorted(k for k, v in topology.LAYOUTS.items() if v.selectable)


def topo_store():
    h, e = light()
    lay = next(k for k in layouts_selectable() if topology_ok(k, {}))
    call(h, "apply_topology", {"layout": lay, "positions": {sorted(topology.POSITION_PLACES)[0]: [1, 2]}})
    return (e.options[const.CONF_TOPOLOGY_LAYOUT] == lay and const.CONF_TOPOLOGY_POSITIONS in e.options
            and card_calls("apply_topology"))


def topology_ok(k, cfg):
    p = P.from_config(cfg)
    return const.topology_layout_valid(k, two_zone=p.two_zone_enabled, throttling=mixing_valve.is_throttling(p.mixing_valve_mode), wood_probe=p.wood_tank_configured)


def topo_rules():
    h, e = light()
    a = refused(h, "apply_topology", {"layout": "two_tank_4way"}) == "apply_topology_unsupported"
    valved = [k for k in layouts_selectable() if k.startswith("valve")]
    b = valved and refused(h, "apply_topology", {"layout": valved[0]}) == "apply_topology_unsupported"
    c = refused(h, "apply_topology", {"layout": "slab_shunt"}) == "schema"
    return bool(a and b and c)


def topo_keys():
    return {"two_tank_4way", "valve_upper_direct_slab"} <= set(layouts_selectable())


def positions_shape():
    s = services.SERVICE_SCHEMA_APPLY_TOPOLOGY
    place = sorted(topology.POSITION_PLACES)[0]
    s({"layout": layouts_selectable()[0], "positions": {place: [1, 2]}})
    try:
        s({"layout": layouts_selectable()[0], "positions": {place: [1]}}); return False
    except vol.Invalid:
        return True


def positions_physics():
    return P.from_config({const.CONF_TOPOLOGY_POSITIONS: {"outside": [1, 2]}}) == P.from_config({})


BARE = memo(lambda: make({const.CONF_DHW_ENABLED: False, const.CONF_WOOD_FURNACE_ENABLED: False}, entry_id="bare"))
FULL = memo(lambda: make({const.CONF_DHW_ENABLED: True, const.CONF_WOOD_FURNACE_ENABLED: True}, entry_id="full"))


def topo_dhw_switch():
    h, e = light()
    lay = next(k for k in layouts_selectable() if topology_ok(k, {}))
    call(h, "apply_topology", {"layout": lay, "dhw": False})
    a = e.options[const.CONF_DHW_ENABLED] is False
    call(h, "apply_topology", {"layout": lay, "dhw": True})
    on = P.from_config({**e.data, **e.options}).dhw_enabled
    off = P.from_config({**e.data, **e.options, const.CONF_DHW_ENABLED: False}).dhw_enabled
    c2, c3 = BARE()[2], FULL()[2]
    return (a and on and not off and c2.describe_setup() != c3.describe_setup()
            and max(c2._optimization_result.dhw_power_schedule or [0]) == 0)


def topo_dhw_volume():
    h, e = light()
    lay = next(k for k in layouts_selectable() if topology_ok(k, {}))
    call(h, "apply_topology", {"layout": lay, "dhw": True})
    a = e.options[const.CONF_DHW_TANK_VOLUME] == const.DEFAULT_DHW_TANK_VOLUME
    h, e = light({const.CONF_DHW_TANK_VOLUME: 321})
    call(h, "apply_topology", {"layout": lay, "dhw": True})
    return a and const.CONF_DHW_TANK_VOLUME not in e.options


def topo_dhw_omit():
    h, e = light()
    lay = next(k for k in layouts_selectable() if topology_ok(k, {}))
    call(h, "apply_topology", {"layout": lay})
    return const.CONF_DHW_ENABLED not in e.options and const.CONF_DHW_TANK_VOLUME not in e.options


def topo_wood():
    h, e = light()
    lay = next(k for k in layouts_selectable() if topology_ok(k, {}))
    call(h, "apply_topology", {"layout": lay, "wood": True})
    a = wood_fuel.wood_furnace_on(e.options)
    call(h, "apply_topology", {"layout": lay, "wood": False})
    b = not wood_fuel.wood_furnace_on(e.options)
    c2, c3 = BARE()[2], FULL()[2]
    src = inspect.getsource(co)
    return (a and b and c2.describe_setup() != c3.describe_setup()
            and "enabled=wood_furnace_on(ctx._config) and ctx._config.external_heat_detection_enabled" in src)


def tank_coupling():
    opts = tuple(valve_store.PLUMBING_ANSWERS["tank_coupling"])
    h, e = light()
    return opts == ("separate", "joined") and "tank_coupling" in valve_store.PLUMBING_ANSWERS and \
        refused(h, "apply_topology", {"layout": next(k for k in layouts_selectable() if topology_ok(k, {})), "tank_coupling": "joined"}) == "apply_topology_plumbing_layout"


def pump_inlet():
    return tuple(valve_store.PLUMBING_ANSWERS["pump_inlet"]) == ("buffer_bottom", "joining_pipe")


def exchanger():
    return tuple(process_plant.DHW_ANSWERS["dhw_exchanger"]) == ("coil", "jacket")


def exchanger_separate():
    a = process_plant.dhw_answers_refused({"dhw_exchanger": "coil"}, {const.CONF_DHW_ENABLED: False}, None)
    b = process_plant.dhw_answers_refused({"dhw_exchanger": "coil"}, {const.CONF_DHW_ENABLED: True}, None)
    return bool(a) and not b


def exchanger_omit():
    h, e = light()
    e.options["dhw_exchanger"] = "jacket"
    lay = next(k for k in layouts_selectable() if topology_ok(k, {}))
    call(h, "apply_topology", {"layout": lay})
    return e.options["dhw_exchanger"] == "jacket"


# ---------------------------------------------------------------- apply_schedule
def sched_saves():
    h, e = light()
    call(h, "apply_schedule", {"comfort_temp_day": 22, "dhw_windows": "06:00-08:30, 17:00-22:00"})
    return e.options["comfort_temp_day"] == 22 and e.options["dhw_windows"] == "06:00-08:30, 17:00-22:00"


def sched_vs_sim():
    return sched_saves() and sim_isolated()


def sched_windows():
    return sched_saves() and P.from_config({"dhw_windows": "06:00-08:30, 17:00-22:00"}).dhw_windows == [(6.0, 8.5), (17.0, 22.0)]


def sched_empty():
    h, e = light({"dhw_windows": "06:00-08:00"})
    call(h, "apply_schedule", {"dhw_windows": ""})
    p = P.from_config({**e.data, **e.options})
    _, learned = eff_windows(dataclasses.replace(p, dhw_schedule_enabled=True))
    w, _ = eff_windows(dataclasses.replace(p, dhw_schedule_enabled=False))
    return e.options["dhw_windows"] == "" and p.dhw_windows == [] and learned and w == [(0.0, 24.0)]


def sched_day_temp():
    h, e = light()
    call(h, "apply_schedule", {"comfort_temp_day": 22.5})
    return e.options["comfort_temp_day"] == 22.5 and day_temp()


def sched_min_usable():
    h, e = light()
    call(h, "apply_schedule", {"dhw_min_temperature": 44})
    return P.from_config(e.options).dhw_min_temp == 44 and min_in_window()


def sched_deadband():
    h, e = light({"dhw_setpoint": 50})
    a = refused(h, "apply_schedule", {"dhw_min_temperature": 47}) == "apply_schedule_dhw_min_no_deadband"
    b = refused(h, "apply_schedule", {"dhw_min_temperature": 45}) is None
    return a and b and const.DHW_MIN_TEMP_SETPOINT_MARGIN == 5


def sched_entry():
    h, e = light()
    e2 = Entry(data=dict(e.data), entry_id="l2"); e2.state = e.state; e2.runtime_data = e.runtime_data
    h.config_entries.entries.append(e2)
    call(h, "apply_schedule", {"comfort_temp_day": 22, "entry_id": "l2"})
    one = "comfort_temp_day" not in e.options and e2.options["comfort_temp_day"] == 22
    return one, h, e, e2


def sched_entry_one():
    return sched_entry()[0]


def sched_entry_all():
    _, h, e, e2 = sched_entry()
    call(h, "apply_schedule", {"comfort_temp_day": 23})
    return e.options["comfort_temp_day"] == 23 == e2.options["comfort_temp_day"]


def sched_setpoint_heats():
    h, e = light()
    call(h, "apply_schedule", {"dhw_setpoint": 53})
    return P.from_config(e.options).dhw_setpoint == 53


def sched_setpoint_persists():
    return sched_setpoint_heats()


def sched_target():
    h, e = light()
    call(h, "apply_schedule", {"target_temperature": 21.5})
    cfg = entry_config.EntryConfig.from_mapping(e.options)
    return e.options["target_temperature"] == 21.5 and cfg.get("target_temperature") == 21.5


# ---------------------------------------------------------------- manual plan
MP = memo(lambda: make(entry_id="mp"))


def mp_apply(data):
    h, e, c = MP()
    return call(h, "apply_manual_plan", data)


def slot(a, b):
    n = dt_util.now().replace(minute=0, second=0, microsecond=0)
    return {"start": (n + timedelta(hours=a)).isoformat(), "end": (n + timedelta(hours=b)).isoformat()}


def mp_pins():
    h, e, c = MP()
    mp_apply({"space_slots": [slot(2, 4)], "dhw_slots": [slot(5, 6)]})
    call(h, "run_optimization")
    o = c._manual_override
    starts = [dt_util.now().replace(minute=0, second=0, microsecond=0) + i * timedelta(minutes=15) for i in range(96)]
    pins = o.channel_pins("space", starts)
    res = c._optimization_result
    ts = [t if isinstance(t, datetime) else datetime.fromisoformat(t) for t in res.timestamps]
    a, b = (datetime.fromisoformat(slot(2, 4)[k]) for k in ("start", "end"))
    outside = [res.power_schedule[i] for i, t in enumerate(ts) if not (a - timedelta(minutes=15) < t < b) and t < o.expires_at
               and i not in res.manual_released_space]
    hours = (o.expires_at - dt_util.now()).total_seconds() / 3600
    return (const.MANUAL_PLAN_WINDOW_HOURS == 20 and abs(hours - 20) < 0.1 and pins[8] == 1.0 and pins[0] == 0.0
            and max(outside, default=0) < 1e-6)


def mp_vs_schedule():
    return mp_pins() and sched_saves()


def legionella_release(days_ago):
    h, e, c = make({const.CONF_DHW_TEMP_ENTITY: "sensor.tank", "dhw_legionella_enabled": True, "dhw_min_temperature": 40,
                    "dhw_idle_min_temperature": 20, "dhw_windows": "01:00-01:15", "dhw_daily_consumption": 50},
                   entry_id=f"leg{days_ago}", states={"sensor.tank": FakeState("55")})
    c._legionella.last_cycle = dt_util.now() - timedelta(days=days_ago)
    c._legionella.attempt = None
    call(h, "apply_manual_plan", {"dhw_slots": []})
    call(h, "run_optimization")
    return bool(c._optimization_result.manual_released_dhw)


def mp_safety():
    h, e, c = make(entry_id="cold", states={"sensor.indoor": FakeState("14")})
    call(h, "apply_manual_plan", {"space_slots": [], "dhw_slots": []})
    call(h, "run_optimization")
    res = c._optimization_result
    room = bool(res.manual_released_space) and max(res.power_schedule) > 0
    h2, e2, c2 = make({const.CONF_DHW_TEMP_ENTITY: "sensor.tank"}, entry_id="tank", states={"sensor.tank": FakeState("25")})
    call(h2, "apply_manual_plan", {"dhw_slots": [], "space_slots": []})
    call(h2, "run_optimization")
    tank = bool(c2._optimization_result.manual_released_dhw) and max(c2._optimization_result.dhw_power_schedule) > 0
    return room and tank and legionella_release(8) and not legionella_release(0)


def mp_list(ch):
    def f():
        h, e, c = MP()
        r = mp_apply({f"{ch}_slots": [slot(1, 2)]})["applied"][e.entry_id]
        return len(r[f"{ch}_slots"]) == 1 and datetime.fromisoformat(r[f"{ch}_slots"][0]["start"]) is not None
    return f


def mp_empty(ch):
    def f():
        h, e, c = MP()
        mp_apply({f"{ch}_slots": []})
        o = c._manual_override
        starts = [dt_util.now() + i * timedelta(minutes=15) for i in range(70)]
        other = "dhw" if ch == "space" else "space"
        return set(o.channel_pins(ch, starts)) == {0.0} and o.channel_pins(other, starts) is None
    return f


def mp_expires():
    h, e, c = MP()
    t = (dt_util.now() + timedelta(hours=3)).replace(microsecond=0)
    mp_apply({"space_slots": [], "expires_at": t.isoformat()})
    o = c._manual_override
    return o.expires_at == t and o.is_expired(t) and not o.is_expired(t - H) and \
        o.channel_pins("space", [t + H])[0] != o.channel_pins("space", [t + H])[0]


def mp_default():
    h, e, c = MP()
    mp_apply({"space_slots": []})
    a = c._manual_override
    a.expires_at -= timedelta(hours=5)
    mp_apply({"space_slots": []})
    return abs((c._manual_override.expires_at - dt_util.now()).total_seconds() / 3600 - 20) < 0.05


def mp_horizon():
    return const.MANUAL_PLAN_WINDOW_HOURS == 20 < opt_mod.OptimizationConfig().horizon_hours == 24


def mp_entry(which):
    def f():
        h, c1, c2 = TWO()
        call(h, "clear_manual_plan")
        if which == "one":
            call(h, "apply_manual_plan", {"space_slots": [], "entry_id": "m1"})
            return c1._manual_override is not None and c2._manual_override is None
        call(h, "apply_manual_plan", {"space_slots": []})
        return c1._manual_override is not None and c2._manual_override is not None
    return f


def clear_plan():
    h, c1, c2 = TWO()
    call(h, "apply_manual_plan", {"space_slots": []})
    call(h, "clear_manual_plan")
    return c1._manual_override is None and c2._manual_override is None


def clear_one():
    h, c1, c2 = TWO()
    call(h, "apply_manual_plan", {"space_slots": []})
    call(h, "clear_manual_plan", {"entry_id": "m1"})
    return c1._manual_override is None and c2._manual_override is not None


# ---------------------------------------------------------------- snapshots / resets
def ring(entries):
    r = snapshots.SnapshotRing()
    for i, (healthy, bias, scale) in enumerate(entries):
        r.take(T0 + timedelta(days=7 * i), {"thermal_learning": {"house_heat_loss_scale": scale}},
               {"temperature_bias": bias}, healthy)
    return r


SNAP = memo(lambda: make(entry_id="rs"))


def restore_latest():
    r = ring([(True, 0.0, 1.1), (True, 0.0, 1.2), (False, 0.0, 1.3), (True, 9.0, 1.4)])
    h, e, c = SNAP()
    c._snapshot_ring = r
    c._snapshots_loaded = True
    c._apply_house_heat_loss_scale(1.7)
    call(h, "restore_learned_snapshot")
    return (snapshots.SNAPSHOT_INTERVAL_DAYS == 7 and abs(c._house_heat_loss_scale - 1.2) < 1e-9
            and {"thermal_learning", "dhw_profile", "dhw_draws", "price_model", "accuracy", "comfort", "defrost"}
            == set(c._learner_snapshot_payloads()))


def restore_every_learner():
    """The duty-switch restart learner is a learned store (_FACTORY_VOID) that a snapshot restore never touches."""
    h, e, c = SNAP()
    r = snapshots.SnapshotRing()
    r.take(T0, c._learner_snapshot_payloads(), {"temperature_bias": 0.0}, True)
    c._snapshot_ring = r
    rec = co.duty_switch.record_for(c)
    direction = next(iter(rec.learner.directions.values()))
    direction.stopped = 41  # evidence gathered after the snapshot
    call(h, "restore_learned_snapshot")
    assert any(name == "duty_switch" for name, _ in co._FACTORY_VOID) and restore_latest()
    return next(iter(rec.learner.directions.values())).stopped != 41


def auto_rollback():
    src = inspect.getsource(co.HeatPumpOptimizerCoordinator)
    return ("auto_rollback_justified" in src and "best_restore()" in src
            and "_drift_inputs_healthy" in inspect.getsource(snapshots.SnapshotRing.auto_rollback_justified.fget))


def restore_continues():
    h, e, c = SNAP()
    c._snapshot_ring = ring([(True, 0.0, 1.2)])
    c._apply_house_heat_loss_scale(1.7)
    call(h, "restore_learned_snapshot")
    return abs(c._house_heat_loss_scale - 1.2) < 1e-9 and len(c._snapshot_ring.snapshots) >= 1


def restore_none():
    h, e, c = SNAP()
    c._snapshot_ring = snapshots.SnapshotRing()
    return refused(h, "restore_learned_snapshot", {}) == "restore_learned_snapshot_no_snapshot"


def refit():
    h, e, c = SNAP()
    c._snapshot_ring = snapshots.SnapshotRing()
    none = refused(h, "restore_learned_snapshot", {"source": "refit"}) == "restore_learned_snapshot_no_refit"
    real = co.model_restart_advice
    co.model_restart_advice = lambda coord: {"refit": {"scale": 1.33}}
    try:
        call(h, "restore_learned_snapshot", {"source": "refit"})
    finally:
        co.model_restart_advice = real
    r = snapshots.SnapshotRing()
    adv = co.restart_advice(r, 1.0, P(), accuracy.AccuracyTracker(), 0.25)
    return (none and abs(c._house_heat_loss_scale - 1.33) < 1e-9 and accuracy.REFIT_SETTLED_DAYS == 3
            and adv["refit"] is None and "if ring is None or not ring.alarmed" in inspect.getsource(co.restart_advice))


RESET = memo(lambda: _reset())
def _reset():
    h, e, c = make({"window_area": 33.0, "target_temperature": 22.0, const.CONF_PRICE_SOURCE: "entity",
                    const.CONF_MAIN_FUSE_A: 25, const.CONF_MIXING_VALVE_MODE: "none"}, entry_id="fr")
    before = ({**e.data, **e.options}, len(h.config_entries.unloaded), len(h.config_entries.set_up))
    r = call(h, "factory_reset", {"entry_id": "fr", "scope": "settings"})
    after = {**e.data, **e.options}
    snap = c._snapshot_ring.snapshots[-1]
    counts = (len(h.config_entries.unloaded) - before[1], len(h.config_entries.set_up) - before[2])
    return h, e, c, before[0], after, snap, counts


def reset_settings():
    h, e, c, before, after, snap, counts = RESET()
    learner_scope = entry_config.undo_point("learners", {}, {})
    return ("window_area" not in after and "target_temperature" not in after
            and const.FACTORY_RESET_SCOPES == ("settings", "learners", "both")
            and any(k == "thermal_learning" for k, _ in co._FACTORY_VOID) and "settings" not in learner_scope)


def reset_kept():
    h, e, c, before, after, snap, counts = RESET()
    want = {const.CONF_INDOOR_TEMP_ENTITY, "price_entity", const.CONF_PRICE_SOURCE, const.CONF_MAIN_FUSE_A, const.CONF_MIXING_VALVE_MODE}
    keys = {const.CONF_TWO_ZONE_MODE, const.CONF_UPPER_EMITTER, const.CONF_LOWER_EMITTER, const.CONF_DHW_ENABLED,
            const.CONF_WOOD_FURNACE_ENABLED, const.CONF_TOPOLOGY_LAYOUT, const.CONF_MIXING_VALVE_MODE}
    return all(after.get(k) == before[k] for k in want) and keys <= set(entry_config.FACTORY_KEPT)


def _reset_undo():
    h, e, c, before, after, snap, counts = RESET()
    a = "before_reset" in snap and c._snapshot_ring.undo_target() is snap
    call(h, "restore_learned_snapshot", {"entry_id": "fr"})
    back = {**e.data, **e.options}.get("window_area") == 33.0
    r = ring([(True, 0.0, 1.0)])
    r.take(T0, {}, {"temperature_bias": 0.0}, True, {"scope": "both"})
    u = r.undo_target().get("before_reset")
    r.take(T0 + timedelta(days=7), {}, {"temperature_bias": 0.0}, True)
    gone = "before_reset" not in r.undo_target()
    return a and back and u is not None and gone and SV["services"]["restore_learned_snapshot"]["name"] == "Återställ inlärd ögonblicksbild"


_UNDO = memo(lambda: _reset_undo())


def reset_undo():
    return _UNDO()


def reset_reloads():
    h, e, c, before, after, snap, counts = RESET()
    return counts == (1, 1)


def reset_one():
    h, c1, c2 = TWO()
    return refused(h, "factory_reset", {"scope": "settings"}) == "schema"


def heat_reset_values():
    h, e, c = ZONES()
    c._apply_house_heat_loss_scale(1.5); c._apply_lower_floor_loss_ratio(1.3)
    c._house_heat_loss_samples = 9
    cw = c._comfort_weight(); d = copy.deepcopy(c._defrost.as_dict()); p = copy.deepcopy(c._dhw_learner.payload())
    cop = (c._cop_scale if hasattr(c, "_cop_scale") else None, c._cop_samples if hasattr(c, "_cop_samples") else None)
    n = []
    real = c.async_request_refresh
    async def spy():
        n.append(1); await real()
    c.async_request_refresh = spy
    call(h, "reset_heat_loss_learners")
    a = c._house_heat_loss_scale == 1.0 and c._lower_floor_loss_ratio == 1.0 and c._house_heat_loss_samples == 0
    return a, cw == c._comfort_weight() and d == c._defrost.as_dict() and p == c._dhw_learner.payload() and \
        cop == (c._cop_scale if hasattr(c, "_cop_scale") else None, c._cop_samples if hasattr(c, "_cop_samples") else None), bool(n)


HEAT = memo(heat_reset_values)


def diag():
    h, e, c = shared()
    st = tm.ThermalState()
    planned = {"electrical_power": 1.0, "outdoor_temp": 0.0, "solar_radiation": 0.0, "wind_speed": 0.0, "precipitation": 0.0, "dt_hours": 0.25}
    realised = {"electrical_power": 3.0, "outdoor_temp": -8.0, "solar_radiation": 400.0, "wind_speed": 0.0, "precipitation": 0.0}
    rep = diagnosis.attribute(tm.ThermalModel(two_zone_model()), st, planned, realised, 21.5)
    return rep


def diag_swaps():
    r = diag()
    got = r["contributions"]
    total = sum(got.values()) + r["unexplained"]
    return {"electrical_power", "outdoor_temp", "solar_radiation"} <= set(got) and abs(total - r["residual"]) < 0.005


def diag_publish():
    h, e, c = shared()
    r = call(h, "diagnose_interval")
    from heatpump_optimizer import sensor
    s = sensor.PredictionAccuracySensor
    name = SV["entity"]["sensor"]["prediction_accuracy"]["name"]
    assert "diagnosis" in r and '"last_diagnosis"' in inspect.getsource(s)
    return name == "Prognosträffsäkerhet"


def diag_entry(which):
    def f():
        h, c1, c2 = TWO()
        r = call(h, "diagnose_interval", {"entry_id": "m1"} if which == "one" else {})["diagnosis"]
        return set(r) == ({"m1"} if which == "one" else {"m1", "m2"})
    return f


# ---------------------------------------------------------------- debug_collect
DBG = memo(lambda: _dbg())
def _dbg():
    h2, e2, c2 = make(entry_id="dbg2")
    call(h2, "debug_collect", {"action": "start"})
    on = e2.options.get(const.CONF_DEBUG_COLLECT)
    e2.options[const.CONF_DEBUG_COLLECT] = True
    run(debugger.async_setup_debugger(h2, e2, c2))
    col = debugger.collector_for(c2)
    col.rows = [{"t": "x"}]
    s1 = call(h2, "debug_collect", {"action": "status"})["debug"]["dbg2"]
    s2 = call(h2, "debug_collect", {"action": "stop"})["debug"]["dbg2"]
    s3 = call(h2, "debug_collect", {"action": "start"})["debug"]["dbg2"]
    return on, s1, s2, s3


def dbg_all():
    on, s1, s2, s3 = DBG()
    return (on is True and s2["final"] and s3["rows"] == 0 and not s3["final"] and s1["rows"] == 1 and s1["bytes"] > 0
            and debugger.COLLECT_SPAN.days == 7)


def dbg_bundle():
    from heatpump_optimizer import diagnostics
    return debugger.COLLECT_SPAN.days == 7 and "debugger" in inspect.getsource(diagnostics) and dbg_all()


def dbg_returns():
    on, s1, s2, s3 = DBG()
    return "rows" in s1 and "active" in s2


def dbg_actions():
    return tuple(debugger.DEBUG_ACTIONS) == ("start", "stop", "status")


def dbg_entry(which):
    def f():
        h, c1, c2 = TWO()
        r = call(h, "debug_collect", {"action": "status", **({"entry_id": "m1"} if which == "one" else {})})["debug"]
        return set(r) == ({"m1"} if which == "one" else {"m1", "m2"})
    return f


# ---------------------------------------------------------------- assistant
ASS = memo(lambda: make({"tibber_token": "SECRETTOKEN123"}, entry_id="as"))


def export_no_write():
    h, e, c = ASS()
    before = (dict(e.data), dict(e.options), len(h.config_entries.updated))
    r = call(h, "export_tuning_brief")
    return (bool(r["prompt"]) and bool(r["brief"]) and "SECRETTOKEN123" not in json.dumps(r, default=str)
            and before == (e.data, e.options, len(h.config_entries.updated)))


def answer(items):
    return json.dumps({"format": "hpo-suggest/1", "suggestions": items})


def keys_of():
    h, e, c = ASS()
    tr = run(services.settings_index.load_translations(h, "options"))
    cat, brief, prompt = services._entry_brief(h, e, services.assistant_runtime(), tr)
    return cat


def valid_answer():
    h, e, c = ASS()
    cat = keys_of()
    stored = services.assistant_runtime().in_force(e)
    for key in ("comfort_temp_day", "target_temperature", "comfort_weight", *cat.items):
        if key not in cat.items:
            continue
        for value in (21.5, 3, 2.5, True, False):
            text = json.dumps({"format": "hpo-suggest/1", "items": [{"key": key, "value": value, "reason": "x"}]})
            p = assistant.parse_tuning_answer(text, cat, stored, assistant_flow.shape_tuple)
            if not p.error and p.accepted:
                return text
    raise AssertionError("no valid answer shape")


def suggest_no_write():
    h, e, c = ASS()
    before = (dict(e.data), dict(e.options), len(h.config_entries.updated))
    r = call(h, "suggest_settings", {"answer": valid_answer()})
    bad = refused(h, "suggest_settings", {"answer": "{}"})
    return bool(r["accepted"]) and bad == "assistant_bad_format" and before == (e.data, e.options, len(h.config_entries.updated))


def suggest_stage():
    h, e, c = ASS()
    r = call(h, "suggest_settings", {"answer": valid_answer(), "stage": True})
    r0 = call(h, "suggest_settings", {"answer": valid_answer()})
    call(h, "suggest_settings", {"answer": valid_answer(), "stage": True})
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(e)
    flow.hass = h
    step = run(flow.async_step_init()).get("step_id")
    step = step == "assistant" and bool(flow._assistant_review["items"])
    return (step and r["staged"] is True and r0["staged"] is False and assistant.STAGING_TTL_SECONDS == 300
            and "STAGING_TTL_SECONDS" in inspect.getsource(assistant_flow))


def suggest_twelve():
    h, e, c = ASS()
    base = json.loads(valid_answer())
    k = "items"
    base[k] = base[k] * 13
    return refused(h, "suggest_settings", {"answer": json.dumps(base)}) == "assistant_too_many"


def suggest_one():
    h, e, c = ASS()
    return (refused(h, "suggest_settings", {}) == "assistant_one_source"
            and refused(h, "suggest_settings", {"answer": "x", "ai_task_entity": "ai_task.a"}) == "assistant_one_source")


def suggest_ai():
    h, e, c = ASS()
    real = assistant_flow.async_answer_from_ai_task
    seen = []
    async def fake(hass, entity, prompt, keys):
        seen.append(entity); return valid
    valid = valid_answer()
    assistant_flow.async_answer_from_ai_task = fake
    try:
        r = call(h, "suggest_settings", {"ai_task_entity": "ai_task.a"})
    finally:
        assistant_flow.async_answer_from_ai_task = real
    return seen == ["ai_task.a"] and bool(r["accepted"])


def entry_required(service, data):
    def f():
        h, c1, c2 = TWO()
        one = refused(h, service, {**data(), "entry_id": "m1"})
        two = refused(h, service, data())
        h2, e2, c = ASS()
        single = refused(h2, service, data())
        return one != "assistant_entry_id_required" and two == "assistant_entry_id_required" and single is None
    return f


exp_entry = entry_required("export_tuning_brief", dict)
sug_entry = entry_required("suggest_settings", lambda: {"answer": valid_answer()})


def restore_entry(which):
    h, c1, c2 = TWO()
    for x in (c1, c2):
        x._snapshot_ring = ring([(True, 0.0, 1.2)])
        x._snapshots_loaded = True
        x._apply_house_heat_loss_scale(1.7)
    call(h, "restore_learned_snapshot", {"entry_id": "m1"} if which == "one" else {})
    got = [abs(x._house_heat_loss_scale - 1.2) < 1e-9 for x in (c1, c2)]
    return got == ([True, False] if which == "one" else [True, True])


def reset_entry():
    h, c1, c2 = TWO()
    for x in (c1, c2):
        x._apply_house_heat_loss_scale(1.5)
    call(h, "reset_heat_loss_learners")
    return c1._house_heat_loss_scale == 1.0 == c2._house_heat_loss_scale


def learners_pick():
    h, c1, c2 = TWO()
    out = []
    for names, want in ((["house_heat_loss_scale"], (1.0, 1.3)), (["lower_floor_loss_ratio"], (1.5, 1.0)), ([], (1.0, 1.0))):
        c1._apply_house_heat_loss_scale(1.5); c1._apply_lower_floor_loss_ratio(1.3)
        call(h, "reset_heat_loss_learners", {"entry_id": "m1", "learners": names})
        out.append((c1._house_heat_loss_scale, c1._lower_floor_loss_ratio) == want)
    return all(out)


# ---------------------------------------------------------------- table
def c(fn, note):
    return (lambda: bool(fn()), note)


def both(*fs):
    return lambda: all([f() for f in fs])


CHECKS = {
 "ea3c9a1143": c(run_fails, "handle_run_optimization: no_prices / solve_failed refusals"),
 "9fd36ac3b4": c(away_on_off, "handle_set_away on/off, set and clear return_time; card calls set_away"),
 "2d6287fbfc": c(away_needs_field, "SERVICE_SCHEMA_SET_AWAY refuses {}"),
 "352e4215d0": c(away_off_clears, "async_set_away(active=False) drops return time"),
 "034fe563f3": c(away_on_off, "handle_set_away active"),
 "6b1cb90525": c(away_omit_active, "return_time only keeps active True and False"),
 "02c298d64f": c(away_on_off, "ISO accepted, '' clears"),
 "b31b7fa16c": c(away_omit_time, "active only keeps stored time"),
 "641256dc51": c(away_time_while_off, "time stored, active stays False"),
 "053737735e": c(boost_verbs, "handle_set_boost start/extend/stop, space and dhw"),
 "9b66a1b91b": c(both(boost_default, boost_verbs), "no length = 120 min, BoostDhwSwitch also 120"),
 "93a962f61c": c(boost_cap, "BoostState.extend capped at 480 min from start; 481 refused"),
 "4af87500a9": c(channels, "boost.CHANNELS dhw/space"),
 "970573f652": c(all_needs_block, "channel all only with block; blocks dhw+space"),
 "cad68e1a03": c(boost_entry, "entry_id boosts only that entry"),
 "b348d046d7": c(boost_entry, "omitted entry_id boosts both entries"),
 "ffbec32461": c(boost_onoff, "active default True, False cancels"),
 "0fed231035": c(boost_onoff, "active False drops running boost"),
 "82fe266d9c": c(boost_range, "15..480 min from now"),
 "71540a126b": c(boost_restart, "second press restarts from now"),
 "38406e8e20": c(not_both, "vol.Exclusive duration/extend"),
 "99290b591d": c(block_zero, "boost.overlay zeroes blocked duties (safety floors can hold a block off)"),
 "63d80ed639": c(block_lengths, "single 120 min; all with duration/extend blocks dhw+space, supply OFF in cooling"),
 "e7aceabba4": c(block_clear, "active false clears blocks"),
 "ea8888d473": c(extend_semantics, "extend keeps start; off channel starts that length; 15..480"),
 "67071a3c1c": c(not_both, "vol.Exclusive duration/extend"),
 "5494450c4c": c(set_mode_sets, "handle_set_mode -> coordinator mode"),
 "df865c7a15": c(modes_list, "OPERATION_MODES; fixed-mode rows; economy widening 1.5 K, floor 15; off mode_change restores"),
 "9f69d7de44": c(tp_updates, "set_thermal_parameters publishes params"),
 "433f52300b": c(tp_affects_model, "parameters change the simulated house"),
 "2f99a812f1": c(tp_supports, "schema keys one/two zone, dhw, wind/rain"),
 "53070ab85e": c(admin("set_thermal_parameters"), "admin handler registration"),
 "ae23797910": c(house_mass_slower, "ThermalModel house mass"),
 "97a16250e1": c(house_mass_slower, "higher mass cools slower"),
 "538723ae3a": c(timber_002, "presets.derive timber 0.020 kWh/°C per m2; heavy floor in slab_thermal_mass"),
 "74dfcfcbd2": c(loss_lower_better, "heat loss coefficient drives cooling"),
 "e1506144ef": c(loss_lower_better, "lower loss cools slower"),
 "e163cc1212": c(slab_smaller_radiator, "presets radiator store < 1/5 of floor slab"),
 "e4b24c05a8": c(tp_slab_used, "slab_heat_transfer published to params"),
 "7717f4f9c7": c(transfer_fifth, "presets 0.002/0.010 = 1/5"),
 "b1be199cb2": c(cop_at_7, "compute_cop(7) == cop_nominal"),
 "06ac4860dc": c(zone_mass(True), "upper mass published and slows upper cooling"),
 "9dee2a9ce8": c(zone_mass(False), "lower mass published and slows lower cooling"),
 "caecde393f": c(inter_zone, "inter_zone_transfer closes floor gap"),
 "1688e77f3c": c(open_plan, "higher transfer couples floors more (open plan)"),
 "bac1f941b8": c(lambda: radiator_fraction(True), "frac 1 heats upper only"),
 "65c428b065": c(lambda: radiator_fraction(False), "0 = slab only, 1 = upper/radiators only"),
 "dda95c6780": c(solar_area, "compute_solar_gain linear in window_area"),
 "7acf3757f1": c(solar_fraction, "gain linear in SHGC"),
 "85dfc8bc54": c(tank_litres, "dhw_store capacity = litres*4.186/3600"),
 "2db2e8a1be": c(dhw_setpoint_target, "dhw_setpoint is charge ceiling"),
 "b76aeeb9fc": c(min_in_window, "_dhw_window_floors: min inside windows, idle outside"),
 "80242a3d77": c(daily_consumption, "dhw_draw_rates proportional to daily litres"),
 "9d5dc29a4d": c(dhw_cooling, "simulate_dhw_step at 45 °C loses rate per hour; reference 45/20"),
 "c6345d800c": c(dhw_cooling_seed, "service resets standby learner to given rate"),
 "91842f5a70": c(buffer_rate, "buffer UA*25 K / capacity == rate"),
 "39b72941d9": c(buffer_seed, "with a buffer sensor a quiet fall is learned; the service reseeds the rate and zeroes the count"),
 "7355cd12ae": c(schedule_on, "planner windows = configured; idle floor outside"),
 "898fae0999": c(schedule_off, "schedule off: FULL_DAY"),
 "fe55579419": c(windows_csv, "comma separated 24 h windows"),
 "236aa44806": c(windows_wrap, "22:00-02:00 covers 23 and 01"),
 "8850f1f33d": c(windows_empty_learned, "'' -> learned windows (schedule on)"),
 "532a636544": c(windows_bad, "refused windows_* and nothing written"),
 "cbb814616f": c(idle_min, "floor outside windows = idle min"),
 "f30ebb6ab1": c(legionella_heats, "_dhw_legionella_due only when enabled"),
 "0d68b6da07": c(legionella_70, "schema 55..70; hard max capped at 70"),
 "5f7f23dcf2": c(legionella_interval, "cycle placed before the interval deadline"),
 "2c8d778320": c(wind15, "effective_heat_loss_coefficient rises with wind"),
 "3c8b239b03": c(wind15, "1.15 at 1 m/s, 1.30 at 2"),
 "2e4300d849": c(wind15, "wind factor multiplies the loss coefficient"),
 "ec01744f66": c(rain_full, "rain factor on loss"),
 "aa6804eb0b": c(rain_full, "1.15 at >=2 mm/h, 1.075 at 1, none at 0.1"),
 "5500f19472": c(pid_speed, "ecl110 pid tau in update_ecl110_displace_state"),
 "bb7f4a7836": c(pid_speed, "lower tau reacts faster"),
 "083970a875": c(displace_min, "command clipped at displace_min"),
 "df626e4e99": c(displace_max, "command clipped at displace_max"),
 "619ac81d7d": c(silent_grammar, "weekly grammar parsed as DHW windows"),
 "3736e16d4a": c(silent_long, "FALSE part: measured_ceiling_kw uses the power entity's LIVE reading (any time, silent mode or not) as the ceiling, not a measured silent-mode ceiling; rest (control gating, fraction fallback) holds"),
 "d3ab53e3ac": c(silent_empty, "'' stored, rows gone"),
 "9bd1a98972": c(off_nothing, "coordinator solve: zero space and dhw power inside off window"),
 "6b9c72a817": c(off_example, "example parses and is accepted"),
 "c580f3f74f": c(off_preheats, "more energy before an off window than without it (flat price)"),
 "aa586c3347": c(off_overlap, "overlap refused"),
 "6e509a7882": c(off_empty, "'' removes off rows"),
 "afa69514d3": c(silent_fraction, "FALSE part: fraction floor 0.6 holds, but the replacing 'measured silent-mode ceiling' is the power entity's live reading (quiet_windows.measured_ceiling_kw)"),
 "40b84ad7b7": c(silent_one, "silent_cap_kw returns None at 1.0 (no power entity)"),
 "efbf488f52": c(tp_entry_id, "entry_id restricts"),
 "8853f19f69": c(sim_isolated, "live plan/options untouched"),
 "f601d58ddf": c(sim_delta, "cost_delta against live plan"),
 "af7b59ee95": c(sim_rate, "second call returns previous answer; card calls simulate_plan"),
 "9f255aa92c": c(sim_errors, "no plan / <4 prices / bad windows raise"),
 "1349bfbe1f": c(sim_field("target_temp", 22.0), "scratch_copies target_temp"),
 "c1b585969e": c(sim_field("min_temp", 19.0), "scratch_copies min_temp"),
 "b4f4bda898": c(sim_field("max_temp", 24.0), "scratch_copies max_temp"),
 "bc1beecae0": c(weight_dir, "comfort_weight changes simulated cost"),
 "10188a59dc": c(day_temp, "get_comfort_temp day"),
 "77b76f8392": c(night_temp, "get_comfort_temp night"),
 "dd129c2278": c(sim_field("dhw_setpoint", 52.0), "scratch dhw_setpoint"),
 "6d60e2ba98": c(sim_field("dhw_min_temperature", 44.0), "scratch dhw_min_temp"),
 "b7bb903063": c(day_start, "day temp from day_start_hour"),
 "b2776af39a": c(day_end, "night from day_end_hour"),
 "0a8496fcd1": c(sim_windows_example, "example parses"),
 "6bed9bafac": c(sim_windows_empty, "'' -> learned, or full day when schedule off"),
 "79c6f5ae55": c(wood_list, "wood_slots start/end/liters -> kW"),
 "17106a43a5": c(wood_shadow, "entry data/options unchanged"),
 "7f5cd1f553": c(wood_type, "birch/pine/mixed change energy"),
 "923e7dde70": c(wood_pack, "packed/loose"),
 "3fd1556c1d": c(wood_price, "price*litres/1000"),
 "f4f2d19b9b": c(wood_eff, "energy linear in percent"),
 "40a3894ba9": c(silent_one_simulate, "1.0 caps nothing; absent keeps stored fraction"),
 "ccfb93e13c": c(assign_set_clear, "handle_assign_entity set/clear"),
 "1bb070af3c": c(assign_card, "card calls assign_entity; writes entry.options"),
 "5f2e1aa70a": c(reloads_on_write, "async_update_options reloads on changed config"),
 "ff8640cda8": c(assign_key, "key from ASSIGNABLE_KEYS"),
 "1d0c9f1cb0": c(assign_set_clear, "entity stored"),
 "9e858922d0": c(assign_set_clear, "'' stores None"),
 "61a6028131": c(assign_validate, "missing / wrong domain refused"),
 "f839604184": c(assign_all, "omitted entry_id writes all"),
 "433dc6ba0d": c(valve_setpoint, "manual target stored and commanded when no target sensor is assigned"),
 "b229f3458a": c(valve_zero, "_command_valve_target with target 0 writes comfort_ceiling (= max_temp)"),
 "c8bcab3068": c(valve_ignored, "ignored for other keys"),
 "51bf322abc": c(topo_store, "layout and positions stored"),
 "453b0cb3c5": c(topo_rules, "catalog only; wood probe / valve needed"),
 "a900adadec": c(topo_keys, "both keys selectable"),
 "a81aa23c6d": c(positions_shape, "positions schema {place: [x,y]}"),
 "244e469b7c": c(positions_physics, "ThermalParameters ignores positions"),
 "51c75a7b4f": c(topo_dhw_switch, "dhw flag -> planned/modelled/setup"),
 "2ff2d346e3": c(topo_dhw_volume, "default volume only when none"),
 "471fc3cf63": c(topo_dhw_omit, "omitted leaves tank keys"),
 "c7d46452bd": c(topo_wood, "SRC: (detector part) wood flag gates external heat detector and setup drawing"),
 "a7e910b7ff": c(tank_coupling, "separate/joined"),
 "4fdeccb21d": c(pump_inlet, "buffer_bottom/joining_pipe"),
 "8ebfa2b4c4": c(exchanger, "coil/jacket"),
 "45553955a2": c(exchanger_separate, "refused without separate tank"),
 "719395810f": c(exchanger_omit, "omitted keeps stored"),
 "a4151a269a": c(sched_saves, "options written"),
 "9ca4da9b9c": c(sched_vs_sim, "apply writes; simulate does not"),
 "2c698756c1": c(sched_windows, "example stored"),
 "259d809ab0": c(sched_empty, "'' -> learned, or full day when schedule off"),
 "e931831324": c(sched_day_temp, "comfort_temp_day"),
 "23f972491e": c(sched_min_usable, "dhw_min_temp floor in windows"),
 "cef5cfcc44": c(sched_deadband, "must be <= setpoint-5"),
 "f70140057a": c(sched_entry_one, "entry_id restricts"),
 "7d910863f8": c(sched_entry_all, "omitted writes all"),
 "0c1adebcfc": c(silent_one_replaces, "1.0 replaces stored; absent keeps"),
 "1bb3825459": c(sched_setpoint_heats, "dhw_setpoint"),
 "78a443a197": c(sched_setpoint_persists, "written to options"),
 "1bb40a87e8": c(sched_target, "target_temperature written to options"),
 "59f58545d4": c(mp_pins, "20 h override pins steps; off outside slots"),
 "373143fb7c": c(mp_vs_schedule, "pins fixed until expiry"),
 "61a4f807f0": c(mp_safety, "cold room, cold tank and due legionella release the off pins"),
 "7410046b27": c(mp_list("space"), "space slot list ISO"),
 "c76ebaa108": c(mp_empty("space"), "[] forces off; omitted automatic"),
 "979b535220": c(mp_list("dhw"), "dhw slot list ISO"),
 "c9e3a71859": c(mp_empty("dhw"), "[] forces off; omitted automatic"),
 "af718bd680": c(mp_expires, "pins free past expires_at"),
 "2af90c5b77": c(mp_default, "default now+20 h, restarted each apply"),
 "b24fe10371": c(mp_horizon, "20 < horizon 24"),
 "b0470a9091": c(mp_entry("one"), "entry_id restricts"),
 "665b760461": c(mp_entry("all"), "omitted -> all"),
 "685d0158c5": c(clear_plan, "override removed"),
 "0bfe2cd4dc": c(clear_one, "entry_id restricts"),
 "2c4ea79657": c(clear_plan, "omitted -> all"),
 "b8d0df3410": c(restore_every_learner, "newest healthy in-band weekly snapshot holds, but NOT every learner: the duty-switch restart learner (coordinator._learner_snapshot_payloads lacks it) is not rolled back"),
 "a8f554cd1e": c(auto_rollback, "SRC: auto rollback only when drift inputs were healthy"),
 "f05ab35dc0": c(restore_continues, "restored state live, ring kept"),
 "51c40683c0": c(restore_none, "no snapshot raises"),
 "e6b3302f91": c(refit, "refit adopts scale; alarm and 3 settled days required"),
 "0437e58209": c(reset_undo, "undo point restored while newest snapshot"),
 "aa21a17999": c(refit, "default snapshot; refit option"),
 "0ff126a13c": c(lambda: HEAT()[0], "scale and ratio -> 1.0"),
 "00b963dda8": c(lambda: HEAT()[1], "comfort weight, dhw, cop, defrost unchanged"),
 "53fca53ef9": c(lambda: HEAT()[2], "handler requests refresh"),
 "8ad1473f44": c(diag_swaps, "report has 'unexplained'"),
 "37052370ad": c(diag_swaps, "diagnosis.attribute swaps power/outdoor/solar"),
 "329f3e556a": c(diag_swaps, "per input attribution"),
 "3b3450c653": c(diag_publish, "sv entity.sensor.prediction_accuracy.name is 'Prognosnoggrannhet', not 'Prognosträffsäkerhet'"),
 "70992996d0": c(diag_entry("one"), "entry_id restricts"),
 "320baa7ac3": c(diag_entry("all"), "omitted -> all"),
 "7913959828": c(dbg_bundle, "start/stop/status; 7-day span; diagnostics carries it"),
 "6f070eec0f": c(dbg_all, "start sets option / restarts finished; stop; status rows+bytes"),
 "c5aed060d5": c(dbg_returns, "status returned"),
 "ea07ec7dd9": c(dbg_actions, "DEBUG_ACTIONS"),
 "8f639896cf": c(dbg_entry("one"), "entry_id restricts"),
 "84ec64d652": c(dbg_entry("all"), "omitted -> all"),
 "46c7bd3d5d": c(reset_settings, "scopes settings/learners/both"),
 "24147ce668": c(reset_kept, "FACTORY_KEPT entities, topology, price source, fuse"),
 "b0737303c8": c(reset_undo, "undo point; restore service undoes until next snapshot"),
 "cd22eb364c": c(reset_reloads, "unload + setup"),
 "539fa66c93": c(reset_one, "entry_id required"),
 "1dcdf5f2bb": c(export_no_write, "brief+prompt, token absent, no writes"),
 "5b906d99bc": c(admin("export_tuning_brief"), "admin"),
 "2b14cc484d": c(exp_entry, "entry_id restricts"),
 "a6c6251e9a": c(exp_entry, "optional with one entry, required with two"),
 "ade15b4a4c": c(suggest_no_write, "parse against catalog, no writes (plant guard inside parse_tuning_answer)"),
 "ad242fcbba": c(suggest_stage, "stage=True stages; 5 min"),
 "5fcda40046": c(sug_entry, "entry_id restricts"),
 "54db3ce1af": c(suggest_twelve, "13 items refused"),
 "4aa9a9d820": c(suggest_one, "exactly one source"),
 "c2ff3eebfc": c(suggest_ai, "ai_task_entity asked instead"),
 "9d20b47018": c(suggest_stage, "staged proposal 5 min"),
}
UNVERIFIABLE = {
 "d1928650f2": "'billigaste' summarises a cost-plus-comfort optimum; no executed reading decides whether it means cheapest within comfort or cheapest outright (fetch, 24 h, actuate, publish hold)",
 "9ff0daa799": "",
 "86ba16bc51": "typical SHGC values of real glazing: physical-world claim, no code decides it",
}
del UNVERIFIABLE["9ff0daa799"]
CHECKS["6a7abae2be"] = c(set_mode_sets, "mode field sets coordinator mode")
CHECKS["9c841a0bb3"] = c(lambda: restore_entry("one"), "entry_id restricts restore")
CHECKS["2c1902f505"] = c(lambda: restore_entry("all"), "omitted -> every entry")
CHECKS["b847239ee7"] = c(lambda: reset_entry(), "omitted entry_id resets every entry")
CHECKS["25baf4a309"] = c(learners_pick, "learners: scale, ratio or both")
CHECKS["a19a67dd53"] = c(learners_pick, "empty learners -> both")
CHECKS["9ff0daa799"] = c(manual_run, "run_optimization produces a new plan")
NO_CLAIM = {
 "0420420974": "instruction (when to use the service)",
 "da30dd29ef": "instruction (when to use the service)",
}
