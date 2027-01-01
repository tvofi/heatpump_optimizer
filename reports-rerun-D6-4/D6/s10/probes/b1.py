"""D6-s10 b1: claims in the UI texts of /root/work/u1.txt."""
import asyncio, json, math, re
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

from probelib import check
from harness import FakeEntry, FakeHass, FakeState
from custom_components.heatpump_optimizer import (
    assistant, assistant_flow, boost, comfort_band as cb, config_flow as cf, const as c,
    coordinator as co, dhw_schedule as ds, fault_hold, fault_log, off_restore, optimizer as opt,
    presets, process_plant, pump_arbiter, pump_mode, quick_setup, room_source, scenario_offer,
    scenario_savings as ss, services, silent_mode, slab_seed, supply_hold, thermal_model as tm,
    zone_answers as za, zone_solver as zs, price_model,
)
from custom_components.heatpump_optimizer.entry_config import EntryConfig, two_zone_from_config

ROOT = __import__("pathlib").Path(c.__file__).parent
S = json.loads((ROOT / "strings.json").read_text())
run = asyncio.run
CF, TI = cf.HeatPumpOptimizerConfigFlow, cf.HeatPumpOptimizerOptionsFlow


def flow(data=None, states=None):
    f = CF(); h = FakeHass()
    for e, s in (states or {}).items():
        h.states.set(e, s)
    f.hass = h
    f._data = dict(data or {})
    return f


def fields(res):
    out = {}
    for m, w in res["data_schema"].schema.items():
        inner = cf._section_inner(w)
        if inner is not None:
            out.update(fields({"data_schema": inner}))
        else:
            out[str(m.schema)] = (m, w)
    return out


def required(res, key):
    import voluptuous as vol
    return isinstance(fields(res)[key][0], vol.Required)


async def _ok(_h, _t):
    return "ok"


def price_page(source):
    real = cf.validate_tibber_token
    cf.validate_tibber_token = _ok
    try:
        f = flow()
        return run(f.async_step_user({"name": "x", c.CONF_PRICE_SOURCE: source, "weather_entity": "weather.h"}))
    finally:
        cf.validate_tibber_token = real


U = "C/user/D"
check(U, "first page asks price source and weather", lambda: {c.CONF_PRICE_SOURCE, "weather_entity"} <= set(fields(run(flow().async_step_user()))))
check(U, "next page asks token or price sensor", lambda: "tibber_token" in fields(price_page(c.PRICE_SOURCE_TIBBER)) and "price_entity" in fields(price_page(c.PRICE_SOURCE_ENTITY)))


def after_token():
    real = cf.validate_tibber_token
    cf.validate_tibber_token = _ok
    try:
        f = flow()
        run(f.async_step_user({"name": "x", c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_TIBBER, "weather_entity": "weather.h"}))
        return run(f.async_step_price_tibber({"tibber_token": "t"}))["step_id"] == "user_sensors"
    finally:
        cf.validate_tibber_token = real


check(U, "optional sensors come after the price page", after_token)
W = "C/user/dd/weather_entity"
check(W, "weather entity is required", lambda: required(run(flow().async_step_user()), "weather_entity"))
check(W, "default plan horizon is 24 h", lambda: opt.OptimizationConfig.from_mapping({}).horizon_hours == 24.0, kind="value")
_now = datetime(2027, 1, 1, tzinfo=timezone.utc)
check(W, "wind and rain are read from the forecast row", lambda: co.current_weather([{"datetime": _now.isoformat(), "temperature": 1, "wind_speed": 4.0, "precipitation": 2.0}], _now + timedelta(minutes=5)) == (4.0, 2.0))

T = "C/price_tibber/dd/tibber_token"
check(T, "quarter-hour query asks QUARTER_HOURLY", lambda: "QUARTER_HOURLY" in price_model.TIBBER_PRICE_QUERY_QUARTER, kind="value")


def tibber_fallback():
    seen = []

    async def post(session, token, body):
        seen.append(body)
        return 200, {"errors": [{"message": "no"}]}

    real = price_model._tibber_post
    price_model._tibber_post = post
    try:
        run(price_model.pull_prices(None, {"tibber_token": "t"}, None, "SEK"))
    finally:
        price_model._tibber_post = real
    return len(seen) == 2 and "QUARTER_HOURLY" in seen[0] and "QUARTER_HOURLY" not in seen[1]


check(T, "falls back to hourly query when quarter query fails", tibber_fallback)


def reconf(source, **stored):
    entry = FakeEntry(data={c.CONF_PRICE_SOURCE: source, "weather_entity": "weather.h", **stored}, options={})
    f = flow()
    f._reconfigure_entry = entry
    f._first_screen = {c.CONF_PRICE_SOURCE: source}
    step = "price_tibber" if source == c.PRICE_SOURCE_TIBBER else "price_sensor"
    own, other = ("tibber_token", "price_entity") if step == "price_tibber" else ("price_entity", "tibber_token")
    return run(f._price_page(step, own, other, None, None)), entry


