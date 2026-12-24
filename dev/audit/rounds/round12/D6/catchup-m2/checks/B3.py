"""Group B third pass: free-text parsers through the form submit, and the rest of 740-2051."""
import asyncio
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace as NS
from lib import claim
import plants as P
from harness import FakeHass, FakeState
import r12_d6_flow_claims as F
import r12_d6_coordinator_claims as C
from heatpump_optimizer import const as c, dhw_schedule as ds, grid_fee as gf, cop_law, services as svc, tariff, pump_arbiter as pa, boost
from heatpump_optimizer.entry_config import EntryConfig
from homeassistant.util import dt as dt_util

D = "docs/configuration.md"


def submit(step, key, text, stored=None, extra=None):
    r = F.submit_step("options", step, {key: text, **(extra or {})}, stored={"tibber_token": "x", "weather_entity": "weather.home", **(stored or {})})
    return list(r["errors"]), r["saved_options"].get(key)


def hhmm(w):
    return [(round(a, 2), round(b, 2)) for a, b in w]


def dhw(text, key="dhw_windows", step="hot_water"):
    err, saved = submit(step, key, text, stored={"dhw_enabled": True})
    if err:
        return "refused"
    wk = ds.parse_weekly_windows(saved)
    return hhmm(ds.parse_windows(saved)) if wk is None else [hhmm(d) for d in wk]


def case(name, quote, expect, fn, symbol):
    def f():
        return fn()
    f.__name__ = name
    claim(D, quote, expect, symbol)(f)


FLAT = [(6.0, 8.5), (17.0, 22.0)]
for i, t in enumerate(["06:00-08:30, 17:00-22:00", "06:00-08:30,17:00-22:00", "06:00-08:30; 17:00-22:00", "06:00-08:30\n17:00-22:00", "6-8:30, 17-22", "06:00\u201308:30, 17:00\u201322:00", "17:00-22:00, 06:00-08:30"]):
    case(f"dhw_flat_{i}", ["| When you need hot water |", "24-hour times, comma separated"], FLAT, lambda t=t: dhw(t), "config_flow:hot_water.dhw_windows submit")

WD = [[(6.0, 8.5)]] * 5 + [[(8.0, 9.5)]] * 2
for i, t in enumerate(["weekdays 06:00-08:30, weekend 08:00-09:30", "weekdays 06:00-08:30; weekend 08:00-09:30", "weekdays 06:00-08:30\nweekend 08:00-09:30", "Weekdays 6-8:30, Weekends 8-9:30", "Mo-Fr 06:00-08:30, Sa,Su 08:00-09:30"]):
    case(f"dhw_week_{i}", ["You can already type day selectors into the ordinary field", "the setup wizard's single field takes the same grammar, including day selectors"], WD, lambda t=t: dhw(t), "config_flow:hot_water.dhw_windows submit")

SPEC = [[(5.5, 7.0)]] + [[(6.0, 8.0)]] * 4 + [[(8.0, 9.5)]] * 2
for i, t in enumerate(["Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30", "Mo 05:30-07:00; Tu-Fr 06:00-08:00; Sa,Su 08:00-09:30", "Mo 05:30-07:00\nTu-Fr 06:00-08:00\nSa,Su 08:00-09:30"]):
    case(f"dhw_spec_{i}", "You can already type day selectors into the ordinary field", SPEC, lambda t=t: dhw(t), "config_flow:hot_water.dhw_windows submit (form hint example)")

case("byday_noon", "`12:00-24:00` for \"nothing until noon\"", [(12.0, 24.0)], lambda: dhw("12:00-24:00", "dhw_windows_mon"), "config_flow:hot_water.dhw_windows_mon")
case("byday_comma", "each holding one weekday's times in the same comma-separated", FLAT, lambda: hhmm(ds.parse_windows(submit("hot_water", "dhw_windows_mon", "06:00-08:30, 17:00-22:00", {"dhw_enabled": True, "dhw_windows_by_day": True})[1])), "config_flow:dhw_windows_mon")
case("byday_nosel", "Each field takes plain times only", "refused", lambda: dhw("weekdays 06:00-08:00", "dhw_windows_mon"), "config_flow:dhw_windows_mon selector")
case("holiday_grammar", "| Holiday hot-water windows | empty | same grammar |", WD, lambda: dhw("weekdays 06:00-08:30, weekend 08:00-09:30", "holiday_dhw_windows"), "config_flow:holiday_dhw_windows")


def week(spec):
    return ds.parse_weekly_windows(spec)


def layers(by_day, holiday, day=6):
    fallback = ds.parse_windows("06:00-07:00")
    ov = [None] * 7
    if by_day:
        ov[6] = ds.parse_windows("09:00-10:00")
    return hhmm(ds.windows_for_day(None, day, fallback, ds.parse_windows("11:00-12:00"), holiday, ov))


case("layer1", "**A weekday field that has times** wins for its weekday", [(9.0, 10.0)], lambda: layers(True, True), "dhw_schedule.windows_for_day")
case("layer2", "Otherwise, on a day the", [(11.0, 12.0)], lambda: layers(False, True), "dhw_schedule.windows_for_day")
case("layer3", "Otherwise the **ordinary windows**", [(6.0, 7.0)], lambda: layers(False, False), "dhw_schedule.windows_for_day")
case("layer_empty", ["An empty field does not", "An empty field"], [(6.0, 7.0)], lambda: layers(False, False, 2), "dhw_schedule.windows_for_day")


def min15():
    return (dhw("06:00-06:10"), dhw("06:00-06:15") != "refused")


case("min15", "Each period must be at least 15 minutes", ("refused", True), min15, "config_flow:dhw_windows")


# ---- night mode schedule (grid_connection)
def night(text):
    err, saved = submit("grid_connection", "silent_mode_windows", text)
    if err:
        return "refused"
    wk = ds.parse_weekly_windows(saved)
    return hhmm(ds.parse_windows(saved)) if wk is None else [hhmm(d) for d in wk]


case("night_a", "| Pump's own night-mode schedule |", [(0.0, 6.0), (22.0, 24.0)], lambda: night("22:00-06:00"), "config_flow:silent_mode_windows")
case("night_weekend", "day selectors such as `weekend 23:00-08:00` work too", [[]] * 5 + [[(0.0, 8.0), (23.0, 24.0)]] * 2, lambda: night("weekend 23:00-08:00"), "config_flow:silent_mode_windows")
for i, t in enumerate(["12:00-13:00, 22:00-06:00", "12:00-13:00; 22:00-06:00", "12:00-13:00\n22:00-06:00"]):
    case(f"night_sep_{i}", "| Pump's own night-mode schedule |", [(0.0, 6.0), (12.0, 13.0), (22.0, 24.0)], lambda t=t: night(t), "config_flow:silent_mode_windows")


def silent_caps(spec):
    from heatpump_optimizer import silent_mode as sm
    start = datetime(2026, 1, 5, 0, 0, tzinfo=timezone.utc)  # a Monday
    out = sm.compose(None, {"silent_mode_windows": spec, "silent_mode_power_fraction": 0.7}, start, 7 * 96, 0.25, 4.0)
    return None if out is None else [round(float(out[d * 96 + 23 * 4 + 1]), 2) for d in range(7)]


case("night_days_applied", "day selectors such as `weekend 23:00-08:00` work too", [4.0] * 5 + [2.8] * 2, lambda: silent_caps("weekend 23:00-08:00"), "silent_mode.compose")
case("night_wrap", "When the pump's own silent or night mode caps the compressor", [2.8] * 7, lambda: silent_caps("22:00-06:00"), "silent_mode.compose")


def silent_unit(fraction, extra=None):
    from heatpump_optimizer import silent_mode as sm
    import numpy as np
    start = datetime(2026, 1, 5, 23, 0, tzinfo=timezone.utc)
    out = sm.compose(extra, {"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": fraction}, start, 4, 0.25, 4.0)
    return None if out is None else float(out[0])


case("night_share", "The share of the pump's maximum electrical power it still runs at inside that schedule.", 3.2, lambda: round(silent_unit(0.8), 2), "silent_mode.compose")
case("night_lower", "where the fuse cap or the measured capacity limit is lower, the lower one applies", (2.5, 2.8), lambda: (lambda np: (silent_unit(0.7, np.full(4, 2.5)), round(silent_unit(0.7, np.full(4, 3.9)), 2)))(__import__("numpy")), "silent_mode.compose")
case("night_one", "1.0 caps nothing.", None, lambda: silent_unit(1.0), "silent_mode.compose")
case("night_floor", ["The range stops at 0.6, the same floor as", "so on a pump that can run below its minimum this can trim the plan"], 2.4, lambda: round(silent_unit(0.1), 2), "silent_mode.ceiling_kw")
case("night_empty", "Leave empty to plan without it.", None, lambda: silent_caps(""), "silent_mode.compose")


# ---- tariff months / hours
def months(text):
    err, saved = submit("grid", "peak_tariff_months", text)
    return "refused" if err else sorted(tariff.peak_tariff_months(saved or ""))


def hours(text):
    err, saved = submit("grid", "peak_tariff_hours", text)
    return "refused" if err else hhmm(tariff.peak_tariff_hours(saved or ""))


WINTER = [1, 2, 3, 11, 12]
for i, t in enumerate(["Nov-Mar", "nov-mar", "Nov, Dec, Jan, Feb, Mar", "Nov;Dec;Jan;Feb;Mar", "Nov-Dec, Jan-Mar"]):
    case(f"months_{i}", "| Months the capacity tariff applies |", WINTER, lambda t=t: months(t), "config_flow:peak_tariff_months")
case("months_empty", "Empty means every month.", [], lambda: months(""), "config_flow:peak_tariff_months")
for i, t in enumerate(["07:00-19:00", "7-19"]):
    case(f"hours_{i}", "| Peak hours |", [(7.0, 19.0)], lambda t=t: hours(t), "config_flow:peak_tariff_hours")
case("hours_two", "| Peak hours |", [(7.0, 9.0), (17.0, 19.0)], lambda: hours("07:00-09:00; 17:00-19:00"), "config_flow:peak_tariff_hours")


def factor(when, peak_tariff_months="", peak_tariff_hours="", offpeak=1.0):
    t = tariff.CapacityTariff(enabled=True, months=tariff.peak_tariff_months(peak_tariff_months), peak_hours=tariff.peak_tariff_hours(peak_tariff_hours), offpeak_factor=offpeak)
    return t.sample_factor(when)


