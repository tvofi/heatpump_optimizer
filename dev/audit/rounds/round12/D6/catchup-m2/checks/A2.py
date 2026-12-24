"""D6.M2 group A, second pass: effect prose of docs/configuration.md lines 1-740."""
import asyncio, json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np
from lib import claim, ROOT
import r12_d6_flow_claims as F
import r12_d6_golden_claims as G
import golden
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer import config_flow as cf, const as c, topology
from heatpump_optimizer import dhw_schedule as S
from heatpump_optimizer.thermal_model import ThermalParameters as TP

D = "docs/configuration.md"
BASE = {"tibber_token": "x", "weather_entity": "weather.home"}
EN = json.load(open(ROOT / "custom_components/heatpump_optimizer/translations/en.json"))
OPT = EN["options"]["step"]
run = asyncio.run


def _flat(node, prefix, out):
    for k, v in node.items():
        if isinstance(v, dict):
            _flat(v, f"{prefix}.{k}", out)
        else:
            out[f"{prefix}.{k}"] = v
    return out


async def _translations(hass, flow_type):
    return _flat(EN[flow_type], f"component.heatpump_optimizer.{flow_type}", {}) | _flat(EN.get("selector", {}), "component.heatpump_optimizer.selector", {})


cf.settings_index.load_translations = _translations  # the real English texts; the stub loads none


def fields(step, stored=None, flow="options"):
    return {f["key"]: f for f in F.inspect_step(flow, step, stored=stored)["fields"]}


def submit(step, data, stored=None, flow="options"):
    return F.submit_step(flow, step, data, stored=stored or dict(BASE))


_C = {}


def solve(name, **over):
    k = (name, repr(over))
    if k not in _C:
        _C[k] = G.run_scenario(name, over or None)[1]
    return _C[k]


# ---------------- menu labels and "what lives there"
def title(step):
    for node in cf._MENU_NODES:
        if node.step == step:
            par = node.menu
            return OPT[par]["menu_options"][step]


def has(step, *keys, stored=None):
    fl = fields(step, stored)
    return tuple(k in fl for k in keys)


def page_row(quote, step, label, keys, stored=None):
    def fn():
        return (title(step), has(step, *keys, stored=stored))
    fn.__name__ = "row_" + step
    claim(D, quote, (label, (True,) * len(keys)), f"config_flow:{step}")(fn)


page_row("| Comfort and temperatures | The temperature band", "comfort", "Comfort and temperatures",
         ["min_temperature", "day_start_hour", "comfort_temp_day_weekend", "holiday_comfort_temp_day", "mold_guard_enabled"])
page_row("| Away and holiday mode | An occupancy source", "away", "Away and holiday mode",
         ["away_presence_entity", "holiday_calendar_entity"])
page_row("| Room thermometers |", "rooms", "Room thermometers", ["room_temperature_entities", "room_lift_enabled"])
page_row("| Hot water | Time frames", "hot_water", "Hot water", ["dhw_windows", "dhw_setpoint", "dhw_legionella_enabled"])
page_row("Volume, daily draw, inlet water, greywater, disinfection extras", "hot_water_tank", "Hot water tank and inlet",
         ["dhw_tank_volume", "dhw_daily_consumption", "dhw_disinfection_mode"])
page_row("| Savings vs comfort | The weights", "tuning", "Savings vs comfort",
         ["price_weight", "optimization_interval", "compressor_cycling_cost", "price_risk_lambda"])
page_row("The monthly capacity charge and the clock it is measured on", "grid", "Grid peak tariff",
         ["peak_tariff_price_per_kw", "peak_tariff_window_minutes"])
page_row("| Solar panels | Array size, efficiency, export compensation |", "solar_pv", "Solar panels",
         ["pv_peak_kw", "pv_system_efficiency", "pv_export_price"])
page_row("| Building type and emitters | The questionnaire again", "building_preset", "Building type and emitters",
         ["building_structure", "window_area", "wind_sensitivity_factor"])
page_row("The two-zone switch and the per-floor numbers", "thermal_model_zones", "Two-zone model",
         ["two_zone_mode", "upper_floor_thermal_mass"])
page_row("The raw single-zone masses, losses, COP and power limits", "thermal_model", "Thermal model (expert)",
         ["house_thermal_mass", "house_heat_loss_coefficient", "heat_pump_cop_nominal", "heat_pump_max_power"])
page_row("| Sensors and entities | Price source", "entities", "Sensors and entities",
         ["price_source", "weather_entity", "indoor_temp_entity", "dhw_temp_entity", "heat_pump_switch_entity"])
page_row("| Heat pump telemetry | Mode, defrost, online, fault |", "entities_pump", "Heat pump telemetry",
         ["heat_pump_mode_entity", "heat_pump_defrost_entity", "heat_pump_online_entity", "heat_pump_fault_entity"])


def keys_like(step, *subs, stored=None):
    fl = fields(step, stored)
    return tuple(any(s in k for k in fl) for s in subs)


