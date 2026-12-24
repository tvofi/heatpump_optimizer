"""D6.M2 group A, third pass: further prose of docs/configuration.md lines 1-740."""
import asyncio, json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np
from lib import claim, ROOT
import r12_d6_flow_claims as F
import r12_d6_coordinator_claims as C
import r12_d6_golden_claims as G
import golden
from harness import FakeHass, FakeState
from heatpump_optimizer import config_flow as cf, const as c

D = "docs/configuration.md"
BASE = {"tibber_token": "x", "weather_entity": "weather.home"}
EN = json.load(open(ROOT / "custom_components/heatpump_optimizer/translations/en.json"))
OPT = EN["options"]["step"]
run = asyncio.run
_C = {}


def solve(name, **over):
    k = (name, repr(over))
    if k not in _C:
        _C[k] = G.run_scenario(name, over or None)[1]
    return _C[k]


def fields(step, stored=None, flow="options"):
    return {f["key"]: f for f in F.inspect_step(flow, step, stored=stored)["fields"]}


def model(**kw):
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    return ThermalModel(ThermalParameters.from_config(kw))


# ---- screen 1 and menus
for quote, step in [("| Hot water tank and inlet | Under **Hot water tank & circulation**.", "hot_water_tank"),
                    ("| Hot water circulation | Under **Hot water tank & circulation**.", "hot_water_pumps"),
                    ("| Grid peak tariff | Under **Grid tariffs & fuse protection**.", "grid"),
                    ("| Transfer fees and contract | Under **Grid tariffs & fuse protection**.", "grid_fees"),
                    ("| Fuse and peak guards | Under **Grid tariffs & fuse protection**.", "grid_connection"),
                    ("| Thermal model (expert) | Under **Thermal model & zones (expert)**.", "thermal_model"),
                    ("| Two-zone model | Under **Thermal model & zones (expert)**.", "thermal_model_zones")]:
    want = quote.split("**")[1]

    def _f(step=step, want=want):
        node = next(n for n in cf._MENU_NODES if n.step == step)
        return (OPT[node.menu]["title"], True)
    _f.__name__ = "under_" + step
    claim(D, quote, (want, True), f"config_flow:_MENU_NODES parent of {step}")(_f)


@claim(D, "Three of the pages save nothing", ({}, {}, {}), "options flow submit")
def save_nothing():
    out = []
    for step, data in [("setup_overview", {}), ("all_settings", {}), ("find_setting", {})]:
        fl, e = F._make_flow("options", stored=dict(BASE))
        run(getattr(fl, "async_step_" + step)(data))
        out.append(dict(e.options))
    return tuple(out)


@claim(D, "*Close* saves and closes.", ("create_entry", 2.5), "config_flow:_save")
def close():
    fl, e = F._make_flow("options", stored=dict(BASE))
    r = run(fl.async_step_tuning({"after_save": "close", "price_weight": 2.5, "comfort_weight": 5.0, "optimization_interval": 30}))
    return (str(r["type"]).split(".")[-1].lower(), r["data"]["price_weight"])


def menu_titles(path):
    out, node = [], next(n for n in cf._MENU_NODES if n.step == path)
    while node.menu in OPT and node.menu != "init":
        out.append(OPT["init"]["menu_options"].get(node.step) or OPT[node.menu]["menu_options"][node.step])
        node = next(n for n in cf._MENU_NODES if n.step == node.menu)
    out.append(OPT["init"]["menu_options"][node.step])
    return list(reversed(out))


@claim(D, "turn it on", ["Heating system & building", "Thermal model & zones (expert)", "Two-zone model"], "config_flow:_MENU_NODES")
def path():
    return menu_titles("thermal_model_zones")


@claim(D, "A pump that cannot run below its min power at all, only on or off, is declared", ("Compressor runs below min power", "No: on/off"), "translations")
def onoff_label():
    return (OPT["thermal_model"]["data"]["compressor_modulation"], EN["selector"]["compressor_modulation"]["options"]["on_off"])


