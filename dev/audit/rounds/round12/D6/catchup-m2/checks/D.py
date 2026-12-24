"""Group D: README, setup, automations, architecture, product page, blueprints."""
import ast, asyncio, json, re, sys, functools
from datetime import timedelta, timezone
from pathlib import Path
import yaml
from lib import claim, ROOT
sys.path.append(str(__import__("pathlib").Path.home() / ".local/lib/python3.13/site-packages"))
import jinja2
import r12_d6_coordinator_claims as h
import r12_d6_flow_claims as f
from heatpump_optimizer import const as c

R, S, A, AR, I = "README.md", "docs/setup.md", "docs/automations.md", "docs/architecture.md", "docs/index.html"
BP = "blueprints/automation/"
PKG = ROOT / "custom_components/heatpump_optimizer"
STR = json.loads((PKG / "translations/en.json").read_text())
MIN = {"tibber_token": "x", "weather_entity": "weather.home"}
DHW = {**MIN, c.CONF_DHW_ENABLED: True}


@functools.lru_cache(maxsize=None)
def built(cfg_json, states_json="{}"):
    saved = h.dt_util.DEFAULT_TIME_ZONE
    h.dt_util.DEFAULT_TIME_ZONE = timezone.utc
    h.dt_util.freeze(h.NOW)
    try:
        h.PRESETS["d"] = json.loads(cfg_json)
        hass, entry, coord = h._seed_coordinator("d", states=json.loads(states_json))
        if "sensor.indoor" not in json.loads(cfg_json).values():
            pass
        asyncio.run(coord._update_current_state())
        coord._forecast_arrays(h.NOW)
        coord.data = coord._build_data_dict()
        ents = []
        for plat, mod in h.PLATFORMS:
            def add(es, *a, plat=plat, **k):
                for e in es:
                    e.hass = hass
                    ents.append((plat, e))
            asyncio.run(mod.async_setup_entry(hass, entry, add))
        return hass, entry, coord, ents
    finally:
        h.dt_util.freeze(None)
        h.dt_util.DEFAULT_TIME_ZONE = saved


def B(cfg=None, states=None):
    return built(json.dumps(cfg or DHW, sort_keys=True), json.dumps(states or {}, sort_keys=True))


def name(plat, e):
    tk = getattr(e, "_attr_translation_key", None)
    return STR["entity"].get(plat, {}).get(tk, {}).get("name")


def enabled(e):
    return bool(getattr(e, "entity_registry_enabled_default", getattr(e, "_attr_entity_registry_enabled_default", True)))


def by(plat, n, cfg=None, states=None):
    return next(e for p, e in B(cfg, states)[3] if p == plat and name(p, e) == n)


def census(cfg=None):
    ents = B(cfg)[3]
    return {p: sum(1 for q, _ in ents if q == p) for p, _ in ents}


# ---- census ----
@claim(R, ["All 84 entities appear"], 84, "platforms:async_setup_entry")
def total(): return len(B()[3])


@claim(R, "### Sensors (62 total)", 62, "sensor:async_setup_entry")
def n_sensor(): return census()["sensor"]


@claim(R, "### Binary Sensors (6 total)", 6, "binary_sensor:async_setup_entry")
def n_bin(): return census()["binary_sensor"]


@claim(R, "### Buttons (7 total)", 7, "button:async_setup_entry")
def n_btn(): return census()["button"]


HYB = {**DHW, "hybrid_source_enabled": True, "mixing_valve_mode": "manual", "room_temperature_entities": ["sensor.indoor"], "pump_duty_mode": "observe", "hybrid_source_cost": 0.8, "hybrid_source_capacity_kw": 10.0}


@claim(R, "more exist only while their feature is configured", 7, "platforms:async_setup_entry(hybrid,rooms,duty)")
def conditional():
    return len(B(HYB)[3]) - len(B()[3])


@claim(R, ["Twenty entities (nineteen sensors and", "Disabled by default: Buffer Tank Temperature"],
       (19, 1, sorted("Buffer Tank Temperature|Compressor Frequency Advisor|Compressor Starts|Cost Contract Comparison|Cost Monthly Peak Power|Cost Power Headroom|DHW Heavy Day Demand|DHW Mixed Water|DHW Temperature|Floor Heating Return Temperature|Heat-Curve Displace|Heat-Curve Effective Displace|Lower Floor Temperature|Measured Power|Slab Temperature (Estimated)|Solar Surplus Forecast|Upper Floor Temperature|Valve Target Recommendation|Wood-Burn Night Advisor|Wood Cheaper Than Heat Pump".split("|"))),
       "entity:entity_registry_enabled_default")
def disabled_default():
    off = [(p, name(p, e)) for p, e in B()[3] if not enabled(e)]
    return (sum(p == "sensor" for p, _ in off), sum(p == "binary_sensor" for p, _ in off), sorted(n for _, n in off))


@claim(R, "six more are disabled by default too", 6, "entity:entity_registry_enabled_default(no tank)")
def six_more():
    off = lambda cfg: {name(p, e) for p, e in B(cfg)[3] if not enabled(e)}
    return len(off(MIN) - off(DHW))


@claim(R, "DHW Boost and Block DHW are unavailable and disabled by default", ((False, False), (False, False)), "switch:DHWEntityMixin")
def dhw_switches():
    return tuple((by("switch", n, MIN).available, enabled(by("switch", n, MIN))) for n in ("DHW Boost", "Block DHW"))


