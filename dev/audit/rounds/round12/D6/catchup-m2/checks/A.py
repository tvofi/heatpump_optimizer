"""D6.M2 group A: docs/configuration.md lines 1-740 (setup, finish menu, pre-fill, options pages)."""
import asyncio, json, sys
from datetime import datetime, timezone, timedelta
from lib import claim, ROOT
import r12_d6_flow_claims as F
import voluptuous as vol
from harness import FakeHass, FakeState
from heatpump_optimizer import config_flow as cf, const as c

D = "docs/configuration.md"
BASE = {"tibber_token": "x", "weather_entity": "weather.home"}
EN = json.load(open(ROOT / "custom_components/heatpump_optimizer/translations/en.json"))


def run(x):
    return asyncio.run(x)


def fields(flow, step, stored=None, **kw):
    r = F.inspect_step(flow, step, stored=stored, **kw)
    return {f["key"]: f for f in r["fields"]}


def rng(f, step=False):
    s = f["selector_config"] or {}
    return (s.get("min"), s.get("max")) + ((s.get("step"),) if step else ())


def errs(flow, step, data, stored=None):
    return F.submit_step(flow, step, data, stored=stored)["errors"]


def row(key, stored=None):
    r = cf._prefill_row(key)
    d = r.default
    if isinstance(d, cf._Computed):
        d = d.of(stored or BASE, FakeHass())
    return d


def q(flow, step, key, quote, expect, what="d", stored=None, name=None):
    """table-row check: default (d) / range (r) / default+range (dr) / default+range+step (drs)."""
    def fn():
        f = fields(flow, step, stored)[key]
        d = f["default"] if f["default"] is not None else f["suggested_value"]
        if what == "d":
            return d
        if what == "r":
            return rng(f)
        if what == "dr":
            return (d,) + rng(f)
        return (d,) + rng(f, True)
    fn.__name__ = name or f"{flow}_{step}_{key}_{what}"
    claim(D, quote, expect, f"config_flow:{step}.{key}")(fn)


# ---- screen 1
q("config", "user", "name", "| Name for this integration | Heat Pump Optimizer |", "Heat Pump Optimizer")
q("config", "user", "price_source", "| Electricity price source | Tibber | Where hourly", "tibber")
q("config", "user", "scenario_savings_enabled", "| Configure optional scenario savings | off |", False)


@claim(D, "Only two answers are genuinely required: a price source", (True, "price_entity_required", "tibber_token_required", True), "config_flow:async_step_user")
def two_required():
    fl = fields("config", "user")
    return (fl["weather_entity"]["required"],
            errs("config", "user", {"name": "n", "price_source": "entity", "weather_entity": "weather.h"}).get("price_entity"),
            errs("config", "user", {"name": "n", "weather_entity": "weather.h"}).get("tibber_token"),
            F.submit_step("config", "user", {"name": "n", "price_source": "entity", "price_entity": "sensor.p", "weather_entity": "weather.h"})["step_id"] == "user_sensors")


@claim(D, "The token is checked against Tibber before the flow continues", ("invalid_tibber_token", "cannot_connect"), "config_flow:validate_tibber_token")
def token_errors():
    out = []
    for verdict in ("invalid_auth", "cannot_connect"):
        orig = cf.validate_tibber_token
        async def v(h, t, verdict=verdict):
            return verdict
        cf.validate_tibber_token = v
        try:
            fl, _ = F._make_flow("config")
            r = run(fl.async_step_user({"name": "n", "tibber_token": "t", "weather_entity": "weather.h"}))
        finally:
            cf.validate_tibber_token = orig
        out.append(r["errors"]["tibber_token"])
    return tuple(out)


@claim(D, "Shown only when **Configure optional scenario savings** is checked", ("scenario_savings", "user_sensors"), "config_flow:async_step_user")
def scenario_screen():
    base = {"name": "n", "price_source": "entity", "price_entity": "sensor.p", "weather_entity": "weather.h"}
    return (F.submit_step("config", "user", {**base, "scenario_savings_enabled": True})["step_id"],
            F.submit_step("config", "user", base)["step_id"])


for key, quote, exp in [
    ("scenario_savings_enabled", "| Enable scenario savings | off |", False),
    ("scenario_source", "| Scenario source | Template |", "template"),
    ("scenario_template", "| Template mode | Flat price |", "flat"),
    ("scenario_flat_price", "| Flat price | 1.0 per kWh |", 1.0),
    ("scenario_scale", "| Price scale factor | 1.0 |", 1.0),
    ("scenario_offset", "| Price offset | 0.0 per kWh |", 0.0),
    ("scenario_entity", "| Scenario price entity | none |", None),
    ("scenario_currency_factor", "| Currency conversion factor | 1.0 |", 1.0)]:
    q("options", "scenario_savings", key, quote, exp)


# ---- screen 2
for key, quote, exp in [
    ("indoor_temp_entity", "| Indoor temperature sensor | none |", None),
    ("outdoor_temp_entity", "| Outdoor temperature sensor | none |", None),
    ("solar_forecast_source", "| Solar irradiance source | Weather entity | `Weather entity` reads", "weather")]:
    q("config", "user_sensors", key, quote, exp)


@claim(D, "Every picker on this second screen is optional", (True, "finish_setup"), "config_flow:async_step_user_sensors")
def sensors_optional():
    fl = fields("config", "user_sensors")
    return (not any(f["required"] for f in fl.values()), F.submit_step("config", "user_sensors", {})["step_id"])


@claim(D, "| Solar irradiance location | your Home Assistant home location | The coordinate", True, "config_flow:_default_location")
def solar_loc():
    h = FakeHass()
    return cf._default_location(h, {}) == {"latitude": h.config.latitude, "longitude": h.config.longitude}


@claim(D, "A `switch`, `input_boolean` or `climate` the optimizer may turn off", (["switch", "input_boolean", "climate"], 10), "config_flow:heat_pump_switch_entity")
def switch_domains():
    from heatpump_optimizer import runs
    w = cf._prefill_row("heat_pump_switch_entity").widget
    a, b = runs.MIN_RUN.total_seconds() / 60, runs.MIN_PAUSE.total_seconds() / 60
    return (w.config["filter"][0]["domain"], a if a == b else (a, b))


# ---- finish menu
def menu(stored=None, ai=False):
    fl, _ = F._make_flow("config", stored=stored)
    if ai:
        fl.hass.states.set("ai_task.x", FakeState("ok", attributes={"supported_features": 1}))
        fl.hass.services.async_register("ai_task", "generate_data", lambda call: None)
    r = run(fl.async_step_finish_setup())
    return list(r["menu_options"].values())