for unit, src, other in (("C/price_tibber/dd/price_entity", c.PRICE_SOURCE_TIBBER, "price_entity"), ("C/price_sensor/dd/tibber_token", c.PRICE_SOURCE_ENTITY, "tibber_token")):
    check(unit, "stored other-source value is shown on reconfigure", lambda src=src, other=other: other in fields(reconf(src, **{other: "sensor.p"})[0]) and other not in fields(reconf(src)[0]))

    def kept(src=src, other=other, cleared=False):
        entry = FakeEntry(data={c.CONF_PRICE_SOURCE: src, "weather_entity": "weather.h", other: "sensor.p"}, options={})
        f = flow()
        f.hass.config_entries.entries.append(entry)
        f._reconfigure_entry = entry
        f._unique_id = "u"
        type(f).unique_id = property(lambda s: "u")
        try:
            run(f._async_save_reconfigure({c.CONF_PRICE_SOURCE: src, "weather_entity": "weather.h", **({} if cleared else {other: "sensor.p"})}))
        finally:
            del type(f).unique_id
        v = {**entry.data, **entry.options}.get(other)
        return v is None if cleared else v == "sensor.p"

    check(unit, "left alone it is kept", kept)
    check(unit, "cleared it is removed", lambda kept=kept: kept(cleared=True))
check("C/price_tibber/dd/price_entity", "price entity unread under Tibber", lambda: not cf._reads_price_entity({c.CONF_PRICE_SOURCE: "tibber", "price_entity": "s"}) and cf._reads_price_entity({c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY}))

# quick setup
check("C/quick_setup/dd/buffer_tank", "yes records 500 l, default is 35 l", lambda: quick_setup.QUICK_SETUP_BUFFER_VOLUME == 500.0 and c.DEFAULT_BUFFER_TANK_VOLUME == 35.0, kind="value")
check("C/quick_setup/dd/buffer_tank", "derive writes 500 on yes", lambda: quick_setup.derive({quick_setup.FIELD_BUFFER_TANK: True}).get(c.CONF_BUFFER_TANK_VOLUME) == 500.0)
def _buf(mode):
    return tm.ThermalParameters.from_config({c.CONF_BUFFER_TANK_VOLUME: 500.0, c.CONF_MIXING_VALVE_MODE: mode}).topology_layout


check("C/quick_setup/dd/buffer_tank", "without a throttling valve the layout has no valve to plan a store through", lambda: _buf("none") == "no_valve" and _buf("manual") != "no_valve")
TZ = "C/quick_setup/dd/two_zone"
check(TZ, "on gives two-zone, off one", lambda: two_zone_from_config(quick_setup.derive({quick_setup.FIELD_TWO_ZONE: True})) and not two_zone_from_config(quick_setup.derive({quick_setup.FIELD_TWO_ZONE: False})))
WB = "C/quick_setup/dd/wood_buffer_tank"