# ---- sensor table: unit and Diagnostic ----
UNITS = {"Optimal Setpoint": "°C", "Recommended Power": "kW", "Cost Electricity Price (now)": "SEK/kWh",
         "Plan Predicted Savings": "SEK", "Plan Savings Percentage": "%", "Cost Predicted": "SEK", "Cost Baseline": "SEK",
         "DHW Heating Cost (next 24 h)": "SEK", "Plan Monthly Savings": "SEK", "Cost Contract Comparison": "SEK/kWh",
         "Lifetime Space Heating Cost": "SEK", "DHW Cost (lifetime)": "SEK", "Lifetime Total Heating Cost": "SEK",
         "Indoor Temperature (Optimizer)": "°C", "Indoor Temperature (Predicted)": "°C", "Outdoor Temperature (Optimizer)": "°C",
         "Upper Floor Temperature": "°C", "Lower Floor Temperature": "°C", "Floor Heating Return Temperature": "°C",
         "Slab Temperature (Estimated)": "°C", "Buffer Tank Temperature": "°C", "DHW Temperature": "°C",
         "Measured Power": "kW", "Lifetime Space Heating Energy": "kWh", "DHW Energy (lifetime)": "kWh", "Lifetime Total Energy": "kWh",
         "Cost Monthly Peak Power": "kW", "Cost Power Headroom": "kW", "Compressor Frequency Advisor": "Hz", "Solar Irradiance": "W/m²",
         "Solar Heat Gain": "kW", "Solar Surplus Forecast": "kWh", "Thermal Battery Charge": "%", "Thermal Battery Energy": "kWh",
         "DHW Setpoint Advisor": "°C", "DHW Mixed Water": "L", "DHW Heavy Day Demand": "kWh", "Prediction Accuracy": "°C",
         "Heat-Curve Displace": "°C", "Heat-Curve Effective Displace": "°C", "Valve Target Recommendation": "°C", "Sensor-Gap Advisor": "SEK"}


def _unit_check(n, u):
    claim(R, f"| {n} | ", u, "sensor:native_unit_of_measurement")(
        lambda: getattr(by("sensor", n), "native_unit_of_measurement", None))


for _n, _u in UNITS.items():
    _unit_check(_n, _u)

DIAG = ["Predictive Optimization Insight", "Optimization Status", "Optimization Schedule", "Optimization Schedule Steps", "Next Optimization",
        "Last Optimization", "Indoor Temperature (Predicted)", "Learning Model Status", "Compressor Starts", "Compressor Frequency Advisor",
        "DHW Setpoint Advisor", "DHW Heavy Day Demand", "Prediction Accuracy", "Learning Comfort Weight", "Heat-Curve Displace",
        "Heat-Curve Effective Displace", "Valve Target Recommendation", "Sensor-Gap Advisor", "Wood-Burn Night Advisor", "Model Restart Advisor", "Cost Contract Comparison"]


def _diag(n):
    claim(R, f"| {n} | ", "diagnostic", "sensor:entity_category")(
        lambda: str(getattr(by("sensor", n), "entity_category", None) or getattr(by("sensor", n), "_attr_entity_category", None)))


for _n in DIAG:
    _diag(_n)


# ---- conditional enablement ----
def _probe(n, key, q):
    claim(R, q, (False, True), "sensor:entity_registry_enabled_default(probe configured)")(
        lambda: (enabled(by("sensor", n)), enabled(by("sensor", n, {**DHW, key: "sensor.p"}))))


_probe("Lower Floor Temperature", c.CONF_LOWER_FLOOR_TEMP_ENTITY, "| Lower Floor Temperature |")
_probe("Floor Heating Return Temperature", c.CONF_FLOOR_RETURN_TEMP_ENTITY, "| Floor Heating Return Temperature |")
_probe("Slab Temperature (Estimated)", c.CONF_FLOOR_RETURN_TEMP_ENTITY, "| Slab Temperature (Estimated) |")
_probe("Buffer Tank Temperature", c.CONF_BUFFER_TANK_TEMP_ENTITY, "| Buffer Tank Temperature |")
_probe("DHW Temperature", c.CONF_DHW_TEMP_ENTITY, "| DHW Temperature |")
_probe("DHW Mixed Water", c.CONF_DHW_TEMP_ENTITY, "| DHW Mixed Water |")