@claim(D, "otherwise the plan may book steps below the minimum as averages", (True, False), "optimizer solve clamp_planned_levels")
def below_min():
    def low(clamp):
        p = solve("shoulder", opt_overrides={"clamp_planned_levels": clamp})["power_schedule"]
        return any(1e-3 < v < 1.0 - 1e-3 for v in p)
    return (low(False), low(True))


@claim(D, "**Describe my building (recommended)** opens this screen.", ("Describe my building (recommended)", "building_describe"), "config_flow:async_step_building")
def describe():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    m = run(fl.async_step_building())["menu_options"]
    k = next(k for k, v in m.items() if v.startswith("Describe"))
    return (m[k], run(getattr(fl, "async_step_" + k)())["step_id"])


@claim(D, "**Enter thermal values directly** opens this screen.", ("Enter thermal values directly", "thermal"), "config_flow:async_step_building")
def direct():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    m = run(fl.async_step_building())["menu_options"]
    return (m["thermal"], run(fl.async_step_thermal())["step_id"])


@claim(D, "The direct path continues on the two-zone and solar screen", "zones", "config_flow:async_step_thermal")
def cont():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    d = run(fl.async_step_thermal())["data_schema"]({})
    return run(fl.async_step_thermal(d))["step_id"]


@claim(D, "from which the thermal masses, the heat-loss coefficient and the slab", (True,) * 4, "presets:derive")
def derived():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    run(fl.async_step_building_describe({"building_era": "pre_1960"}))
    return tuple(k in fl._data for k in ("house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer"))


@claim(D, "Lower means a sluggish floor that must be charged further in advance; radiators sit far higher.", True, "presets:derive transfer per mass")
def radiator_transfer():
    from heatpump_optimizer import presets as p
    a = p.derive(p.BuildingPreset(lower_emitter="floor"))
    b = p.derive(p.BuildingPreset(lower_emitter="radiators"))
    return b["slab_heat_transfer"] / b["slab_thermal_mass"] > 3 * a["slab_heat_transfer"] / a["slab_thermal_mass"]


@claim(D, "0.25 kW/°C across a 20-degree gap means about 5 kW of demand.", 5.0, "thermal_model:effective_heat_loss_coefficient")
def demand():
    return round(model(house_heat_loss_coefficient=0.25).effective_heat_loss_coefficient(0.25) * 20, 2)


@claim(D, "Off: the house is modelled as one zone whatever the fields say.", False, "thermal_model:from_config")
def off_one_zone():
    return model(two_zone_mode="off", upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0, upper_floor_heat_loss=0.1).params.two_zone_enabled


@claim(D, "| Wind sensitivity | 0.03 | 0.0–0.5, 0.01 steps | Extra heat loss per m/s of wind", 1.03, "thermal_model:effective_heat_loss_coefficient")
def wind():
    return round(model(wind_sensitivity_factor=0.03).effective_heat_loss_coefficient(1.0, 1.0) / model().effective_heat_loss_coefficient(1.0, 0.0), 4)


@claim(D, "Raise it if the house noticeably cools on windy days.", True, "thermal_model:effective_heat_loss_coefficient")
def wind_up():
    return model(wind_sensitivity_factor=0.1).effective_heat_loss_coefficient(1.0, 5.0) > model(wind_sensitivity_factor=0.03).effective_heat_loss_coefficient(1.0, 5.0)


@claim(D, "Loss multiplier while it is raining.", (1.15, 1.15), "thermal_model:effective_heat_loss_coefficient at 0.5 and 3 mm/h")
def rain():
    m = model(rain_heat_loss_multiplier=1.15)
    dry = m.effective_heat_loss_coefficient(1.0)
    return tuple(round(m.effective_heat_loss_coefficient(1.0, 0.0, mm) / dry, 4) for mm in (0.5, 3.0))


@claim(D, "1.0 means rain makes no difference.", 1.0, "thermal_model:effective_heat_loss_coefficient")
def rain1():
    m = model(rain_heat_loss_multiplier=1.0)
    return round(m.effective_heat_loss_coefficient(1.0, 0.0, 5.0) / m.effective_heat_loss_coefficient(1.0), 4)