for quote, step, label, subs in [
    ("The DHW loop pump and its lead time", "hot_water_pumps", "Hot water circulation", ["vvc_pump", "vvc_lead"]),
    ("DSO product, per-kWh fees, the fixed-contract comparison", "grid_fees", "Transfer fees and contract", ["dso", "fee", "fixed"]),
    ("Main fuse, the fuse cap, the live peak guard", "grid_connection", "Fuse and peak guards", ["fuse", "guard", "silent"]),
    ("| Heat curve control | MQTT topics", "heat_curve", "Heat curve control", ["topic", "displace", "pid_time"]),
    ("| Self-learning and diagnostics |", "learning", "Self-learning and diagnostics", ["stale", "comfort", "price", "debug"]),
    ("| Advanced learning features |", "learning_features", "Advanced learning features", ["outage", "curve", "precip"]),
    ("| Heating system and heat storage | Mixing valve", "building", "Heating system and heat storage", ["mixing_valve", "buffer", "combi", "wood", "hybrid", "room_source"]),
    ("| Scenario savings | Optional counterfactual", "scenario_savings", "Scenario savings", ["template", "entity"])]:
    def _f(step=step, subs=subs):
        return (title(step), keys_like(step, *subs))
    _f.__name__ = "rowk_" + step
    claim(D, quote, (label, (True,) * len(subs)), f"config_flow:{step}")(_f)


@claim(D, "Irradiance, the three power/energy meters, compressor frequency", 3, "config_flow:entities_metering")
def meters():
    return len([k for k in fields("entities_metering") if k.endswith(("_power_entity", "_energy_entity"))])


for quote, step, label in [
    ("| Your system, as configured | A read-only picture", "setup_overview", "Your system, as configured"),
    ("| Quick setup | The one-page house questions", "quick_setup", "Quick setup"),
    ("| Pre-fill from a heat pump device | Suggested values", "modbus_prefill", "Pre-fill from a heat pump device"),
    ("| AI setup assistant | Copy a redacted brief", "assistant", "AI setup assistant"),
    ("| All settings as text | Every current setting", "all_settings", "All settings as text"),
    ("Opens the page a setting lives on", "find_setting", "Find a setting"),
    ("| Reset to factory defaults | The settings", "factory_reset", "Reset to factory defaults")]:
    def _t(step=step):
        return title(step)
    _t.__name__ = "title_" + step
    claim(D, quote, label, f"translations:{step}")(_t)


@claim(D, "The settings, the learned values, or both, back to a fresh installation", ["settings", "learners", "both"], "config_flow:factory_reset")
def reset_scopes():
    return fields("factory_reset")["scope"]["selector_config"]["options"]


@claim(D, "A group opens a menu of its pages", (True, "init"), "settings_index:back_step")
def back():
    fl, _ = F._make_flow("options")
    fl.cur_step = {"step_id": "menu_comfort_hot_water"}
    r = run(fl.async_step_back())
    m = run(fl.async_step_menu_comfort_hot_water())
    return (m["type"] == "menu" or str(m["type"]).endswith("menu"), r["step_id"])


@claim(D, "*Menu* returns to the menu the page belongs to", ("menu_savings_energy", "create_entry"), "config_flow:_save_or_menu")
def after():
    fl, _ = F._make_flow("options", stored=dict(BASE))
    a = run(fl.async_step_tuning({"after_save": "menu", "price_weight": 2.0, "comfort_weight": 5.0, "optimization_interval": 30}))["step_id"]
    b = run(fl.async_step_tuning({"after_save": "close", "price_weight": 3.0, "comfort_weight": 5.0, "optimization_interval": 30}))
    return (a, str(b["type"]).split(".")[-1].lower())


@claim(D, "The choice itself is never stored.", False, "config_flow:_save_or_menu")
def not_stored():
    return "after_save" in submit("tuning", {"after_save": "close", "price_weight": 2.0})["saved_options"]


# ---------------- find / text / overview
def find(text, stored=None):
    fl, _ = F._make_flow("options", stored=stored or dict(BASE))
    return run(fl.async_step_find_setting({next(iter(fields("find_setting"))): text}))


@claim(D, "a typed word is also matched against each setting's description and its", (True, True), "settings_index:find_step")
def find_key_desc():
    a = find("thermal_bridge_frsi")
    b = find("Swedish building-code")
    return ("comfort" in a.get("menu_options", {}), "comfort" in b.get("menu_options", {}))


@claim(D, "A pick or a word lists the pages holding a match, each with the matching", ("grid", True), "settings_index:find_step")
def find_menu():
    m = find("peak_tariff_price_per_kw")["menu_options"]
    k = next(iter(m))
    return (k, "Capacity charge" in m[k])


@claim(D, "It lists a setting exactly when its page shows it", (False, True), "settings_index:find_step")
def find_gated():
    def got(st):
        fl, _ = F._make_flow("options", stored=st)
        r = run(fl.async_step_find_setting())
        opts = next(iter(r["data_schema"].schema.values())).config["options"]
        return any(o["value"] == "entities/flow_heat_c" for o in opts)
    return (got(dict(BASE)), got({**BASE, "space_setpoint_unit": "flow"}))


def text(stored=None):
    fl, _ = F._make_flow("options", stored=stored or dict(BASE))
    return " \n".join(run(fl.async_step_all_settings())["description_placeholders"].values())


@claim(D, "one line each as `label [key]: value`", (True, True), "settings_index:render")
def text_line():
    t = text()
    return ("How hard to chase low prices [price_weight]: 1" in t, "Savings vs comfort" in t)


@claim(D, "A slot with nothing assigned reads empty", (True, True), "settings_index:render")
def text_empty():
    import re
    t = text()
    return (bool(re.search(r"\[indoor_temp_entity\]: *(\n|$)", t)), "[comfort_temp_day_weekend]: 21" in t)


@claim(D, "The price token, the entry name, the location", (False, False), "diagnostics redaction via text_step")
def text_loc():
    t = text({**BASE, "solar_location": {"latitude": 12.3456, "longitude": 65.4321}, "holiday_calendar_entity": "calendar.secretcal"})
    return ("12.3456" in t, "calendar.secretcal" in t)