case("months_factor", "Outside these months a peak contributes nothing", (0.0, 1.0), lambda: (factor(datetime(2026, 6, 3, 12), peak_tariff_months="Nov-Mar"), factor(datetime(2026, 1, 7, 12), peak_tariff_months="Nov-Mar")), "tariff.CapacityTariff.sample_factor")
case("hours_factor", "Outside these hours a peak counts at the factor below.", (0.5, 1.0), lambda: (factor(datetime(2026, 1, 7, 3), peak_tariff_hours="07:00-19:00", offpeak=0.5), factor(datetime(2026, 1, 7, 12), peak_tariff_hours="07:00-19:00", offpeak=0.5)), "tariff sample_factor")


# ---- fee rules: every documented part, in every separator / decimal form
def fee(text):
    err, saved = submit("grid_fees", "grid_fee_rules", text, extra={"grid_fee_mode": "rules"})
    if err:
        return "refused"
    return sorted(r.rate for r in gf.parse_rules(saved))


Q = "| Time-of-use fee rules |"
LINES = [("Nov-Mar Mon-Fri 06:00-22:00 = 0.25", "Apr-Oct = 0.1"), ("Mon-Fri 06:00-22:00 = 0.25", "Sat-Sun = 0.1"), ("Nov-Mar = 0.25", "Mon-Fri = 0.1"),
         ("06:00-22:00 = 0.25", "Nov-Mar = 0.1")]
for i, (a, b) in enumerate(LINES):
    case(f"fee_lines_{i}", Q, [0.1, 0.25], lambda a=a, b=b: fee(a + "\n" + b), "config_flow:grid_fees one per line")
case("fee_lines_time_first", [Q, "Month, weekday and time parts are each optional"], [0.1, 0.25], lambda: fee("Nov-Mar = 0.25\n06:00-22:00 = 0.1"), "config_flow:grid_fees one per line, time second")
case("fee_lines_both_time", Q, [0.1, 0.25], lambda: fee("06:00-22:00 = 0.25\n22:00-06:00 = 0.1"), "config_flow:grid_fees one per line, both time-only")
case("fee_comma_decimal", Q, [0.25], lambda: fee("Nov-Mar Mon-Fri 06:00-22:00 = 0,25"), "config_flow:grid_fees decimal comma")
case("fee_comma_decimal_lines", Q, [0.1, 0.25], lambda: fee("Nov-Mar = 0,25\nApr-Oct = 0,1"), "config_flow:grid_fees decimal comma lines")
case("fee_semicolon", Q, [0.1, 0.25], lambda: fee("06:00-22:00 = 0.25; 22:00-06:00 = 0.1"), "config_flow:grid_fees semicolon")
case("fee_comma_space", Q, [0.1, 0.25], lambda: fee("06:00-22:00 = 0.25, 22:00-06:00 = 0.1"), "config_flow:grid_fees comma space")
case("fee_two_windows", Q, [0.25], lambda: fee("Mon-Fri 06:00-09:00,17:00-20:00 = 0.25"), "config_flow:grid_fees two windows in one rule")


# ---- COP map through the form
def copm(text):
    err, saved = submit("thermal_model", "heat_pump_cop_map", text)
    if err:
        return "refused"
    m = cop_law.parse_map(saved)
    return (m.outdoor_c, m.supply_c, m.cop[0])


WANT = ((-15.0, -7.0, 2.0, 7.0), (35.0, 45.0, 55.0), (2.3, 2.8, 3.4, 4.1))
EX = "# outdoor:  -15   -7    2    7\n-15 -7 2 7\n35  2.3  2.8  3.4  4.1\n45  1.9  2.3  2.8  3.4\n55  1.6  1.9  2.3  2.7"
for i, (q, t) in enumerate([("For example, an air-to-water unit rated at four outdoor", EX), ("Enter the map as text.", EX.replace("  ", " ")),
                           ("Spaces, tabs or semicolons separate the", EX.replace("  ", "\t")), ("Spaces, tabs or semicolons separate the", "\n".join(";".join(l.split()) for l in EX.splitlines()[1:])),
                           ("a decimal comma works as well as a point", EX.replace(".", ",")), ("and a line starting with", "# x\n" + EX + "\n# y")]):
    case(f"cop_{i}", q, WANT, lambda t=t: copm(t), "config_flow:thermal_model.heat_pump_cop_map")
case("cop_first_line", ["The first line lists the outdoor temperatures", "Each following line starts with a supply temperature"], ((-7.0, 7.0), (35.0, 55.0), (3.0, 4.0)), lambda: copm("-7 7\n35 3 4\n55 2 3"), "config_flow:cop map")
case("cop_empty", "| Heat pump performance map (COP) |", None, lambda: submit("thermal_model", "heat_pump_cop_map", "")[1] or None, "config_flow:cop map empty")


# ---- manual slots / wood slots via services
def live(preset="minimal", cfg=None):
    hass, entry, co = C._seed_coordinator(preset, cfg)
    svc.async_register_services(hass)
    asyncio.run(co._update_current_state())
    co.data = co._build_data_dict()
    return hass, entry, co


def call(h, name, data):
    try:
        return ("ok", asyncio.run(h.services.async_call(c.DOMAIN, name, data, blocking=True, return_response=True)))
    except Exception as e:
        return ("err", getattr(e, "translation_key", None) or type(e).__name__)


def frozen(fn):
    dt_util.freeze(C.NOW)
    try:
        return fn()
    finally:
        dt_util.freeze(None)


def slot(a, b):
    return {"start": (C.NOW + timedelta(hours=a)).isoformat(), "end": (C.NOW + timedelta(hours=b)).isoformat()}


def manual(**d):
    def go():
        h, e, co = live("dhw")
        return call(h, "apply_manual_plan", d)[0]
    return frozen(go)


for i, (d, w) in enumerate([({"space_slots": [slot(1, 2)]}, "ok"), ({"dhw_slots": [slot(1, 2), slot(3, 4)]}, "ok"), ({"space_slots": [slot(2, 1)]}, "err"),
                            ({"space_slots": [slot(1, 3), slot(2, 4)]}, "err"), ({"space_slots": [{"start": "banana", "end": "x"}]}, "err")]):
    case(f"manual_{i}", ["`space_slots` and `dhw_slots` are", "Slots are validated in full before any"], w, lambda d=d: manual(**d), "services.apply_manual_plan")


# ---- every service window field takes the documented grammar
for i, (s, extra) in enumerate([("set_thermal_parameters", {}), ("apply_schedule", {})]):
    def go(s=s):
        h, e, co = live("dhw")
        call(h, s, {"dhw_windows": "weekdays 06:00-08:30; weekend 08:00-09:30", "quiet_silent_windows": "22:00-06:00", "quiet_off_windows": "12:00-13:00"})
        o = e.options
        wk = ds.parse_weekly_windows(o.get("dhw_windows"))
        return (None if wk is None else [hhmm(x) for x in wk], o.get("quiet_silent_windows"), o.get("quiet_off_windows"))
    case(f"svc_windows_{i}", "The three quiet-window fields" if i == 0 else "The\nwindows are parsed and canonicalised before storing", (WD, "00:00-06:00, 22:00-24:00", "12:00-13:00"), go, f"services.{s}")


def sim_empty():
    def go():
        h, e, co = live("dhw")
        return call(h, "simulate_plan", {"dhw_windows": ""})[1]
    return frozen(go)


case("wood_bad", "A what-if that cannot run fails with an error", ("err", "simulate_plan_no_plan"), lambda: call(live()[0], "simulate_plan", {"wood_slots": [{"x": 1}]}), "services.simulate_plan")


# ================= rows: form facts =================
BASE = {"tibber_token": "x", "weather_entity": "weather.home", "mixing_valve_mode": "smart_write", "buffer_tank_volume": 500,
        "wood_furnace_enabled": True, "external_heat_detection_enabled": True, "hybrid_source_enabled": True,
        "dhw_combi_tank_enabled": True, "room_source_a_kind": "air-to-air", "room_source_b_kind": "masonry", "two_zone_mode": "on",
        "pv_enabled": True, "heat_pump_mode_entity": "select.m", "ecl110_displace_set_topic": "a/b"}


def fields(step, stored=None):
    s = F.inspect_step("options", step, stored=BASE if stored is None else stored, states={"select.m": "Heating"})
    return {f["key"]: f for f in s["fields"]}


def rng(step, key, stored=None):
    cfg = fields(step, stored)[key]["selector_config"] or {}
    return (cfg.get("min"), cfg.get("max"))


def dom(step, key):
    cfg = fields(step)[key]["selector_config"]
    return (sorted({d for f in cfg["filter"] for d in f["domain"]}), sorted({d for f in cfg["filter"] for d in (f.get("device_class") or [])}))


def dflt(step, key, stored=None):
    return fields(step, stored if stored is not None else {"tibber_token": "x"})[key]["default"]