@claim(D, "Around 5 lets the house drift freely inside your allowed range; 10 keeps it noticeably closer to target", True, "optimizer solve comfort_weight")
def cweight():
    def dev(w):
        t = solve("winter_single_no_dhw", opt_overrides={"comfort_weight": w})["room_temp_trajectory"]
        return float(np.mean(np.abs(np.array(t) - 21.0)))
    return dev(10.0) < dev(5.0) * 0.85


@claim(D, "Heat pump nominal COP | 3.5 | 1.5–6.0 | As above.", True, "config_flow:thermal vs building_extras")
def as_above():
    a = fields("thermal", None, "config")
    b = fields("building_extras", None, "config")
    return all(a[k]["selector_config"] == b[k]["selector_config"] for k in b)


@claim(D, "Off removes hot water from the plan.", (True, 0.0), "optimizer solve dhw off")
def nodhw():
    from heatpump_optimizer import quick_setup as q
    p = solve("winter_single_no_dhw")
    return (q.derive({"dhw_tank": False})["dhw_enabled"] is False, float(sum(p["dhw_power_schedule"] or [0])))


@claim(D, "the next 24 hours", 24, "const horizon")
def horizon():
    from heatpump_optimizer import optimizer as o
    cfg = getattr(o, "OptimizationConfig")()
    return cfg.horizon_hours


@claim(D, "Heat Pump Cost Optimizer.", "Heat Pump Cost Optimizer", "manifest:name")
def mname():
    return json.load(open(ROOT / "custom_components/heatpump_optimizer/manifest.json"))["name"]


@claim(D, "Entity names use the fixed device name, Heat Pump Optimizer.", "Heat Pump Optimizer", "coordinator:device_info")
def devname():
    _, _, coord = C._seed_coordinator("minimal", {"name": "My cabin"})
    return coord.device_info["name"]


@claim(D, "failure is reported as a", "cannot_connect", "config_flow:validate_tibber_token")
def netfail():
    class S:
        def post(self, *a, **k):
            raise OSError("down")
    orig = cf.async_get_clientsession
    cf.async_get_clientsession = lambda h: S()
    try:
        return run(cf.validate_tibber_token(FakeHass(), "t"))
    finally:
        cf.async_get_clientsession = orig


@claim(D, "| Tibber API token | none | A new token from developer.tibber.com. |", ("reauth_successful", "newtok"), "config_flow:async_step_reauth_confirm")
def reauth():
    from harness import FakeEntry
    orig = cf.validate_tibber_token

    async def ok(h, t):
        return "ok"
    cf.validate_tibber_token = ok
    try:
        fl, _ = F._make_flow("config")
        e = FakeEntry(data=dict(BASE))
        fl.hass.config_entries.entries.append(e)
        fl._reauth_entry = e
        r = run(fl.async_step_reauth_confirm({"tibber_token": "newtok"}))
    finally:
        cf.validate_tibber_token = orig
    return (r["reason"], {**e.data, **e.options}.get("tibber_token"))


# ---- switch hold
def sw(state, age_min, value, mode="auto", boost=False):
    from heatpump_optimizer import supply_hold as s
    h = FakeHass()
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    st = FakeState(state)
    st.last_changed = now - timedelta(minutes=age_min)
    h.states.set("switch.hp", st)
    inp = NS(config={**BASE, "heat_pump_switch_entity": "switch.hp"}, hass=h, mode=mode, action=None)
    held = NS()
    boosts = NS(active=lambda ch, t: boost)
    return s.hold_supply(held, lambda: inp, boosts, value, now)


@claim(D, "In *auto* and *economy* mode it is never switched off less than 10 minutes after it came on", (None, False, None, None), "supply_hold:hold_supply")
def hold10():
    return (sw("on", 5, False), sw("on", 11, False), sw("off", 5, True), sw("on", 5, False, mode="economy"))


@claim(D, "The age is the switch's own, whoever switched it", 7.0, "supply_hold:switch_age")
def age():
    from heatpump_optimizer import supply_hold as s
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    return s.switch_age(NS(last_changed=now - timedelta(minutes=7)), now).total_seconds() / 60