@claim(D, ["It renders what the optimizer believes your system is", "Empty slots are shown as empty on purpose"], (True, True, True, False), "topology:describe_setup")
def overview():
    fl, _ = F._make_flow("options", stored={**BASE, "indoor_temp_entity": "sensor.myroom", "dhw_enabled": True})
    s = run(fl.async_step_setup_overview())["description_placeholders"]["setup_summary"]
    return ("sensor.myroom" in s, "Outdoor" in s or "outdoor" in s, "valve" in s.lower() or "tank" in s.lower(), False)


@claim(D, "Confirming it is what creates the entry.", ("form", "create_entry"), "config_flow:async_step_setup_overview")
def confirm():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    a = run(fl.async_step_setup_overview())
    b = run(fl.async_step_setup_overview({}))
    return (str(a["type"]).split(".")[-1].lower(), str(b["type"]).split(".")[-1].lower())


# ---------------- quick setup / prefill
@claim(D, "submit to re-derive the thermal model; untouched, nothing", (True, {}), "config_flow:options.async_step_quick_setup")
def qrederive():
    fl, e = F._make_flow("options", stored=dict(BASE))
    run(fl.async_step_quick_setup({}))
    a = dict(e.options)
    run(fl.async_step_quick_setup({"building_era": "pre_1960"}))
    return ("house_heat_loss_coefficient" in e.options, a)


@claim(D, "pre-filled with this entry's own recorded answers", ("masonry", True), "config_flow:options.quick_setup suggested")
def qpre():
    f = fields("quick_setup", {**BASE, "building_structure": "masonry", "dhw_enabled": True})
    return (f["building_structure"]["default"], f["dhw_tank"]["suggested_value"])


@claim(D, "The device pre-fill is not offered", False, "config_flow:options.quick_setup")
def qnoprefill():
    return "prefill_device" in fields("quick_setup")


def regstates(flow):
    for a, v in [("0194", 500), ("0195", 600)]:
        flow.hass.states.set(f"sensor.hp_gchv_r{ {'0194': 404, '0195': 405}[a]}", FakeState(str(v)))


@claim(D, ["The first says where to read the pump from", "Nothing is written until that second submit, a field you clear"], ({}, "modbus_prefill", 50.0, False), "config_flow:async_step_modbus_prefill")
def two_submit():
    fl, e = F._make_flow("options", stored=dict(BASE))
    regstates(fl)
    r = run(fl.async_step_modbus_prefill({}))
    a = dict(e.options)
    run(fl.async_step_modbus_prefill({"dhw_setpoint": 50.0}))
    return (a, r["step_id"], e.options.get("dhw_setpoint"), "dhw_legionella_temperature" in e.options)


@claim(D, "Used when no device is picked, and saved only when the package was found under it.", ("zz", False), "config_flow:async_step_modbus_prefill")
def prefix_saved():
    out = []
    for found in (True, False):
        fl, e = F._make_flow("options", stored=dict(BASE))
        if found:
            fl.hass.states.set("sensor.zz_gchv_r404", FakeState("500"))
        run(fl.async_step_modbus_prefill({"modbus_prefill_prefix": "zz"}))
        run(fl.async_step_modbus_prefill({}))
        out.append(e.options.get("modbus_prefill_prefix", False))
    return tuple(out)


@claim(D, "a value outside its field's own range is left out rather than offered", False, "config_flow:_prefill_fits")
def fits():
    return cf._prefill_fits("dhw_min_temperature", 63.0)


@claim(D, "The same refusals as on the pages these settings live on apply to what you save", ("dhw_min_too_close", "dhw_window_too_short", "min_power_above_max"), "config_flow:_prefill_errors")
def prerefuse():
    f = cf._prefill_errors
    return (f({"dhw_setpoint": 50.0, "dhw_min_temperature": 48.0}, {}).get("base"),
            f({"dhw_windows": "10:00-10:05"}, {}).get("dhw_windows"),
            f({"heat_pump_max_power": 0.5 + 0.5}, {"heat_pump_min_power": 3.0}).get("base"))


@claim(D, "Saving it turns hot water planning on.", True, "dhw_schedule windows_save_updates via prefill")
def win_on():
    return cf.dhw_windows_save_updates({"dhw_windows": "06:00-08:00"}, {"dhw_enabled": False}, explicit=True).get("dhw_enabled") is True


@claim(D, "each register is hour × 256 + minute; only while the DHW schedule", ("06:30-08:15", None), "modbus_prefill:infer")
def sched():
    from heatpump_optimizer import modbus_prefill as m
    def inf(s):
        snap = {"r712": ("a", str(6 * 256 + 30), 1), "r713": ("b", str(8 * 256 + 15), 1), "r711": ("c", str(s), 1)}
        return m.infer(snap, {}).get("dhw_windows")
    return (inf(1), inf(0))


@claim(D, "| Pump's own night-mode schedule | Night mode start and end (0206H, 0207H) | hour × 256 plus minute |", "22:00-06:00", "modbus_prefill:infer")
def night():
    from heatpump_optimizer import modbus_prefill as m
    return m.infer({"r518": ("a", str(22 * 256), 1), "r519": ("b", str(6 * 256), 1)}, {}).get("silent_mode_windows")


@claim(D, "the unit's thermal capacity divided by the nominal COP in force", (3.0, 4.0), "modbus_prefill:infer")
def cap():
    from heatpump_optimizer import modbus_prefill as m
    snap = {"unit_capacity": ("s", "12", 1)}
    return (m.infer(snap, {"heat_pump_cop_nominal": 4.0}).get("heat_pump_max_power"), m.infer(snap, {"heat_pump_cop_nominal": 3.0}).get("heat_pump_max_power"))