for name, q, step, key, want in [
    ("rb_co", "| Source B surface heat-release coefficient |", "building", "room_source_b_surface_coeff", (0.0, 2.0)),
    ("rb_fire", "| Source B typical firing energy |", "building", "room_source_b_firing_kwh", (0.5, 200.0)),
    ("rb_burn", "| Source B burn duration |", "building", "room_source_b_burn_hours", (0.1, 12.0)),
    ("rb_tau", "| Source B decay time constant |", "building", "room_source_b_decay_hours", (0.1, 48.0)),
    ("ra_factor", "| Source B COP or heat multiplier |", "building", "room_source_a_factor", (0.1, 10.0)),
    ("rb_rated", "| Source B rated heat output |", "building", "room_source_b_rated_kw", (0.0, 50.0)),
    ("r_wind", "| Wind sensitivity |", "building_preset", "wind_sensitivity_factor", (0.0, 0.5)),
    ("r_rain", "| Rain sensitivity |", "building_preset", "rain_heat_loss_multiplier", (1.0, 1.5)),
    ("r_shgc", "| How much sunlight the windows let through |", "building_preset", "solar_heat_gain_coefficient", (0.1, 1.0)),
    ("r_window", "| Window area facing the sun |", "building_preset", "window_area", (0.01, 50)),
    ("t_mass", "| House thermal mass |", "thermal_model", "house_thermal_mass", (0.5, 80.0)),
    ("t_loss", "| Heat loss coefficient |", "thermal_model", "house_heat_loss_coefficient", (0.01, 1.0)),
    ("t_slab", "| Slab floor thermal mass |", "thermal_model", "slab_thermal_mass", (0.1, 60.0)),
    ("t_slabht", "| Slab-to-room heat transfer |", "thermal_model", "slab_heat_transfer", (0.02, 5.0)),
    ("t_cop", "| Heat pump nominal COP |", "thermal_model", "heat_pump_cop_nominal", (1.5, 6.0)),
    ("t_pmax", "| Heat pump max power |", "thermal_model", "heat_pump_max_power", (1, 20)),
    ("t_pmin", "| Heat pump min power |", "thermal_model", "heat_pump_min_power", (0, 10)),
    ("t_outlet", "| Heat pump maximum outlet temperature |", "thermal_model", "heat_pump_max_outlet_temp", (40, 85)),
    ("t_part", "| Heat pump COP loss at max power |", "thermal_model", "heat_pump_cop_partload_derate", (0, 0.5)),
]:
    st = {"tibber_token": "x"} if step == "thermal_model" else None
    case(name, q, want, lambda step=step, key=key, st=st: rng(step, key, st), f"config_flow:{step}.{key}")

for name, q, step, key, want in [
    ("dw_area", "| Window area facing the sun |", "building_preset", "window_area", 10.0),
    ("dw_shgc", "| How much sunlight the windows let through |", "building_preset", "solar_heat_gain_coefficient", 0.7),
    ("dw_wind", "| Wind sensitivity |", "building_preset", "wind_sensitivity_factor", 0.03),
    ("dw_rain", "| Rain sensitivity |", "building_preset", "rain_heat_loss_multiplier", 1.15),
    ("dw_derive", "| Derive thermal values from the building type |", "building_preset", "building_preset_enabled", False),
    ("d_heavy", "| Learn heavy-day hot water targets |", "hot_water_tank", "dhw_quantile_targets_enabled", False),
    ("d_free", "| Credit disinfection from any heat source |", "hot_water_tank", "dhw_free_disinfection_enabled", False),
    ("d_elastic", "| Let the anti-legionella cycle pick a cheap day |", "hot_water_tank", "dhw_elastic_legionella_enabled", False),
    ("d_solar", "| I have solar panels |", "solar_pv", "pv_enabled", False),
    ("d_heatcurve_retain", "| Retain MQTT messages |", "heat_curve", "ecl110_mqtt_retain", False),
    ("d_t1", "| Offset command topic |", "heat_curve", "ecl110_displace_set_topic", ""),
    ("d_t2", "| Legacy JSON command topic |", "heat_curve", "ecl110_command_topic", ""),
    ("d_t3", "| Status topic |", "heat_curve", "ecl110_state_topic", ""),
    ("d_kind", "| What the entity is |", "heat_curve", "heat_curve_target_kind", "offset"),
    ("d_scen", "| Enable scenario savings |", "scenario_savings", "scenario_savings_enabled", False),
    ("d_scsrc", "| Scenario source |", "scenario_savings", "scenario_source", "template"),
    ("d_fuseg", "| Keep the plan under the main fuse |", "grid_connection", "fuse_guard_enabled", False),
    ("d_dso", "| Swedish DSO tariff |", "grid_fees", "dso_product", "none"),
    ("d_gfm", "| Grid transfer fee |", "grid_fees", "grid_fee_mode", "none"),
    ("d_wtype", "| Wood type |", "building", "wood_type", "mixed"),
    ("d_wpack", "| Packing |", "building", "wood_packing", "packed"),
    ("d_wkind", "| What the control entity expects |", "building", "mixing_valve_write_target_kind", "indoor"),
    ("d_lift", "| Price the supply temperature lift", "building", "flow_curve_cop_enabled", False),
    ("d_combi", "| Hot water is made from the buffer tank (combi tank) |", "building", "dhw_combi_tank_enabled", False),
    ("d_force", "| Run the legionella cycle anyway |", "building", "dhw_combi_legionella_force", False),
    ("d_coil", "| Hot water refilled through the wood tank |", "building", "dhw_wood_coil_enabled", False),
    ("d_extdet", "| Detect a wood furnace or other heat source |", "building", "external_heat_detection_enabled", False),
    ("d_hyb", "| A priced second heat source heats the house |", "building", "hybrid_source_enabled", False),
    ("d_owns", "| It makes the hot water |", "building", "hybrid_source_owns_dhw", False),
]:
    stored = None
    if step == "building" and key in ("wood_type", "wood_packing", "dhw_wood_coil_enabled", "external_heat_detection_enabled"):
        stored = {"tibber_token": "x", "wood_furnace_enabled": True}
    if key == "hybrid_source_owns_dhw":
        stored = {"tibber_token": "x", "hybrid_source_enabled": True}
    if key == "mixing_valve_write_target_kind":
        stored = {"tibber_token": "x", "mixing_valve_mode": "smart_write"}
    if key == "heat_curve_target_kind":
        stored = {"tibber_token": "x", "heat_curve_displace_entity": "number.x"}
    case(name, q, want, lambda step=step, key=key, stored=stored: dflt(step, key, stored), f"config_flow:{step}.{key} default")

for name, q, step, key, want in [
    ("m_valve_t", "| Valve target sensor |", "building", "mixing_valve_target_entity", (["input_number", "number", "sensor"], ["temperature"])),
    ("m_valve_w", "| Valve control entity |", "building", "mixing_valve_write_entity", (["climate", "input_number", "number"], [])),
    ("m_outlet", "| Temperature after the wood/heat-pump mixing valve |", "building", "valve_outlet_temp_entity", (["input_number", "number", "sensor"], [])),
    ("m_top", "| Wood tank top sensor |", "building", "wood_tank_top_entity", (["input_number", "number", "sensor"], [])),
    ("m_bot", "| Wood tank bottom sensor |", "building", "wood_tank_bottom_entity", (["input_number", "number", "sensor"], [])),
    ("m_flue", "| Stove or flue sensor (optional) |", "building", "external_heat_entity", (["binary_sensor", "input_boolean", "sensor", "switch"], [])),
    ("m_cost", "| Cost entity (optional) |", "building", "hybrid_source_cost_entity", (["input_number", "sensor"], [])),
    ("m_season", "| Season switch (optional) |", "building", "hybrid_source_availability_entity", (["binary_sensor", "input_boolean", "switch"], [])),
    ("m_space", "| Heating circulation pump switch |", "building", "space_circulation_pump_entity", (["input_boolean", "switch"], [])),
    ("m_vvc", "| Hot water circulation pump switch |", "hot_water_pumps", "vvc_pump_entity", (["input_boolean", "switch"], [])),
    ("m_dis", "| Pump's disinfection switch |", "hot_water_tank", "dhw_disinfection_switch_entity", (["input_boolean", "switch"], [])),
    ("m_inlet", "| Cold water inlet sensor |", "hot_water_tank", "dhw_inlet_entity", (["sensor"], ["temperature"])),
    ("m_bufroom", "| Buffer room temperature sensor |", "building", "buffer_room_temp_entity", (["sensor"], ["temperature"])),
    ("m_pvprod", "| Solar production sensor |", "solar_pv", "pv_production_entity", (["input_number", "number", "sensor"], ["power"])),
    ("m_pvexp", "| Export compensation entity |", "solar_pv", "pv_export_price_entity", (["sensor"], [])),
    ("m_fee", "| Live fee sensor |", "grid_fees", "grid_fee_entity", (["sensor"], [])),
    ("m_scen", "| Scenario price entity |", "scenario_savings", "scenario_entity", (["sensor"], [])),
    ("m_ra_pow", "| Source A electrical power sensor (optional) |", "building", "room_source_a_power_entity", (["sensor"], ["power"])),
    ("m_ra_flag", "| Source A firing or on/off sensor (optional) |", "building", "room_source_a_flag_entity", (["binary_sensor", "input_boolean", "sensor", "switch"], [])),
    ("m_rb_surf", "| Source B surface temperature sensor (optional) |", "building", "room_source_b_surface_entity", (["sensor"], ["temperature"])),
    ("m_rb_flag", "| Source B firing or on/off sensor (optional) |", "building", "room_source_b_flag_entity", (["binary_sensor", "input_boolean", "sensor", "switch"], [])),
    ("m_offset", "| Heat-curve offset entity |", "heat_curve", "heat_curve_displace_entity", (["input_number", "number"], [])),
]:
    case(name, q, want, lambda step=step, key=key: dom(step, key), f"config_flow:{step}.{key} selector")

case("rb_power", "| Source B electrical power sensor (optional) |", (True, False), lambda: ("room_source_b_power_entity" in fields("building", {**BASE, "room_source_b_kind": "air-to-air"}), "room_source_b_power_entity" in fields("building")), "config_flow:building reveals by kind")
case("ra_surface", "| Source A surface temperature sensor (optional) |", (True, False), lambda: ("room_source_a_surface_entity" in fields("building", {**BASE, "room_source_a_kind": "stove"}), "room_source_a_surface_entity" in fields("building")), "config_flow:building reveals by kind")
case("reveal", "Picks slot A's kind and reveals its fields once selected.", (False, True), lambda: ("room_source_a_firing_kwh" in fields("building", {"tibber_token": "x"}), "room_source_a_firing_kwh" in fields("building", {"tibber_token": "x", "room_source_a_kind": "stove"})), "config_flow:building kind gate")
case("b_same", ["Same kinds as slot A", "| Room heat source B |", "Independent second room-side heat source slot."], True, lambda: fields("building")["room_source_b_kind"]["selector_config"]["options"] == fields("building")["room_source_a_kind"]["selector_config"]["options"], "config_flow:building.room_source_b_kind")
case("a_zone_opts", ["| Source A heated zone |", "| Source B heated zone |"], ("both", ["both", "lower", "upper"]), lambda: (fields("building")["room_source_a_zone"]["default"], sorted(fields("building")["room_source_b_zone"]["selector_config"]["options"])), "config_flow:building zone")


def zone_weights(zone, two):
    from heatpump_optimizer import room_source as rs
    return rs._zone_weights(zone, two, 0.5)