@claim(D, "with four answers when adding a fresh entry", (["Quick setup (recommended)", "AI setup assistant", "Continue setup", "Finish setup now"], 5), "config_flow:async_step_finish_setup")
def finish_menu():
    return (menu(), len(menu(ai=True)))


@claim(D, "**Finish setup now** moves straight to the review", ("setup_overview", "temperature", "create_entry"), "config_flow:async_step_finish_now")
def finish_now():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    a = run(fl.async_step_finish_now())["step_id"]
    t = run(fl.async_step_temperature())["step_id"]
    r = run(fl.async_step_setup_overview({}))
    return (a, t, str(r["type"]).split(".")[-1])


@claim(D, "offers to read the heat pump's own entities off a detected device", ("device_prefill", "finish_setup"), "config_flow:async_step_quick_setup")
def quick_to_prefill():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    a = run(fl.async_step_quick_setup({}))["step_id"]
    b = run(fl.async_step_device_prefill({}))["step_id"]
    return (a, b)


@claim(D, "a fresh install with no entry yet has it off, so this never fires on first setup", (False, True), "config_flow:_prefill_offer_stored")
def offer_off():
    from harness import FakeEntry
    h = FakeHass()
    a = cf._prefill_offer_stored(h)
    e = FakeEntry(data=dict(BASE), options={c.CONF_PREFILL_OFFER: True})
    h.config_entries.entries.append(e)
    return (a, cf._prefill_offer_stored(h))


@claim(D, "leave empty to return to **Finish setup now?**", "finish_setup", "assistant_flow:ConfigAssistantMixin.async_step_assistant_setup")
def assistant_empty():
    return F.submit_step("config", "assistant_setup", {"assistant_answer": ""}, stored=dict(BASE))["step_id"]


@claim(D, "comfort and hot-water temperatures are never proposed", [], "assistant:SETUP_KEYS")
def assistant_keys():
    from heatpump_optimizer import assistant
    return [k for k in assistant.SETUP_KEYS if "temp" in k or "comfort" in k]


@claim(D, "The entity is asked once per submit, with a 60-second limit", 60, "assistant_flow:AI_TASK_TIMEOUT_SECONDS")
def ai_timeout():
    from heatpump_optimizer import assistant_flow as af
    return af.AI_TASK_TIMEOUT_SECONDS


@claim(D, "Leave the entity empty to go back.", "finish_setup", "assistant_flow:async_step_assistant_setup_ai_task")
def ai_empty():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    return run(fl.async_step_assistant_setup_ai_task({}))["step_id"]


# ---- quick setup screen
@claim(D, "asks the whole house on one page: five yes/no", (5, 2, 6), "config_flow:_quick_setup_schema")
def quick_counts():
    fl = fields("config", "quick_setup")
    from heatpump_optimizer import quick_setup as qs
    probes = [k for k in fl if k.startswith("wood_tank")]
    return (len([k for k in fl if k in qs.FIELD_QUESTIONS]), len(probes), len(fl) - 5 - len(probes))


for key, quote, exp in [
    ("two_zone", "| Two-zone house | off |", False), ("buffer_tank", "| Buffer tank | off |", False),
    ("dhw_tank", "| Hot water tank | on | The pump keeps", True), ("wood_furnace", "| Wood furnace | off |", False),
    ("wood_buffer_tank", "| Wood buffer tank | off |", False),
    ("building_structure", "| What the house is built from | Timber frame on a concrete slab | As on", "timber_slab"),
    ("building_era", "| Roughly when it was built | 1980–2005 | As above", "1980_2005"),
    ("building_foundation", "| Foundation | Slab on ground | As above", "none"),
    ("heated_area_m2", "| Heated floor area | 140 m² | As above", 140.0),
    ("upper_floor_emitter", "| Upper floor heating | Radiators | As above", "radiators"),
    ("lower_floor_emitter", "| Lower floor heating | Floor heating | As above", "floor")]:
    q("config", "quick_setup", key, quote, exp)


@claim(D, "large enough to store heat (recorded as 500 L)", 500.0, "quick_setup:derive")
def q_buffer():
    from heatpump_optimizer import quick_setup as qs
    return qs.derive({"buffer_tank": True})["buffer_tank_volume"]


@claim(D, "Alone it is read as 5 °C colder than it shows", (45.0, 45.0, None), "external_heat:wood_mean_temperature")
def wood_probe():
    from heatpump_optimizer.external_heat import wood_mean_temperature as w
    return (w(50.0, None), w(50.0, 40.0), w(None, 40.0))


# ---- prefill (setup)
@claim(D, "leaving the device empty skips the screen", "finish_setup", "config_flow:async_step_device_prefill")
def prefill_empty():
    return F.submit_step("config", "device_prefill", {}, stored=dict(BASE))["step_id"]


@claim(D, "At 1.0 the schedule caps nothing, so keeping a schedule with 1.0 is refused", "silent_mode_fraction_uncapped", "config_flow:_prefill_errors")
def silent_refused():
    return cf._prefill_errors({c.CONF_SILENT_MODE_WINDOWS: "22:00-06:00"}, dict(BASE)).get(c.CONF_SILENT_MODE_FRACTION)


# ---- temperatures
T = "| Setting | Default | Range |"
for key, quote, exp in [
    ("target_temperature", "| Target indoor temperature | 21.0 °C | 15–28, 0.5 steps | As on", (21.0, 15, 28, 0.5)),
    ]:
    q("config", "temperature", key, quote, exp, "drs")
for key, quote, exp in [
    ("min_temperature", "| Coldest acceptable temperature | 19.0 °C | 14–25 |", (19.0, 14, 25)),
    ("max_temperature", "| Warmest acceptable temperature | 23.0 °C | 18–28 |", (23.0, 18, 28)),
    ("comfort_temp_day", "| Daytime comfort temperature | 21.0 °C | 16–26 |", (21.0, 16, 26)),
    ("comfort_temp_night", "| Night-time comfort temperature | 19.5 °C | 15–24 |", (19.5, 15, 24)),
    ("day_start_hour", "| Day starts at | 07 | 00–23 |", (7, 0, 23)),
    ("day_end_hour", "| Day ends at | 22 | 01–24 |", (22, 1, 24))]:
    q("config", "temperature", key, quote, exp, "dr")
    q("options", "comfort", key, quote, exp, "dr")