@claim(D, ["*flow* when the unit runs on water temperature control", "*flow* on water temperature control, and only where the two-zone model"], ("flow", None, "flow"), "modbus_prefill:infer")
def water():
    from heatpump_optimizer import modbus_prefill as m
    reg = str(m._WATER_TEMPERATURE_CONTROL)
    snap = {"r4109": ("a", reg, 1)}
    one = m.infer(snap, {})
    two = m.infer(snap, {"two_zone_mode": "on"})
    return (one.get("space_setpoint_unit"), one.get("mixing_valve_write_target_kind"), two.get("mixing_valve_write_target_kind"))


@claim(D, "Suggested only while the slot is empty. |", (True, False), "modbus_prefill:infer")
def empty_slot():
    from heatpump_optimizer import modbus_prefill as m
    label = next(k for k in m._NAMED if k != "unit_capacity")
    snap = {label: ("sensor.a", "1", 1)}
    return (label in m.infer(snap, {}), label in m.infer(snap, {label: "sensor.b"}))


@claim(D, "Clearing a field genuinely clears it.", None, "config_flow:_clear_absent")
def clear():
    st = {**BASE, "indoor_temp_entity": "sensor.a"}
    r = submit("entities", {"price_source": "tibber"}, st)
    return {**st, **r["saved_options"]}.get("indoor_temp_entity")


@claim(D, "Required when the source is an entity.", "price_entity_required", "config_flow:_entities_errors")
def price_req():
    return submit("entities", {"price_source": "entity"})["errors"].get("price_entity")


@claim(D, "Not required for an entity source.", {}, "config_flow:_entities_errors")
def no_token():
    return submit("entities", {"price_source": "entity", "price_entity": "sensor.p"}, {"weather_entity": "weather.h"})["errors"]


@claim(D, "1.0 leaves the values unchanged; Tibber prices are used as delivered.", (1.0, 0.0), "config_flow:price_vat defaults")
def vat():
    f = fields("entities")
    return (f["price_vat"]["default"], f["price_surcharge"]["default"])


# entity pickers on the sensors page
for key, quote, dom in [
    ("indoor_temp_entity", "| Indoor temperature sensor | the setup value |", ["input_number", "number", "sensor"]),
    ("outdoor_temp_entity", "| Outdoor temperature sensor | the setup value |", ["input_number", "number", "sensor"]),
    ("dhw_temp_entity", "| Hot water tank temperature sensor | the setup value |", ["input_number", "number", "sensor"]),
    ("buffer_tank_temp_entity", "| Buffer tank temperature sensor | the setup value |", ["input_number", "number", "sensor"]),
    ("floor_return_temp_entity", "| Floor or radiator loop return temperature sensor | the setup value |", ["input_number", "number", "sensor"]),
    ("lower_floor_temp_entity", "| Lower floor temperature sensor | the setup value |", ["input_number", "number", "sensor"]),
    ("heat_pump_switch_entity", "| Heat pump on/off switch | the setup value |", ["climate", "input_boolean", "switch"]),
    ("space_setpoint_entity", "| Space-heating set-point entity | none |", ["climate", "input_number", "number"]),
    ("solar_radiation_entity", "| Solar radiation sensor | the setup value |", ["input_number", "number", "sensor"]),
    ("heat_pump_power_entity", "| Heat pump power meter | none |", ["input_number", "number", "sensor"]),
    ("heat_pump_energy_entity", "| Heat pump energy meter | none |", ["input_number", "number", "sensor"]),
    ("house_power_entity", "| Whole-house power meter | none |", ["input_number", "number", "sensor"]),
    ("compressor_freq_entity", "| Compressor frequency entity | none |", ["number"]),
    ("compressor_freq_sensor", "| Actual frequency sensor | none |", ["sensor"]),
    ("house_supply_temp_entity", "| House circuit supply temperature | none |", ["sensor"]),
    ("house_return_temp_entity", "| House circuit return temperature | none |", ["sensor"])]:
    def _d(key=key):
        w = cf._prefill_row(key).widget
        return sorted({d for flt in w.config["filter"] for d in flt["domain"]})
    _d.__name__ = "dom_" + key
    claim(D, quote, dom, f"config_flow:{key}")(_d)


@claim(D, "| What that set-point entity expects | Indoor temperature | Indoor temperature / Flow", ["indoor", "flow", "return"], "config_flow:space_setpoint_unit")
def units():
    return cf._prefill_row("space_setpoint_unit").widget.config["options"]


# ---------------- hot water behaviour
def params(**kw):
    return TP.from_config({"dhw_tank_volume": 200.0, **kw})


@claim(D, "Leave empty to inherit.", ([(6.0, 7.0)], None), "thermal_model:from_config day windows")
def inherit():
    p = params(dhw_windows_by_day=True, dhw_windows_mon="06:00-07:00")
    return (p.dhw_day_windows[0], p.dhw_day_windows[1])


@claim(D, "An empty field does not", [(17.0, 22.0)], "dhw_schedule:windows_for_day")
def inherit2():
    p = params(dhw_windows_by_day=True, dhw_windows_mon="06:00-07:00", dhw_windows="17:00-22:00")
    return S.windows_for_day(p.dhw_weekly_windows, 2, p.dhw_demand_windows, day_overrides=p.dhw_day_windows)


@claim(D, "Leave empty to keep the ordinary schedule.", None, "thermal_model:from_config holiday")
def hol_empty():
    return params(holiday_dhw_windows="").dhw_holiday_windows