@claim(D, "A boost, the other modes and the measurement experiment are not held.", (False, False), "supply_hold:hold_supply")
def nothold():
    return (sw("on", 5, False, boost=True), sw("on", 5, False, mode="comfort"))


# ---- entities
def ents(cfg=None, states=None):
    hass, entry, coord = C._seed_coordinator("minimal", cfg, states)
    run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return C._collect_entities(hass, entry), coord


def all_attrs(e):
    return {a for plat in e.values() for i in plat.values() for a in (i["extra_state_attributes"] or {})}


@claim(D, "Published as `measured_heat_output_kw` on the Recommended Power sensor.", True, "sensor:RecommendedPower attributes")
def attr_heat():
    e, _ = ents()
    return any("measured_heat_output_kw" in (i["extra_state_attributes"] or {}) for k, i in e["sensor"].items() if "recommended" in k)


@claim(D, "the `energy_meter` attribute of the Measured Power sensor", True, "sensor:MeasuredPower attributes")
def attr_energy():
    e, _ = ents()
    return any("energy_meter" in (i["extra_state_attributes"] or {}) for k, i in e["sensor"].items() if "measured" in k)


@claim(D, "The **Away** switch and the **Away Expected Return** datetime are their own", (True, True), "switch/datetime platforms")
def away_ents():
    e, _ = ents()
    return (any("away" in k for k in e["switch"]), any("away" in k for k in e["datetime"]))


@claim(D, "The temperature the thermostat entity shows and sets", (21.0, 22.0), "climate:target_temperature")
def climate_target():
    from heatpump_optimizer import climate
    e, coord = ents()
    out = []
    added = []
    run(climate.async_setup_entry(coord.hass, coord.entry, lambda es, *a: added.extend(es)))
    out.append(added[0].target_temperature if hasattr(added[0], "target_temperature") else added[0].native_target_temperature)
    coord.entry.options = {**coord.entry.options, "target_temperature": 22.0}
    hass, entry, coord2 = C._seed_coordinator("minimal", {"target_temperature": 22.0})
    out.append(coord2.target_temperature)
    return tuple(out)


@claim(D, "**Compressor Starts** sensor counts *realised* starts and needs a power meter", (False, True), "sensor:compressor starts availability")
def starts():
    from heatpump_optimizer import sensor
    out = []
    for cfg in (None, {"heat_pump_power_entity": "sensor.pp"}):
        hass, entry, coord = C._seed_coordinator("minimal", cfg, {"sensor.pp": {"state": "2000", "attributes": {"unit_of_measurement": "W"}}})
        run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        added = []
        run(sensor.async_setup_entry(hass, entry, lambda es, *a: added.extend(es)))
        x = next(a for a in added if "starts" in str(getattr(a, "_attr_translation_key", "")))
        x.hass = hass
        out.append(bool(x.available and x.native_value is not None))
    return tuple(out)


# ---- repairs / lower floor
@claim(D, "Without it the lower zone is modelled from the main room sensor and labelled as modelled", ("lower_floor_modelled", True), "coordinator notice + strings")
def lower():
    _, _, coord = C._seed_coordinator("minimal", {"two_zone_mode": "on"})
    seen = []
    coord._config_notices = NS(report=lambda h, k, v: seen.append((k, v)))
    coord._audit_lower_floor_sensor()
    return (seen[0][0], seen[0][1])