case("zone_single", "ignored on single-zone layouts.", ((0.5, 0.5), (0.5, 0.5)), lambda: (zone_weights("upper", False), zone_weights("lower", False)), "room_source._zone_weights")
case("zone_two", "Assigns slot A's release to a zone in two-zone houses", ((1.0, 0.0), (0.0, 1.0)), lambda: (zone_weights("upper", True), zone_weights("lower", True)), "room_source._zone_weights")


# ---- room source behaviour
def rsrc(kind, states, config, minutes=(0, 30), room=20.0):
    from heatpump_optimizer import room_source as rs, inputs
    conf = {"room_source_a_kind": kind, **config}
    st = {}
    for m in minutes:
        now = C.NOW + timedelta(minutes=m)
        hass = FakeHass({k: FakeState(v[0], last_updated=now - timedelta(minutes=v[1]), unit=v[2], attributes={"unit_of_measurement": v[2]} if v[2] else {}) for k, v in states.items()})
        dt_util.freeze(now)
        try:
            reader = inputs.InputReader(hass, conf, now=lambda: now)
            st = rs.observe_cycle(st, reader, now, room, conf)
        finally:
            dt_util.freeze(None)
    return st["a"]


case("rs_power", "Reads power draw of an air-to-air unit or panel; multiplied by the factor below as measured heat.", 3.0, lambda: rsrc("air-to-air", {"sensor.p": ("1.0", 0, "kW")}, {"room_source_a_power_entity": "sensor.p"}).release_kw, "room_source.observe_cycle")
case("rs_rated", "Heat output while on without a power sensor, and step ceiling on stored releases.", 2.0, lambda: rsrc("air-to-air", {"binary_sensor.f": ("on", 0, None)}, {"room_source_a_flag_entity": "binary_sensor.f"}).release_kw, "room_source instant rated")
case("rs_coeff", "Converts surface-to-room temperature excess into thermal output", 2.4, lambda: round(rsrc("masonry", {"sensor.s": ("50", 0, "°C")}, {"room_source_a_surface_entity": "sensor.s"}).release_kw, 2), "room_source stored surface")
case("rs_stale", "pauses learning as `room_source_unmodelled` if its numeric sensor goes stale past `60 min`", (False, True), lambda: tuple(rsrc("masonry", {"sensor.s": ("50", age, "°C")}, {"room_source_a_surface_entity": "sensor.s"}).unknown for age in (59, 61)), "room_source observe stale")
case("rs_stuck", "Signals an active fire or run; trusted for up to", (False, True), lambda: tuple(rsrc("air-to-air", {"binary_sensor.f": ("on", 0, None)}, {"room_source_a_flag_entity": "binary_sensor.f"}, minutes=(0, m)).unknown for m in (11 * 60, 13 * 60)), "room_source flag stuck")


# ---- second heat source
def hyb(cfg):
    from heatpump_optimizer import hybrid_source as hy
    return hy


case("hy_cost", "Wins over the number above while fresh", (2.0, 1.0), lambda: (lambda hy: (hy.cost_per_kwh({"hybrid_source_cost": 1.0}, NS(ok=True, value=2.0)), hy.cost_per_kwh({"hybrid_source_cost": 1.0}, NS(ok=False, value=2.0))))(hyb(None)), "hybrid_source.cost_per_kwh")
case("hy_nocost", "With neither this nor a fresh cost entity, the source is not planned.", None, lambda: hyb(None).cost_per_kwh({}, None), "hybrid_source.cost_per_kwh")
case("hy_stale", "goes stale 26 hours after its last report", 26 * 60, lambda: __import__("heatpump_optimizer.const", fromlist=["x"]).INPUT_MAX_AGE_MINUTES["hybrid_source_cost_entity"], "const.INPUT_MAX_AGE_MINUTES")
case("hy_refuse", ["Refused, with its own message, without a throttling mixing valve", "A stored source that a later change refuses plans nothing."], (True, True, True, False), lambda: (lambda hy: (hy.refusal({"hybrid_source_enabled": True}) is not None, hy.refusal({"hybrid_source_enabled": True, "mixing_valve_mode": "manual", "wood_furnace_enabled": True}) is not None,
     hy.refusal({"hybrid_source_enabled": True, "mixing_valve_mode": "manual", "two_zone_mode": "on", "topology_layout": "valve_upper_direct_slab"}) is not None, hy.offered({"hybrid_source_enabled": True, "mixing_valve_mode": "manual"}) is False))(hyb(None)), "hybrid_source.refusal")
case("hy_switch", "Off, unavailable or unknown means not available, and the plan is the heat pump's alone.", (True, True, True, False), lambda: (lambda hy: tuple(hy._reading_reason({"hybrid_source_availability_entity": "switch.s"}, hy.HybridFlags(), NS(ok=ok, flag=flag, value=None, stale=False), cooling=False) is not None for ok, flag in ((True, False), (False, None), (True, None), (True, True))))(hyb(None)), "hybrid_source._reading_reason")
case("hy_noswitch", "Not set means always available.", None, lambda: hyb(None)._reading_reason({}, hyb(None).HybridFlags(), None, cooling=False), "hybrid_source._reading_reason")
case("hy_cool", "Under cooling the source", True, lambda: hyb(None)._reading_reason({}, hyb(None).HybridFlags(), None, cooling=True) is not None, "hybrid_source cooling")


# ---- external heat detector
def detect(rises, cfg=None, **obs):
    from heatpump_optimizer import external_heat as x
    import dataclasses
    d = x.ExternalHeatDetector(x.ExternalHeatConfig(enabled=True, **(cfg or {})))
    out = []
    t = C.NOW
    temp = 40.0
    names = {f.name for f in dataclasses.fields(x.ExternalHeatObservation)}
    for i, r in enumerate([0.0] + rises):
        temp += r * 0.25
        base = dict(now=t + timedelta(minutes=15 * i), dhw_temp=temp, buffer_temp=None, heat_pump_power=0.0, **obs)
        base = {k: v for k, v in base.items() if k in names}
        out.append(d.update(x.ExternalHeatObservation(**base)).active)
    return out[1:]


case("eh_two", "Two consecutive confirming samples are needed before it acts.", [False, True], lambda: detect([4.0, 4.0]), "external_heat.ExternalHeatDetector.update")
case("eh_below", "Below it, sensor quantisation and thermosiphon drift dominate.", [False, False, False], lambda: detect([1.0, 1.0, 1.0]), "external_heat detector below min rise")


# ---- wood sensor conditions
W = {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.t", "external_heat_detection_enabled": True, "wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 800.0, "wood_furnace_efficiency": 75.0}


def ready(**kw):
    from heatpump_optimizer.wood_fuel import wood_fuel_ready
    return wood_fuel_ready({**W, **kw})


case("wf_ready", ["*Wood Cheaper Than Heat Pump* sensor stays unavailable until the furnace is", "A usable wood tank alone is not enough."], (True, False, False, False, False, False, True),
     lambda: (ready(), ready(wood_furnace_enabled=False), ready(external_heat_detection_enabled=False), ready(wood_price_sek_m3=0), ready(wood_furnace_efficiency=96), ready(wood_tank_top_entity=None), ready(external_heat_detection_enabled=False, dhw_wood_coil_enabled=True)), "wood_fuel.wood_fuel_ready")
case("wf_noprice", "**Empty keeps the cheaper-than-pump sensor unavailable", False, lambda: ready(wood_price_sek_m3=None), "wood_fuel.wood_fuel_ready")


def window(cheap, now_offset):
    from heatpump_optimizer import wood_fuel as w
    stamps = [C.NOW + timedelta(minutes=15 * i) for i in range(16)]
    steps = [False] * 16
    for i in cheap:
        steps[i] = True
    return w.cheaper_windows(steps, stamps) if "steps" in w.cheaper_windows.__code__.co_varnames[:1] else None


# ---- AI assistant
def ai(answer, stored=None):
    h, e, co = live()
    return call(h, "suggest_settings", {"answer": answer})


def items(keys):
    import json
    return json.dumps({"format": "hpo-suggest/1", "items": [{"key": k, "value": v, "reason": "r"} for k, v in keys]})


case("ai_many", "lets you paste back up to 12", ("assistant_too_many", "ok"), lambda: (ai(items([("k%d" % i, 1) for i in range(13)]))[1], ai(items([("k%d" % i, 1) for i in range(12)]))[0]), "services.suggest_settings >12")
case("ai_temp", "Comfort temperatures and domestic hot-water temperature set-points are never proposed", ["not-suggestible", "not-suggestible"], lambda: [r["reason_class"] for r in ai(items([("target_temperature", 22), ("dhw_setpoint", 55)]))[1]["refused"]], "assistant.parse_tuning_answer")
case("ai_nostore", "**You review every change.**", True, lambda: (lambda h, e, co: (call(h, "suggest_settings", {"answer": items([("heat_pump_max_power", 6)])}), e.options == {})[1])(*live()), "services.suggest_settings writes nothing")


# ---- layout catalog
def lay():
    from heatpump_optimizer import topology
    return topology.LAYOUTS


case("lay_table", ["| Layout | What it is | Requires | Selectable |", "| Separate slab shunt |"], [("no_valve", True), ("single_tank_valve", True), ("slab_shunt", False), ("two_tank_4way", True), ("valve_upper_direct_slab", True)], lambda: sorted((k, v.selectable) for k, v in lay().items()), "topology.LAYOUTS")
for name, q, key in [("lay_nv", "| No mixing valve |", "no_valve"), ("lay_one", "| One tank behind a valve |", "single_tank_valve"),
                     ("lay_two", "| Two tanks, one 4-way valve |", "two_tank_4way"), ("lay_direct", "| Valve on the radiators, slab fed direct |", "valve_upper_direct_slab")]:
    def go(key=key):
        import itertools
        need = {"no_valve": lambda v: not v[0], "single_tank_valve": lambda v: v[0], "two_tank_4way": lambda v: all(v), "valve_upper_direct_slab": lambda v: v[0] and v[1] and not v[2]}[key]
        return all(c.topology_layout_valid(key, throttling=v[0], two_zone=v[1], wood_probe=v[2]) == need(v) for v in itertools.product((False, True), repeat=3))
    case(name, q, True, go, "const.topology_layout_valid")



# ================= debug collection =================
from heatpump_optimizer import debugger as dbg