GOOD = dict(target_temperature=21.0, min_temperature=19.0, max_temperature=23.0, comfort_temp_day=21.0,
            comfort_temp_night=19.5, day_start_hour=7, day_end_hour=22)


@claim(D, "The form refuses the combinations that would leave the plan permanently in", (True,) * 7, "comfort_band:errors")
def refusals():
    bad = [dict(min_temperature=22.0), dict(max_temperature=20.0, comfort_temp_day=20.0), dict(comfort_temp_night=22.0),
           dict(day_start_hour=22), dict(comfort_temp_day=24.0), dict(comfort_temp_night=18.0), dict(day_start_hour=23, day_end_hour=5)]
    return tuple(bool(errs("config", "temperature", {**GOOD, **b})) for b in bad)


@claim(D, "weekend and holiday pairs get them too, except that a holiday pair may sit below", (True, True, True, False, True), "comfort_band:errors")
def holiday_refusals():
    s = dict(BASE)
    f = lambda d: bool(errs("options", "comfort", {**GOOD, **d}, s))
    return (f({"comfort_temp_night_weekend": 22.0, "comfort_temp_day_weekend": 21.0}), f({"comfort_temp_day_weekend": 25.0}),
            f({"holiday_comfort_temp_night": 22.0, "holiday_comfort_temp_day": 21.0}),
            f({"holiday_comfort_temp_day": 16.0, "holiday_comfort_temp_night": 15.0}), f({"holiday_comfort_temp_day": 25.0}))


# ---- building
q("config", "building_describe", "building_structure", "| What the house is built from | Timber frame on a concrete slab | Timber frame, crawl", "timber_slab")
q("config", "building_describe", "building_era", "| Roughly when it was built | 1980–2005 | Before 1960", "1980_2005")
q("config", "building_describe", "building_foundation", "| Foundation | Slab on ground | Slab on ground · Crawl", "none")
q("config", "building_describe", "heated_area_m2", "| Heated floor area | 140 m² | 20–1000, 5 steps |", (140.0, 20, 1000, 5), "drs")
q("config", "building_describe", "upper_floor_emitter", "| Upper floor heating | Radiators | Radiators · Floor", "radiators")
q("config", "building_describe", "lower_floor_emitter", "| Lower floor heating | Floor heating | Radiators · Floor", "floor")


@claim(D, "Used only when the house is derived as two-zone", (True, False), "presets:derive")
def upper_emitter_onezone():
    from heatpump_optimizer import presets as p
    a = p.derive(p.BuildingPreset(upper_emitter="floor"))
    b = p.derive(p.BuildingPreset(upper_emitter="radiators"))
    a2 = p.derive(p.BuildingPreset(upper_emitter="floor", two_zone=True))
    b2 = p.derive(p.BuildingPreset(upper_emitter="radiators", two_zone=True))
    return (a == b, a2 == b2)


@claim(D, "the water and steel of the radiator circuit, which is far smaller (about 0.2 kWh/°C for 100 m²)", 0.2, "presets:derive")
def radiator_mass():
    from heatpump_optimizer import presets as p
    return p.derive(p.BuildingPreset(heated_area_m2=100, lower_emitter="radiators"))["slab_thermal_mass"]


@claim(D, "roughly 0.02 kWh/°C per m² of heated area for timber, 0.05 or more for stone", (True, True), "presets:derive")
def mass_per_m2():
    from heatpump_optimizer import presets as p
    t = p.derive(p.BuildingPreset(structure="timber_slab"))["house_thermal_mass"] / 140
    m = p.derive(p.BuildingPreset(structure="masonry"))["house_thermal_mass"] / 140
    return (0.015 <= t <= 0.025, m >= 0.05)


for step in ("building_extras",):
    q("config", step, "heat_pump_cop_nominal", "| Heat pump nominal COP | 3.5 | 1.5–6.0, 0.1 steps |", (3.5, 1.5, 6.0, 0.1), "drs")
    q("config", step, "heat_pump_max_power", "| Heat pump max power | 5.0 kW | 1–20, 0.5 steps |", (5.0, 1, 20, 0.5), "drs")
    q("config", step, "heat_pump_min_power", "| Heat pump min power | 1.0 kW | 0–10, 0.5 steps |", (1.0, 0, 10, 0.5), "drs")


@claim(D, "Must not exceed the maximum.", "min_power_above_max", "config_flow:_power_errors")
def minmax():
    return errs("config", "building_extras", {"heat_pump_cop_nominal": 3.5, "heat_pump_max_power": 2, "heat_pump_min_power": 3}).get("heat_pump_min_power")


@claim(D, "That is the whole questionnaire path", ("building_extras", "dhw", True, False), "config_flow:async_step_building_describe")
def describe_path():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    a = run(fl.async_step_building_describe({}))["step_id"]
    b = run(fl.async_step_building_extras({"heat_pump_cop_nominal": 3.5, "heat_pump_max_power": 5, "heat_pump_min_power": 1}))["step_id"]
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    return (a, b, "solar_orientation_factor" not in fl._data, P.from_config(fl._data).two_zone_enabled)


for key, quote, exp, w in [
    ("house_thermal_mass", "| House thermal mass | 10.0 kWh/°C | 0.5–80, 0.5 steps |", (10.0, 0.5, 80.0, 0.5), "drs"),
    ("house_heat_loss_coefficient", "| Heat loss coefficient | 0.15 kW/°C | 0.01–1.0, 0.01 steps |", (0.15, 0.01, 1.0, 0.01), "drs"),
    ("slab_thermal_mass", "| Slab floor thermal mass | 5.0 kWh/°C | 0.1–60, 0.5 steps |", (5.0, 0.1, 60.0, 0.5), "drs"),
    ("slab_heat_transfer", "| Slab-to-room heat transfer | 0.8 kW/°C | 0.02–5.0, 0.1 steps |", (0.8, 0.02, 5.0, 0.1), "drs"),
    ("heat_pump_cop_nominal", "| Heat pump nominal COP | 3.5 | 1.5–6.0 | As above", (3.5, 1.5, 6.0), "dr"),
    ("heat_pump_max_power", "| Heat pump max power | 5.0 kW | 1–20 | As above", (5.0, 1, 20), "dr"),
    ("heat_pump_min_power", "| Heat pump min power | 1.0 kW | 0–10 | As above", (1.0, 0, 10), "dr"),
    ("optimization_interval", "| Recalculate every | 30 min | 10–120, 5 steps | How often the plan", (30, 10, 120, 5), "drs"),
    ("price_weight", "| How hard to chase low prices | 1.0 | 0.1–10, 0.1 steps |", (1.0, 0.1, 10, 0.1), "drs"),
    ("comfort_weight", "| How strictly to hold the temperature | 5.0 | 0.1–20, 0.1 steps |", (5.0, 0.1, 20, 0.1), "drs")]:
    q("config", "thermal", key, quote, exp, w)