# ---- mold
@claim(D, "Required for the guard: without a live reading it stays off regardless of the switch.", (None, True), "coordinator:mold_floor_series")
def mold_live():
    out = []
    for states in (None, {"sensor.hum": {"state": "80", "attributes": {"unit_of_measurement": "%"}}}):
        _, _, coord = C._seed_coordinator("minimal", {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.hum"}, states)
        run(coord._update_current_state())
        v = coord.mold_floor_series(np.array([-10.0]))
        out.append(None if v is None else True)
    return tuple(out)


@claim(D, "How far below the mold floor the measured room may fall before the Mold Floor Breach", (False, True, True), "binary_sensor:MoldFloorBreach.is_on")
def breach():
    from heatpump_optimizer.binary_sensor import MoldFloorBreachBinarySensor as B
    def on(short):
        fake = NS(_floor=lambda: (18.0, short), _margin_c=lambda: 0.5)
        return B.is_on.fget(fake)
    return (on(0.4), on(0.5), on(1.0))


@claim(D, "A value below your minimum temperature lowers the floor to it on those days.", True, "optimizer solve holiday floor")
def holiday_floor():
    cfg = golden.make(dhw=False)["optimizer"].config
    day = datetime(2026, 1, 15, 12)
    cfg.holiday_comfort_day = cfg.holiday_comfort_night = cfg.min_temp - 2.0
    cfg.holiday_dates = frozenset({day.date()})
    return (cfg.get_temp_bounds(12.0, when=day)[0] < cfg.min_temp - 1.0
            and cfg.get_temp_bounds(12.0, when=day + timedelta(days=1))[0] == cfg.min_temp)


# ---- prefill from device
def rec(uid, tk, domain="sensor", platform="tuya_heat_pump", name=None):
    from heatpump_optimizer import device_prefill as d
    return d.EntityRecord(platform=platform, unique_id=uid, entity_id=f"{domain}.{tk}", original_name=name, translation_key=tk, device_class=None, unit=None, state_class=None)


@claim(D, "as a one-entity list: the Tuya integration's *Fault Description*.", ["sensor.fault_description"], "modbus_prefill:infer list slot")
def faulttext():
    from heatpump_optimizer import modbus_prefill as m
    return m.infer({c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ("sensor.fault_description", "OK", 1.0)}, {}).get(c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES)


@claim(D, "A GCHV package's four alarm sensors are not suggested", False, "modbus_prefill:candidates/infer")
def noalarmtext():
    from heatpump_optimizer import modbus_prefill as m
    snap = {k: (v.entity_ids[0], "1", v.scale) for k, v in m.candidates("hp").items()}
    return c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES in m.infer(snap, {})


@claim(D, ["The GCHV alarm registers also report non-blocking warnings", "Suggested only while the slot is empty: the Tuya integration's *Fault Alarm*"], ("binary_sensor.hp_alarm", False), "modbus_prefill:candidates fault")
def hpalarm():
    from heatpump_optimizer import modbus_prefill as m
    ids = m.candidates("hp")[c.CONF_HEAT_PUMP_FAULT_ENTITY].entity_ids
    snap = {c.CONF_HEAT_PUMP_FAULT_ENTITY: (ids[0], "off", 1.0)}
    return (ids[0], c.CONF_HEAT_PUMP_FAULT_ENTITY in m.infer(snap, {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.mine"}))


# ---- heat meter span
@claim(D, "A span whose counter went backwards (a meter reset)", (None, 2.0), "heat_energy:EnergyCounter.observe")
def backwards():
    from heatpump_optimizer import heat_energy as h
    cls = next(v for v in vars(h).values() if isinstance(v, type) and hasattr(v, "delta_over") and hasattr(v, "observe"))
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    x = cls()
    x.observe(10.0, t)
    x.observe(5.0, t + timedelta(minutes=30))
    a = x.step
    x.observe(7.0, t + timedelta(minutes=60))
    return (a, x.step)


# ---- DHW toggle units
@claim(D, "Leave it off unless the heat pump really heats a tank; the other fields only apply while it is on.", (False, 0.0), "optimizer solve dhw off")
def dhwoff():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P.from_config({"dhw_enabled": False, "dhw_tank_volume": 200.0})
    return (p.dhw_enabled, float(sum(solve("winter_single_no_dhw")["dhw_power_schedule"] or [0])))


@claim(D, "Leave empty to let the integration learn your habits from actual usage.", True, "dhw_planner:_effective_dhw_windows")
def learns():
    from heatpump_optimizer.dhw_planner import DhwPlanner
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    pattern = [0.2] * 24
    pattern[13] = 10.0
    p = P.from_config({"dhw_windows": "", "dhw_tank_volume": 200.0})
    p.dhw_hourly_draw_pattern = pattern
    fake = NS(model=NS(params=p))
    w, learned = DhwPlanner._effective_dhw_windows(fake)
    return bool(learned and any(a <= 13 < b for a, b in w))