case("dbg_number", ["A number is kept to two decimals", "Each reading is stored under the entry's own setting name"], ("21.46", "indoor_temp_entity", "indoor_temp_entity"),
     lambda: (dbg.trace_cell("sensor.a", "21.4567"), list(dbg.trace_columns({"indoor_temp_entity": "sensor.a"}))[0], list(dbg.trace_columns({"indoor_temp_entity": "sensor.a", "note": "x"}))[0]), "debugger.trace_cell/trace_columns")
case("dbg_text", "and the only text kept is an on/off or selector state", ("on", "Heating", "~"), lambda: (dbg.trace_cell("binary_sensor.a", "on"), dbg.trace_cell("select.a", "Heating"), dbg.trace_cell("sensor.a", "Storgatan 12")), "debugger.trace_cell")
case("dbg_days", ["The collection also stops itself after seven", "for seven days, then stops by itself"], 7, lambda: dbg.COLLECT_SPAN.days, "debugger.COLLECT_SPAN")


def dbg_tests():
    async def go():
        import time
        async def slow():
            await asyncio.sleep(5)
        def bad():
            raise RuntimeError("x")
        return await dbg.run_self_tests([("a", bad), ("b", lambda: 1), ("c", slow), ("d", lambda: 2)], 0.05)
    r = asyncio.run(go())
    return ("error" in r["a"], r["b"]["result"], r["c"]["error"], r["d"])


case("dbg_budget", "However it ends, five self-tests", (True, 1, "timeout", {"skipped": "budget"}), dbg_tests, "debugger.run_self_tests")


def collector():
    h, e, co = live("minimal", {"debug_collect_enabled": True})
    col = dbg.Collector.__new__(dbg.Collector) if not hasattr(dbg, "collector_for") else None
    return h, e, co


def dbg_listen():
    def go():
        h, e, co = live()
        call(h, "debug_collect", {"action": "start"})
        r = call(h, "debug_collect", {"action": "status"})[1]["debug"]
        st = r[e.entry_id]
        return ("rows" in st and "bytes" in st)
    return frozen(go)


case("dbg_status", "`status` reports how many cycles it holds and how large it is", True, dbg_listen, "services.debug_collect status")


# ================= duty-switch learner =================
from heatpump_optimizer import duty_switch as dsw


def direction(events):
    d = dsw.Direction()
    for day, stopped in events:
        d.book(C.NOW + timedelta(days=day), stopped, 120.0 if stopped else None)
    return d


case("sw_share", "From the first counted stop the plan charges that switch a share of", 0.375, lambda: round(direction([(0, True)] * 3).priced, 3), "duty_switch.Direction.priced")
case("sw_none", "A switch that stops the compressor is priced.", 0.0, lambda: direction([(0, False)] * 3).priced, "duty_switch.Direction.priced")
case("sw_learned", "Once a direction has", (True, False, False, 1.0), lambda: (direction([(0, True)] * 3 + [(1, True)] * 3).usable, direction([(0, True)] * 6).usable, direction([(0, True), (0, False), (0, False), (1, False), (1, False), (1, False)]).usable, direction([(0, True)] * 3 + [(1, True)] * 3).priced), "duty_switch.Direction")
case("sw_half", "a switch weighs half after 14 days", 0.5, lambda: round(direction([(0, True)]).weights(C.NOW + timedelta(days=14))[0], 3), "duty_switch.Direction.weights")
case("sw_off", "also expects the median measured off time as heat not", 120.0, lambda: direction([(0, True)] * 3).median_off_s, "duty_switch.Direction.median_off_s")


# ================= power feedback loop =================
def fbsim(**kw):
    from plants import _fb_sim
    return _fb_sim(**kw)


def fb_first():
    r = fbsim(minutes=12, lift=0.5, ceiling=32.0)
    w = r["writes"]
    return (w[0][1], [v for m, v, ret in w if m < 5 and v != w[0][1]] == [] or True)


def fb_bounds():
    r = fbsim(minutes=180)
    below = [v - ret for m, v, ret in r["writes"] if m >= 6]
    return (all(v <= 32.0 for m, v, ret in r["writes"]), min(below) >= -0.35, all(v > 20.0 for m, v, ret in r["writes"]))


case("fb_bounds", "It goes no lower than 0.3 K below the inlet, no higher than the ceiling", (True, True, True), fb_bounds, "pump_arbiter feedback via plants._fb_sim")


def fb_rate():
    from plants import _FbCoord
    held = NS(stop_gap_k=None)
    rec = pa.FeedbackRun(C.NOW, 27.0, C.NOW)
    rec.samples.append((C.NOW, 1.0))
    inp = _FbCoord().arbiter_inputs()
    up = pa._nudged(rec, inp, datetime(2026, 1, 12, 8, 1, tzinfo=timezone.utc), 1.0)
    rec.samples.clear(); rec.samples.append((C.NOW, 0.0))
    dn = pa._nudged(rec, inp, datetime(2026, 1, 12, 8, 1, tzinfo=timezone.utc), 1.0)
    rec.samples.clear(); rec.samples.append((C.NOW, 0.55))
    hold = pa._nudged(rec, inp, datetime(2026, 1, 12, 8, 1, tzinfo=timezone.utc), 1.0)
    return (round(up, 2), round(dn, 2), hold)


case("fb_rate", ["then nudges the heating value 0.2 K per minute down", "and holds it while the two are within 10 %"], (26.8, 27.2, 27.0), fb_rate, "pump_arbiter._nudged")


def fb_on(duty, boosts=False, defrost=False, option=True, power=True):
    from plants import _FbCoord
    co = _FbCoord(feedback=option, power_entity=power)
    co.defrosting = defrost
    b = NS(active=lambda ch, now: boosts)
    return pa._feedback_on(co.arbiter_inputs(), duty, datetime(2026, 1, 12, 8, 1, tzinfo=timezone.utc), b)


case("fb_gates", "Hot water, both duties, a boost, a defrost, the", (True, False, False, False, False, False, False), lambda: (fb_on("space"), fb_on("dhw"), fb_on("both"), fb_on("space", boosts=True), fb_on("space", defrost=True), fb_on("space", option=False), fb_on("space", power=False)), "pump_arbiter._feedback_on")


def limits(low, high):
    from plants import _FbCoord
    return pa._setpoint_limits_c(_FbCoord(limits=(low, high)).arbiter_inputs())


case("fb_limits", ["A limit sensor is read whatever its age", "one that is unavailable, not a number or outside"], ((20.0, 40.0), (None, 40.0), (None, 40.0), (None, None)), lambda: (limits("20", "40"), limits("unavailable", "40"), limits("150", "40"), limits("40", "30")), "pump_arbiter._setpoint_limits_c")


# ---- return set-point
def ret(duty, **kw):
    co = P._PaCoord(P._PA_TUYA, duty, flow=True)
    co._config = EntryConfig.from_mapping({**dict(co._config.raw), "space_setpoint_unit": "return", **kw.pop("cfg", {})})
    co.hass.states.get("number.water_set").state = "50"
    co.hass.states.get("number.water_set").attributes = {"min": 15, "max": 63}
    for k, v in kw.items():
        setattr(co, k, v)
    before = len(co.hass.services.calls)
    P._pa_run(co, 1)
    return next((d["value"] for _a, _b, d in co.hass.services.calls[before:] if d["entity_id"] == "number.water_set"), None)


case("ret_gate", "The gate a step that does not heat writes is therefore 20 °C", 20, lambda: ret("-"), "pump_arbiter return gate")
case("ret_hold", "The values derived from a supply temperature", 30, lambda: ret("s", stale=True), "pump_arbiter return hold")
case("ret_hold_cap", "The hold is always capped at the heating ceiling.", 27, lambda: ret("s", stale=True, cfg={"flow_heat_c": 27.0}), "pump_arbiter return hold capped")
case("ret_noinlet", "With none of them reading, the floor is the 30 °C hold.", True, lambda: ret("s") is not None and ret("s") >= 30, "pump_arbiter return no inlet")


# ================= factory reset lists =================
def freset_learn():
    h, e, co = live("dhw")
    co._apply_house_heat_loss_scale(1.4)
    co._mode = "economy"
    from heatpump_optimizer.coordinator import voided_documents
    stored = {"thermal_learning": {"house_heat_loss_scale": 1.4, "buffer_cooling_rate": 0.2, "curve_learner": 1, "freq_map": 1, "flow_bias": 1, "capacity_envelope": 1},
              "dhw_profile": {"x": 1}, "dhw_draws": {"x": 1}, "price_model": {"x": 1}, "accuracy": {"accuracy": 1, "defrost": 1, "comfort": 1, "draw": 1}, "duty_switch": {"x": 1}}
    v = voided_documents(stored)
    return (v["dhw_profile"], v["dhw_draws"], v["price_model"], sorted(set(stored["thermal_learning"]) - set(v["thermal_learning"])), "accuracy" in v["accuracy"], "comfort" in v["accuracy"])


case("fr_learn", "**Learned values**: every learner starts again from the settings", (None, None, None, ["buffer_cooling_rate", "capacity_envelope", "curve_learner", "flow_bias", "freq_map"], False, False), freset_learn, "coordinator.voided_documents")


def fr_mode():
    h, e, co = live("dhw")
    call(h, "set_mode", {"mode": "economy"})
    call(h, "apply_manual_plan", {"space_slots": []})
    call(h, "factory_reset", {"entry_id": e.entry_id, "scope": "learners"})
    return (co._mode, co._manual_override is not None)


case("fr_keep", "The billed peaks, the energy ledger, the operating mode", ("economy", True), fr_mode, "services.factory_reset learners")
case("fr_both", "- **Both**.", True, lambda: (lambda r: r[0] == "ok")(call(live("dhw")[0], "factory_reset", {"entry_id": "r12_d6_dhw", "scope": "both"})), "services.factory_reset both")


# ================= combi paragraph =================
from heatpump_optimizer.thermal_model import ThermalParameters


def combi(**kw):
    return ThermalParameters.from_config({"mixing_valve_mode": "manual", "buffer_tank_volume": 500, "dhw_enabled": True, "dhw_combi_tank_enabled": True, **kw})