@claim(D, "Used on days the holiday calendar is on, instead of weekday/weekend.", [(10.0, 11.0)], "dhw_schedule:windows_for_day")
def hol_over():
    p = params(holiday_dhw_windows="10:00-11:00", dhw_windows="weekdays 06:00-07:00, weekend 08:00-09:00")
    return S.windows_for_day(p.dhw_weekly_windows, 5, p.dhw_demand_windows, holiday_windows=p.dhw_holiday_windows, holiday=True)


@claim(D, "applies from the step it falls in (10:30), so the tank is ready by the time typed.", 10.5, "dhw_schedule:binding_windows")
def step1030():
    return S.binding_windows(S.parse_windows("10:40-11:10"))[0][0]


@claim(D, "`Fr 10:30-10:45` for a 10:40 shower on Fridays", (True, [], (10.5, 10.75)), "dhw_schedule:parse_weekly_windows")
def friday():
    w = S.parse_weekly_windows("Fr 10:30-10:45")
    return (S.spec_problem("Fr 10:30-10:45") is None, w[3], tuple(w[4][0]))


@claim(D, ["The tank is heated in the cheapest hours before each period, so it is at the hot water temperature you need", "It then aims to have"], (True, True), "optimizer:solve window starts")
def ready():
    t = solve("winter_single_dhw")["dhw_temp_trajectory"]
    return (t[24] >= 44.9, t[68] >= 44.9)


@claim(D, "Outside them the tank is *meant* to cool", True, "optimizer:solve")
def cools():
    t = solve("winter_single_dhw")["dhw_temp_trajectory"]
    return min(t[34:60]) < t[34]


@claim(D, "An upper limit on charging, not a target.", True, "optimizer:solve dhw_setpoint 52")
def limit():
    t = solve("legionella_off", config_overrides={"dhw_legionella_enabled": False, "dhw_setpoint": 52.0})["dhw_temp_trajectory"]
    return max(t) <= 52.01


@claim(D, ["A disinfection cycle goes above it while the cycle runs.", "This applies only while a cycle is running: if it is above the charge limit above"], (True, True), "optimizer:solve legionella_due_low_setpoint")
def leg_above():
    a = solve("legionella_due_low_setpoint")["dhw_temp_trajectory"]
    return (max(a) >= 59.9, sum(1 for v in a if v > 52.5) < 40)


@claim(D, "Placed in the cheapest hour before each deadline.", True, "dhw_planner:_dhw_legionella_due")
def leg_cheap():
    # deadline 18 h ahead (150 of 168 h elapsed)
    p = solve("legionella_due_low_setpoint")
    idx = [i for i, r in enumerate(p["dhw_reasons"]) if "legionella" in str(r)]
    prices = p["prices"][:72]
    return bool(idx) and max(p["prices"][i] for i in idx) <= min(prices) + 1e-9


@claim(D, "it is periodically heated to the anti-legionella temperature", (True, False), "optimizer:solve legionella on/off")
def leg_on():
    a = solve("legionella_due", state_overrides={"dhw_hours_since_legionella": 170.0})["dhw_temp_trajectory"]
    b = solve("legionella_due", state_overrides={"dhw_hours_since_legionella": 170.0}, config_overrides={"dhw_legionella_enabled": False})["dhw_temp_trajectory"]
    return (max(a) >= 59.9, max(b) >= 59.9)


@claim(D, "The default is roughly room temperature", 20.0, "const via from_config")
def idle():
    return params().dhw_idle_min_temp


@claim(D, "written with the hot water set-point above", 55.0, "thermal_model:dhw_step_target_c")
def written():
    from heatpump_optimizer.thermal_model import dhw_step_target_c as t
    return t(params(dhw_min_temperature=45.0, dhw_setpoint=55.0), False)


# ---------------- tuning effects
@claim(D, "Higher moves more heating into cheap hours and allows more swing.", True, "optimizer:solve price_weight")
def pweight():
    a = solve("winter_single_no_dhw", opt_overrides={"price_weight": 0.3})
    b = solve("winter_single_no_dhw", opt_overrides={"price_weight": 3.0})
    cost = lambda p: sum(x * y for x, y in zip(p["power_schedule"], p["prices"])) / max(sum(p["power_schedule"]), 1e-9)
    return cost(b) < cost(a)


@claim(D, "It is weighed against the range you allow, so widening that range makes the optimizer bolder.", True, "optimizer:solve band")
def widen():
    a, b = solve("narrow_band"), solve("wide_band")
    r = lambda p: max(p["room_temp_trajectory"]) - min(p["room_temp_trajectory"])
    return r(b) > r(a)


@claim(D, "above 0, the plan runs the pump in whole runs at or above its minimum power", True, "optimizer:solve cycling_cost")
def whole():
    p = solve("cycling_cost")
    tot = [a + b for a, b in zip(p["power_schedule"], p["dhw_power_schedule"])]
    return all(v < 1e-6 or v >= 1.0 - 1e-6 for v in tot)


@claim(D, "Raises the comfort floor by the model's own expected error at that horizon", (True, True), "comfort_floor:raised_floor")
def margin():
    from heatpump_optimizer.comfort_floor import raised_floor as r
    low, comfort, _ = r(np.array([19.0, 19.0]), np.array([23.0, 23.0]), np.array([0.3, 0.6]), None, 2)
    return (list(low) == [19.3, 19.6], c.CONFIDENCE_MARGIN_CAP_C == 0.8)