for key, quote, exp, w in [
    ("upper_floor_thermal_mass", "| Upper floor thermal mass | 3.0 kWh/°C | 0.25–60 |", (3.0, 0.25, 60), "dr"),
    ("lower_floor_thermal_mass", "| Lower floor thermal mass | 8.0 kWh/°C | 0.25–60 |", (8.0, 0.25, 60), "dr"),
    ("upper_floor_heat_loss", "| Upper floor heat loss | 0.08 kW/°C | 0.001–1.0 |", (0.08, 0.001, 1.0), "dr"),
    ("lower_floor_heat_loss", "| Lower floor heat loss | 0.07 kW/°C | 0.001–1.0 |", (0.07, 0.001, 1.0), "dr"),
    ("inter_zone_heat_transfer", "| Inter-zone heat transfer | 0.5 kW/°C | 0.01–3.0 |", (0.5, 0.01, 3.0), "dr"),
    ("radiator_power_fraction", "| Share of heat going to radiators | 0.4 | 0.0–1.0, 0.05 steps |", (0.4, 0.0, 1.0, 0.05), "drs"),
    ("upper_floor_area_ratio", "| Upper floor area ratio | 0.5 | 0.1–0.9 |", (0.5, 0.1, 0.9), "dr"),
    ("buffer_tank_volume", "| Buffer tank size | 35 L | 10–1500, 5 steps |", (35.0, 10, 1500, 5), "drs"),
    ("window_area", "| Window area facing the sun | 10 m² | 0.01–50, 0.5 steps |", (10.0, 0.01, 50, 0.5), "drs"),
    ("solar_orientation_factor", "| Solar orientation factor | 0.7 | 0.0–1.0 |", (0.7, 0.0, 1.0), "dr"),
    ("solar_heat_gain_coefficient", "| How much sunlight the windows let through | 0.7 | 0.1–1.0 |", (0.7, 0.1, 1.0), "dr")]:
    q("config", "zones", key, quote, exp, w)


@claim(D, "Below 100 L it is modelled but not planned around as a store.", 100.0, "const:BUFFER_STORE_MIN_VOLUME")
def store_min():
    return c.BUFFER_STORE_MIN_VOLUME


@claim(D, "| The house has two zones (two floors heated separately) | unticked |", (False, "off"), "config_flow:async_step_zones")
def zones_untouched():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    r = run(fl.async_step_zones())
    s = fields("config", "zones")["two_zone"]["suggested_value"]
    run(fl.async_step_zones({}))
    r2 = F._make_flow("config", stored=dict(BASE))[0]
    run(r2.async_step_zones({"two_zone": False}))
    return (s, r2._data["two_zone_mode"])


# ---- DHW screen
for key, quote, exp, w in [
    ("dhw_tank_volume", "| Hot water tank size | 200 L | 50–1500, 10 steps |", (200.0, 50, 1500, 10), "drs"),
    ("dhw_setpoint", "| Highest tank temperature to charge to | 55 °C | 40–65 | As on [Hot water]", (55.0, 40, 65), "dr"),
    ("dhw_min_temperature", "| Hot water temperature you need | 45 °C | 35–55 | What the plan aims to reach inside the time frames below", (45.0, 35, 55), "dr"),
    ("dhw_daily_consumption", "| Hot water used per day | 150 L/day | 50–1500 |", (150.0, 50, 1500), "dr"),
    ("dhw_cooling_rate", "| Tank heat loss (learned) | 0.3 °C/h | 0.05–3.0, 0.05 steps |", (0.3, 0.05, 3.0, 0.05), "drs"),
    ("dhw_schedule_enabled", "| Only plan hot water for set times | on | on/off | As on", True, "d"),
    ("dhw_windows", "| When you need hot water | `06:00-08:30, 17:00-22:00` | 24-hour times, comma separated | The tank is heated in the cheapest hours before each period.", "06:00-08:30, 17:00-22:00", "d"),
    ("dhw_idle_min_temperature", "| Let the tank cool to | 20 °C | 10–55 | As on", (20.0, 10, 55), "dr"),
    ("dhw_legionella_enabled", "| Run an anti-legionella cycle | on | on/off | As on", True, "d"),
    ("dhw_legionella_temperature", "| Anti-legionella temperature | 60 °C | 55–70 | The temperature each cycle heats the tank to; 60 °C is the default, not a recommendation. ", (60.0, 55, 70), "dr"),
    ("dhw_legionella_interval_days", "| Anti-legionella interval | 7 days | 1–30 | As on", (7.0, 1, 30), "dr")]:
    q("config", "dhw", key, quote, exp, w)


@claim(D, "| The house has a hot water tank | unticked, or your Quick setup answer |", (False, True), "config_flow:async_step_dhw")
def dhw_tick():
    return (fields("config", "dhw")["dhw_enabled"]["suggested_value"],
            fields("config", "dhw", {"dhw_enabled": True})["dhw_enabled"]["suggested_value"])


@claim(D, ["Must be at least 5 °C below the charge limit"], (True, False), "comfort_band:dhw_deadband")
def dhw_margin():
    f = lambda m: bool(errs("options", "hot_water", {"dhw_setpoint": 55, "dhw_min_temperature": m}, dict(BASE)))
    return (f(51), f(50))


@claim(D, "Each period must be at least 15 minutes, and one starting between quarter hours applies from the quarter hour before it.", ("dhw_window_too_short", None, 10.5), "dhw_schedule:binding_windows")
def fifteen():
    from heatpump_optimizer import dhw_schedule as s
    return (errs("config", "dhw", {"dhw_windows": "10:00-10:10"}).get("dhw_windows"),
            errs("config", "dhw", {"dhw_windows": "10:00-10:15"}).get("dhw_windows"),
            s.binding_windows(s.parse_windows("10:40-11:00"))[0][0])


@claim(D, "the setup wizard's single field takes the same grammar, including day selectors", True, "config_flow:async_step_dhw")
def day_sel_setup():
    return not errs("config", "dhw", {"dhw_windows": "weekdays 06:00-08:30, weekend 08:00-09:30"})