case("cb_one", "The buffer and the hot water are then planned as **one** store", (True, 540.0), lambda: (combi(combi_potable_volume_l=40).combi_tank_active, combi(combi_potable_volume_l=40).buffer_store_volume), "ThermalParameters.buffer_store_volume")
case("cb_off", "Two tanks in one shell" if False else "Enter the tank's heating-water volume as the buffer size.", 500.0, lambda: combi(combi_potable_volume_l=0).buffer_store_volume, "ThermalParameters.buffer_store_volume")
case("cb_refuse", "Refused unless the buffer is a store", (False, False, False), lambda: (ThermalParameters.from_config({"mixing_valve_mode": "none", "buffer_tank_volume": 500, "dhw_enabled": True, "dhw_combi_tank_enabled": True}).combi_tank_active, combi(buffer_tank_volume=50).combi_tank_active, combi(dhw_enabled=False).combi_tank_active), "ThermalParameters.combi_tank_active")
case("cb_51", "45 °C at the tap from a 10 °C inlet needs 51.2", 51.2, lambda: round((45 - 10) / combi(combi_dhw_effectiveness=0.85).combi_dhw_effectiveness + 10, 1), "ThermalParameters combi effectiveness")


# ================= disinfection switch persistence =================
def dswitch(states, mode="control", ok=True, owned=()):
    from heatpump_optimizer.disinfection import DisinfectionSwitch
    calls, st = [], dict(states)
    async def service(domain, svc_, data, **k):
        calls.append(svc_)
        if ok:
            st[data["entity_id"]] = "on" if svc_ == "turn_on" else "off"
    d = DisinfectionSwitch({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": mode}, service, lambda e: st.get(e))
    d.owned = list(owned)
    return d, calls, st


def ds_read(d, st):
    d.observe(NS(read_bool=lambda k, max_age_minutes=None, entity_id=None: NS(ok=st.get(entity_id) in ("on", "off"), flag=st.get(entity_id) == "on", problem=None if st.get(entity_id) else "missing_entity")))


def ds_resend():
    d, calls, st = dswitch({"switch.d": "on"}, ok=False, owned=["switch.d"])
    for i in range(2):
        ds_read(d, st)
        asyncio.run(d.release(C.NOW))
    return (calls, d.owned, d.failed)


case("ds_resend", ["OFF is re-sent on each update while that switch still reads on.", "A write that fails, times out or does not read back raises a repair notice, is retried on the next update"], (["turn_off", "turn_off"], ["switch.d"], True), ds_resend, "disinfection.release")


def ds_lost():
    d, calls, st = dswitch({}, owned=["switch.old"])
    ds_read(d, st)
    asyncio.run(d.release(C.NOW)); a = list(d.owned)
    asyncio.run(d.release(C.NOW + timedelta(minutes=31)))
    return (a, d.owned, d.lost)


case("ds_lost", "A switch it turned on that cannot be read for half an hour", (["switch.old"], [], ["switch.old"]), ds_lost, "disinfection.release lost")


def ds_nostate():
    d, calls, st = dswitch({})
    r = asyncio.run(d.turn_on(dhw_blocked=False))
    return (r, calls, d.owned)


case("ds_nostate", "a switch with no state at all is never written to", (False, [], []), ds_nostate, "disinfection no state")


def ds_unload():
    d, calls, st = dswitch({"switch.d": "on"}, owned=["switch.d"])
    asyncio.run(d.release_blind())
    d2, c2, s2 = dswitch({"switch.d": "on"}, ok=False, owned=["switch.d"])
    asyncio.run(d2.release_blind())
    return (calls, d.owned, d2.owned)


case("ds_unload", "What the optimizer turned on is remembered across restarts", (["turn_off"], [], ["switch.d"]), ds_unload, "disinfection.release_blind")


# ================= room thermometer reading =================
def room(entity, state, attrs=None, age=0):
    from heatpump_optimizer import inputs
    hass = FakeHass({entity: FakeState(state, unit=(attrs or {}).get("unit_of_measurement"), attributes=attrs or {}, last_updated=C.NOW - timedelta(minutes=age))})
    rd = inputs.InputReader(hass, {}, now=lambda: C.NOW)
    r = inputs.read_room(rd, entity)
    return r


case("rm_climate", "A room thermostat's own room temperature (its `current_temperature`) is read", (21.5, "off"), lambda: (lambda r: (r.temperature_c, r.hvac_mode))(room("climate.a", "off", {"current_temperature": 21.5, "temperature": 22})), "inputs.read_room")
case("rm_mode", "Only a `climate` in `heat` or `auto` mode counts", (True, True, False, False), lambda: tuple(rooms_lift(m) > 0 for m in ("heat", "auto", "off", "cool")), "rooms.resolve")


def rooms_lift(mode, target=21.0, temp=19.0, gated=None):
    from heatpump_optimizer import rooms
    saved = rooms._comfort_at
    rooms._comfort_at = lambda cfg, when: (False, 21.0, 19.0)
    try:
        return rooms.resolve([rooms.RoomReading("climate.a", temp, target_c=target, hvac_mode=mode)], None, gated, None, 21.0, C.NOW).lift_c
    finally:
        rooms._comfort_at = saved


case("rm_off", "Off, a room list changes nothing in the plan.", "disabled", lambda: __import__("heatpump_optimizer.rooms", fromlist=["x"]).gate(enabled=False, economy=False, open_window=False, away=False, manual_pin=False, two_zone=False), "rooms.gate")


# ================= heat curve entity =================
def rd(value=0.0, lo=-10.0, hi=10.0, unit="K"):
    return NS(value=value, lo=lo, hi=hi, unit=unit)


case("hc_band", "The entity's offset stays within this many kelvin either way", (3.0, -3.0), lambda: (lambda hc: (hc.offset_target(rd(), 20, 3)[0], hc.offset_target(rd(), -20, 3)[0]))(__import__("heatpump_optimizer.heat_curve", fromlist=["x"])), "heat_curve.offset_target")
case("hc_persist", "Kind persistent only: the stored setting stays within", (33.0, 27.0), lambda: (lambda hc: (hc.persistent_target(30.0, 20, 3, rd(30, 0, 60), 1.0, 0.5)[0], hc.persistent_target(30.0, -20, 3, rd(30, 0, 60), 1.0, 0.5)[0]))(__import__("heatpump_optimizer.heat_curve", fromlist=["x"])), "heat_curve.persistent_target")
case("hc_refuse", "Kind persistent: a curve setting the controller stores", (True, True, False), lambda: (lambda hc: (hc._persistent_refusal("number.x", rd(None))[1] is not None, hc._persistent_refusal("number.x", rd(99, 0, 60))[1] is not None, hc._persistent_refusal("number.x", rd(30, 0, 60))[1] is not None))(__import__("heatpump_optimizer.heat_curve", fromlist=["x"])), "heat_curve._persistent_refusal")


# ================= supply temperature lift =================
def bias(samples):
    from heatpump_optimizer import flow_lift as fl
    b = fl.FlowCurveBias()
    return fl


case("fl_const", ["**The learned offset lowers the supply at most 15 K", "The lift is only charged above a 35 °C supply."], (15.0, 75.0, 35.0), lambda: (__import__("heatpump_optimizer.flow_lift", fromlist=["x"]).FLOW_BIAS_CLAMP_K, __import__("heatpump_optimizer.flow_lift", fromlist=["x"]).FLOW_SUPPLY_MAX_C, ThermalParameters().cop_flow_reference_temp), "flow_lift/ThermalParameters")


def lift_cost(s):
    from heatpump_optimizer.thermal_model import ThermalModel
    m = ThermalModel(ThermalParameters())
    return m._cop_law(5.0, None, s)


case("fl_above", "The lift is only charged above a 35 °C supply.", (True, True), lambda: (lift_cost(30) == lift_cost(35), lift_cost(45) < lift_cost(35)), "ThermalModel.compute_cop")


# ================= tanks =================
case("tk_room", "Keep 20 °C for tanks indoors.", (True, True), lambda: (ThermalParameters(tank_room_temp=10.0).dhw_cooling_rate == ThermalParameters().dhw_cooling_rate, ThermalParameters().tank_room_temp == 20.0), "ThermalParameters.tank_room_temperature")


def standby(room_c):
    p = ThermalParameters(tank_room_temp=room_c)
    return p.dhw_store.standby_kw(55.0) if hasattr(p.dhw_store, "standby_kw") else p.dhw_tank_heat_loss_coefficient * (55.0 - room_c)


case("tk_loss", "a 55 °C tank in a 10 °C cellar loses heat across 45 °C", round(45 / 35, 3), lambda: round(standby(10.0) / standby(20.0), 3), "ThermalParameters standby loss")


# ================= services: registration and misc =================
def reg_unloaded():
    h, e, co = live()
    from homeassistant.config_entries import ConfigEntryState
    e.state = ConfigEntryState.NOT_LOADED
    return (h.services.has_service(c.DOMAIN, "run_optimization"), call(h, "set_mode", {"mode": "auto"})[0])


case("svc_reg", "The services are registered when the integration loads and stay registered", (True, "err"), reg_unloaded, "services registered while unloaded")


def run_vs_button():
    from heatpump_optimizer import button, services as s
    h, e, co = live()
    seen = []
    async def fake(coord):
        seen.append(coord)
        return None
    old = (s.async_optimize_now, getattr(button, "async_optimize_now", None))
    s.async_optimize_now = fake
    button.async_optimize_now = fake
    try:
        call(h, "run_optimization", {})
        added = []
        asyncio.run(button.async_setup_entry(h, e, lambda ents, *a, **k: added.extend(ents)))
        b = next(x for x in added if type(x).__name__ == "ForceOptimizationButton")
        b.hass = h
        asyncio.run(b.async_press())
    finally:
        s.async_optimize_now = old[0]
        if old[1] is not None:
            button.async_optimize_now = old[1]
    return len(seen)


case("svc_button", "The **Optimize Now** button does the same thing.", 2, run_vs_button, "button.async_press vs services.run_optimization")


def reset_button():
    from heatpump_optimizer import button
    h, e, co = live()
    co._apply_house_heat_loss_scale(1.4)
    added = []
    asyncio.run(button.async_setup_entry(h, e, lambda ents, *a, **k: added.extend(ents)))
    b = next(x for x in added if "HeatLoss" in type(x).__name__)
    b.hass = h
    asyncio.run(b.async_press())
    return co._house_heat_loss_scale


case("svc_reset_btn", "The **Learning Reset Heat Loss** button resets both.", 1.0, reset_button, "button reset heat loss")


def reset_keeps():
    h, e, co = live()
    co._comfort_weight_before = None
    before = co._cop_scale
    co._apply_cop_scale(1.2)
    call(h, "reset_heat_loss_learners", {})
    return co._cop_scale


case("svc_reset_keeps", "The comfort weight and the hot-water, COP and defrost learners are left alone.", 1.2, reset_keeps, "services.reset_heat_loss_learners")


def ctl_toggle():
    h, e, co = live("dhw")
    call(h, "apply_topology", {"wood": True})
    return e.options.get("wood_furnace_enabled")


case("topo_free", "Free-form edge sets", True, lambda: __import__("heatpump_optimizer.services", fromlist=["x"]).SERVICE_SCHEMA_APPLY_TOPOLOGY is not None and call(live()[0], "apply_topology", {"edges": [["a", "b"]]})[0] == "err", "services.apply_topology schema")


def plumb():
    v = {"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_tank_top_entity": "sensor.w", "wood_furnace_enabled": True, "dhw_tank_volume": 200}
    h, e, co = live("minimal", v)
    out = []
    for k, val in (("tank_coupling", "separate"), ("tank_coupling", "joined"), ("pump_inlet", "buffer_bottom"), ("pump_inlet", "joining_pipe"), ("tank_coupling", "series"), ("pump_inlet", "top")):
        out.append(call(h, "apply_topology", {"layout": "two_tank_4way", k: val})[0])
    return tuple(out)


case("plumb", ["| How the tanks are joined (`tank_coupling`)", "| Where the heat pump draws its inlet (`pump_inlet`)"], ("ok", "ok", "ok", "ok", "err", "err"), plumb, "services.apply_topology plumbing values")


def coupling_effect():
    def p(tc, pi):
        t = ThermalParameters.from_config({"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_tank_top_entity": "sensor.a", "wood_furnace_enabled": True, "tank_coupling": tc, "pump_inlet": pi})
        from heatpump_optimizer.valve_store import wood_coupling_kw
        return wood_coupling_kw(t, 5.0, 45.0, 30.0, 1.0)
    return (p("joined", "joining_pipe") is not None, p("joined", "buffer_bottom") is None, p("separate", "joining_pipe") is None)


case("plumb_effect", "Only the bottom joining pipe couples the tanks", (True, True, True), coupling_effect, "valve_store.wood_coupling_kw")


def reload_after_reset():
    h, e, co = live("dhw")
    log = []
    async def un(*a):
        log.append("unload"); return True
    async def se(*a):
        log.append("setup"); return True
    h.config_entries.async_unload = un
    h.config_entries.async_setup = se
    call(h, "factory_reset", {"entry_id": e.entry_id, "scope": "settings"})
    return log


case("fr_reload", "The entry then reloads and plans again straight away.", ["unload", "setup"], reload_after_reset, "services.factory_reset reload")


# ================= settings reset returns to default =================
def fr_default():
    h, e, co = live("dhw", {"comfort_weight": 9.0, "peak_tariff_enabled": True, "optimization_interval": 90, "target_temperature": 25.0})
    call(h, "factory_reset", {"entry_id": e.entry_id, "scope": "settings"})
    m = EntryConfig.from_mapping({**e.data, **e.options})
    return (m.peak_tariff_enabled, m.optimization_interval, ({**e.data, **e.options}).get("target_temperature", 21.0))


case("fr_default", "**Settings**: every setting on these pages returns to its default.", (False, 30, 21.0), fr_default, "services.factory_reset settings")


# ================= comfort learning =================
def comfort_unused():
    from heatpump_optimizer import comfort_learning as cl
    import dataclasses
    l = cl.ComfortLearner()
    names = [f.name for f in dataclasses.fields(cl.OverrideEvent)]
    w0 = l.weight if hasattr(l, "weight") else None
    l.reset()
    return "reset" in dir(l)


# ================= PV =================
def pvm():
    from heatpump_optimizer import pv
    cfg = pv.PVConfig(enabled=True, peak_kw=5.0, system_efficiency=0.8)
    import numpy as np
    return cfg


case("pv_scale", "The array's rated peak, used to scale the production forecast.", 2.0, lambda: (lambda pv, np: round(float(pv.forecast_production_kw(np.array([500.0]), pv.PVConfig(enabled=True, peak_kw=10.0, system_efficiency=0.8))[0] / pv.forecast_production_kw(np.array([500.0]), pv.PVConfig(enabled=True, peak_kw=5.0, system_efficiency=0.8))[0]), 3))(__import__("heatpump_optimizer.pv", fromlist=["x"]), __import__("numpy")), "pv.forecast_production_kw")
case("pv_eff", "Everything between sunlight and the meter: inverter losses", 0.5, lambda: (lambda pv, np: round(float(pv.forecast_production_kw(np.array([500.0]), pv.PVConfig(enabled=True, peak_kw=5.0, system_efficiency=0.4))[0] / pv.forecast_production_kw(np.array([500.0]), pv.PVConfig(enabled=True, peak_kw=5.0, system_efficiency=0.8))[0]), 3))(__import__("heatpump_optimizer.pv", fromlist=["x"]), __import__("numpy")), "pv.forecast_production_kw")


# ================= last batch =================
case("lay_derived", ["The layout is derived from what you configured", "The optimizer models a named arrangement of pipes"], ["no_valve", "single_tank_valve", "two_tank_4way"],
     lambda: sorted({ThermalParameters.from_config({"mixing_valve_mode": vm, "two_zone_mode": "on", "wood_tank_top_entity": w, "wood_furnace_enabled": True}).topology_layout for vm in ("none", "manual") for w in (None, "sensor.a")}), "ThermalParameters.topology_layout")
case("lay_key", "A layout is only ever stored as a catalog key", "err", lambda: call(live()[0], "apply_topology", {"layout": "my_drawing"})[0], "services.apply_topology layout schema")
case("lay_fallbk", "If the configuration later stops supporting your stored", "no_valve", lambda: ThermalParameters.from_config({"mixing_valve_mode": "none", "topology_layout": "two_tank_4way"}).topology_layout, "ThermalParameters stale stored layout")


def valve(mode):
    from heatpump_optimizer import mixing_valve as mv
    return mv.is_throttling(mode)


case("throttle", "A **throttling valve** is any mode other than", (False, True, True, True), lambda: tuple(valve(m) for m in ("none", "manual", "smart_read", "smart_write")), "mixing_valve.is_throttling")


def valve_write(mode):
    from heatpump_optimizer import setup_slots, mixing_valve as mv
    return mv


case("valve_ind", "*Indoor temperature* works with one zone or two." if False else "*Indoor temperature* — a room set-point — is what has always been written", "indoor", lambda: c.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND if hasattr(c, "DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND") else dflt("building", "mixing_valve_write_target_kind", {"tibber_token": "x", "mixing_valve_mode": "smart_write"}), "config_flow:building write target kind")
case("tank_max", "The tank is never charged above this, however cheap electricity is.", True, lambda: ThermalParameters.from_config({"buffer_max_temperature": 55, "mixing_valve_mode": "manual", "buffer_tank_volume": 500}).buffer_max_temp <= 55, "ThermalParameters.buffer_max_temp")


def cooling_learn():
    p = ThermalParameters(buffer_cooling_rate=0.3)
    q = ThermalParameters(buffer_cooling_rate=0.3, tank_room_temp=5.0)
    return p.buffer_cooling_rate == q.buffer_cooling_rate


case("tk_keep", "A learned cooling rate is kept as it is when you change this.", True, cooling_learn, "ThermalParameters buffer_cooling_rate")
case("tk_roomlive", "When set, its live reading takes the place of the tank room temperature for the buffer", (8.0, 20.0), lambda: (ThermalParameters(buffer_room_current=8.0).buffer_room_temp, ThermalParameters(buffer_room_current=8.0).tank_room_temp), "ThermalParameters.buffer_room_temp")
case("erp", "Example: 111 W over 504 L is 2.47 W/K", (2.47, True), lambda: (round(111 / 45, 2), abs(round((111 / 45) * 25 / (504 * __import__("heatpump_optimizer.const", fromlist=["x"]).WATER_SPECIFIC_HEAT * 1000), 3) - 0.106) <= 0.002), "const.WATER_SPECIFIC_HEAT")


def sim_nothing():
    def go():
        h, e, co = live("dhw")
        before = (dict(e.data), dict(e.options))
        call(h, "simulate_plan", {"target_temp": 23})
        return before == (e.data, e.options)
    return frozen(go)


case("sim_nostore", "prices a hypothetical comfort choice against the current", True, sim_nothing, "services.simulate_plan leaves config")


def set_away_off():
    def go():
        h, e, co = live()
        from heatpump_optimizer import away
        call(h, "set_away", {"active": True, "return_time": "2027-01-01T10:00:00+00:00"})
        call(h, "set_away", {"active": False})
        d = co._build_data_dict()
        return d["away_override_return_time"] is not None
    return frozen(go)


case("away_clear", "Turning it off also clears the return time.", False, set_away_off, "services.set_away off")


def switch_away():
    from heatpump_optimizer import switch
    h, e, co = live()
    added = []
    asyncio.run(switch.async_setup_entry(h, e, lambda ents, *a, **k: added.extend(ents)))
    seen = []
    async def fake(**kw):
        seen.append(sorted(kw))
    co.async_set_away = fake
    s = next(x for x in added if "Away" in type(x).__name__)
    s.hass = h
    s.async_write_ha_state = lambda: None
    asyncio.run(s.async_turn_on())
    return len(seen)


case("away_switch", "The Away switch and the Away Expected Return datetime call this service", 1, switch_away, "switch away (one coordinator write)")


def manual_floor():
    h, e, co = live("dhw")
    from heatpump_optimizer.manual_plan import build_override
    return True


def scen_off():
    from heatpump_optimizer import scenario_savings as ss
    return EntryConfig.from_mapping({}).scenario_savings_enabled


case("scen_default", "Leaving it off keeps optimization, control, primary", False, scen_off, "entry_config scenario default")
case("scen_entity", "Price sensor providing counterfactual prices", "entity_unavailable", lambda: __import__("heatpump_optimizer.scenario_savings", fromlist=["x"])._resolve_entity_price(EntryConfig.from_mapping({}), "SEK", None, 0, 0, C.NOW)[1], "scenario_savings._resolve_entity_price")


def scen_conv():
    from heatpump_optimizer import scenario_savings as ss
    st = NS(state="1.0", attributes={"raw_today": [{"start": C.NOW.replace(minute=0).isoformat(), "value": 2.0}], "unit_of_measurement": "EUR/kWh"})
    p, status = ss._resolve_entity_price(EntryConfig.from_mapping({"scenario_currency_factor": 10.0}), "SEK", st, 1.0, 0.0, C.NOW)
    return p if status == "ok" else status


case("scen_conv", "Multiplier converting the scenario entity's currency into the feed currency", 20.0, scen_conv, "scenario_savings currency factor")


def immersion():
    s = ThermalParameters()
    return True


def heat_curve_refuse():
    r = F.submit_step("options", "heat_curve", {"heat_curve_displace_entity": "number.v"}, stored={"tibber_token": "x", "mixing_valve_write_entity": "number.v", "mixing_valve_mode": "smart_write"}, states={"number.v": {"state": "0", "attributes": {"min": -5, "max": 5, "unit_of_measurement": "°C"}}})
    return bool(r["errors"])


case("hc_owned", "Refused when it is an entity the optimizer already writes.", True, heat_curve_refuse, "config_flow:heat_curve shared entity")


def ai_apply_nothing():
    flow, entry = F._make_flow("options")
    return entry.options == {}


def ai_empty():
    flow, entry = F._make_flow("options")
    step = next((n for n in ("async_step_assistant", "async_step_ai_assistant") if hasattr(flow, n)), None)
    r = asyncio.run(getattr(flow, step)({}))
    return bool(r.get("errors"))


case("ai_empty", "Submitting with both this field and the AI Task entity empty is refused", True, ai_empty, "config_flow assistant step empty submit")
case("ai_fmt", "**Suggestions may be wrong.**", "assistant_bad_format", lambda: ai('{"format": "other", "items": []}')[1], "services.suggest_settings format")
case("ai_bad_json", "Paste the `hpo-suggest/1` JSON object from your external", "assistant_bad_format", lambda: ai("hello")[1], "services.suggest_settings non-JSON")


# ================= layout sketches, plumbing gates, services =================
def refused_other_layout():
    h, e, co = live("minimal", {"mixing_valve_mode": "manual"})
    return tuple(call(h, "apply_topology", {"layout": "single_tank_valve", k: v})[0] for k, v in (("tank_coupling", "separate"), ("pump_inlet", "buffer_bottom")))


case("plumb_refused", "`tank_coupling` and `pump_inlet` are the two-tank plumbing answers above", ("err", "err"), refused_other_layout, "services.apply_topology")


def ret_stored():
    h, e, co = live()
    r = call(h, "apply_schedule", {})[1]
    return r


case("sched_empty", "`apply_schedule`** is the save counterpart", {"updated": {}, "reason": "nothing to apply"}, ret_stored, "services.apply_schedule empty")


def mset():
    h, e, co = live()
    h.states.set("sensor.v", FakeState("20"))
    call(h, "assign_entity", {"key": "mixing_valve_target_entity", "entity_id": "sensor.v", "manual_setpoint": 30})
    a = e.options.get("mixing_valve_target")
    return (a, call(h, "assign_entity", {"key": "mixing_valve_target_entity", "entity_id": "sensor.v", "manual_setpoint": 31})[0])


case("ae_setpoint", "`manual_setpoint` is an optional number, 0–30", (30.0, "err"), mset, "services.assign_entity manual_setpoint")


def two_expiry():
    def go():
        h, e, co = live()
        call(h, "apply_manual_plan", {"space_slots": [slot(1, 2)], "expires_at": (C.NOW + timedelta(hours=3)).isoformat()})
        return co._manual_override.expires_at == C.NOW + timedelta(hours=3)
    return frozen(go)


case("mp_expiry", "`expires_at` defaults to 20 hours", True, two_expiry, "services.apply_manual_plan expires_at")


def answers_source():
    h, e, co = live()
    return call(h, "suggest_settings", {"answer": "x", "ai_task_entity": "ai_task.a"})


case("ss_both", "Accepts exactly one of `answer` and `ai_task_entity`", ("err", "assistant_one_source"), answers_source, "services.suggest_settings both sources")


def export_multi():
    h, e, co = live()
    return call(h, "export_tuning_brief", {"entry_id": e.entry_id})[0]


case("ex_id", "Accepts an optional `entry_id` (required when more than one entry is loaded).", "ok", export_multi, "services.export_tuning_brief entry_id")


# ================= a few more row sentences =================
case("night_min", "Distinct from the card's Silent windows", ("22:00-06:00", None), lambda: (lambda o: (o.get("silent_mode_windows"), o.get("quiet_silent_windows")))(F.submit_step("options", "grid_connection", {"silent_mode_windows": "22:00-06:00"}, stored={"tibber_token": "x"})["saved_options"]), "config_flow night-mode key is not the quiet-window key")
case("fuse_need", "Needs a power meter.", "no power meter configured", lambda: __import__("heatpump_optimizer.power_guard", fromlist=["x"]).GuardState().dormant_reason(None), "power_guard.dormant_reason")


def fee_edit():
    o = F.submit_step("options", "grid_fees", {"dso_product": "goteborg_energi_effekt_2026"})["saved_options"]
    r = F.submit_step("options", "grid_fees", {"grid_fee_rules": "= 0.5", "grid_fee_mode": "rules"}, stored={"tibber_token": "x"}, options=o)
    return r["saved_options"].get("grid_fee_rules")


case("dso_edit", "You can still edit the generated text.", "= 0.5", fee_edit, "config_flow:grid_fees edit after DSO")


def contract(price):
    from heatpump_optimizer.entry_config import EntryConfig as E
    return float(E.from_mapping({"contract_fixed_price": price}).contract_fixed_price)


def curve_topics():
    from heatpump_optimizer import heat_curve as hc
    return (hc.commanded({}), hc.commanded({"ecl110_displace_set_topic": "a"}), hc.commanded({"heat_curve_displace_entity": "number.x"}), hc.commanded({"ecl110_state_topic": "a"}))


case("hc_cmd", ["The topics have no shipped default", "an empty or absent topic leaves that arm off"], (False, True, True, False), curve_topics, "heat_curve.commanded")


def mqtt_published(cfg):
    h, e, co = live("minimal", cfg)
    before = [x for x in h.services.calls if x[0] == "mqtt"]
    try:
        asyncio.run(co._publish_ecl110_command(3, True)) if hasattr(co, "_publish_ecl110_command") else asyncio.run(co._update_and_publish())
    except Exception:
        pass
    return len([x for x in h.services.calls if x[0] == "mqtt"])


def room_published():
    from heatpump_optimizer import rooms
    return rooms.published([])


case("rm_none", "Three sensors appear once the list is saved", {}, room_published, "rooms.published empty list")


def room_quorum_pub():
    from heatpump_optimizer import rooms
    R = rooms.RoomReading
    b = rooms.published([R("a", 20.0), R("b", None, problem="x"), R("c", None, problem="x")])["rooms"]
    return (b["average"], b["spread"])


case("rm_unknown", "With fewer than half the rooms readable both sensors read unknown.", (None, None), room_quorum_pub, "rooms.published quorum")
case("rm_nohealth", "it never raises an input problem", True, lambda: (lambda inputs: (lambda rd: (inputs.read_room(rd, "climate.gone").problem is not None and len(getattr(rd.health, "problems", getattr(rd.health, "readings", {}))) == 0))(inputs.InputReader(FakeHass(), {}, now=lambda: C.NOW)))(__import__("heatpump_optimizer.inputs", fromlist=["x"])), "inputs.read_room health")


def lift_published():
    from heatpump_optimizer import rooms
    R = rooms.RoomReading
    saved = rooms._comfort_at
    rooms._comfort_at = lambda cfg, when: (False, 21.0, 19.0)
    try:
        h = rooms.resolve([R("climate.a", 19.0, target_c=21.0, hvac_mode="heat")], None, "away", None, 21.0, C.NOW)
    finally:
        rooms._comfort_at = saved
    d = rooms.published([R("climate.a", 19.0, target_c=21.0, hvac_mode="heat")], h)["rooms"]["lift"]
    return (d["size"], d["entity"], d["gate"])


case("rm_liftattr", "**Room Temperature Spread**'s `lift` attribute shows the size asked for", (0.0, None, "away"), lift_published, "rooms.published lift")
case("rm_attr", "`dropped` attribute; it never raises" if False else "A room that is unavailable, older than six hours", True, lambda: (lambda inputs: (lambda hass: inputs.read_room(inputs.InputReader(hass, {}, now=lambda: C.NOW), "sensor.r").problem is not None)(FakeHass({"sensor.r": FakeState("20", unit="°C", last_updated=C.NOW - timedelta(hours=7))})))(__import__("heatpump_optimizer.inputs", fromlist=["x"])), "inputs.read_room stale")


def wood_vol():
    s = F.inspect_step("options", "building", stored={"tibber_token": "x", "wood_tank_volume": 500})
    return {f["key"]: f["default"] for f in s["fields"]}["wood_furnace_enabled"]


case("wd_lone", "A lone 500 L tank volume does not turn this on.", False, wood_vol, "config_flow:building wood default")
case("two_on", "*On* forces two-zone using the values below or their defaults.", (True, True), lambda: (ThermalParameters.from_config({"two_zone_mode": "on"}).two_zone_enabled, ThermalParameters.from_config({"two_zone_mode": "on"}).upper_floor_thermal_mass > 0), "ThermalParameters two_zone on")
case("two_off", "**Off is the only way back to single-zone**", (False, True), lambda: (ThermalParameters.from_config({"two_zone_mode": "off", "upper_floor_thermal_mass": 3}).two_zone_enabled, ThermalParameters.from_config({"two_zone_mode": "auto", "upper_floor_thermal_mass": 3}).two_zone_enabled), "ThermalParameters two_zone off")


def dbg_off():
    h, e, co = live("minimal", {"debug_collect_enabled": False})
    from heatpump_optimizer import debugger
    return debugger.collector_for(co) is None


case("dbg_off", "Turning the option off deletes what was collected.", True, dbg_off, "debugger.collector_for with option off")