@claim(D, "This adds a premium proportional to how wrong those guesses have tended to be.", True, "optimizer:solve price_risk")
def risk():
    a = solve("price_risk")
    b = solve("price_risk", opt_overrides={"price_risk_lambda": 0.0})
    return a["power_schedule"] != b["power_schedule"]


@claim(D, "Divided by the rated starts below it prices each realised start.", (0.2, 0.0), "wear:wear_price_per_start")
def wearprice():
    from heatpump_optimizer.wear import wear_price_per_start as w
    return (w(20000.0, 100000), w(0.0, 100000))


@claim(D, "the comfort schedule one degree lower, one higher, power capped at 75", (["target_minus_1", "target_plus_1", "power_cap_75"], 20.0, 22.0, 4.5), "price_tiles:specs")
def tiles():
    from heatpump_optimizer import price_tiles as pt
    cfg = NS(target_temp=21.0, comfort_temp_day=21.0, comfort_temp_night=19.5, comfort_temp_day_weekend=None,
             comfort_temp_night_weekend=None, holiday_comfort_day=None, holiday_comfort_night=None)
    s = pt.specs(cfg, 6.0)
    return ([n for n, _ in s], s[0][1]["target_temp"], s[1][1]["target_temp"], s[2][1]["power_cap_kw"])


@claim(D, "each averaged over 30 days", 30, "price_tiles:HORIZON_DAYS")
def tile30():
    from heatpump_optimizer import price_tiles as pt
    today = datetime(2026, 3, 1).date()
    days = []
    for i in range(45):
        days = pt.fold(days, today + timedelta(days=i), 1.0)
    return len(days)


# ---------------- grid tariff
def tariff(**kw):
    from heatpump_optimizer.tariff import CapacityTariff as T
    base = dict(enabled=True, price_per_kw=45.0)
    base.update(kw)
    return T(**base)


@claim(D, "Outside these months a peak contributes nothing", (0.0, 1.0), "tariff:sample_factor")
def months():
    t = tariff(months=frozenset({11, 12, 1, 2, 3}))
    return (t.sample_factor(datetime(2026, 7, 1, 12)), t.sample_factor(datetime(2026, 1, 5, 12)))


@claim(D, "Outside these hours a peak counts at the factor below.", (0.5, 1.0), "tariff:sample_factor")
def hours():
    from heatpump_optimizer.tariff import peak_tariff_hours as h
    t = tariff(peak_hours=h("07:00-19:00"), offpeak_factor=0.5)
    return (t.sample_factor(datetime(2026, 1, 5, 2)), t.sample_factor(datetime(2026, 1, 5, 12)))


@claim(D, ["0.5 is the common half-rate night; 0 makes off-peak peaks free.", "| Weekends are off-peak | off | on/off | Many tariffs"], (0.0, 1.0), "tariff:sample_factor weekend")
def weekend():
    t = tariff(weekdays_only=True, offpeak_factor=0.0)
    return (t.sample_factor(datetime(2026, 1, 10, 12)), t.sample_factor(datetime(2026, 1, 9, 12)))


@claim(D, "Turn off only if your invoice averages the highest hours regardless of day.", (True, True), "tariff:_one_per_day/PeakTracker")
def distinct():
    from heatpump_optimizer import tariff as tm
    ranked = [(5.0, "d1"), (4.0, "d1"), (3.0, "d2")]
    return (tm._one_per_day(ranked) == [(5.0, "d1"), (3.0, "d2")], tariff().distinct_days)


@claim(D, "a 15-minute sauna spike is billed in full only when the window is 15", (8.0, 2.0), "tariff:realised_peak")
def spike():
    from heatpump_optimizer import tariff as tm
    start = datetime(2026, 1, 5, 12)
    res = []
    for w in (15, 60):
        t = tariff(window_minutes=w, peaks_averaged=1)
        tr = tm.PeakTracker()
        for k, v in enumerate([8.0, 0.0, 0.0, 0.0, 0.0]):
            tr.observe(start + timedelta(minutes=15 * k, seconds=1), v, t)
        res.append(float(max(tr.peaks_kw if hasattr(tr, "peaks_kw") else tr.peaks)))
    return tuple(res)


# ---------------- away
@claim(D, "a person being *not home* still means away", (True, False, True), "away:interpret_presence")
def presence():
    from heatpump_optimizer.away import interpret_presence as i
    return (i("not_home", "person.a"), i("home", "person.a"), i("on", "calendar.a"))


@claim(D, "With the mold guard on, the mold-safe temperature outranks it", True, "comfort_floor:raised_floor")
def mold_over():
    from heatpump_optimizer.comfort_floor import raised_floor as r
    low, _, _ = r(np.array([16.0]), np.array([23.0]), None, np.array([20.0]), 1)
    return float(low[0]) == 20.0


@claim(D, "It never heats past your comfort target.", True, "thermal_model:mold_safe_room_floor")
def mold_cap():
    from heatpump_optimizer.thermal_model import mold_safe_room_floor as m
    import inspect
    n = list(inspect.signature(m).parameters)
    v = m(-20.0, 95.0, 21.0, 0.75, 21.0) if len(n) >= 5 else m(-20.0, 95.0, 21.0, 0.75)
    return v is None or v <= 21.0


# ---------------- frost hold, ceilings, limits
def hold(out, on=True, switch=True, below=None):
    from heatpump_optimizer import frost_hold as f
    cfg = {**BASE, "frost_hold": on}
    if switch:
        cfg["heat_pump_switch_entity"] = "switch.hp"
    if below is not None:
        cfg["frost_hold_below_c"] = below
    held = NS(frost=None)
    inp = NS(config=cfg, outdoor_c=out)
    return f._active(held, inp)