# ---- weather
q("config", "weather_sensitivity", "wind_sensitivity_factor", "| Wind sensitivity | 0.03 | 0.0–0.5, 0.01 steps |", (0.03, 0.0, 0.5, 0.01), "drs")
q("config", "weather_sensitivity", "rain_heat_loss_multiplier", "| Rain sensitivity | 1.15 | 1.0–1.5, 0.01 steps |", (1.15, 1.0, 1.5, 0.01), "drs")


@claim(D, "Saving this page moves to the review screen.", "setup_overview", "config_flow:async_step_weather_sensitivity")
def weather_next():
    return F.submit_step("config", "weather_sensitivity", {}, stored=dict(BASE))["step_id"]


@claim(D, "All 84 entities appear at once", 84, "sensor/...:async_setup_entry")
def entity_count():
    import r12_d6_coordinator_claims as C
    return C.build_snapshot("minimal")["entity_total"]


@claim(D, "Enter a valid token and price updates resume.", ["tibber_token"], "config_flow:async_step_reauth_confirm")
def reauth():
    return list(fields("config", "reauth_confirm"))


# ---- options menu
def walk():
    return F.walk_menu_tree()


@claim(D, "There are **29 pages** in a three-level menu whose first level has seven", (29, 7, 6, 3, True), "config_flow:_MENU_NODES")
def pages():
    t = walk()
    m = t["menus"]
    init = m["init"]
    groups = [k for k in init if k in m]
    nested = [g for g in groups if any(k in m for k in m[g])]
    return (len(cf._OPTION_PAGES), len(init), len(groups), len(nested), all(m[k][-1] == "back" for k in m if k != "init"))


@claim(D, "Every page also ends with one shared navigation", 24, "config_flow:_options_schema")
def after_save_count():
    n = 0
    for p in cf._OPTION_PAGES:
        try:
            r = F.inspect_step("options", p.step)
        except Exception:
            continue
        n += any(f["key"] == "after_save" for f in r["fields"])
    return n


@claim(D, "| After saving | Menu | Menu / Close |", ("menu", ["menu", "close"]), "config_flow:_options_schema")
def after_save():
    f = fields("options", "tuning")["after_save"]
    return (f["default"], f["selector_config"]["options"])


@claim(D, "Leaving the field empty returns to the menu.", "init", "settings_index:find_step")
def find_empty():
    return F.submit_step("options", "find_setting", {})["step_id"]


@claim(D, "The price token, the entry name, the", (False, False, False), "settings_index:text_step")
def alltext_redact():
    fl, _ = F._make_flow("options", stored={**BASE, "tibber_token": "SECRETTOK", "name": "SECRETNAME", "away_entity": "person.secretbob"})
    r = run(fl.async_step_all_settings())
    t = " ".join(r["description_placeholders"].values())
    return ("SECRETTOK" in t, "SECRETNAME" in t, "person.secretbob" in t)


# ---- comfort page
for key, quote, exp in [
    ("comfort_temp_day_weekend", "| Weekend daytime comfort | weekday daytime value | 16–26, 0.5 steps |", (23.0, 16, 26, 0.5)),
    ("comfort_temp_night_weekend", "| Weekend night-time comfort | weekday night-time value | 15–24, 0.5 steps |", (18.0, 15, 24, 0.5))]:
    q("options", "comfort", key, quote, exp, "drs", stored={**BASE, "comfort_temp_day": 23.0, "comfort_temp_night": 18.0})
for key, quote, exp in [
    ("day_start_hour_weekend", "| Weekend day starts at | the weekday start | 00–23 |", (5, 0, 23)),
    ("day_end_hour_weekend", "| Weekend day ends at | the weekday end | 01–24 |", (21, 1, 24)),
    ("holiday_comfort_temp_day", "| Holiday daytime comfort | weekday daytime value | 16–26, 0.5 steps |", (23.0, 16, 26)),
    ("holiday_comfort_temp_night", "| Holiday night-time comfort | weekday night-time value | 15–24, 0.5 steps |", (18.0, 15, 24)),
    ("holiday_day_start_hour", "| Holiday day starts at | the weekday start |", (5, 0, 23)),
    ("holiday_day_end_hour", "| Holiday day ends at | the weekday end |", (21, 1, 24))]:
    q("options", "comfort", key, quote, exp, "dr", stored={**BASE, "comfort_temp_day": 23.0, "comfort_temp_night": 18.0, "day_start_hour": 5, "day_end_hour": 21})
q("options", "comfort", "mold_guard_enabled", "| Keep cold surfaces below mold humidity | off |", False)
q("options", "comfort", "thermal_bridge_frsi", "| Worst thermal bridge factor (fRsi) | 0.75 | 0.3–0.98, 0.01 steps |", (0.75, 0.3, 0.98, 0.01), "drs")
q("options", "comfort", "mold_floor_breach_margin", "| Mold floor breach warning margin | 0.5 °C | 0–5 °C, 0.1 steps |", (0.5, 0.0, 5.0, 0.1), "drs")


# ---- hot water page
@claim(D, "| Customize by weekday | off | on/off | Reveals seven fields", (False, 0, 7), "config_flow:dhw day rows")
def byday():
    a = [k for k in fields("options", "hot_water", {**BASE, "dhw_enabled": True}) if k.startswith("dhw_windows_") and k != "dhw_windows_by_day"]
    b = [k for k in fields("options", "hot_water", {**BASE, "dhw_windows_by_day": True}) if k.startswith("dhw_windows_") and k != "dhw_windows_by_day"]
    return (row("dhw_windows_by_day"), len(a), len(b))


@claim(D, "day selectors belong in the ordinary field, and the form refuses one here", True, "dhw_schedule:day_spec_problem")
def day_sel_refused():
    return "dhw_windows_mon" in errs("options", "hot_water", {"dhw_windows_mon": "weekdays 06:00-08:00"}, {**BASE, "dhw_windows_by_day": True})


@claim(D, "**A weekday field that has times** wins for its weekday", ([(1.0, 2.0)], [(3.0, 4.0)], [(5.0, 6.0)]), "dhw_schedule:windows_for_day")
def layers():
    from heatpump_optimizer.dhw_schedule import windows_for_day as w
    days = [[(1.0, 2.0)]] + [None] * 6
    return (w(None, 0, [(5.0, 6.0)], [(3.0, 4.0)], True, days), w(None, 1, [(5.0, 6.0)], [(3.0, 4.0)], True, days),
            w(None, 1, [(5.0, 6.0)], [(3.0, 4.0)], False, days))