def two_tank(top=True, valve=True, two=True, layout=None):
    cfg = {c.CONF_TWO_ZONE_MODE: "on" if two else "off", c.CONF_BUFFER_TANK_VOLUME: 500.0}
    if top:
        cfg[c.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.w"
    if valve:
        cfg[c.CONF_MIXING_VALVE_MODE] = "manual"
    if layout:
        cfg[c.CONF_TOPOLOGY_LAYOUT] = layout
    return tm.ThermalParameters.from_config(cfg).two_tank_modelled


check(WB, "two-tank model with top sensor, valve and two zones", lambda: two_tank() is True)
check(WB, "not without the top sensor", lambda: two_tank(top=False) is False)
check(WB, "not without a throttling valve", lambda: two_tank(valve=False) is False)
check(WB, "not with one zone", lambda: two_tank(two=False) is False)
check(WB, "not when a single-tank layout is chosen", lambda: two_tank(layout="single_tank_valve") is False)
WF = "C/quick_setup/dd/wood_furnace"
check(WF, "on records the furnace", lambda: quick_setup.derive({quick_setup.FIELD_WOOD_FURNACE: True})[c.CONF_WOOD_FURNACE_ENABLED] is True)

# scenario
def scfg(**k):
    return EntryConfig.from_mapping({c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_TEMPLATE, **k})


check("C/scenario_savings/dd/scenario_flat_price", "flat template price is the stored constant", lambda: ss._resolve_template_price(scfg(scenario_template=c.SCENARIO_TEMPLATE_FLAT, scenario_flat_price=0.7), 9.0)[0] == 0.7 == ss._resolve_template_price(scfg(scenario_template=c.SCENARIO_TEMPLATE_FLAT, scenario_flat_price=0.7), 0.1)[0])
sc = lambda: scfg(scenario_template=c.SCENARIO_TEMPLATE_SCALED, scenario_scale=2.0, scenario_offset=0.5)
check("C/scenario_savings/dd/scenario_offset", "offset added after scaling", lambda: ss._resolve_template_price(sc(), 3.0)[0] == 6.5)
check("C/scenario_savings/dd/scenario_scale", "scale multiplies spot", lambda: ss._resolve_template_price(sc(), 10.0)[0] == 20.5)
check("C/scenario_savings/dd/scenario_template", "templates build distinct counterfactual prices", lambda: ss._resolve_template_price(sc(), 3.0)[0] != ss._resolve_template_price(scfg(scenario_template=c.SCENARIO_TEMPLATE_FLAT), 3.0)[0])

# temperature
def oc(**k):
    return opt.OptimizationConfig.from_mapping(k)


NI = "C/temperature/dd/comfort_temp_night"
check(NI, "night target used outside the day window", lambda: oc(comfort_temp_night=17.0, comfort_temp_day=21.0).get_comfort_temp(2.0) == 17.0)
_d = lambda: oc(day_start_hour=7, day_end_hour=22, comfort_temp_day=21.0, comfort_temp_night=18.0)
check("C/temperature/dd/day_end_hour", "night value from the end hour", lambda: _d().get_comfort_temp(21.9) == 21.0 and _d().get_comfort_temp(22.0) == 18.0)
check("C/temperature/dd/day_start_hour", "day value from the start hour", lambda: _d().get_comfort_temp(6.9) == 18.0 and _d().get_comfort_temp(7.0) == 21.0)
MX = "C/temperature/dd/max_temperature"
check(MX, "plan aims at comfort, not at max", lambda: oc(max_temperature=25.0, comfort_temp_day=21.0).get_comfort_temp(12.0) == 21.0 and oc(max_temperature=25.0).get_temp_bounds(12.0)[1] == 25.0)
MN = "C/temperature/dd/min_temperature"
check(MN, "night limit is 0.5 K lower by default", lambda: oc(min_temperature=19.0).get_temp_bounds(12.0)[0] == 19.0 and oc(min_temperature=19.0).get_temp_bounds(2.0)[0] == 18.5)
check(MN, "economy lowers 1.5 K", lambda: zs.widened_floor(19.0, (c.ECONOMY_MIN_TEMP_WIDENING,)) == 17.5)
check(MN, "open window lowers 1 K", lambda: c.OPEN_WINDOW_RELAX_C == 1.0, kind="value") if hasattr(c, "OPEN_WINDOW_RELAX_C") else check(MN, "open window lowers 1 K", lambda: co.OPEN_WINDOW_RELAX_C == 1.0, kind="value")


def relax(enabled, tripped, mode="auto"):
    o = co.HeatPumpOptimizerCoordinator.__new__(co.HeatPumpOptimizerCoordinator)
    o._learned = NS(vent_cusum=NS(tripped=tripped))
    o._mode = mode
    o._ctx = NS(_config=NS(open_window_relax_enabled=enabled))
    return sum(o._floor_widening())


check(MN, "window relax only when enabled and detected", lambda: relax(True, True) == 1.0 and relax(False, True) == 0 and relax(True, False) == 0)
check(MN, "widening never takes the floor below 15", lambda: zs.widened_floor(16.0, (1.5, 1.0)) == 15.0)
NM = "C/temperature/dd/night_min_offset"
check(NM, "night floor is min minus offset", lambda: oc(min_temperature=19.0, night_min_offset=2.0).get_temp_bounds(2.0)[0] == 17.0)
check(NM, "zero offset keeps minimum at night", lambda: oc(min_temperature=19.0, night_min_offset=0.0).get_temp_bounds(2.0)[0] == 19.0)

# thermal
def pre(emitter, area=100.0, two=False):
    return presets.derive(presets.BuildingPreset(heated_area_m2=area, lower_emitter=emitter, two_zone=two))


SH, SM = "C/thermal/dd/slab_heat_transfer", "C/thermal/dd/slab_thermal_mass"
check(SH, "radiator circuit 100 m2 about 0.2, floor about 1", lambda: abs(pre("radiators")["slab_heat_transfer"] - 0.2) < 0.05 and abs(pre("floor")["slab_heat_transfer"] - 1.0) < 0.25)
check(SM, "radiator 100 m2 near 0.2 kWh/C", lambda: abs(pre("radiators")["slab_thermal_mass"] - 0.2) < 0.05)
check(SM, "heated slab 100 m2 near 10 kWh/C", lambda: abs(pre("floor")["slab_thermal_mass"] - 10.0) < 2.5)

# building / prefill
UE = "C/building_describe/dd/upper_floor_emitter"
def up(two, e):
    return presets.derive(presets.BuildingPreset(upper_emitter=e, two_zone=two))
def house(two, e):
    a = {quick_setup.FIELD_TWO_ZONE: two, c.CONF_UPPER_EMITTER: e, c.CONF_LOWER_EMITTER: "floor"}
    return tm.ThermalParameters.from_config(quick_setup.derive(a))


check(UE, "two-zone: upper emitter changes upper heat store and delivery", lambda: house(True, "floor") != house(True, "radiators"))
check(UE, "one zone: upper emitter has no effect", lambda: up(False, "floor") == up(False, "radiators"))
PW = "C/device_prefill/dd/heat_pump_max_power"
from custom_components.heatpump_optimizer import modbus_prefill as mp, device_prefill as dp
def plant(cap, cop):
    return mp._plant({"unit_capacity": ("sensor.c", str(cap), float(cap))}, {c.CONF_HEAT_PUMP_COP_NOMINAL: cop})[c.CONF_HEAT_PUMP_MAX_POWER]
check(PW, "capacity divided by nominal COP in force", lambda: plant(9.0, 3.0) == 3.0 and plant(9.0, 4.5) == 2.0)
PF = "C/device_prefill/dd/heat_pump_fault_entity"
def infer(cur):
    return mp.infer({c.CONF_HEAT_PUMP_FAULT_ENTITY: ("binary_sensor.a", "off", 0.0)}, cur)
check(PF, "suggested only while the slot is empty", lambda: infer({}).get(c.CONF_HEAT_PUMP_FAULT_ENTITY) == "binary_sensor.a" and c.CONF_HEAT_PUMP_FAULT_ENTITY not in infer({c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.b"}))
check(PF, "Tuya fault role maps to this slot", lambda: dp.__dict__ and any(v[0] == c.CONF_HEAT_PUMP_FAULT_ENTITY for d in dp.__dict__.values() if isinstance(d, dict) for k, v in d.items() if k == ("binary_sensor", "fault")), kind="value")


def hold(minutes, enabled=True):
    h = FakeHass()
    now = datetime.now(timezone.utc) - timedelta(seconds=5)
    h.states.set("binary_sensor.f", FakeState("on", last_updated=now - timedelta(minutes=minutes)))
    return fault_hold.holding(FakeEntry(data={}, options={}), h, {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f", c.CONF_FAULT_HOLD: enabled}, off=False, now=now)


for u in (PF, "C/user_sensors/dd/heat_pump_fault_entity"):
    check(u, "Fault hold default on", lambda: c.DEFAULT_FAULT_HOLD is True, kind="value")
    check(u, "suspends after 10 min on, not before", lambda: hold(11) is True and hold(9) is False and hold(11, False) is False)
FU = "C/user_sensors/dd/heat_pump_fault_entity"
check(FU, "numeric fault reading is coded in hex", lambda: fault_log.flag_text("sensor.f", "255") == ("bitmap", "0x00FF"))

# dhw
D = "C/dhw/D"
check("C/dhw/dd/dhw_cooling_rate", "reference 45 C tank in 20 C room", lambda: (c.DHW_COOLING_REFERENCE_TANK_TEMP, c.DHW_COOLING_REFERENCE_AMBIENT_TEMP) == (45.0, 20.0), kind="value")


def learner():
    from custom_components.heatpump_optimizer import dhw_learning as dl
    p = tm.ThermalParameters.from_config({c.CONF_DHW_COOLING_RATE: 0.5})
    async def save():
        pass
    cls = next(v for v in vars(dl).values() if isinstance(v, type) and "superseded" in vars(v))
    return cls(lambda: p, lambda **k: None, save)


check("C/dhw/dd/dhw_cooling_rate", "changing the setting restarts learning", lambda: learner().superseded({"cooling_configured": 0.3, "cooling_samples": 5}) and not learner().superseded({"cooling_configured": 0.5, "cooling_samples": 5}))


def planner_windows(sched, windows):
    p = tm.ThermalParameters.from_config({c.CONF_DHW_ENABLED: True, c.CONF_DHW_SCHEDULE_ENABLED: sched, c.CONF_DHW_WINDOWS: windows})
    from custom_components.heatpump_optimizer import dhw_planner as pl
    o = pl.DhwPlanner.__new__(pl.DhwPlanner)
    o.model = NS(params=p)
    return o._effective_dhw_windows()[0]


for u in ("C/dhw/dd/dhw_schedule_enabled", D):
    check(u, "schedule on plans only the entered windows", lambda: planner_windows(True, "06:00-08:00") == [(6.0, 8.0)])
check("C/dhw/dd/dhw_schedule_enabled", "schedule off keeps hot all day", lambda: planner_windows(False, "06:00-08:00") == [ds.FULL_DAY])
W2 = "C/dhw/dd/dhw_windows"
check(W2, "plain windows apply every day", lambda: ds.parse_weekly_windows("06:00-08:30, 17:00-22:00") is None and ds.parse_windows("06:00-08:30, 17:00-22:00") == [(6.0, 8.5), (17.0, 22.0)])
check(W2, "weekdays/weekend selector", lambda: ds.parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30") == [[(6.0, 8.5)]] * 5 + [[(8.0, 9.5)]] * 2)
check(W2, "specific day selectors", lambda: ds.parse_weekly_windows("Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30") == [[(5.5, 7.0)]] + [[(6.0, 8.0)]] * 4 + [[(8.0, 9.5)]] * 2)


SP = "C/dhw/dd/dhw_setpoint"
check(SP, "disinfection temperature may exceed the limit", lambda: cf._dhw_legionella_warning({c.CONF_DHW_SETPOINT: 50.0, c.CONF_DHW_LEGIONELLA_TEMP: 60.0}, {}) is not None)
def store(setp, mn):
    return cb.combi_store_needs(tm.ThermalParameters.from_config({c.CONF_COMBI_STORE: "tank_in_tank", c.CONF_DHW_ENABLED: True, c.CONF_DHW_SETPOINT: setp, c.CONF_DHW_MIN_TEMP: mn, c.CONF_BUFFER_TANK_VOLUME: 500.0}))
check(SP, "combi: limit gives way where the tap minimum needs a hotter tank", lambda: store(40.0, 45.0) > 40.0)
check(SP, "no credit: minimum must stay under the limit (pair refused)", lambda: cf._dhw_min_too_close({c.CONF_DHW_SETPOINT: 45.0, c.CONF_DHW_MIN_TEMP: 50.0}, {}))

# user sensors
BT = "C/user_sensors/dd/buffer_tank_temp_entity"
SW = "C/user_sensors/dd/heat_pump_switch_entity"
check(SW, "switch restored on at HA stop", lambda: off_restore._STOP_RESTORES[pump_arbiter.SUPPLY] is True)
check(SW, "restore turns the switch on", lambda: pump_arbiter._supply_restorer({c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p"}).neutral == 1.0)
MO = "C/user_sensors/dd/heat_pump_mode_entity"
check(MO, "cooling / DHW-only cannot heat house; heating-only cannot make hot water", lambda: not pump_mode.MODES[pump_mode.MODE_COOL].space_heat and not pump_mode.MODES[pump_mode.MODE_DHW].space_heat and not pump_mode.MODES[pump_mode.MODE_HEAT].dhw)
check(MO, "no reading assumes full capability", lambda: pump_mode.capability(None).space_heat and pump_mode.capability(None).dhw)
check(MO, "No cooling circuit defaults off (no write)", lambda: c.DEFAULT_NO_COOLING_CIRCUIT is False, kind="value")
SL = "C/user_sensors/dd/solar_location"
def loc(cfgloc):
    o = co.HeatPumpOptimizerCoordinator.__new__(co.HeatPumpOptimizerCoordinator)
    o._ctx = NS(_config=NS(solar_location=cfgloc))
    o.hass = NS(config=NS(latitude=60.0, longitude=24.0))
    return o._solar_location()
check(SL, "defaults to HA home location", lambda: loc(None) == (60.0, 24.0) and loc({"latitude": 1.0, "longitude": 2.0}) == (1.0, 2.0))
def fetch(source):
    o = co.HeatPumpOptimizerCoordinator.__new__(co.HeatPumpOptimizerCoordinator)
    o._open_meteo = "stale"
    o._solar_forecast_source = lambda: source
    o._solar_location = lambda: None
    o._ctx = NS()
    seen = []
    real = co.log_held
    co.log_held = lambda *a, **k: seen.append(1)
    try:
        run(o._fetch_solar_forecast())
    finally:
        co.log_held = real
    return bool(seen)
check(SL, "coordinate used only with Open-Meteo source", lambda: fetch(c.SOLAR_SOURCE_OPEN_METEO) and not fetch(c.SOLAR_SOURCE_WEATHER))
FR = "C/user_sensors/dd/floor_return_temp_entity"
def fed(emitter, **k):
    cfg = {c.CONF_LOWER_EMITTER: emitter, c.CONF_UPPER_EMITTER: "radiators", c.CONF_SLAB_THERMAL_MASS: 0.2, c.CONF_HEATED_AREA: 100.0, **k}
    return slab_seed.above_room_limit(cfg, tm.ThermalParameters.from_config(cfg))
check(FR, "floor loop ignores readings more than 12 K above room", lambda: slab_seed.above_room(33.1, 21.0, fed("floor", slab_thermal_mass=10.0)) and not slab_seed.above_room(32.9, 21.0, fed("floor", slab_thermal_mass=10.0)))
check(FR, "radiator loop has no limit", lambda: math.isinf(fed("radiators", two_zone_mode="off")))
check(FR, "two-zone radiators on both floors keeps the limit", lambda: fed("radiators", two_zone_mode="on") == 12.0)

# weather
RM = "C/weather_sensitivity/dd/rain_heat_loss_multiplier"
def lossf(mult, rain):
    m = tm.ThermalModel(tm.ThermalParameters.from_config({c.CONF_RAIN_HEAT_LOSS_MULTIPLIER: mult}))
    return m.effective_heat_loss_coefficient(0.15, 0.0, rain)


check(RM, "1.0 makes rain irrelevant; >1 adds loss", lambda: lossf(1.0, 3.0) == lossf(1.0, 0.0) and lossf(1.3, 3.0) > lossf(1.3, 0.0))

# zones
def ans(**k):
    return za.ZoneAnswer(label="a", **k)
ZD, ZN = "C/zone_group/dd/zone_day_c", "C/zone_group/dd/zone_night_c"
def zc(day, night=None):
    return zs.ZoneComfort("a", (), day, night, None, None, True, True)
check(ZD, "empty follows the house", lambda: zs.with_house_band(opt.OptimizationConfig(), zc(None)) == zc(None))
check(ZD, "no emitter needs a day target", lambda: za.answer_problem(ans(emitter=za.EMITTER_NONE), []) == ("day_c", "zone_target_needed"))
check(ZN, "empty keeps day target round the clock", lambda: zs.with_house_band(opt.OptimizationConfig(), zc(20.0)).night_c == 20.0)
check("C/zone_group/dd/zone_rooms", "a thermometer only in one zone", lambda: za.answer_problem(za.ZoneAnswer(label="b", rooms=("r",)), [ans(rooms=("r",))]) == ("rooms", "zone_room_taken"))
check("C/zones/dd/two_zone", "on runs two-zone, off one zone despite zone fields", lambda: two_zone_from_config({c.CONF_TWO_ZONE_MODE: "on"}) and not two_zone_from_config({c.CONF_TWO_ZONE_MODE: "off", c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0}))


def zg():
    house = tm.ThermalParameters.from_config({c.CONF_TWO_ZONE_MODE: "off"})
    groups = za.build_groups([za.ZoneAnswer(label=n) for n in "abc"], {}, house)
    return all(tm.ThermalParameters.from_config({c.CONF_ZONE_GROUPS: groups, c.CONF_TWO_ZONE_MODE: m}).nzone_active for m in ("on", "off"))


check("C/zone_groups/D", "stored zones override the one/two-zone choice", zg)

# assistant
check("C/assistant_setup/D", "setup suggestions exclude temperatures", lambda: not any("temp" in k for k in assistant.SETUP_KEYS))
check("C/assistant_setup_ai_task/D", "setup suggestions exclude temperatures", lambda: not any("temp" in k for k in assistant.build_setup_brief()["questions"]))
for u in ("C/assistant_setup/D", "C/assistant_setup_ai_task/D"):
    check(u, "reply proposing a comfort temperature is not accepted", lambda: not assistant.parse_setup_answer(json.dumps({"format": "hpo-suggest/1", "items": [{"key": "comfort_temp_day", "value": 23, "reason": "x"}]})).accepted if hasattr(assistant.parse_setup_answer(""), "accepted") else not assistant.parse_setup_answer(json.dumps({"format": "hpo-suggest/1", "items": [{"key": "comfort_temp_day", "value": 23, "reason": "x"}]})).items)


def ai_send():
    seen = {}

    async def go():
        h = FakeHass()

        async def call(domain, service, data=None, **k):
            seen.update(data)
            return {"data": {"format": "hpo-suggest/1", "items": []}}

        h.services.async_call = call
        real = assistant_flow.ai_task_available
        assistant_flow.ai_task_available = lambda x: True
        try:
            await assistant_flow.async_answer_from_ai_task(h, "ai_task.x", "PROMPT-TEXT", ["two_zone"])
        finally:
            assistant_flow.ai_task_available = real
    run(go())
    return seen["instructions"] == "PROMPT-TEXT" and seen["entity_id"] == "ai_task.x"


check("C/assistant_setup_ai_task/D", "shown text is sent to the chosen AI Task entity", ai_send)

# config errors
def E(key, fn):
    check("config/error/" + key, "refusal fires exactly on the stated condition", fn)


def errs(cand):
    return cb.errors(cand, {})


E("comfort_outside_band", lambda: errs({c.CONF_COMFORT_TEMP_DAY: 25.0, c.CONF_MAX_TEMP: 23.0}).get(c.CONF_COMFORT_TEMP_DAY) == "comfort_outside_band" and errs({c.CONF_COMFORT_TEMP_NIGHT: 22.0, c.CONF_COMFORT_TEMP_DAY: 21.0}).get(c.CONF_COMFORT_TEMP_NIGHT) == "night_above_day")
E("day_window_empty", lambda: "day_window_empty" in errs({c.CONF_DAY_START_HOUR: 8, c.CONF_DAY_END_HOUR: 8}).values() and "day_window_empty" not in errs({c.CONF_DAY_START_HOUR: 8, c.CONF_DAY_END_HOUR: 9}).values())
E("max_below_target", lambda: "max_below_target" in errs({c.CONF_MAX_TEMP: 20.0, c.CONF_TARGET_TEMP: 21.0}).values() and "max_below_target" not in errs({c.CONF_MAX_TEMP: 21.0, c.CONF_TARGET_TEMP: 21.0}).values())
E("min_above_target", lambda: "min_above_target" in errs({c.CONF_MIN_TEMP: 22.0, c.CONF_TARGET_TEMP: 21.0}).values() and "min_above_target" not in errs({c.CONF_MIN_TEMP: 21.0, c.CONF_TARGET_TEMP: 21.0}).values())
E("night_below_limit", lambda: "night_below_limit" in errs({c.CONF_COMFORT_TEMP_NIGHT: 18.0, c.CONF_MIN_TEMP: 19.0}).values() and "night_below_limit" not in errs({c.CONF_COMFORT_TEMP_NIGHT: 18.5, c.CONF_MIN_TEMP: 19.0}).values())
E("min_power_above_max", lambda: cf._power_errors({c.CONF_HEAT_PUMP_MIN_POWER: 5.0, c.CONF_HEAT_PUMP_MAX_POWER: 3.0}, {}) != {} and cf._power_errors({c.CONF_HEAT_PUMP_MIN_POWER: 1.0, c.CONF_HEAT_PUMP_MAX_POWER: 3.0}, {}) == {})
def flowt(two):
    return cf._prefill_errors({c.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow"}, {c.CONF_TWO_ZONE_MODE: two}).get(c.CONF_MIXING_VALVE_WRITE_TARGET_KIND)
E("flow_target_needs_two_zone", lambda: flowt("off") == "flow_target_needs_two_zone" and flowt("on") is None)
E("heat_curve_entity_in_use", lambda: all(cf._written_entity_collision({c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.x", k: "number.x"}) == {"base": "heat_curve_entity_in_use"} for k in (c.CONF_SPACE_SETPOINT_ENTITY, c.CONF_MIXING_VALVE_WRITE_ENTITY, c.CONF_COMPRESSOR_FREQ_ENTITY, c.CONF_HEAT_PUMP_MODE_ENTITY)) and cf._written_entity_collision({c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.x"}) == {})
E("invalid_dhw_windows", lambda: ds.spec_problem("nonsense") == ds.ERROR_INVALID and ds.ERROR_INVALID == "invalid_dhw_windows" and ds.spec_problem("06:00-08:30, 17:00-22:00") is None)
E("price_entity_required", lambda: cf.price_entity_error(FakeHass(), {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY}, {}) == "price_entity_required")
E("tibber_token_required", lambda: run(cf.tibber_token_error(FakeHass(), "")) == "tibber_token_required")
E("scenario_entity_required", lambda: all(scenario_offer.validate_entity_selection(FakeHass(), None, s, "SEK", 1.0) == {c.CONF_SCENARIO_ENTITY: "scenario_entity_required"} for s in (c.SCENARIO_SOURCE_TEMPLATE, c.SCENARIO_SOURCE_EXTERNAL)))
E("scenario_currency_mismatch", lambda: ss.currency_mismatch("EUR", "SEK", 1.0) and not ss.currency_mismatch("EUR", "SEK", 11.0) and not ss.currency_mismatch("SEK", "SEK", 1.0))
def sil(fr, win="22:00-06:00"):
    return cf._silent_schedule_errors({c.CONF_SILENT_MODE_WINDOWS: win, c.CONF_SILENT_MODE_FRACTION: fr}, {})
E("silent_mode_fraction_uncapped", lambda: sil(1.0).get(c.CONF_SILENT_MODE_FRACTION) == "silent_mode_fraction_uncapped" and sil(0.9) == {})
def under(mod, fr):
    return silent_mode.no_level_left({c.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", c.CONF_SILENT_MODE_FRACTION: fr, c.CONF_HEAT_PUMP_MAX_POWER: 4.0, c.CONF_HEAT_PUMP_MIN_POWER: 3.0, c.CONF_COMPRESSOR_MODULATION: mod})
E("silent_mode_under_floor", lambda: under("on_off", 0.7) and not under("on_off", 0.8) and not under("modulating", 0.7))
E("silent_mode_window_too_short", lambda: cf._prefill_errors({c.CONF_SILENT_MODE_WINDOWS: "22:00-22:10"}, {}).get(c.CONF_SILENT_MODE_WINDOWS) == "silent_mode_window_too_short" and ds.MIN_WINDOW_MINUTES == 15)
E("stored_value_out_of_range", lambda: (lambda s, r: bool(r))(*cf._fit_stored_values(__import__("voluptuous").Schema({__import__("voluptuous").Optional("x", description={"suggested_value": 50}): cf.selector.NumberSelector(cf.selector.NumberSelectorConfig(min=0, max=10))}))))
E("zone_night_above_day", lambda: za.answer_problem(ans(day_c=20.0, night_c=21.0), []) == ("night_c", "zone_night_above_day") and za.answer_problem(ans(day_c=20.0, night_c=20.0), []) is None)
E("zone_night_needs_day", lambda: za.answer_problem(ans(night_c=18.0), []) == ("day_c", "zone_night_needs_day"))
E("zone_no_emitter", lambda: __import__("custom_components.heatpump_optimizer.zone_flow", fromlist=["x"]) is not None and zone_none())
E("zone_target_needed", lambda: za.answer_problem(ans(emitter=za.EMITTER_NONE), []) == ("day_c", "zone_target_needed") and za.answer_problem(ans(emitter=za.EMITTER_NONE, day_c=19.0), []) is None)


def zone_none():
    from custom_components.heatpump_optimizer import zone_flow as zf
    cls = next(v for v in vars(zf).values() if isinstance(v, type) and "groups" in vars(v))
    o = cls.__new__(cls)
    o.draft = (za.ZoneAnswer(label="a", emitter=za.EMITTER_NONE, day_c=19.0),)
    o.config = lambda: {}
    o.overview = lambda e=None: e
    return run(o.groups({zf.FIELD_PICK: zf.PICK_DONE})) == {"base": "zone_no_emitter"}


# exceptions
def raised(fn):
    try:
        r = fn()
        if asyncio.iscoroutine(r):
            run(r)
    except Exception as e:
        return e
    return None


def X(name, fn):
    check(f"exceptions/{name}/message", "raised under the stated condition with its placeholders filled", fn)


def msg_ok(e, name, **want):
    if e is None or e.translation_key != name:
        return False
    ph = dict(e.translation_placeholders or {})
    S["exceptions"][name]["message"].format(**ph)
    return all(ph.get(k) == v for k, v in want.items())


def viol(cand, variant):
    v = [x for x in cb.violations(cand, {}) if x.variant == variant]
    if not v:
        return False
    text = S["exceptions"]["comfort_band_" + variant]["message"].format(**cb.numbers(v))
    return "{" not in text


X("comfort_band_day_outside_band", lambda: viol({c.CONF_COMFORT_TEMP_DAY: 25.0}, "day_outside_band"))
X("comfort_band_day_window_empty", lambda: viol({c.CONF_DAY_START_HOUR: 9, c.CONF_DAY_END_HOUR: 8}, "day_window_empty"))
X("comfort_band_max_below_target", lambda: viol({c.CONF_MAX_TEMP: 20.0}, "max_below_target"))
X("comfort_band_min_above_target", lambda: viol({c.CONF_MIN_TEMP: 22.0}, "min_above_target"))
X("comfort_band_night_above_day", lambda: viol({c.CONF_COMFORT_TEMP_NIGHT: 22.0, c.CONF_COMFORT_TEMP_DAY: 21.0}, "night_above_day"))
X("comfort_band_night_below_limit", lambda: viol({c.CONF_COMFORT_TEMP_NIGHT: 17.0}, "night_below_limit"))
X("comfort_band_night_outside_band", lambda: viol({c.CONF_COMFORT_TEMP_NIGHT: 24.0, c.CONF_MAX_TEMP: 23.0}, "night_outside_band"))
X("apply_topology_exchanger_tank", lambda: msg_ok(raised(lambda: services._refuse_plumbing(FakeHass(), "x", {next(iter(process_plant.DHW_ANSWERS)): "y"}, {c.CONF_DHW_ENABLED: False}, None)), "apply_topology_exchanger_tank"))


def entries(*opts):
    h = FakeHass()
    out = []
    for i, o in enumerate(opts):
        e = FakeEntry(data={}, options=dict(o))
        e.entry_id = f"e{i}"
        h.config_entries.entries.append(e)
        out.append(e)
    return h, out


def dup():
    h, es = entries({"weather_entity": "weather.h"}, {"weather_entity": "weather.h", c.CONF_INDOOR_TEMP_ENTITY: "sensor.t"})
    for e in es:
        e.unique_id = cf.entry_identity(e.options)
    h.states.set("sensor.t", FakeState("20"))
    real = services._loaded_entries
    services._loaded_entries = lambda hs, t=None: [es[0]]
    try:
        e = raised(lambda: services.handle_assign_entity(h, NS(data={"key": c.CONF_INDOOR_TEMP_ENTITY, "entity_id": "sensor.t"})))
    finally:
        services._loaded_entries = real
    return msg_ok(e, "assign_entity_duplicate", key=c.CONF_INDOOR_TEMP_ENTITY) and c.CONF_INDOOR_TEMP_ENTITY not in es[0].options


X("assign_entity_duplicate", dup)


def shared():
    slot = next(iter(room_source._SLOT_FIELDS))
    keys = {role: key for key, role in room_source._SLOT_FIELDS[slot].items()}
    wood = c.CONF_WOOD_TANK_TOP_ENTITY
    h, es = entries({wood: "switch.z", keys["kind"]: "stove"})
    e = raised(lambda: services._refuse_shared_entity(es, keys["flag"], "switch.z"))
    return msg_ok(e, "assign_entity_shared", entity_id="switch.z", key=wood)


X("assign_entity_shared", shared)
def block(channel, **data):
    return raised(lambda: services._refuse_block_shape(NS(data=data), channel, channel != boost.CHANNEL_ALL))
X("block_length_needs_all", lambda: msg_ok(block(boost.CHANNEL_DHW, duration=30), "block_length_needs_all", channel=boost.CHANNEL_DHW) and block(boost.CHANNEL_DHW) is None)
X("boost_all_needs_block", lambda: msg_ok(raised(lambda: services.handle_set_boost(FakeHass(), NS(data={"channel": boost.CHANNEL_ALL, "active": True, "block": False}))), "boost_all_needs_block"))


def fr(done):
    real_t, real_f = services._manual_targets, services.async_factory_reset
    async def f(coord, scope):
        return done
    services._manual_targets = lambda h, e: [("e1", None)]
    services.async_factory_reset = f
    try:
        return raised(lambda: services.handle_factory_reset(FakeHass(), NS(data={"entry_id": "e1", "scope": "all"})))
    finally:
        services._manual_targets, services.async_factory_reset = real_t, real_f


X("factory_reset_not_applied", lambda: msg_ok(fr(False), "factory_reset_not_applied", entry_id="e1") and fr(True) is None)


def unread():
    class St:
        async def async_read_landed(self):
            return False
    real = co._restored_stores
    co._restored_stores = lambda x: ()
    try:
        return run(co.async_factory_reset(NS(_snapshot_store=St()), "all")) is False
    finally:
        co._restored_stores = real


X("factory_reset_not_applied", unread)


def tankless(key, **kw):
    real = services.has_hot_water
    services.has_hot_water = lambda co_: co_
    try:
        return (raised(lambda: services._refuse_hot_water_without_tank([("e1", False)], key, "x", **kw)),
                raised(lambda: services._refuse_hot_water_without_tank([("e1", True)], key, "x", **kw)))
    finally:
        services.has_hot_water = real


X("manual_plan_no_hot_water", lambda: msg_ok(tankless("manual_plan_no_hot_water")[0], "manual_plan_no_hot_water", entry_ids="e1") and tankless("manual_plan_no_hot_water")[1] is None)
X("set_thermal_params_no_hot_water", lambda: msg_ok(tankless("set_thermal_params_no_hot_water", keys="dhw_setpoint")[0], "set_thermal_params_no_hot_water", entry_ids="e1", keys="dhw_setpoint"))
one, two = [("e", NS(effective_config={c.CONF_TWO_ZONE_MODE: "off"}))], [("e", NS(effective_config={c.CONF_TWO_ZONE_MODE: "on"}))]
hf = c.SINGLE_ZONE_HOUSE_FIELDS[0] if hasattr(c, "SINGLE_ZONE_HOUSE_FIELDS") else services.SINGLE_ZONE_HOUSE_FIELDS[0]
X("set_thermal_params_house_field_two_zone", lambda: msg_ok(raised(lambda: services._refuse_house_fields_on_two_zones(two, {hf: 5})), "set_thermal_params_house_field_two_zone", field=hf) and raised(lambda: services._refuse_house_fields_on_two_zones(one, {hf: 5})) is None)
def zonef(t, f):
    return raised(lambda: services._refuse_zone_fields_on_one_zone(t, {f: 3}))
def zf_():
    f = next(iter(sorted(services.TWO_ZONE_FIELDS)))
    return msg_ok(zonef(one, f), "set_thermal_params_zone_field_one_zone", field=f) and zonef(two, f) is None
X("set_thermal_params_zone_field_one_zone", zf_)


def win(name, spec, token):
    def f():
        try:
            ds.parse_windows(spec)
        except ds.DHWWindowError as err:
            e = services._windows_refused(err.reason, err.token)
            return msg_ok(e, name, token=token)
        return False
    X(name, f)


win("windows_empty_range", "07:00-07:00", "07:00-07:00")
win("windows_invalid_hour", "06:00-25:00", "25:00")
win("windows_invalid_minute", "06:75-08:00", "06:75")
win("windows_invalid_range", "0600", "0600")
win("windows_invalid_time", "ab-08:00", "ab")
win("windows_selector_without_range", "weekdays", "weekdays")
check("exceptions/windows_invalid_hour/message", "24:00 itself is accepted", lambda: ds.parse_windows("06:00-24:00") == [(6.0, 24.0)])


def place(prices):
    import numpy as np
    from custom_components.heatpump_optimizer import dhw_planner as pl
    return pl.place_legionella_step(np.array(prices, float), 0, len(prices), np.zeros(len(prices), bool))


check("C/dhw/dd/dhw_legionella_interval_days", "disinfection takes the cheapest step before the deadline", lambda: place([5, 3, 1, 4]) == 2 and place([1, 3, 5, 4]) == 0)


def credit(temp):
    from custom_components.heatpump_optimizer import legionella as lg
    o = lg.LegionellaGuard.__new__(lg.LegionellaGuard)

    class St:
        async def async_wait_for_read(self):
            pass

    o.store, o._config, o.last_cycle = St(), {}, None
    o._params = lambda: NS(dhw_legionella_temp=60.0)
    seen = []

    async def save():
        seen.append(1)

    o.async_save = save
    o._publish = lambda **k: None
    o.hass, o.entry_id = FakeHass(), "e"
    try:
        run(o.async_track(temp))
    except AttributeError:
        pass
    return o.last_cycle is not None


check("C/user_sensors/dd/dhw_temp_entity", "a tank reading at the disinfection temperature resets the timer, whatever heated it", lambda: credit(60.0) and not credit(50.0))