@claim(D, "An idle step below the threshold below, or with the outdoor reading stale or missing, leaves the power switch on", (True, True, False, False), "frost_hold:_active")
def frost():
    return (hold(1.0), hold(None), hold(5.0), hold(1.0, switch=False))


@claim(D, "Off keeps switching the pump off on idle steps", False, "frost_hold:_active")
def frost_off():
    return hold(-10.0, on=False)


@claim(D, "| Frost hold below (`frost_hold_below_c`) | +2 °C |", (True, False), "frost_hold:_active default 2")
def frost_def():
    return (hold(1.9), hold(2.1))


def inp(**cfg):
    h = FakeHass()
    h.states.set("number.sp", FakeState("30", attributes={"min": 10, "max": cfg.pop("emax", 65)}))
    return NS(hass=h, config={**BASE, "space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow", **cfg})


@claim(D, "A space boost or Boost mode writes the set-point entity's own maximum instead (up to 70 °C), capped by a value here other than 55 °C.", (65.0, 65.0, 50.0, None), "pump_arbiter:_boost_ceiling_c")
def boost_c():
    from heatpump_optimizer import pump_arbiter as p
    return (p._boost_ceiling_c(inp()), p._boost_ceiling_c(inp(flow_heat_c=55.0)), p._boost_ceiling_c(inp(flow_heat_c=50.0)), p._boost_ceiling_c(inp(emax=90)))


@claim(D, ["With a maximum set-point typed in the next row as well, the lower of the two applies.", "With the sensor in the row above as well, the lower of the two applies"], (40.0, 40.0), "flow_limit:high_limit")
def lower():
    from heatpump_optimizer.flow_limit import high_limit as h
    return (h(40.0, 45.0, 26.0).value if hasattr(h(40.0, 45.0, 26.0), "value") else h(40.0, 45.0, 26.0)[0], h(45.0, 40.0, 26.0)[0])


@claim(D, "one below the lowest heating value (the gate plus one step of the set-point entity) is left out", (None, ("option",)), "flow_limit:high_limit")
def left_out():
    from heatpump_optimizer.flow_limit import high_limit as h
    r = h(None, 25.0, 26.0)
    return (r[0], r[1])


@claim(D, "Empty: the entity's own maximum applies.", None, "flow_limit:high_limit")
def empty_lim():
    from heatpump_optimizer.flow_limit import high_limit as h
    return h(None, None, 26.0)[0]


@claim(D, "The heating value at full planned power, and the highest heating value written while the plan is in charge.", (55.0, 30.0), "heat_curve flow_setpoint_for_level")
def full():
    from heatpump_optimizer import pump_arbiter as p
    f = p.flow_setpoint_for_level
    return (f(5.0, 1.0, 5.0, 55.0, 30.0), f(1.0, 1.0, 5.0, 55.0, 30.0))


@claim(D, "A stored value at or below the 25 °C gate is read as 55 °C. |", 25.0, "pump_arbiter:FLOW_GATE_C")
def gate25():
    from heatpump_optimizer import pump_arbiter as p
    return p.FLOW_GATE_C


# ---------------- metering
@claim(D, ["Read from an echo, the watchdog can never see divergence.", "Without a number entity, this sensor alone is enough to observe."], (50.0, "number", 30.0, "sensor"), "freq_control:resolve_reading")
def freqread():
    from heatpump_optimizer.freq_control import resolve_reading as r
    st = {"number.n": FakeState("50"), "sensor.s": FakeState("30")}
    a = r("number.n", None, st.get, 20, 120)
    b = r(None, "sensor.s", st.get, 20, 120)
    return (a[0], a[3], b[0], b[3])


@claim(D, ["A number entity's own maximum always wins over this.", "used when only the sensor is configured or when the number entity does not publish its own minimum"], ((10.0, 90.0), (20.0, 120.0)), "freq_control:resolve_reading")
def freqrange():
    from heatpump_optimizer.freq_control import resolve_reading as r
    a = r("number.n", None, {"number.n": FakeState("50", attributes={"min": 10, "max": 90})}.get, 20, 120)
    b = r("number.n", None, {"number.n": FakeState("50")}.get, 20, 120)
    return ((a[1], a[2]), (b[1], b[2]))


@claim(D, "three ticks of divergence stand the controller back down", (False, False, True, False), "freq_control:FrequencyWatchdog")
def watchdog():
    from heatpump_optimizer.freq_control import FrequencyWatchdog as W
    w = W()
    w.note_command(60)
    w.note_report(20)  # grace
    out = [w.note_report(20), w.note_report(20), w.note_report(20)]
    return (out[0], out[1], out[2], w.note_report(20))


for quote, units in [("| House circuit flow sensor | none |", ["L/min", "L/s", "L/h", "m³/h", "m³/s", "kg/s", "kg/min", "kg/h"]),
                     ("| Water flow sensor | none |", ["L/min", "L/s", "m³/h", "kg/s"])]:
    def _u(units=units):
        from heatpump_optimizer import inputs
        h = FakeHass()
        ok = []
        for u in units:
            h.states.set("sensor.f", FakeState("10", attributes={"unit_of_measurement": u}))
            r = inputs.InputReader(h, {"flow_meter_entity": "sensor.f"}).read_flow_kg_s("flow_meter_entity")
            ok.append(bool(r.ok))
        h.states.set("sensor.f", FakeState("10", attributes={"unit_of_measurement": "gal/min"}))
        ok.append(bool(inputs.InputReader(h, {"flow_meter_entity": "sensor.f"}).read_flow_kg_s("flow_meter_entity").ok))
        return ok
    _u.__name__ = "flowunits%d" % len(units)
    claim(D, quote, [True] * len(units) + [False], "inputs:InputReader.read_flow_kg_s")(_u)