for key, quote, exp, w in [
    ("dhw_min_temperature", "| Hot water temperature you need | 45 °C | 35–55 | What the plan aims to reach inside the time frames.", (45.0, 35, 55), "dr"),
    ("dhw_idle_min_temperature", "| Let the tank cool to | 20 °C | 10–55 | How cold", (20.0, 10, 55), "dr"),
    ("dhw_setpoint", "| Highest tank temperature to charge to | 55 °C | 40–65 | An upper limit", (55.0, 40, 65), "dr"),
    ("dhw_legionella_temperature", "| Anti-legionella temperature | 60 °C | 55–70 | The temperature each cycle heats the tank to; 60 °C is the default, not a recommendation.", (60.0, 55, 70), "dr"),
    ("dhw_legionella_interval_days", "| Anti-legionella interval | 7 days | 1–30 | Placed", (7.0, 1, 30), "dr"),
    ("holiday_dhw_windows", "| Holiday hot-water windows | empty |", "", "d")]:
    q("options", "hot_water", key, quote, exp, w)


@claim(D, "| Heat pump DHW set-point entity | none |", ["number", "input_number", "climate", "water_heater"], "config_flow:dhw_setpoint_entity")
def dhw_sp_domains():
    return cf._prefill_row("dhw_setpoint_entity").widget.config["filter"][0]["domain"]


# ---- tuning
for key, quote, exp, w in [
    ("price_weight", "| How hard to chase low prices | 1.0 | 0.1–10 | Higher", (1.0, 0.1, 10), "dr"),
    ("comfort_weight", "| How strictly to hold the temperature | 5.0 | 0.1–20 | The most", (5.0, 0.1, 20), "dr"),
    ("optimization_interval", "| Recalculate every | 30 min | 10–120, 5 steps | More often", (30, 10, 120, 5), "drs"),
    ("compressor_cycling_cost", "| Cost of one compressor start | 0.0 | 0–10, 0.05 steps |", (0.0, 0, 10, 0.05), "drs"),
    ("price_risk_lambda", "| Caution with guessed prices | 0.0 | 0.0–2.0, 0.05 steps |", (0.0, 0.0, 2.0, 0.05), "drs"),
    ("confidence_margins_enabled", "| Hold a safety margin where the model is unsure | off |", False, "d"),
    ("compressor_replacement_cost", "| Compressor replacement cost | 0 | 0–100 000, 100 steps |", (0, 0, 100000, 100), "drs"),
    ("compressor_rated_starts", "| Compressor rated starts | 100 000 | 1 000–1 000 000 |", (100000, 1000, 1000000), "dr"),
    ("wear_autotune_enabled", "| Let realised wear tune the cycling cost | off |", False, "d"),
    ("price_tiles_enabled", "| Refresh price tiles after each solve | off |", False, "d")]:
    q("options", "tuning", key, quote, exp, w)

# ---- grid
for key, quote, exp, w in [
    ("peak_tariff_enabled", "| My grid bill has a capacity charge | off |", False, "d"),
    ("peak_tariff_price_per_kw", "| Capacity charge per kW per month | 45 | 0–500 |", (45.0, 0, 500), "dr"),
    ("peak_tariff_peaks_averaged", "| Number of peak hours averaged | 3 | 1–10 |", (3, 1, 10), "dr"),
    ("peak_tariff_window_minutes", "| Measurement window | hourly |", "60", "d"),
    ("peak_tariff_months", "| Months the capacity tariff applies | empty |", "", "d"),
    ("peak_tariff_hours", "| Peak hours | empty |", "", "d"),
    ("peak_tariff_weekdays_only", "| Weekends are off-peak | off |", False, "d"),
    ("peak_tariff_offpeak_factor", "| What off-peak hours count at | 1.0 | 0.0–1.0, 0.05 steps |", (1.0, 0.0, 1.0, 0.05), "drs"),
    ("peak_tariff_distinct_days", "| Peaks on different days | on |", True, "d")]:
    q("options", "grid", key, quote, exp, w)


@claim(D, "Empty means every month.", True, "grid_fee:valid_months_spec")
def months_ok():
    from heatpump_optimizer import grid_fee as g
    return g.valid_months_spec("Nov-Mar") and g.valid_months_spec("")


# ---- away
@claim(D, "This page has four fields.", 4, "config_flow:away")
def away_n():
    return len([k for k in fields("options", "away") if k != "after_save"])


@claim(D, "| Away indicator | none | `person`, `device_tracker`, `calendar`, `binary_sensor` |", ["person", "device_tracker", "calendar", "binary_sensor"], "config_flow:away_entity")
def away_dom():
    f = fields("options", "away")
    k = next(k for k in f if "away" in k and "entity" in k)
    return cf._prefill_row(k).widget.config["filter"][0]["domain"]


@claim(D, "| Temperature while away | 16.0 °C | 5–21, 0.5 steps |", (16.0, 5, 21, 0.5), "config_flow:away temp")
def away_t():
    f = fields("options", "away")
    k = next(k for k in f if "away" in k and "temp" in k and "dhw" not in k)
    return (f[k]["default"],) + rng(f[k], True)


@claim(D, "| Hot water minimum while away | 20.0 °C | 10–55 |", (20.0, 10, 55), "config_flow:away dhw")
def away_dhw():
    f = fields("options", "away")
    k = next(k for k in f if "dhw" in k)
    return (f[k]["default"],) + rng(f[k])


# ---- quick setup / prefill options
@claim(D, "submit without changing anything and nothing is written", True, "config_flow:options.async_step_quick_setup")
def quick_noop():
    fl, e = F._make_flow("options", stored=dict(BASE))
    run(fl.async_step_quick_setup({}))
    return dict(e.options) == {}


@claim(D, "| Modbus package entity prefix | `hp` | text |", "hp", "const:DEFAULT_MODBUS_PREFILL_PREFIX")
def prefix():
    return c.DEFAULT_MODBUS_PREFILL_PREFIX


@claim(D, "| Offer this pre-fill at setup | off |", False, "const:DEFAULT_PREFILL_OFFER")
def offer_default():
    return c.DEFAULT_PREFILL_OFFER


def snap(regs):
    from heatpump_optimizer import modbus_prefill as m
    return {f"r{a}": (f"sensor.hp_gchv_r{a}", str(v), s) for a, v, s in regs}