@claim(R, "| Heat-Curve Displace |", (False, True), "sensor:entity_registry_enabled_default(curve entity)")
def curve_on():
    return (enabled(by("sensor", "Heat-Curve Displace")), enabled(by("sensor", "Heat-Curve Displace", {**DHW, c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.x"})))


@claim(R, "| Valve Target Recommendation |", (False, True, True, True), "sensor:_MixingValveGate")
def valve_modes():
    return (enabled(by("sensor", "Valve Target Recommendation")),) + tuple(
        enabled(by("sensor", "Valve Target Recommendation", {**DHW, "mixing_valve_mode": m})) for m in ("manual", "smart_read", "smart_write"))


@claim(R, "| Heat Pump Action |", sorted(["off", "hot_water", "eco", "normal", "pre_heat", "boost", "comfort", "idle", "system_identification", "unknown"]), "sensor:HeatPumpActionSensor.options")
def actions():
    return sorted(by("sensor", "Heat Pump Action").options if hasattr(by("sensor", "Heat Pump Action"), "options") else by("sensor", "Heat Pump Action")._attr_options)


@claim(R, ["| Optimization Mode |", "| `set_mode` | Set the operating mode: auto, comfort, economy, boost or off"], sorted("auto comfort economy boost off".split()), "services:SERVICE_SCHEMA_SET_MODE")
def modes():
    from heatpump_optimizer import services as sv
    return sorted(next(v for k, v in sv.SERVICE_SCHEMA_SET_MODE.schema.items() if str(k) == "mode").container)


@claim(R, "thermostat's current temperature stay unavailable", (False, False), "sensor/climate:available(no indoor)")
def no_indoor():
    return (by("sensor", "Indoor Temperature (Optimizer)").available, by("climate", "Heat Pump Optimizer").native_current_temperature is not None)


@claim(R, "presets (auto, comfort, economy, boost)", (["auto", "heat", "off"], ["auto", "boost", "comfort", "economy"]), "climate:HeatPumpOptimizerClimate")
def climate_modes():
    e = by("climate", "Heat Pump Optimizer")
    return (sorted(str(getattr(m, "value", m)) for m in e._attr_hvac_modes), sorted(e._attr_preset_modes))


@claim(R, "exposes `dhw_in_demand_window`", True, "sensor:DHWTemperatureSensor.extra_state_attributes")
def dhw_attrs():
    a = by("sensor", "DHW Temperature").extra_state_attributes
    return {"dhw_in_demand_window", "dhw_next_window_in_hours", "dhw_required_temperature"} <= set(a)


@claim(R, "It also exposes `dhw_cooling_rate`", True, "sensor:DHWTemperatureSensor.extra_state_attributes")
def dhw_attrs2():
    a = by("sensor", "DHW Temperature").extra_state_attributes
    return {"dhw_cooling_rate", "dhw_cooling_rate_learned", "dhw_cooling_samples", "dhw_hold_hours"} <= set(a)


@claim(R, "| Input Problem |", True, "binary_sensor:Input Problem attrs")
def input_attrs():
    return {"problem_inputs", "problem_messages"} <= set(by("binary_sensor", "Input Problem").extra_state_attributes)


@claim(R, ["| Mold Floor Breach |"], True, "binary_sensor:Mold Floor Breach attrs")
def mold_attrs():
    return {"floor_c", "shortfall_c", "space_blocked"} <= set(by("binary_sensor", "Mold Floor Breach").extra_state_attributes)


# ---- services ----
def regs():
    from heatpump_optimizer import services as sv
    from homeassistant.core import SupportsResponse
    admin, plain = {}, {}
    saved = sv.async_register_admin_service
    sv.async_register_admin_service = lambda hass, d, n, fn, schema=None, supports_response=None, **k: admin.__setitem__(n, supports_response)

    class S_:
        def async_register(self, d, n, fn, schema=None, supports_response=None, **k): plain[n] = supports_response
    try:
        sv.async_register_services(type("H", (), {"services": S_()})())
    finally:
        sv.async_register_admin_service = saved
    norm = lambda r: {None: "-"}.get(r) or {"only": "Always", "optional": "Optional", "none": "-"}[str(getattr(r, "value", r)).lower()]
    return {k: norm(v) for k, v in admin.items()}, {k: norm(v) for k, v in plain.items()}


@claim(R, "18 services are registered under", 18, "services:async_register_services")
def n_services(): return len(regs()[0]) + len(regs()[1])


@claim(R, "**Ten of them need an administrator**", sorted("set_thermal_parameters apply_schedule apply_topology assign_entity factory_reset debug_collect reset_heat_loss_learners restore_learned_snapshot export_tuning_brief suggest_settings".split()), "services:admin registrations")
def admin(): return sorted(regs()[0])


@claim(R, "The other eight — running the", sorted("run_optimization set_mode set_away set_boost apply_manual_plan clear_manual_plan simulate_plan diagnose_interval".split()), "services:plain registrations")
def open_(): return sorted(regs()[1])


RET = {"run_optimization": "-", "set_away": "-", "set_mode": "-", "set_boost": "-", "set_thermal_parameters": "-", "simulate_plan": "Always",
       "apply_schedule": "Optional", "apply_manual_plan": "Optional", "clear_manual_plan": "Optional", "restore_learned_snapshot": "Optional",
       "reset_heat_loss_learners": "Optional", "factory_reset": "Optional", "diagnose_interval": "Optional", "debug_collect": "Optional",
       "assign_entity": "Optional", "apply_topology": "Optional", "export_tuning_brief": "Always", "suggest_settings": "Always"}


def _ret(n, v):
    claim(R, f"| `{n}` |", v, "services:supports_response")(lambda: {**regs()[0], **regs()[1]}.get(n))


for _n, _v in RET.items():
    _ret(_n, _v)


@claim(R, "31 fields of `set_thermal_parameters`", 31, "services:SERVICE_SCHEMA_SET_THERMAL_PARAMS")
def fields31():
    from heatpump_optimizer import services as sv
    s = sv.SERVICE_SCHEMA_SET_THERMAL_PARAMS
    s = getattr(s, "schema", None) if hasattr(s, "schema") else s.validators[0].schema
    return len([k for k in s if str(k) != "entry_id"])


# ---- learners ----
@claim(R, ["Every learner is snapshotted weekly", "Roll every learner back to the last weekly snapshot"], True, "coordinator:_learner_snapshot_payloads vs _FACTORY_VOID stores")
def every_learner():
    from heatpump_optimizer import coordinator as co
    snap = set(B()[2]._learner_snapshot_payloads())
    learned = {n for n, _ in co._FACTORY_VOID}
    return learned <= snap


@claim(I, "Every learner is snapshotted weekly", True, "coordinator:_learner_snapshot_payloads vs _FACTORY_VOID stores")
def every_learner_page(): return every_learner()


@claim(R, "the last eight are", 8, "snapshots:SnapshotRing.take")
def ring8():
    from heatpump_optimizer import snapshots as sn
    r = sn.SnapshotRing()
    for i in range(20):
        r.take(h.NOW + timedelta(days=7 * i), {}, {}, True)
    return len(r.snapshots)


# ---- numbers ----
@claim(R, "30 minutes by default", 30, "entry_config:EntryConfig.optimization_interval")
def interval():
    from heatpump_optimizer.entry_config import EntryConfig
    return int(EntryConfig.from_mapping({}).optimization_interval)


@claim(A, "up to 1.5 °C below the comfort floor", (1.5, 15.0), "const:ECONOMY_*")
def economy():
    return (c.ECONOMY_MIN_TEMP_WIDENING, c.ECONOMY_ABSOLUTE_FLOOR)


@claim(BP + "economy_mode_on_price_peak.yaml", "to 1.5 °C below the comfort floor", (1.5, 15.0), "const:ECONOMY_*")
def economy_bp(): return economy()


@claim(R, "three-level menu: seven", (29, 7), "config_flow:options menu walk")
def menus():
    w = f.walk_menu_tree()
    return (w["reachable_page_count"], len(w["menus"]["init"]))


@claim(S, "29 options pages", 29, "config_flow:options menu walk")
def pages(): return f.walk_menu_tree()["reachable_page_count"]


@claim(AR, "29 option pages in a three-level menu", 29, "config_flow:options menu walk")
def pages_ar(): return f.walk_menu_tree()["reachable_page_count"]


@claim(S, "Quick setup** is the second page of the first group", "quick_setup", "config_flow:menu_overview_setup")
def second(): return f.walk_menu_tree()["menus"]["menu_overview_setup"][1]


@claim(S, "each of the three answers still ends with a working entry", 3, "config_flow:async_step_finish_setup")
def answers():
    flow, _ = f._make_flow("config")
    return len(asyncio.run(flow.async_step_finish_setup(None))["menu_options"])


@claim(R, "four choices when you add an entry", 4, "config_flow:async_step_finish_setup")
def four():
    flow, _ = f._make_flow("config")
    return len(asyncio.run(flow.async_step_finish_setup(None))["menu_options"])


def cdefaults(step, keys):
    d = {x["key"]: x["default"] for x in f.inspect_step("config", step)["fields"]}
    return tuple(d[k] for k in keys)


@claim(R, "comfort temperatures for day (21 °C) and night (19.5 °C)", (21.0, 21.0, 19.5, 7, 22), "config_flow:async_step_temperature")
def temps(): return cdefaults("temperature", ["target_temperature", "comfort_temp_day", "comfort_temp_night", "day_start_hour", "day_end_hour"])


@claim(S, "seven sliders for target, minimum, maximum", 7, "config_flow:async_step_temperature")
def sliders(): return len(f.inspect_step("config", "temperature")["fields"])


@claim(R, "demand time frames — the periods", ("06:00-08:30, 17:00-22:00",), "config_flow:async_step_dhw")
def frames(): return cdefaults("dhw", ["dhw_windows"])


@claim(R, "Anti-legionella is on by default at 60 °C every 7 days", (True, 60.0, 7.0), "config_flow:async_step_dhw")
def legio(): return cdefaults("dhw", ["dhw_legionella_enabled", "dhw_legionella_temperature", "dhw_legionella_interval_days"])


@claim(R, "The defaults (3 % per m/s of wind, 15 % while raining)", (0.03, 1.15), "config_flow:async_step_weather_sensitivity")
def wind(): return cdefaults("weather_sensitivity", ["wind_sensitivity_factor", "rain_heat_loss_multiplier"])


@claim(R, "(`comfort_weight`, default 5)", 5.0, "config_flow:options tuning")
def weight():
    return {x["key"]: x["default"] for x in f.inspect_step("options", "tuning")["fields"]}["comfort_weight"]


@claim(S, ["| Two-zone house | off |", "| Buffer tank | off |", "| Hot water tank | **on** |", "| Wood furnace | off |", "| Wood buffer tank | off |"], (False, False, True, False, False), "config_flow:async_step_quick_setup")
def toggles(): return cdefaults("quick_setup", ["two_zone", "buffer_tank", "dhw_tank", "wood_furnace", "wood_buffer_tank"])


@claim(S, "records a store-sized tank (500 litres; the shipped default of 35 litres", (500, 35), "quick_setup/const:buffer volume")
def buffer_l():
    from heatpump_optimizer import quick_setup as qs
    out = qs.derive({"buffer_tank": True})
    return (int(out["buffer_tank_volume"]), int(c.DEFAULT_BUFFER_TANK_VOLUME))


@claim(S, "The six questions below the toggles", 6, "config_flow:async_step_quick_setup")
def six_q():
    k = [x["key"] for x in f.inspect_step("config", "quick_setup")["fields"]]
    return len([x for x in k if x.startswith(("building_", "heated_", "upper_floor_", "lower_floor_"))])


@claim(S, "| Configure optional scenario savings |", "scenario_savings", "config_flow:async_step_user")
def scen():
    res = f.submit_step("config", "user", {"name": "x", "price_source": "entity", "price_entity": "sensor.p", "weather_entity": "weather.home", "scenario_savings_enabled": True},
                        states={"sensor.p": {"state": "1", "attributes": {"raw_today": [{"start": "2026-01-15T00:00:00+00:00", "value": 1}]}}, "weather.home": "sunny"})
    return res["step_id"]


# ---- wording of titles and menu paths ----
def label(step, key):
    v = STR["options"]["step"][step]
    d = dict(v.get("data", {}))
    for s in v.get("sections", {}).values():
        d.update(s.get("data", {}))
    return d.get(key)


@claim(R, "switch on *Allow a", "Allow a one-off measurement experiment", "translations:learning.system_identification_enabled")
def lbl_sysid(): return label("learning", "system_identification_enabled")


@claim(R, "*Pump duty control* on the **Heat pump telemetry** page", ("Pump duty control", "Heat pump telemetry", "off"), "config_flow:entities_pump")
def lbl_duty():
    d = {x["key"]: x["default"] for x in f.inspect_step("options", "entities_pump")["fields"]}
    return (label("entities_pump", "pump_duty_mode"), STR["options"]["step"]["entities_pump"]["title"], d["pump_duty_mode"])


@claim(R, "The single-zone masses, losses and the", True, "config_flow:thermal_model fields")
def tm_fields():
    k = {x["key"] for x in f.inspect_step("options", "thermal_model")["fields"]}
    return {"house_thermal_mass", "house_heat_loss_coefficient", "heat_pump_max_power", "heat_pump_min_power"} <= k


@claim(R, "two-zone split — per-floor masses and losses", True, "config_flow:thermal_model_zones fields")
def tz_fields():
    k = {x["key"] for x in f.inspect_step("options", "thermal_model_zones")["fields"]}
    return {"upper_floor_thermal_mass", "lower_floor_heat_loss", "inter_zone_heat_transfer", "radiator_power_fraction", "solar_orientation_factor"} <= k


@claim(R, "storage**; window area and SHGC are on **Building type and emitters**", True, "config_flow:building_preset fields")
def bp_fields():
    k = {x["key"] for x in f.inspect_step("options", "building_preset")["fields"]}
    return {"window_area", "solar_heat_gain_coefficient"} <= k


@claim(R, "**Heating system and heat storage** page before the first window", True, "translations:building.wood_lighting_lead_minutes")
def lead(): return label("building", "wood_lighting_lead_minutes") == "Light the furnace this long before a cheaper window" and STR["options"]["step"]["building"]["title"] == "Heating system and heat storage"


TITLES = [("cop_degradation",), ("accuracy_drift",), ("accuracy_drift_rolled_back",), ("freq_watchdog",), ("solve_failures",), ("price_feed_stale",),
          ("solve_worker_fallback",), ("floor_return_silent",), ("pump_mode_unreadable_heat",), ("dhw_disinfection_switch_lost",), ("dhw_disinfection_write_failed",),
          ("dhw_disinfection_reverted",), ("dhw_legionella_mode_blocked",), ("dhw_legionella_unreachable",), ("dhw_legionella_off_step",), ("dhw_legionella_unverified",),
          ("dhw_legionella_above_setpoint",), ("price_currency_mismatch",), ("price_unit_unrecognised",), ("grid_fee_magnitude",), ("grid_fee_sign",), ("lower_floor_modelled",),
          ("comfort_band_contradiction",), ("floor_return_implausible",), ("valve_target_above_comfort",), ("dhw_setpoint_below_disinfection",), ("space_setpoint_unreadable",),
          ("pump_fault_hold",), ("pump_mode_cooling_cool",), ("pump_mode_cooling_kept_cool",), ("pump_write_ignored",), ("store_version",), ("quiet_silent_not_enforced",),
          ("dhw_minimum_above_start",), ("scenario_external_offer",)]


def _title(key):
    t = STR["issues"][key]["title"]
    claim(R, f"- **{t}**", t, "translations:issues." + key)(lambda: STR["issues"][key]["title"])


for (_k,) in TITLES:
    _title(_k)


# ---- storage files ----
@claim(R, "keeps its learners and ledgers in 22 files", 22, "source tree: per-entry store keys")
def stores():
    keys = set()
    for p in PKG.glob("*.py"):
        keys |= set(re.findall(r'f"\{DOMAIN\}_\{(?:[\w.]*entry_id|entry_id)\}_(\w+)"', p.read_text()))
    return len(keys)


# ---- manual plan override ----
def dhw_only():
    saved = h.dt_util.DEFAULT_TIME_ZONE
    h.dt_util.DEFAULT_TIME_ZONE = timezone.utc
    h.dt_util.freeze(h.NOW)
    try:
        h.PRESETS["m"] = dict(DHW)
        hass, entry, coord = h._seed_coordinator("m")
        from heatpump_optimizer import services as sv, sensor
        sv.async_register_services(hass)
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        asyncio.run(hass.services.async_call(c.DOMAIN, "apply_manual_plan", {"dhw_slots": []}, blocking=True, return_response=True))
        coord.data = coord._build_data_dict()
        added = []
        asyncio.run(sensor.async_setup_entry(hass, entry, lambda es, *a: added.extend(es)))
        e = next(x for x in added if name("sensor", x) == "Plan Space Heating (next 24 h)")
        e.hass = hass
        attr = e.extra_state_attributes["manual_override"]
        pins = coord._manual_pins(h.NOW, 96)
        return attr, pins[0] is not None
    finally:
        h.dt_util.freeze(None)
        h.dt_util.DEFAULT_TIME_ZONE = saved


def load_bp(n):
    class L(yaml.SafeLoader):
        pass
    L.add_constructor("!input", lambda l, node: ("input", node.value))
    return yaml.load((ROOT / BP / n).read_text(), Loader=L)


class St:
    def __init__(self, attrs, state="on"): self.attributes, self.state = attrs, state


def manual_bp_message():
    attr, space_pinned = dhw_only()
    bp = load_bp("notify_on_manual_plan.yaml")
    env = jinja2.Environment()
    trig = type("T", (), {"from_state": None, "to_state": St({"manual_override": attr})})
    fires = all(env.from_string(t).render(trigger=trig).strip() == "True" for t in bp["condition"])
    return fires, bp["action"][0]["data"]["message"].startswith("Heating slots are pinned"), space_pinned


@claim(R, "while an `apply_manual_plan` override pins the heating slots", False, "blueprint notify_on_manual_plan + apply_manual_plan(dhw only)")
def manual_readme():
    fires, _, pinned = manual_bp_message()
    return fires and not pinned   # fires although heating is not pinned


@claim(BP + "notify_on_manual_plan.yaml", "Heating slots are pinned until", True, "blueprint message + apply_manual_plan(dhw only)")
def manual_msg():
    fires, says_heating, pinned = manual_bp_message()
    return pinned if fires and says_heating else True


@claim(A, "the plan sensors carry a `manual_override` attribute", True, "sensor:_PlanSensorBase")
def manual_attr(): return bool(dhw_only()[0] and dhw_only()[0]["expires_at"])


# ---- wood blueprint follow-ups ----
def wood_followups(n_replans):
    bp = load_bp("notify_wood_cheaper_window.yaml")
    from datetime import datetime
    now = datetime(2026, 1, 15, 9, 0, tzinfo=timezone.utc)
    env = jinja2.Environment()
    iso = lambda hh: now.replace(hour=hh).isoformat()
    lists = [[{"start": iso(10 + 3 * i), "end": iso(11 + 3 * i)}] for i in range(n_replans + 1)]
    sent = 0
    for i in range(1, n_replans + 1):
        cur = {"cheaper_windows": lists[i], "lighting_start": iso(9)}
        state_attr = lambda e, a: cur.get(a)
        env.globals.update(state_attr=state_attr, now=lambda: now, as_timestamp=lambda s: (s if hasattr(s, "timestamp") else datetime.fromisoformat(s)).timestamp(),
                           today_at=lambda t: now.replace(hour=int(t[:2]), minute=int(t[3:5])))
        v = {"windows": lists[i], "wood_sensor": "b", "notify_on_replan": True, "send_time": "06:00:00", "followup_until": "21:00:00",
             "trigger": type("T", (), {"id": "replan", "from_state": St({"cheaper_windows": lists[i - 1]})})}

        def ev(cnd):
            if isinstance(cnd, str):
                if cnd.strip() == "{{ windows | count > 0 }}":
                    return len(v["windows"]) > 0
                return env.from_string(cnd).render(**v).strip() == "True"
            results = [ev(x) for x in cnd["conditions"]]
            return any(results) if cnd["condition"] == "or" else all(results)
        sent += all(ev(x) for x in bp["condition"])
    return sent


@claim(BP + "notify_wood_cheaper_window.yaml", ["Later the same day, send one more notification", "optionally a follow-up later the same day"], 1, "blueprint conditions over two same-day replans")
def one_followup(): return wood_followups(2)


@claim(R, "with an optional follow-up after a replan", 1, "blueprint conditions over two same-day replans")
def one_followup_readme(): return wood_followups(2)


@claim(BP + "notify_wood_cheaper_window.yaml", "A day with no cheaper window sends nothing", 0, "blueprint conditions")
def no_window():
    bp = load_bp("notify_wood_cheaper_window.yaml")
    env = jinja2.Environment()
    return int(env.from_string(bp["condition"][0]).render(windows=[]).strip() == "True")


@claim(BP + "notifications.yaml", "Every event carries the config entry id as entry_id", True, "notifier:EVENT_DATA")
def entry_ids():
    return all("entry_id" in v for v in fired().values())


def fired():
    from heatpump_optimizer import notifier as nf
    out = {}

    class Bus:
        def async_fire(self, e, d): out[e] = d
    n = nf.Notifier.__new__(nf.Notifier)
    n._hass = type("H", (), {"bus": Bus()})()
    n._entry_id, n._sent, n._baseline, n._spawn = "e", {}, False, lambda co: co.close()
    n._store = None
    data = {"insight": {"monthly_report": {"month": "2026-01", "total_sek": 1.0}}, "savings_months": [{"month": "2026-01", "savings_sek": 1, "saving_wood_cost": "estimated"}],
            "currency": "SEK", "min_temperature": 19.0, "schedule": [{"room_temp": 18.0, "time": "t"}], "input_problems": [{"input": "i", "problem": "stale", "age_minutes": 5, "max_age_minutes": 1}],
            "plan_stale": True, "plan_age_minutes": 100, "manual_plan": {"released_space": [{"step": 1, "reason": "r"}], "released_dhw": [], "expires_at": "x"}}
    async def _s(): pass
    n._async_save = _s
    n.handle(data)
    return out


EV = {"monthly_receipt": "entry_id month total_sek saving_sek saving_pct currency saving_old_basis saving_includes_wood saving_below_meter_floor saving_wood_cost",
      "comfort_at_risk": "entry_id predicted_min_c at floor_c peak_guard_suppressing cause",
      "input_stale": "entry_id input age_minutes max_age_minutes", "plan_stale": "entry_id age_minutes",
      "manual_plan_released": "entry_id channel steps reason expires_at"}


def _ev(n, keys):
    e = "heatpump_optimizer_" + n
    claim(A, f"| `{e}` |", sorted(keys.split()), "notifier:Notifier.handle")(lambda: sorted(fired()[e]))


for _n, _k in EV.items():
    _ev(_n, _k)


@claim(A, "The integration fires five Home Assistant events", 5, "notifier:Notifier.handle")
def five(): return len(fired())


@claim(A, "older than three solve cycles (at least 90 minutes)", (90.0, 180.0), "coordinator:plan_stale_limit_minutes")
def stale_lim():
    from heatpump_optimizer import coordinator as co
    from heatpump_optimizer.entry_config import EntryConfig
    return tuple(co.plan_stale_limit_minutes(EntryConfig.from_mapping({"optimization_interval": i})) for i in (15, 60))


# ---- entity ids ----
def eid(plat, n): return by(plat, n).entity_id


@claim(A, "(`sensor.heat_pump_optimizer_cost_power_headroom`)", "sensor.heat_pump_optimizer_cost_power_headroom", "sensor:entity_id")
def eid_h(): return eid("sensor", "Cost Power Headroom")


@claim(A, "(`sensor.heat_pump_optimizer_cost_current_electricity_price`)", "sensor.heat_pump_optimizer_cost_current_electricity_price", "sensor:entity_id")
def eid_p(): return eid("sensor", "Cost Electricity Price (now)")


@claim(A, "entity_id: sensor.heat_pump_optimizer_plan_space_heating", "sensor.heat_pump_optimizer_plan_space_heating", "sensor:entity_id")
def eid_s(): return eid("sensor", "Plan Space Heating (next 24 h)")


@claim(BP + "notify_wood_cheaper_window.yaml", "Entity ids are fixed at `binary_sensor.heat_pump_optimizer_*`", "binary_sensor.heat_pump_optimizer_wood_cheaper", "binary_sensor:entity_id")
def eid_w():
    d = load_bp("notify_wood_cheaper_window.yaml")["blueprint"]["input"]["wood_sensor"]["default"]
    return d if d == eid("binary_sensor", "Wood Cheaper Than Heat Pump") else None


@claim(A, "disabled by default: enable it on the integration's device page", False, "sensor:Cost Power Headroom enabled default")
def hr_off(): return enabled(by("sensor", "Cost Power Headroom"))


# ---- architecture ----
def importers():
    out = []
    for p in sorted(PKG.glob("*.py")):
        t = ast.parse(p.read_text())
        body = list(t.body)
        for n in t.body:
            if isinstance(n, ast.If) and 'TYPE_CHECKING' in ast.dump(n.test):
                body += n.body
        for n in body:
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) and n.level == 0 else []
            if any(m.split(".")[0] == "homeassistant" for m in mods):
                out.append(p.stem)
                break
    return out


@claim(AR, "fewer than half of the modules import the", True, "source tree: imports")
def half(): return len(importers()) * 2 < len(list(PKG.glob("*.py")))


@claim(AR, "These modules import `homeassistant` at module level", True, "source tree: imports")
def impset():
    txt = (ROOT / AR).read_text().split("## The Home Assistant boundary")[1].split("No module outside")[0]
    return set(re.findall(r"`(\w+)`", txt)) - {"homeassistant"} == set(importers())


@claim(AR, "No module there imports `homeassistant`", [], "source tree: imports")
def pure(): return sorted(set("thermal_model optimizer dhw_planner price_model tariff grid_fee ledger process_worker".split()) & set(importers()))


@claim(AR, "Most are pure; three still import", ["accuracy", "defrost", "dhw_learning"], "source tree: imports")
def learners_imp(): return sorted(set("accuracy comfort_learning curve_learning defrost dhw_draws dhw_learning drift snapshots sysid".split()) & set(importers()))


@claim(AR, "`open_meteo.py` owns the network client", ["open_meteo"], "source tree: modules opening an HTTP client session")
def netclient():
    return sorted(p.stem for p in PKG.glob("*.py") if re.search(r"async_get_clientsession\(|aiohttp\.ClientSession\(", p.read_text()))


@claim(AR, "that the switch and binary-sensor rows name every entity their platforms construct", [], "switch:async_setup_entry(hybrid) vs module map rows")
def rows():
    txt = (ROOT / AR).read_text()
    row = txt.split("switch.py             #")[1].split("datetime.py")[0]
    row = " ".join(row.replace("│", " ").replace("#", " ").split())
    return sorted(name("switch", e) for p, e in B(HYB)[3] if p == "switch" and name(p, e) not in row)


@claim(AR, "84 entities<br/>62 sensors", (84, 62, 6, 7, 7, 1, 1), "platforms:async_setup_entry")
def arch_census():
    k = census()
    return (len(B()[3]), k["sensor"], k["binary_sensor"], k["button"], k["switch"], k["climate"], k["datetime"])


@claim(AR, "lists every module", [], "source tree vs module map")
def mm():
    block = (ROOT / AR).read_text().split("## The module map")[1].split("```")[1]
    return sorted(p.name for p in PKG.glob("*.py") if p.name not in block)


@claim(AR, "seven of those", 7, "services:admin registrations with a response")
def seven(): return sum(v != "-" for k, v in regs()[0].items() if k not in ("export_tuning_brief", "suggest_settings"))


@claim(AR, "`hacs.json` floor", "2025.6.0", "hacs.json")
def floor(): return json.loads((ROOT / "hacs.json").read_text())["homeassistant"]


@claim(R, "row starts one of 2, 4, 6 or 8 hours", (False, True, True, False), "services:handle_set_boost(duration)")
def boost_range():
    from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
    from heatpump_optimizer import services as sv
    saved = h.dt_util.DEFAULT_TIME_ZONE
    h.dt_util.DEFAULT_TIME_ZONE = timezone.utc
    h.dt_util.freeze(h.NOW)
    try:
        out = []
        for m in (14, 15, 480, 481):
            h.PRESETS["b"] = dict(DHW)
            hass, entry, coord = h._seed_coordinator("b")
            sv.async_register_services(hass)
            try:
                asyncio.run(hass.services.async_call(c.DOMAIN, "set_boost", {"channel": "space", "duration": m}, blocking=True))
                out.append(True)
            except (HomeAssistantError, ServiceValidationError):
                out.append(False)
        return tuple(out)
    finally:
        h.dt_util.freeze(None)
        h.dt_util.DEFAULT_TIME_ZONE = saved


@claim(R, "12 hours after a two-hour boost", (12.0, True), "boost:settle_tail")
def tail():
    from heatpump_optimizer import boost
    return (boost.settle_tail(timedelta(hours=2)).total_seconds() / 3600, 19 <= boost.settle_tail(timedelta(hours=8)).total_seconds() / 3600 <= 21)


def _ret(n, v):
    claim(R, f"| `{n}` |", v, "services:supports_response")(lambda: {**regs()[0], **regs()[1]}.get(n))


def _title(key):
    t = STR["issues"][key]["title"]
    claim(R, f"- **{t}**", t, "translations:issues." + key)(lambda: STR["issues"][key]["title"])


def _ev(n, keys):
    e = "heatpump_optimizer_" + n
    claim(A, f"| `{e}` |", sorted(keys.split()), "notifier:Notifier.handle")(lambda: sorted(fired()[e]))


@claim(R, "**Ten of them need an administrator**", 10, "services:admin registrations")
def ten(): return len(regs()[0])


@claim(R, ["6 languages", "Entity names are translated into 6 languages"], ["da", "de", "en", "fi", "nb", "sv"], "translations/")
def langs(): return sorted(p.stem for p in (PKG / "translations").glob("*.json"))


@claim(R, "- `numpy`, `scipy` and `threadpoolctl`", ["numpy", "scipy", "threadpoolctl"], "manifest.json requirements")
def reqs(): return sorted(re.split(r"[<>=~!]", r)[0] for r in json.loads((PKG / "manifest.json").read_text())["requirements"])


@claim(R, "release carries `heatpump_optimizer.zip`", "heatpump_optimizer.zip", "hacs.json filename")
def zipn(): return json.loads((ROOT / "hacs.json").read_text()).get("filename")


@claim(R, "the eight that change the configuration", 8, "services:admin registrations")
def eight(): return len(set(regs()[0]) - {"export_tuning_brief", "suggest_settings"})


@claim(AR, ["the 18 services, entry migrations", "The domain's 18 services", "The 18 service definitions"], (18, 18), "services + services.yaml")
def ar18(): return (n_services(), len(yaml.safe_load((PKG / "services.yaml").read_text())))


@claim(AR, "62 sensors", 62, "sensor:async_setup_entry")
def ar62(): return census()["sensor"]


@claim(R, "row starts one of 2, 4, 6 or 8 hours", (False, True, True, False), "services:handle_set_boost(duration)")
def boost_range():
    from homeassistant.exceptions import HomeAssistantError
    from heatpump_optimizer import services as sv
    saved = h.dt_util.DEFAULT_TIME_ZONE
    h.dt_util.DEFAULT_TIME_ZONE = timezone.utc
    h.dt_util.freeze(h.NOW)
    try:
        out = []
        for m in (14, 15, 480, 481):
            h.PRESETS["b"] = dict(DHW)
            hass, entry, coord = h._seed_coordinator("b")
            sv.async_register_services(hass)
            try:
                asyncio.run(hass.services.async_call(c.DOMAIN, "set_boost", {"channel": "space", "duration": m, "active": True, "block": False}, blocking=True))
                out.append(True)
            except HomeAssistantError:
                out.append(False)
        return tuple(out)
    finally:
        h.dt_util.freeze(None)
        h.dt_util.DEFAULT_TIME_ZONE = saved


@claim(R, "12 hours after a two-hour boost", (12.0, True), "boost:settle_tail")
def tail():
    from heatpump_optimizer import boost
    return (boost.settle_tail(timedelta(hours=2)).total_seconds() / 3600, 19 <= boost.settle_tail(timedelta(hours=8)).total_seconds() / 3600 <= 21)