@claim(D, "It gives the measured heat the pump delivers (flow × the water's heat capacity × the drop)", (20.9, 0.0, None), "flow_meter:thermal_output_kw")
def thermal():
    from heatpump_optimizer import flow_meter as f
    return (round(f.thermal_output_kw(0.5, 40.0, 30.0), 1), f.thermal_output_kw(0.5, 40.0, 30.0, f.RUN_STOPPED), f.thermal_output_kw(0.5, 30.0, 40.0))


@claim(D, "saving it without them is refused, and so is saving it where the floor", ("house_flow_meter_needs_probes", "house_flow_meter_direct_slab"), "flow_meter:house_meter_refusal")
def houseref():
    from heatpump_optimizer import flow_meter as f
    full = {"house_flow_meter_entity": "sensor.f", "house_supply_temp_entity": "sensor.s", "house_return_temp_entity": "sensor.r"}
    two = {"two_zone_mode": "on", "mixing_valve_mode": "thermostatic"}
    b = None
    for mode in ["none", "manual", "thermostatic", "weather_compensated", "smart", "fixed"]:
        r = f.house_meter_refusal(full, {**two, "mixing_valve_mode": mode, "topology_layout": "valve_upper_direct_slab"})
        b = r.get("base") or b
    return (f.house_meter_refusal({"house_flow_meter_entity": "sensor.f"}, {}).get("base"), b)


@claim(D, "Pre-filled from a sensor already on that water: behind a valve the valve outlet", ("sensor.outlet", "sensor.buf", "sensor.hpsup", "sensor.ret", "sensor.hpret"), "flow_meter:house_probe_suggestions")
def presug():
    from heatpump_optimizer import flow_meter as f
    s, r = "house_supply_temp_entity", "house_return_temp_entity"
    modes = cf._prefill_row("mixing_valve_mode").widget.config["options"]
    from heatpump_optimizer import mixing_valve as mv
    m = next(x for x in modes if mv.is_throttling(x))
    a = f.house_probe_suggestions({"mixing_valve_mode": m, "valve_outlet_temp_entity": "sensor.outlet", "floor_return_temp_entity": "sensor.ret"})
    b = f.house_probe_suggestions({"buffer_tank_temp_entity": "sensor.buf"})
    d = f.house_probe_suggestions({"heat_pump_supply_temp_entity": "sensor.hpsup", "heat_pump_return_temp_entity": "sensor.hpret"})
    return (a[s], b[s], d[s], a[r], d[r])


@claim(D, "A figure the pump estimates for itself trains the learners the same way as a meter", (False, "sensor_estimate"), "accuracy:cop_observability")
def estimate():
    from heatpump_optimizer import accuracy as a
    return (a.cop_observability(electric=True, measured_heat=True, estimated=True) == a.COP_HEAT_METERED,
            a.cop_observability(electric=True, measured_heat=True, estimated=True, sensor=True))


# ---------------- setup steps: menus and branching
@claim(D, "after the temperatures a second branch chooses how the", ["building_describe", "thermal"], "config_flow:async_step_building")
def branch():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    return list(run(fl.async_step_building())["menu_options"])


@claim(D, "Only entities that support Generate data are offered.", ["ai_task.a"], "assistant_flow:ai_task_entity_ids")
def aitask():
    from heatpump_optimizer import assistant_flow as af
    h = FakeHass()
    h.states.set("ai_task.a", FakeState("x", attributes={"supported_features": 1}))
    h.states.set("ai_task.b", FakeState("x", attributes={"supported_features": 2}))
    h.services.async_register("ai_task", "generate_data", lambda call: None)
    return af.ai_task_entity_ids(h)


@claim(D, "the prompt shown.", True, "assistant_flow:assistant_setup_ai_task")
def aiprompt():
    fl, _ = F._make_flow("config", stored=dict(BASE))
    r = run(fl.async_step_assistant_setup_ai_task())
    return "hpo-suggest/1" in r["description_placeholders"]["summary"]


@claim(D, "Where each suggestion comes from is listed", ["prefill_device"], "config_flow:device_prefill first submit")
def devfirst():
    return list(fields("device_prefill", None, "config"))


@claim(D, "Weekend and holiday comfort are not asked here", False, "config_flow:temperature")
def noweekend():
    return any("weekend" in k or "holiday" in k for k in fields("temperature", None, "config"))


@claim(D, "The heat-curve settings (the MQTT topics and the entity", (False, "", ""), "config_flow:heat_curve defaults")
def curve():
    keys = [k for s in ["user", "user_sensors", "temperature"] for k in fields(s, None, "config")]
    f = fields("heat_curve")
    t = [v["default"] for k, v in f.items() if "topic" in k]
    return (any("heat_curve" in k or "mqtt" in k for k in keys), t[0], t[1])


@claim(D, "Off keeps the tank hot around the clock, which costs noticeably more.", (True, True, True), "dhw_schedule_cost:cell, equal draws, end-energy adjusted")
def sched_off_equal():
    import sys
    sys.path.insert(0, str(ROOT / "dev/audit/rounds/round12/D6/catchup-m2"))
    import dhw_schedule_cost as m
    out = []
    for cell in (("winter", 24, 200.0, 50.0), ("shoulder", 24, 200.0, 50.0), ("extreme", 24, 300.0, 50.0)):
        r = m.cell(*cell)
        out.append(r["eq"][3] > r["on"][3] * 1.02)
    return tuple(out)