@claim(D, "| Highest tank temperature to charge to | DHW normal setpoint (register 0194H) | register × 0.1 |", (50.0, 60.0, 45.0), "modbus_prefill:infer")
def reg_temps():
    from heatpump_optimizer import modbus_prefill as m
    r = m.infer(snap([(0x194, 500, .1), (0x195, 600, .1), (0x196, 450, .1)]), {})
    return (r.get("dhw_setpoint"), r.get("dhw_legionella_temperature"), r.get("dhw_min_temperature"))


@claim(D, "| Anti-legionella interval | Anti-legionella schedule days (02CAH) | 7 days divided by the number of days set, rounded down |", 3, "modbus_prefill:infer")
def reg_interval():
    from heatpump_optimizer import modbus_prefill as m
    return m.infer(snap([(0x2CA, 0b110, 1)]), {}).get("dhw_legionella_interval_days")


@claim(D, "a value equal to the one already in force is not suggested", None, "modbus_prefill:infer")
def reg_equal():
    from heatpump_optimizer import modbus_prefill as m
    return m.infer(snap([(0x194, 500, .1)]), {"dhw_setpoint": 50.0}).get("dhw_setpoint")


@claim(D, "The raw register sensors are found under either spelling", ("sensor.hp_gchv_r404", "sensor.hp_gchv_r404_0194h"), "modbus_prefill:candidates")
def spellings():
    from heatpump_optimizer import modbus_prefill as m
    return m.candidates("hp")["r404"].entity_ids


@claim(D, "any value but 7 means the pump has electric heat", "7", "modbus_prefill:notes")
def heater():
    from heatpump_optimizer import modbus_prefill as m
    return m.notes(snap([(601, 7, 1)]))["backup_heater_type"]


# ---- sensors page
for key, quote, exp, w in [
    ("price_vat", "| VAT multiplier | 1.0 | 0–2, 0.01 steps |", (1.0, 0.0, 2.0, 0.01), "drs"),
    ("price_surcharge", "| Surcharge per kWh | 0 | 0–2, 0.01 steps |", (0.0, 0.0, 2.0, 0.01), "drs"),
    ("space_setpoint_unit", "| What that set-point entity expects | Indoor temperature | Indoor temperature / Flow", "indoor", "d")]:
    q("options", "entities", key, quote, exp, w)
W = {**BASE, "space_setpoint_unit": "flow", "heat_pump_switch_entity": "switch.hp"}
for key, quote, exp, w in [
    ("flow_min_lift_k", "| Minimum lift above the inlet water (`flow_min_lift_k`) | 5 K | 0.5–15 K, 0.5 steps |", (5.0, 0.5, 15, 0.5), "drs"),
    ("flow_heat_c", "| Heating flow ceiling (`flow_heat_c`) | 55 °C | 30–70 °C, 0.5 steps |", (55.0, 30, 70, 0.5), "drs"),
    ("frost_hold", "| Frost hold: keep the pump on when cold", True, "d"),
    ("frost_hold_below_c", "| Frost hold below (`frost_hold_below_c`) | +2 °C | −15–10 °C |", (2.0, -15, 10), "dr"),
    ("space_setpoint_power_feedback", "| Follow the planned power on the measured draw", True, "d"),
    ("space_setpoint_high_limit_c", "| Controller's maximum set-point (`space_setpoint_high_limit_c`) | none | 30–70 °C, 0.5 steps |", (None, 30, 70, 0.5), "drs")]:
    q("options", "entities", key, quote, exp, w, stored=W)


@claim(D, ["| Frost hold below (`frost_hold_below_c`)", "| Minimum lift above the inlet water (`flow_min_lift_k`)", "| Heating flow ceiling (`flow_heat_c`)"], (False, False, True, True, True), "config_flow:entities gates")
def gates():
    a = fields("options", "entities")
    b = fields("options", "entities", W)
    r = fields("options", "entities", {**BASE, "space_setpoint_unit": "return"})
    return ("frost_hold" in a, "flow_min_lift_k" in a, "frost_hold" in b, "flow_min_lift_k" in b, "flow_heat_c" in r)


@claim(D, "| Electricity price source | Tibber | Tibber / Price entity |", "price_entity_required", "config_flow:_entities_errors")
def ent_price():
    return errs("options", "entities", {"price_source": "entity"}, dict(BASE)).get("price_entity")


@claim(D, "Re-validated against Tibber whenever you change it.", ("invalid_tibber_token", None), "config_flow:_entities_errors")
def revalidate():
    return (errs("options", "entities", {"tibber_token": "new"}, dict(BASE)).get("tibber_token"),
            errs("options", "entities", {"tibber_token": "x"}, dict(BASE)).get("tibber_token"))


# ---- metering page
for key, quote, exp, w in [
    ("solar_forecast_source", "| Solar irradiance source | Weather entity | Weather entity / Open-Meteo |", "weather", "d"),
    ("heat_pump_power_source", "| Heat pump power meter: meter or estimate", "auto", "d"),
    ("heat_pump_thermal_power_source", "| Heat pump thermal power meter: meter or estimate", "auto", "d"),
    ("heat_meter_sees_dhw", "| Heat reading (meter or flow sensor) covers hot water (`heat_meter_sees_dhw`) | off |", False, "d"),
    ("freq_control_mode", "| Frequency mode | Observe | Observe / Control |", "observe", "d"),
    ("compressor_freq_min_hz", "| Lowest compressor frequency | 20 Hz | 1–250, 1 steps |", (20.0, 1, 250, 1), "drs"),
    ("compressor_freq_max_hz", "| Highest compressor frequency | 120 Hz | 1–250, 1 steps |", (120.0, 1, 250, 1), "drs")]:
    q("options", "entities_metering", key, quote, exp, w)


@claim(D, "Control needs the number entity; with only the sensor the page refuses it.", "freq_control_needs_number", "config_flow:_metering_errors")
def freq_ref():
    return errs("options", "entities_metering", {"freq_control_mode": "control", "compressor_freq_sensor": "sensor.f"}, dict(BASE)).get("freq_control_mode")


@claim(D, "Both of those sensors are required; saving the flow sensor without them is refused.", True, "config_flow:_registry_save needs_probes")
def flow_ref():
    return bool(errs("options", "entities_metering", {"flow_meter_entity": "sensor.flow"}, dict(BASE)))


@claim(D, "saving it without them is refused, and so is saving it where the floor", True, "config_flow:_registry_save")
def house_flow_ref():
    return bool(errs("options", "entities_metering", {"house_flow_meter_entity": "sensor.flow"}, dict(BASE)))


@claim(D, ["| Heat pump COP sensor: meter or estimate", "| COP sensor covers hot water (`heat_pump_cop_sees_dhw`)"], (False, True), "config_flow:entities_metering gates")
def cop_gates():
    return ("heat_pump_cop_source" in fields("options", "entities_metering"),
            all(k in fields("options", "entities_metering", {**BASE, "heat_pump_cop_entity": "sensor.cop"}) for k in ("heat_pump_cop_source", "heat_pump_cop_sees_dhw")))


# ---- cross-page and behaviour
@claim(D, "Each page saves on its own, so changing one setting never touches", (True, True), "config_flow:options.async_step_quick_setup/_thermal_save")
def never_touches():
    stored = {**BASE, "house_thermal_mass": 22.0, "building_preset_enabled": True}
    fl, e = F._make_flow("options", stored=dict(stored))
    run(fl.async_step_quick_setup({"two_zone": True}))
    a = e.options.get("house_thermal_mass", 22.0) != 22.0
    r = F.submit_step("options", "thermal_model", {"house_thermal_mass": 30.0}, stored=dict(stored))
    b = r["saved_options"].get("building_preset_enabled") is False
    return (not a, not b)


@claim(D, ["| The house has two zones (two floors heated separately) | unticked |"], False, "config_flow:async_step_zones after quick_setup")
def zones_after_quick():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    run(fl.async_step_quick_setup({"two_zone": True}))
    r = run(fl.async_step_zones())
    return next(m.description["suggested_value"] for m in r["data_schema"].schema if str(getattr(m, "schema", m)) == "two_zone")


@claim(D, "Switching *Customize by weekday* off suspends the weekday fields without", ("06:00-07:00", False), "config_flow:hot_water save")
def byday_off():
    from heatpump_optimizer import dhw_schedule as s
    st = {**BASE, "dhw_windows_by_day": True, "dhw_windows_mon": "06:00-07:00"}
    r = F.submit_step("options", "hot_water", {"dhw_windows_by_day": False}, stored=st)
    cfg = {**st, **r["saved_options"]}
    return (cfg.get("dhw_windows_mon"), s.day_overrides_enabled(cfg))


@claim(D, "leave every one at that default and weekends and holidays simply follow", [], "config_flow:comfort save")
def comfort_noop():
    fl = fields("options", "comfort")
    data = {k: f["default"] for k, f in fl.items() if f["default"] is not None and k != "after_save"}
    r = F.submit_step("options", "comfort", data, stored=dict(BASE))
    return sorted(k for k in r["saved_options"] if "weekend" in k or "holiday" in k)


@claim(D, "three ticks of divergence stand the controller back down to Observe", 3, "freq_control:FREQ_WATCHDOG_TICKS")
def ticks():
    from heatpump_optimizer import freq_control as f
    return f.FREQ_WATCHDOG_TICKS


@claim(D, "a flow under 1.2 L/min (0.02 kg/s) is reported", 0.02, "flow_meter:MIN_RUN_FLOW_KG_S")
def noflow():
    from heatpump_optimizer import flow_meter as f
    return f.MIN_RUN_FLOW_KG_S


@claim(D, "capped at 0.8 °C and shrinking", 0.8, "const:CONFIDENCE_MARGIN_CAP_C")
def cap():
    return c.CONFIDENCE_MARGIN_CAP_C


@claim(D, "The hold ends 1 K above it.", 1.0, "frost_hold:CLEAR_K")
def clear():
    from heatpump_optimizer import frost_hold as f
    return f.CLEAR_K


@claim(D, "Auto reads an entity whose id contains `estimat` as an estimate.", (True, False, False), "thermal_model:_estimated")
def estimat():
    from heatpump_optimizer.thermal_model import _estimated as e
    return (e("auto", "sensor.estimated_power"), e("auto", "sensor.meter"), e("meter", "sensor.estimated_power"))


@claim(D, "A stored value at or below the 25 °C gate is read as 55 °C.", (55.0, 55.0, 26.0), "pump_arbiter:_heat_ceiling_c")
def ceiling():
    from heatpump_optimizer import pump_arbiter as p
    from heatpump_optimizer.entry_config import EntryConfig
    out = []
    for v in (20.0, 25.0, 26.0):
        cfg = {**BASE, "flow_heat_c": v}
        try:
            out.append(p._heat_ceiling_c(cfg))
        except Exception:
            out.append(p._heat_ceiling_c(EntryConfig.from_mapping(cfg)))
    return tuple(out)


@claim(D, "the plan prices each start at 0.1 instead", (0.1, 0.3, 0.0), "optimizer:OptimizerConfig.start_price")
def startprice():
    from heatpump_optimizer import optimizer as o
    def sp(cost, clamp):
        cfg = o.OptimizationConfig() if hasattr(o, "OptimizationConfig") else o.OptimizerConfig()
        cfg.cycling_cost, cfg.clamp_planned_levels = cost, clamp
        return cfg.start_price
    return (sp(0.0, True), sp(0.3, True), sp(0.0, False))


@claim(D, "With *Fault hold* on (the default), a fault on for 10 minutes suspends", (True, 10.0), "fault_hold:FAULT_HOLD_AFTER")
def fault():
    from heatpump_optimizer import fault_hold as f
    return (row("fault_hold"), f.FAULT_HOLD_AFTER.total_seconds() / 60)


@claim(D, "Turn on only if its figure also covers hot-water runs", (True, False), "config_flow:heat_pump_cop_sees_dhw default")
def copsees():
    return tuple(fields("options", "entities_metering", {**BASE, "heat_pump_cop_entity": "sensor.cop", "heat_meter_sees_dhw": v})["heat_pump_cop_sees_dhw"]["default"] for v in (True, False))


@claim(D, "A device from which nothing can be read is refused, and you can name a prefix instead.", "prefill_device_unreadable", "config_flow:async_step_modbus_prefill")
def unreadable():
    return errs("options", "modbus_prefill", {"prefill_device": "nodevice"}, dict(BASE)).get("base")


@claim(D, "A word no setting holds says so.", True, "settings_index:find_step")
def find_word():
    from heatpump_optimizer import settings_index as si
    fl = fields("options", "find_setting")
    return bool(errs("options", "find_setting", {next(iter(fl)): "zzzqqqxx"}))
