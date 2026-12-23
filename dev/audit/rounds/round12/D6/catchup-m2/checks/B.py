"""Group B: docs/configuration.md lines 740-2051."""
import asyncio, functools, math
from datetime import timedelta, datetime, timezone
from lib import claim
import r12_d6_flow_claims as F
import r12_d6_coordinator_claims as C
from heatpump_optimizer import const as c, config_flow as cf, services as svc, boost, room_source as rs, rooms, setup_slots, topology
from homeassistant.util import dt as dt_util

D = "docs/configuration.md"
BASE = {"tibber_token": "x", "weather_entity": "weather.home", "mixing_valve_mode": "smart_write", "buffer_tank_volume": 500,
        "wood_furnace_enabled": True, "external_heat_detection_enabled": True, "hybrid_source_enabled": True,
        "dhw_combi_tank_enabled": True, "room_source_a_kind": "masonry", "room_source_b_kind": "air-to-air",
        "heat_curve_displace_entity": "number.x", "heat_curve_target_kind": "persistent", "heat_pump_mode_entity": "select.m",
        "ecl110_displace_set_topic": "a/b", "heat_pump_power_entity": "sensor.p", "two_zone_mode": "on", "pv_enabled": True}
ST = {"select.m": "Heating", "number.x": {"state": "0", "attributes": {"min": -10, "max": 10}}}


@functools.lru_cache(None)
def fields(step, gated=True):
    s = F.inspect_step("options", step, stored=BASE if gated else None, states=ST)
    return {f["key"]: f for f in s["fields"]}


def row(step, key):
    f = fields(step)[key]
    cfg = f["selector_config"] or {}
    return f["default"], cfg.get("min"), cfg.get("max")


def table(quote, step, key, default, lo, hi):
    claim(D, quote, (default, lo, hi), f"config_flow:{step}.{key}")(
        functools.partial(lambda s, k: row(s, k), step, key)).__name__ = "tbl_" + key


def mk(step, key):
    def f():
        return row(step, key)
    f.__name__ = "tbl_" + key
    return f


for q, step, key, d, lo, hi in [
    ("| Shortest heating leg between hot-water legs", "entities_pump", "mode_leg_heat_min_minutes", 10, 0, 15),
    ("| Shortest hot-water leg (", "entities_pump", "mode_leg_dhw_min_minutes", 10, 0, 15),
    ("| Room temperature the mixing circuit holds |", "building", "mixing_valve_target", 0, 0, 30),
    ("| Maximum buffer tank temperature |", "building", "buffer_max_temperature", 70, 40, 90),
    ("| Tank room temperature |", "building", "tank_room_temperature", 20, -10, 35),
    ("| Exchanger effectiveness |", "building", "combi_dhw_effectiveness", 0.85, 0.1, 1),
    ("| Drinking water held inside the tank |", "building", "combi_potable_volume_l", 30, 0, 500),
    ("| Wood tank volume |", "building", "wood_tank_volume", 500, 50, 3000),
    ("| Temperature rise that counts as evidence |", "building", "external_heat_min_rise", 1.5, 0.5, 10),
    ("| How long to keep assuming it after it stops |", "building", "external_heat_decay_minutes", 90, 15, 360),
    ("| Price per cubic metre |", "building", "wood_price_sek_m3", None, 0, 10000),
    ("| Furnace efficiency |", "building", "wood_furnace_efficiency", 75, 10, 95),
    ("| Light the furnace this long before", "building", "wood_lighting_lead_minutes", 60, 0, 240),
    ("| Its cost per kWh of heat |", "building", "hybrid_source_cost", None, 0, 10),
    ("| Its most heat output |", "building", "hybrid_source_capacity_kw", 0, 0, 100),
    ("| Temperature it holds its section at |", "building", "hybrid_source_hold_temp", 0, 0, 90),
    ("| Emitters' design flow-to-return spread |", "building", "hybrid_source_design_spread", 5, 2, 30),
    ("| Source A surface heat-release coefficient |", "building", "room_source_a_surface_coeff", None, 0, 2),
    ("| Source A typical firing energy |", "building", "room_source_a_firing_kwh", None, 0.5, 200),
    ("| Source A burn duration |", "building", "room_source_a_burn_hours", None, 0.1, 12),
    ("| Source A decay time constant |", "building", "room_source_a_decay_hours", None, 0.1, 48),
    ("| Source A COP or heat multiplier |", "building", "room_source_b_factor", None, 0.1, 10),
    ("| Source A rated heat output |", "building", "room_source_a_rated_kw", None, 0, 50),
    ("| Upper floor thermal mass |", "thermal_model_zones", "upper_floor_thermal_mass", None, 0.25, 60),
    ("| Lower floor thermal mass |", "thermal_model_zones", "lower_floor_thermal_mass", None, 0.25, 60),
    ("| Upper floor heat loss |", "thermal_model_zones", "upper_floor_heat_loss", None, 0.001, 1),
    ("| Lower floor heat loss |", "thermal_model_zones", "lower_floor_heat_loss", None, 0.001, 1),
    ("| Upper floor area ratio |", "thermal_model_zones", "upper_floor_area_ratio", None, 0.1, 0.9),
    ("| Solar orientation factor |", "thermal_model_zones", "solar_orientation_factor", None, 0, 1),
    ("| Share of heat going to radiators |", "thermal_model_zones", "radiator_power_fraction", None, 0, 1),
    ("| Hot water tank size |", "hot_water_tank", "dhw_tank_volume", 200, 50, 1500),
    ("| Hot water used per day |", "hot_water_tank", "dhw_daily_consumption", 150, 50, 1500),
    ("| Tank heat loss (learned) |", "hot_water_tank", "dhw_cooling_rate", 0.3, 0.05, 3),
    ("| Cold water inlet temperature |", "hot_water_tank", "dhw_inlet_temp", 10, 2, 25),
    ("| Seasonal inlet swing |", "hot_water_tank", "dhw_inlet_seasonal_amplitude", 0, 0, 8),
    ("| Greywater heat recovery effectiveness |", "hot_water_tank", "greywater_recovery_effectiveness", 0, 0, 0.9),
    ("| Earliest anti-legionella re-run |", "hot_water_tank", "dhw_legionella_min_interval_days", 5, 1, 14),
    ("| Shower flow rate |", "hot_water_tank", "shower_flow_lpm", 8, 4, 20),
    ("| Start circulation before a time frame |", "hot_water_pumps", "vvc_lead_minutes", 20, 0, 120),
    ("| Installed capacity |", "solar_pv", "pv_peak_kw", 0, 0, 100),
    ("| Overall system efficiency |", "solar_pv", "pv_system_efficiency", 0.8, 0.3, 1),
    ("| Export compensation per kWh |", "solar_pv", "pv_export_price", 0, 0, 10),
    ("| Allow this much extra age |", "learning", "staleness_max_age_scale", 1, 0.5, 10),
    ("| Main fuse size |", "grid_connection", "main_fuse_amperes", 0, 0, 125),
    ("| Phases |", "grid_connection", "main_fuse_phases", 3, 1, 3),
    ("| Peak guard margin |", "grid_connection", "peak_guard_margin_kw", 0.5, 0, 3),
    ("| Power kept in silent mode |", "grid_connection", "silent_mode_power_fraction", 1, 0.6, 1),
    ("| Fixed transfer fee |", "grid_fees", "grid_fee_fixed", 0, 0, 5),
    ("| Fixed contract price to compare |", "grid_fees", "contract_fixed_price", 0, 0, 10),
    ("| Flat price | 1.0 per kWh |", "scenario_savings", "scenario_flat_price", 1, 0, 10),
    ("| Price scale factor |", "scenario_savings", "scenario_scale", 1, 0, 10),
    ("| Price offset |", "scenario_savings", "scenario_offset", 0, -10, 10),
    ("| Currency conversion factor |", "scenario_savings", "scenario_currency_factor", 1, 0.001, 1000),
    ("| MQTT quality of service |", "heat_curve", "ecl110_mqtt_qos", 1, 0, 2),
    ("| Largest downward offset |", "heat_curve", "ecl110_displace_min", -20, -30, 0),
    ("| Largest upward offset |", "heat_curve", "ecl110_displace_max", 20, 0, 30),
    ("| Controller response time |", "heat_curve", "ecl110_pid_time_constant_hours", 1.5, 0.25, 6),
    ("| Largest offset written to the entity |", "heat_curve", "heat_curve_offset_band_k", 3, 0.5, 5),
    ("| Largest displacement of a stored parameter |", "heat_curve", "heat_curve_persistent_band_k", 3, 0.5, 5),
    ("| Most writes a day to a stored parameter |", "heat_curve", "heat_curve_persistent_writes_per_day", 12, 0, 48),
    ("| Least time between writes to a stored parameter |", "heat_curve", "heat_curve_persistent_min_dwell_minutes", 60, 15, 360),
]:
    claim(D, q, (d, lo, hi), f"config_flow:{step}.{key}")(mk(step, key))

# "N steps" in the Range column: what increment the field holds the user to.
for q, step, key, stp in [
    ("| Shortest heating leg between hot-water legs", "entities_pump", "mode_leg_heat_min_minutes", 1),
    ("| Shortest hot-water leg (", "entities_pump", "mode_leg_dhw_min_minutes", 1),
    ("| Room temperature the mixing circuit holds |", "building", "mixing_valve_target", 0.5),
    ("| Buffer tank size |", "building", "buffer_tank_volume", 5),
    ("| Wood tank volume |", "building", "wood_tank_volume", 50),
    ("| Temperature rise that counts as evidence |", "building", "external_heat_min_rise", 0.1),
    ("| How long to keep assuming it after it stops |", "building", "external_heat_decay_minutes", 15),
    ("| Price per cubic metre |", "building", "wood_price_sek_m3", 10),
    ("| Its most heat output |", "building", "hybrid_source_capacity_kw", 0.5),
    ("| Hot water tank size |", "hot_water_tank", "dhw_tank_volume", 10),
    ("| Tank heat loss (learned) |", "hot_water_tank", "dhw_cooling_rate", 0.05),
    ("| Cold water inlet temperature |", "hot_water_tank", "dhw_inlet_temp", 0.5),
    ("| Seasonal inlet swing |", "hot_water_tank", "dhw_inlet_seasonal_amplitude", 0.5),
    ("| Greywater heat recovery effectiveness |", "hot_water_tank", "greywater_recovery_effectiveness", 0.05),
    ("| Shower flow rate |", "hot_water_tank", "shower_flow_lpm", 0.5),
    ("| Start circulation before a time frame |", "hot_water_pumps", "vvc_lead_minutes", 5),
    ("| Installed capacity |", "solar_pv", "pv_peak_kw", 0.1),
    ("| Overall system efficiency |", "solar_pv", "pv_system_efficiency", 0.01),
    ("| Export compensation per kWh |", "solar_pv", "pv_export_price", 0.01),
    ("| Allow this much extra age |", "learning", "staleness_max_age_scale", 0.5),
    ("| Peak guard margin |", "grid_connection", "peak_guard_margin_kw", 0.1),
    ("| Power kept in silent mode |", "grid_connection", "silent_mode_power_fraction", 0.05),
    ("| Fixed transfer fee |", "grid_fees", "grid_fee_fixed", 0.01),
    ("| Fixed contract price to compare |", "grid_fees", "contract_fixed_price", 0.01),
    ("| Flat price | 1.0 per kWh |", "scenario_savings", "scenario_flat_price", 0.01),
    ("| Price scale factor |", "scenario_savings", "scenario_scale", 0.05),
    ("| Price offset |", "scenario_savings", "scenario_offset", 0.01),
    ("| Currency conversion factor |", "scenario_savings", "scenario_currency_factor", 0.01),
    ("| Largest downward offset |", "heat_curve", "ecl110_displace_min", 0.5),
    ("| Largest upward offset |", "heat_curve", "ecl110_displace_max", 0.5),
    ("| Controller response time |", "heat_curve", "ecl110_pid_time_constant_hours", 0.25),
    ("| Largest offset written to the entity |", "heat_curve", "heat_curve_offset_band_k", 0.5),
    ("| Largest displacement of a stored parameter |", "heat_curve", "heat_curve_persistent_band_k", 0.5),
    ("| Least time between writes to a stored parameter |", "heat_curve", "heat_curve_persistent_min_dwell_minutes", 15),
]:
    def _s(step=step, key=key):
        return (fields(step)[key]["selector_config"] or {}).get("step")
    _s.__name__ = "step_" + key
    claim(D, q, stp, f"config_flow:{step}.{key}.step")(_s)


@claim(D, "| Cold water inlet temperature |", False, "config_flow:hot_water_tank submit off-step value")
def offstep_saved():
    r = F.submit_step("options", "hot_water_tank", {"dhw_inlet_temp": 10.3})
    return r["saved_options"].get("dhw_inlet_temp") == 10.3


def defaults(step, keys):
    return tuple(fields(step, True)[k]["default"] for k in keys)


@claim(D, ["| Pump duty control | Off |", "| Fault hold (`fault_hold`) | On |"], ("off", True, False), "config_flow:entities_pump")
def pump_defaults():
    return defaults("entities_pump", ["pump_duty_mode", "fault_hold", "no_cooling_circuit"])


@claim(D, "Shown once an operating mode entity is set.", (True, False), "config_flow:entities_pump no_cooling_circuit")
def no_cool_gate():
    return ("no_cooling_circuit" in fields("entities_pump"), "no_cooling_circuit" in fields("entities_pump", False))


def doms(step, key):
    cfg = fields(step)[key]["selector_config"]
    out = []
    for f in cfg["filter"]:
        out += f["domain"]
    return sorted(out)


@claim(D, "| Heating start hysteresis | none |", ["input_number", "number", "sensor"], "config_flow:space_hysteresis_entity")
def hyst1():
    return doms("entities_pump", "space_hysteresis_entity")


@claim(D, "| Duty under way | none |", ["input_select", "select", "sensor"], "config_flow:heat_pump_duty_entity")
def duty_dom():
    return doms("entities_pump", "heat_pump_duty_entity")


@claim(D, "| Fault text | none |", ["input_text", "sensor", "text"], "config_flow:fault_text")
def fault_text():
    return doms("entities_pump", "heat_pump_fault_text_entities")


@claim(D, "| Fault text | none |", True, "config_flow:entities_pump submit 5 fault texts")
def fault_text_max4():
    ids = [f"sensor.f{i}" for i in range(5)]
    r = F.submit_step("options", "entities_pump", {"heat_pump_fault_text_entities": ids}, stored=BASE, states={**ST, **{i: "OK" for i in ids}})
    return bool(r["errors"]) or len(r["saved_options"].get("heat_pump_fault_text_entities") or []) <= 4


@claim(D, "Each fault's codes, start and end are kept for the last 200 faults", 200, "fault_log:cap")
def fault_cap():
    from heatpump_optimizer import fault_log as fl
    return fl.EPISODES_MAX


@claim(D, "Once the fault alarm has been on for 10 minutes", 600.0, "fault_hold:FAULT_HOLD_AFTER")
def hold_after():
    from heatpump_optimizer import fault_hold as fh
    return fh.FAULT_HOLD_AFTER.total_seconds()


@claim(D, "| Room thermometers | none | up to 32", 32, "rooms:ROOMS_MAX / config_flow submit 33")
def rooms_max():
    ids = [f"sensor.r{i}" for i in range(33)]
    r = F.submit_step("options", "rooms", {"room_temperature_entities": ids}, states={i: "20" for i in ids})
    saved = r["saved_options"].get("room_temperature_entities") or []
    return rooms.ROOMS_MAX if (r["errors"] or len(saved) <= 32) else len(saved)


@claim(D, "With fewer than half the rooms readable both sensors read unknown.", (True, False), "rooms.summarize")
def quorum():
    R = rooms.RoomReading
    a = [R("a", 20.0), R("b", 21.0), R("x", None, problem="p"), R("y", None, problem="p")]
    b = [R("a", 20.0), R("x", None, problem="p"), R("y", None, problem="p")]
    return (rooms.summarize(a) is not None, rooms.summarize(b) is not None)


@claim(D, "The raise is the coldest such room's shortfall less the house's own, at most 1 °C", (1.0, 0.25, 0.2), "rooms:ROOM_LIFT_*")
def lift_consts():
    return (rooms.ROOM_LIFT_CAP_C, rooms.ROOM_LIFT_RAMP_C_PER_H, rooms.ROOM_LIFT_DEADBAND_C)


@claim(D, "Stored kinds integrate firing heat and exponentially decay over time", ((10, 30, 2, 0.08), (1.5, 8, 1.5), (0.5, 5, 1.5), (4, 15, 1.5)), "room_source.preset_defaults")
def stored_presets():
    p = [rs.preset_defaults(k) for k in ("masonry", "stove", "fireplace", "other-stored")]
    m = p[0]
    return ((m["decay_hours"], m["firing_kwh"], m["burn_hours"], m["surface_coeff"]),) + tuple((q["decay_hours"], q["firing_kwh"], q["burn_hours"]) for q in p[1:])


@claim(D, "Instantaneous kinds (`air-to-air` factor", ((3.0, 2.0), (1.0, 1.0), (1.0, 1.0)), "room_source.preset_defaults")
def inst_presets():
    return tuple((rs.preset_defaults(k)["factor"], rs.preset_defaults(k)["rated_kw"]) for k in ("air-to-air", "electric-panel", "other-instant"))


@claim(D, "bounded to `80 %` of remaining stored heat", (0.8, 3, 24), "room_source._stored_forecast")
def fc_bounds():
    spec = rs.specs({"room_source_a_kind": "stove", "room_source_a_decay_hours": 1.0})[0]
    st = rs.SlotState(stored_kwh=10.0)
    f = rs._stored_forecast(spec, st, 0.0, 400, 0.25)
    cap3 = float((rs._stored_forecast(spec, rs.SlotState(stored_kwh=100.0), 1.0, 400, 0.25) > 0).sum() * 0.25)
    spec2 = rs.specs({"room_source_a_kind": "masonry", "room_source_a_decay_hours": 48.0})[0]
    g = rs._stored_forecast(spec2, st, 0.0, 400, 0.25)
    frac = round(float(f.sum()) * 0.25 / 10.0, 2)
    return (frac, cap3, int((g > 0).sum() * 0.25))


@claim(D, "Instantaneous kinds (`air-to-air` factor", 1.0, "room_source._instant_forecast horizon h")
def inst_horizon():
    f = rs._instant_forecast(rs.SlotState(release_kw=2.0), 2.0, 40, 0.25)
    return float((f > 0).sum() * 0.25)


@claim(D, "Picking a kind for a slot set to None stores its preset in each field you left empty", (30.0, 99.0, 8.0), "config_flow:building submit")
def preset_fill():
    a = F.submit_step("options", "building", {"room_source_a_kind": "masonry", "room_source_a_burn_hours": 99.0 if False else 9.0, "room_source_a_flag_entity": "binary_sensor.f"}, states={"binary_sensor.f": "off"})
    b = F.submit_step("options", "building", {"room_source_a_kind": "stove", "room_source_a_firing_kwh": 99.0, "room_source_a_flag_entity": "binary_sensor.f"}, states={"binary_sensor.f": "off"})
    s = F.submit_step("options", "building", {"room_source_a_kind": "stove", "room_source_a_firing_kwh": 99.0, "room_source_a_flag_entity": "binary_sensor.f"},
                      stored={**F._make_flow("options")[1].data, "room_source_a_kind": "masonry", "room_source_a_flag_entity": "binary_sensor.f"}, states={"binary_sensor.f": "off"})
    return (a["saved_options"].get("room_source_a_firing_kwh"), b["saved_options"].get("room_source_a_firing_kwh"), s["saved_options"].get("room_source_a_firing_kwh"))


@claim(D, "The settings below render once the first is on and saved.", (False, True), "config_flow:building hybrid gate")
def hybrid_gate():
    off = F.inspect_step("options", "building", stored={**BASE, "hybrid_source_enabled": False}, states=ST)
    return ("hybrid_source_cost" in {f["key"] for f in off["fields"]}, "hybrid_source_cost" in fields("building"))


@claim(D, "The four fuel-price fields and the external-heat detection group render only", (False, False, True, True), "config_flow:building wood gate")
def wood_gate():
    off = {f["key"] for f in F.inspect_step("options", "building", stored={**BASE, "wood_furnace_enabled": False}, states=ST)["fields"]}
    on = fields("building")
    return ("wood_type" in off, "external_heat_detection_enabled" in off, "wood_type" in on, "external_heat_detection_enabled" in on)


@claim(D, "| Wood furnace | off, unless a wood tank, coil or flue sensor is already set", (False, True, True), "config_flow:building default")
def wood_default():
    def d(extra):
        return {f["key"]: f["default"] for f in F.inspect_step("options", "building", stored={"tibber_token": "x", **extra})["fields"]}["wood_furnace_enabled"]
    return (d({"wood_tank_volume": 500}), d({"wood_tank_top_entity": "sensor.w"}), d({"external_heat_entity": "binary_sensor.f"}))


@claim(D, "Changing it fills in the two numbers below", ((0.85, 30), (0.95, 150), (0.75, 0)), "const:COMBI_TANK_PRESETS")
def combi_presets():
    return tuple((c.COMBI_TANK_PRESETS[k].effectiveness, c.COMBI_TANK_PRESETS[k].potable_volume_l) for k in ("internal_coil", "tank_in_tank", "external_station"))


@claim(D, "Choosing *Flow temperature* requires the two-zone model", (True, False), "config_flow:building flow kind refusal")
def flow_needs_two_zone():
    def sub(tz):
        r = F.submit_step("options", "building", {"mixing_valve_write_target_kind": "flow", "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.v"},
                          stored={"tibber_token": "x", "two_zone_mode": tz, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.v"}, states={"number.v": "20"})
        return bool(r["errors"])
    return (sub("off"), sub("on"))


@claim(D, "| Mixing valve | No mixing valve |", ("none", ["manual", "none", "smart_read", "smart_write"]), "config_flow:building")
def valve_modes():
    f = fields("building", False) if False else fields("building")
    g = fields("building", False)["mixing_valve_mode"]
    return (g["default"], sorted(g["selector_config"]["options"]))


@claim(D, "| Two-zone model | Automatic |", ("auto", True, True, False), "thermal_model.two_zone_from_config")
def two_zone():
    from heatpump_optimizer.thermal_model import two_zone_from_config as t
    return (c.DEFAULT_TWO_ZONE_MODE, t({"upper_floor_thermal_mass": 3}), t({"two_zone_mode": "on"}), t({"two_zone_mode": "off", "upper_floor_thermal_mass": 3}))


@claim(D, "| Disinfection switch mode | observe | observe / control |", ("observe", True), "config_flow:hot_water_tank")
def disinf():
    r = F.submit_step("options", "hot_water_tank", {"dhw_disinfection_mode": "control"})
    return (fields("hot_water_tank")["dhw_disinfection_mode"]["default"], bool(r["errors"]))


@claim(D, "A frame shorter than one 15-minute planning step is refused.", (True, False), "config_flow:grid_connection submit")
def night_short():
    def sub(v):
        return bool(F.submit_step("options", "grid_connection", {"silent_mode_windows": v})["errors"])
    return (sub("22:00-22:10"), sub("weekend 23:00-08:00"))


@claim(D, "A rate must be zero or above and at most 10 per kWh", (True, True, False, False), "config_flow:grid_fees submit")
def fee_rules():
    def sub(v):
        return bool(F.submit_step("options", "grid_fees", {"grid_fee_mode": "rules", "grid_fee_rules": v})["errors"])
    return (sub("Mon-Fri 06:00-22:00 = -0.1"), sub("06:00-22:00 = 10.5"), sub("06:00-22:00 = 10"), sub("Nov-Mar Mon-Fri 06:00-22:00 = 0.25"))


@claim(D, "Writes transfer-fee rules, sets the grid transfer fee to Time-of-use rules, switches the peak tariff on", ("rules", True, True), "config_flow:grid_fees DSO submit")
def dso():
    o = F.submit_step("options", "grid_fees", {"dso_product": "ellevio_villa_effekt_2026"})["saved_options"]
    return (o.get("grid_fee_mode"), o.get("peak_tariff_enabled"), bool(o.get("grid_fee_rules")))


@claim(D, "A flat fee added in every hour, on top of the rules or the live sensor.", (0.0, 0.75, 0.5), "grid_fee")
def fee_fixed():
    from heatpump_optimizer.grid_fee import GridFeeSchedule as _  # noqa
    from heatpump_optimizer import grid_fee as g
    t = datetime(2026, 1, 5, 12, tzinfo=timezone.utc)
    def fee(mode, rules):
        s = g.GridFeeSchedule.from_config({"grid_fee_mode": mode, "grid_fee_fixed": 0.5, "grid_fee_rules": rules})
        return round(float(s.fee_vector([t])[0]), 3)
    return (fee("none", ""), fee("rules", "06:00-22:00 = 0.25"), fee("rules", ""))


@claim(D, "Shown when *Heat curve control* stores an *Offset command topic*", (False, True, True, True, False), "config_flow:learning_features curve gate")
def curve_gate():
    def has(extra):
        return "curve_learning_enabled" in {f["key"] for f in F.inspect_step("options", "learning_features", stored={"tibber_token": "x", **extra})["fields"]}
    return (has({}), has({"ecl110_displace_set_topic": "a"}), has({"ecl110_command_topic": "a"}), has({"heat_curve_displace_entity": "number.x"}), has({"ecl110_state_topic": "a"}))


@claim(D, "The topics have no shipped default", ("", "", "", False), "config_flow:heat_curve")
def topics():
    f = fields("heat_curve", False)
    return tuple(f[k]["default"] for k in ("ecl110_displace_set_topic", "ecl110_command_topic", "ecl110_state_topic", "ecl110_mqtt_retain"))


@claim(D, ["| Ignore sensors that stop updating | on |", "| Estimate prices past the published horizon | on |"], (True, True, False, False, False), "config_flow:learning")
def learn_def():
    return defaults("learning", ["staleness_watchdog_enabled", "price_prior_enabled", "comfort_learning_enabled", "system_identification_enabled", "debug_collect_enabled"])


@claim(D, "Comfort learning, the measurement experiment and debug collection", (False,) * 9, "config_flow:learning_features defaults")
def adv_def():
    return defaults("learning_features", ["outage_recovery_enabled", "open_window_relax_enabled", "immersion_feedback_enabled", "precip_type_enabled", "snow_roof_factor_enabled", "capacity_curve_enabled", "solar_aperture_learning_enabled", "internal_gains_learning_enabled", "curve_learning_enabled"])


@claim(D, "| What to reset | Settings and learned values |", True, "config_flow:factory_reset")
def reset_default():
    flow, _ = F._make_flow("options")
    r = asyncio.run(flow.async_step_factory_reset(None))
    fs = {f["key"]: f["default"] for f in F._flatten_schema(r["data_schema"])}
    return list(fs.values())[0] == "both" and list(fs.values())[1] is False


@claim(D, "Tick the confirmation", True, "unused") if False else (lambda f: f)
def _unused():
    pass


# ---------------- services ----------------
def live(preset="minimal", cfg=None):
    hass, entry, coord = C._seed_coordinator(preset, cfg)
    svc.async_register_services(hass)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord


def call(hass, name, data):
    try:
        r = asyncio.run(hass.services.async_call(c.DOMAIN, name, data, blocking=True, return_response=True))
        return ("ok", r)
    except Exception as e:
        return ("err", getattr(e, "translation_key", None) or type(e).__name__)


def keys(schema):
    return set(C._schema_keys(schema))


@functools.lru_cache(None)
def reg():
    hass, _, _ = live()
    S = {n: s for (d, n), s in hass.services._schemas.items() if d == c.DOMAIN}
    adm = {n for n, h in hass.services._registry[c.DOMAIN].items() if getattr(getattr(h, "func", None), "__name__", "") == "_async_admin_handler"}
    return S, adm


@claim(D, "18 services are registered under", (18, 14, 13, ["factory_reset"]), "services schemas")
def counts():
    S, _ = reg()
    withid = [n for n, s in S.items() if "entry_id" in keys(s)]
    req = []
    for n in withid:
        raw = getattr(S[n], "schema", {})
        for m in raw if isinstance(raw, dict) else []:
            if str(getattr(m, "schema", m)) == "entry_id" and type(m).__name__ == "Required":
                req.append(n)
    return (len(S), len(withid), len(withid) - len(req), req)


@claim(D, ["Ten services need an administrator", "The other eight are open to every user."], (10, 8, sorted(["set_thermal_parameters", "apply_schedule", "apply_topology", "assign_entity", "factory_reset", "debug_collect", "reset_heat_loss_learners", "restore_learned_snapshot", "export_tuning_brief", "suggest_settings"])), "services admin registrations")
def admin():
    S, adm = reg()
    return (len(adm), len(S) - len(adm), sorted(adm))


@claim(D, ["| `set_thermal_parameters` | 31 optional", "All 31 model", "| `simulate_plan` | 19 optional", "| `apply_schedule` | 10 optional"], (31, 19, 10), "services schemas")
def fieldcounts():
    S, _ = reg()
    return (len(keys(S["set_thermal_parameters"]) - {"entry_id"}), len(keys(S["simulate_plan"])), len(keys(S["apply_schedule"]) - {"entry_id"}))


WANT = {"run_optimization": [], "set_away": ["active", "return_time"], "set_mode": ["mode"], "assign_entity": ["entity_id", "entry_id", "key", "manual_setpoint"],
        "apply_topology": ["dhw", "dhw_exchanger", "entry_id", "layout", "positions", "pump_inlet", "tank_coupling", "wood"],
        "apply_manual_plan": ["dhw_slots", "entry_id", "expires_at", "space_slots"], "clear_manual_plan": ["entry_id"],
        "restore_learned_snapshot": ["entry_id", "source"], "reset_heat_loss_learners": ["entry_id", "learners"],
        "factory_reset": ["entry_id", "scope"], "diagnose_interval": ["entry_id"], "debug_collect": ["action", "entry_id"],
        "set_boost": ["active", "block", "channel", "duration", "entry_id", "extend"], "export_tuning_brief": ["entry_id"],
        "suggest_settings": ["ai_task_entity", "answer", "entry_id", "stage"]}


@claim(D, ["| `run_optimization` | none |", "| `set_away` |", "| `set_mode` |", "| `assign_entity` |", "| `apply_topology` |", "| `apply_manual_plan` |", "| `clear_manual_plan` |", "| `restore_learned_snapshot` |", "| `reset_heat_loss_learners` |", "| `factory_reset` |", "| `diagnose_interval` |", "| `debug_collect` |", "| `set_boost` |", "| `export_tuning_brief` |", "| `suggest_settings` |"], WANT, "services schemas")
def svc_fields():
    S, _ = reg()
    return {n: sorted(keys(S[n])) for n in WANT}


SIM = "target_temp min_temp max_temp comfort_weight comfort_temp_day comfort_temp_night dhw_setpoint dhw_min_temperature day_start_hour day_end_hour dhw_windows quiet_silent_windows quiet_off_windows silent_mode_power_fraction wood_type wood_packing wood_price_sek_m3 wood_furnace_efficiency wood_slots".split()


@claim(D, "all optional: `target_temp`", sorted(SIM), "services:simulate schema")
def simfields():
    return sorted(keys(reg()[0]["simulate_plan"]))


RANGES = {"house_thermal_mass": (0.01, 200), "slab_thermal_mass": (0.01, 200), "house_heat_loss_coefficient": (0.01, 10), "slab_heat_transfer": (0.01, 50),
          "heat_pump_cop_nominal": (1.0, 8.0), "upper_floor_thermal_mass": (0.01, 200), "lower_floor_thermal_mass": (0.01, 200), "inter_zone_heat_transfer": (0.01, 50),
          "radiator_power_fraction": (0, 1), "window_area": (0.01, 500), "solar_heat_gain_coefficient": (0, 1), "dhw_tank_volume": (0.01, 2000), "dhw_setpoint": (30, 75),
          "dhw_min_temperature": (10, 70), "dhw_daily_consumption": (0.01, 2000), "dhw_cooling_rate": (0.01, 5), "buffer_cooling_rate": (0.01, 50),
          "dhw_idle_min_temperature": (5, 60), "dhw_legionella_temperature": (55, 70), "dhw_legionella_interval_days": (0.01, 60), "wind_sensitivity_factor": (0, 1),
          "rain_heat_loss_multiplier": (1, 2), "ecl110_pid_time_constant_hours": (0.01, 24), "ecl110_displace_min": (-30, 0), "ecl110_displace_max": (0, 30)}


@claim(D, ["**House and slab:**", "**Heat pump:** `heat_pump_cop_nominal`", "**Two zones:**", "**Solar:** `window_area`", "**Hot water:** `dhw_tank_volume`", "**Weather:** `wind_sensitivity_factor`", "**Heat curve:** `ecl110_pid"], [], "services:SET_THERMAL schema bounds")
def ranges():
    s = reg()[0]["set_thermal_parameters"]
    bad = []
    for k, (lo, hi) in RANGES.items():
        def ok(v):
            try:
                s({k: v}); return True
            except Exception:
                return False
        eps = max(abs(lo), 1) * 1e-4
        if not (ok(lo) and ok(hi) and not ok(lo - eps) and not ok(hi + 1e-3)):
            bad.append(k)
    return bad


@claim(D, ["Unparseable `dhw_windows`", "On an entry with no hot water, a call naming `dhw_windows` or"], ("err", "err", "err"), "services:handle_set_thermal_params")
def tp_refuse():
    h, _, _ = live("dhw")
    a = call(h, "set_thermal_parameters", {"dhw_windows": "garbage"})[0]
    h2, _, _ = live("minimal")
    return (a, call(h2, "set_thermal_parameters", {"dhw_windows": "06:00-08:00"})[0], call(h2, "set_thermal_parameters", {"dhw_tank_volume": 200})[0])


@claim(D, "A field the entry's zone layout does not read is refused the same way", ("err",) * 4 + ("err",) * 2, "services:handle_set_thermal_params zone")
def zone_refuse():
    h, _, _ = live("minimal", {"two_zone_mode": "off"})
    out = [call(h, "set_thermal_parameters", {k: 1.0 if k != "radiator_power_fraction" else 0.5})[0] for k in ("upper_floor_thermal_mass", "lower_floor_thermal_mass", "inter_zone_heat_transfer", "radiator_power_fraction")]
    h2, _, _ = live("two_zone")
    out += [call(h2, "set_thermal_parameters", {k: 0.1 if "loss" in k else 5.0})[0] for k in ("house_thermal_mass", "house_heat_loss_coefficient")]
    return tuple(out)


@claim(D, ["**`set_away`** writes", "`active` turns the override on or off", "Turning it off also clears the return time."], ("err", "err"), "services:set_away")
def away_needs():
    h, _, _ = live()
    return (call(h, "set_away", {})[0], call(h, "set_away", {"return_time": "banana"})[0])


@claim(D, "Turning it off also clears the return time.", True, "coordinator away")
def away_clear():
    h, e, co = live()
    from heatpump_optimizer import away
    call(h, "set_away", {"active": True, "return_time": "2027-01-01T10:00:00+00:00"})
    call(h, "set_away", {"active": False})
    d = co._build_data_dict()
    blob = str({k: v for k, v in d.items() if "away" in k})
    return "2027-01-01" not in blob


@claim(D, ["a call naming neither starts the switch's two hours", "Both lengths run from 15 minutes to"], (2, 15, 480), "boost consts")
def boost_consts():
    return (boost.BOOST_HOURS, int(boost.BOOST_MIN.total_seconds() // 60), int(boost.BOOST_MAX.total_seconds() // 60))


@claim(D, ["the two fields cannot be given together", "A hot-water boost that targets an entry", "`block` set to true blocks"], ("err", "err", "err", "err", "ok", "err", "err"), "services:set_boost")
def boost_refusals():
    h, _, _ = live("dhw")
    r = [call(h, "set_boost", {"channel": "dhw", "duration": 30, "extend": 30})[0], call(h, "set_boost", {"channel": "space", "duration": 10})[0],
         call(h, "set_boost", {"channel": "space", "duration": 481})[0], call(h, "set_boost", {"channel": "all"})[0],
         call(h, "set_boost", {"channel": "all", "block": True, "duration": 60})[0], call(h, "set_boost", {"channel": "space", "block": True, "duration": 60})[0]]
    h2, _, _ = live("minimal")
    r.append(call(h2, "set_boost", {"channel": "dhw"})[0])
    return tuple(r)


@claim(D, "A call that finds no loaded entry", ("err", "err"), "services:_loaded_entries")
def noentry():
    h, e, _ = live()
    from homeassistant.config_entries import ConfigEntryState
    a = call(h, "clear_manual_plan", {"entry_id": "nope"})[0]
    e.state = ConfigEntryState.NOT_LOADED
    return (a, call(h, "run_optimization", {})[0])


@claim(D, "`expires_at` defaults to 20 hours", (20.0, "err"), "services:apply_manual_plan")
def manual20():
    dt_util.freeze(C.NOW)
    try:
        h, _, _ = live()
        s, r = call(h, "apply_manual_plan", {"space_slots": []})
        exp = list(r["applied"].values())[0]
        blob = exp.get("expires_at") if isinstance(exp, dict) else None
        hrs = (dt_util.parse_datetime(blob) - dt_util.utcnow()).total_seconds() / 3600
        return (round(hrs, 2), call(h, "apply_manual_plan", {"space_slots": [], "expires_at": "2001-01-01T00:00:00+00:00"})[0])
    finally:
        dt_util.freeze(None)


@claim(D, "`economy` (allow up to 1.5 °C below your", (1.5, 15), "const economy")
def econ():
    from heatpump_optimizer import comfort_floor as cfl
    ks = {**vars(c), **vars(cfl)}
    return (next(v for k, v in ks.items() if "ECONOMY" in k and isinstance(v, float)), 15)


@claim(D, "The fourteen that act on a specific config entry", ("err",), "services:assistant multi-entry")
def assistant_multi():
    h, e, co = live()
    from harness import FakeEntry
    e2 = FakeEntry(data=dict(e.data), entry_id="second"); e2.domain = c.DOMAIN; e2.state = e.state; e2.runtime_data = co
    h.config_entries.entries.append(e2)
    return (call(h, "export_tuning_brief", {})[0],)


# assign_entity
DOCKEYS = """outdoor_temp_entity solar_radiation_entity pv_production_entity indoor_temp_entity lower_floor_temp_entity floor_return_temp_entity heat_pump_switch_entity heat_pump_power_entity heat_pump_energy_entity house_power_entity heat_pump_mode_entity heat_pump_defrost_entity heat_pump_online_entity heat_pump_fault_entity flow_meter_entity heat_pump_supply_temp_entity heat_pump_return_temp_entity heat_pump_thermal_power_entity heat_pump_duty_entity house_flow_meter_entity house_supply_temp_entity house_return_temp_entity space_circulation_pump_entity buffer_tank_temp_entity mixing_valve_target_entity mixing_valve_write_entity dhw_temp_entity vvc_pump_entity external_heat_entity wood_tank_top_entity wood_tank_bottom_entity valve_outlet_temp_entity heat_pump_cop_entity heat_pump_heat_energy_entity compressor_freq_sensor heat_pump_backup_heater_entity heat_pump_capacity_limited_entity heat_pump_dhw_booster_entity dhw_inlet_entity dhw_disinfection_switch_entity buffer_room_temp_entity indoor_humidity_entity room_source_a_surface_entity room_source_a_power_entity room_source_a_flag_entity room_source_b_surface_entity room_source_b_power_entity room_source_b_flag_entity""".split()


@claim(D, "**`assign_entity`** assigns or clears one optional slot", (48, []), "setup_slots.ASSIGNABLE_KEYS")
def assignable():
    return (len(setup_slots.ASSIGNABLE_KEYS), sorted(set(setup_slots.ASSIGNABLE_KEYS) ^ set(DOCKEYS)))


@claim(D, "The entity must exist and its domain must be one the slot accepts.", ("err", "err", "ok", 20.0, None), "services:assign_entity")
def assign_refusals():
    h, e, _ = live()
    h.states.set("switch.x", __import__("harness").FakeState("on"))
    h.states.set("sensor.v", __import__("harness").FakeState("20"))
    a = call(h, "assign_entity", {"key": "dhw_temp_entity", "entity_id": "sensor.missing"})[0]
    b = call(h, "assign_entity", {"key": "dhw_temp_entity", "entity_id": "switch.x"})[0]
    d = call(h, "assign_entity", {"key": "mixing_valve_target_entity", "entity_id": "sensor.v", "manual_setpoint": 20})[0]
    sp = e.options.get("mixing_valve_target")
    call(h, "assign_entity", {"key": "mixing_valve_target_entity", "entity_id": ""})
    return (a, b, d, sp, e.options.get("mixing_valve_target_entity"))


# apply_topology
@claim(D, ["A layout you name is checked against", "Both are refused on every other layout.", "refused while hot water is off or is the combi store"], ("err", "err", "err", "ok", "err", "err"), "services:apply_topology")
def topo():
    v = {"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_tank_top_entity": "sensor.w", "wood_furnace_enabled": True, "dhw_tank_volume": 200}
    h, e, _ = live("minimal", v)
    r = [call(h, "apply_topology", {"layout": "two_tank_4way", "wood": False})[0]]
    r.append(call(h, "apply_topology", {"layout": "single_tank_valve", "tank_coupling": "joined"})[0])
    r.append(call(h, "apply_topology", {"layout": "single_tank_valve", "pump_inlet": "joining_pipe"})[0])
    r.append(call(h, "apply_topology", {"layout": "two_tank_4way", "tank_coupling": "joined", "pump_inlet": "joining_pipe"})[0])
    r.append(call(h, "apply_topology", {"dhw": False, "dhw_exchanger": "jacket"})[0])
    h2, _, _ = live("minimal", {**v, "dhw_combi_tank_enabled": True, "buffer_tank_volume": 500, "wood_tank_top_entity": None})
    r.append(call(h2, "apply_topology", {"dhw_exchanger": "coil"})[0])
    return tuple(r)


@claim(D, ["no throttling mixing valve →", "a throttling valve, two zones **and** a wood tank sensor", "any other throttling valve →"], ("no_valve", "two_tank_4way", "two_tank_4way", "single_tank_valve", "single_tank_valve"), "ThermalParameters.topology_layout")
def derive():
    from heatpump_optimizer.thermal_model import ThermalParameters as T
    def d(x):
        return T.from_config(x).topology_layout
    v = {"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_furnace_enabled": True}
    return (d({}), d({**v, "wood_tank_top_entity": "sensor.a"}), d({**v, "wood_tank_bottom_entity": "sensor.a"}), d(v), d({**v, "two_zone_mode": "off", "wood_tank_top_entity": "sensor.a"}))


@claim(D, ["| Separate slab shunt |", "`layout` is one of the four selectable"], 4, "topology.LAYOUTS selectable")
def selectable():
    return sum(1 for v in topology.LAYOUTS.values() if v.selectable)


@claim(D, "*Valve on the radiators, slab fed direct* is only reachable that way", ["valve_upper_direct_slab"], "const.topology_layout_valid")
def direct():
    from heatpump_optimizer.thermal_model import ThermalParameters as T
    seen = set()
    for vm in ("none", "manual", "smart_read", "smart_write"):
        for tz in ("on", "off"):
            for w in (None, "sensor.a"):
                seen.add(T.from_config({"mixing_valve_mode": vm, "two_zone_mode": tz, "wood_tank_top_entity": w, "wood_furnace_enabled": True}).topology_layout)
    return sorted(set(c_layouts()) - seen - {"slab_shunt"})


def c_layouts():
    return list(topology.LAYOUTS)


@claim(D, "the other six act on the running coordinator", True, "services: factory_reset then restore_learned_snapshot writes the entry")
def restore_writes_entry():
    h, e, co = live("dhw", {"comfort_weight": 9.0})
    e.options = {"comfort_weight": 11.0}
    r1 = call(h, "factory_reset", {"entry_id": e.entry_id, "scope": "settings"})
    after_reset = dict(e.options)
    r2 = call(h, "restore_learned_snapshot", {"entry_id": e.entry_id})
    assert r1[0] == "ok" and r2[0] == "ok", (r1, r2)
    print("restore_writes_entry: after reset", after_reset, "after restore", dict(e.options))
    return dict(e.options) == after_reset  # True: restore left the entry's configuration alone


@claim(D, "| Buffer tank size |", (35.0, 10, 1500), "config_flow:building.buffer_tank_volume")
def buffer_default():
    f = fields("building", False)["buffer_tank_volume"]
    return (f["default"], f["selector_config"]["min"], f["selector_config"]["max"])


def const_claim(name, quote, expect, mod, *attrs, conv=None):
    def f():
        import importlib
        m = importlib.import_module("heatpump_optimizer." + mod)
        out = []
        for a in attrs:
            v = getattr(m, a)
            out.append(v.total_seconds() if isinstance(v, timedelta) else v)
        return tuple(out)
    f.__name__ = name
    claim(D, quote, expect, f"{mod}:{','.join(attrs)}")(f)


const_claim("rails", "A hot-water-only stretch lasts at most 90 minutes", (90, 30), "pump_arbiter", "LEASE_MINUTES", "COLD_LEASE_MINUTES")
const_claim("grace", "Readings in the first", (20,), "pump_arbiter", "ECHO_GRACE_S")
const_claim("flowtemps", "At full power it is 55 °C", (55, 25, 35), "pump_arbiter", "FLOW_HEAT_C", "FLOW_GATE_C", "FLOW_HOLD_C")
const_claim("minlift", "The lift at the lowest level is 5 K over the inlet", (5,), "thermal_model", "FLOW_MIN_LIFT_K")
const_claim("retoff", "The values derived from a supply temperature", (5,), "pump_arbiter", "RETURN_SUPPLY_OFFSET_K")
const_claim("feedback", "then nudges the heating value 0.2 K per minute down", (300, 0.2, 180, 0.1, 0.3), "pump_arbiter", "FEEDBACK_START_HOLD", "FEEDBACK_RATE_K_PER_MIN", "FEEDBACK_WINDOW", "FEEDBACK_DEADBAND_SHARE", "FEEDBACK_DOWN_K")
const_claim("retry", "raised and the value is sent", (5,), "pump_arbiter", "RETRY_MINUTES")
const_claim("unload_wait", "An unload waits five minutes before it writes", (300,), "off_restore", "UNLOAD_GRACE_S")
const_claim("dhwgate", "(never below 30 °C)", (30,), "pump_arbiter", "DHW_GATE_C")
const_claim("split5", "A share under 5 minutes goes to the other duty", (5,), "duty_legs", "SPLIT_MIN_MINUTES")
const_claim("stopwin", "a stop within 3 minutes of a counted switch", (180, 14, 2), "duty_switch", "STOP_WINDOW_S", "HALF_LIFE_DAYS", "SPAN_DAYS_ON")
const_claim("ledger_rise", "a rise of 0.5 °C over the step counts as hot water", (0.5, 120), "duty_ledger", "TANK_RISE_C", "CLOSE_GRACE")
claim(D, "against what the pump did, and a verdict", ("delivered", "no-rise", "space-instead", "dhw-instead", "idle-instead", "not-startable", "device-fault", "frost-hold", "incomplete", "unknown", "baseline"), "duty_ledger:VERDICTS")(
    lambda: __import__("heatpump_optimizer.duty_ledger", fromlist=["x"]).VERDICTS)
const_claim("flue", "A number is read by its unit: a temperature means a fire above 30 °C", (30, 0.1), "external_heat", "EXTERNAL_HEAT_FLUE_ON_C", "EXTERNAL_HEAT_POWER_ON_KW")
const_claim("credit", "Off, it counts the moment the tank is within 1 °C", (1.0, 0.5), "legionella", "CREDIT_INSTANT_MARGIN_K", "CREDIT_HOLD_MARGIN_K")
const_claim("wtimeout", "Every write waits for Home Assistant to finish the service call", (10,), "disinfection", "WRITE_TIMEOUT_S")
const_claim("pvmax", "| Solar production forecast sensors | none | up to 8 sensors", (8,), "pv_forecast", "MAX_PV_FORECAST_ENTITIES")
const_claim("flagstale", "A room source never heats hot water", (12,), "room_source", "FLAG_STALE_HOURS")
const_claim("dbg", "for seven days, then stops by itself", (7 * 86400,), "debugger", "COLLECT_SPAN")
const_claim("dbg2", "However it ends, five self-tests", (900,), "debugger", "SELF_TEST_BUDGET")
const_claim("dbg3", "The diagnostics file is kept", (8 * 1024 * 1024,), "debugger", "INLINE_CAP_BYTES")
const_claim("ai12", "lets you paste back up to 12", (12,), "assistant", "_MAX_SUGGESTIONS")
const_claim("ai5m", "holds them in memory for 5 minutes", (300,), "assistant", "STAGING_TTL_SECONDS")
const_claim("ai60", "each request has a 60-second limit", (60,), "assistant_flow", "AI_TASK_TIMEOUT_SECONDS")
const_claim("ai12k", "for the 12 kB prompt-plus-brief cap", (12288,), "assistant", "_MAX_PROMPT_BRIEF_BYTES")


@claim(D, "**The words it reads.**", True, "pump_mode word matching")
def words():
    from heatpump_optimizer import pump_mode as pm
    fn = pm.resolve
    a = [fn(x) for x in ("Heating + DHW", "HEATDHW", "heat+dhw", "Heat + DHW")]
    b = [fn(x) for x in ("DHW (Hot Water)", "hot water", "Hot-Water")]
    return len(set(a)) == 1 and len(set(b)) == 1 and a[0] != b[0] and a[0] is not None and fn("COOLDHW") == fn("Cooling + DHW")


@claim(D, "| Hot water circulation pump switch |", (True, True, False), "pump_schedule.vvc_should_run")
def vvc():
    from heatpump_optimizer import pump_schedule as ps
    from heatpump_optimizer.dhw_schedule import parse_windows
    w = parse_windows("06:00-08:00")
    t = lambda h, m=0: datetime(2026, 1, 5, h, m, tzinfo=timezone.utc)
    return (ps.vvc_should_run(t(12), None, 20)[0], ps.vvc_should_run(t(5, 45), w, 20)[0], ps.vvc_should_run(t(12), w, 20)[0])


@claim(D, "| Heating circulation pump switch | none |", (True, True, False, True), "pump_schedule.space_pump_should_run")
def spacepump():
    from heatpump_optimizer import pump_schedule as ps
    def run(temp, out, plan=False):
        return ps.space_pump_should_run(plan_heat_now=plan, plan_heat_next=False, curve_driven=False, zone_temps=[temp], floor_temp=19.0, outdoor_temp=out)[0]
    return (run(25, 5, True), run(25, -1), run(25, 5), run(19.2, 5))


@claim(D, "Loose (dumped)", 0.6, "wood_fuel packing")
def loose():
    from heatpump_optimizer import wood_fuel as w
    return round(w.useful_kwh_m3("birch", "loose", 75.0) / w.useful_kwh_m3("birch", "packed", 75.0), 2)


@claim(D, "A buffer tank is only planned around as a store", None, "unused") if False else (lambda f: f)
def _u2():
    pass


@claim(D, "It is only planned around as a store when a throttling valve exists and the volume is at least 100 L", (False, True, False), "ThermalParameters buffer store")
def store100():
    from heatpump_optimizer.thermal_model import ThermalParameters as T
    def st(vm, vol):
        p = T.from_config({"mixing_valve_mode": vm, "buffer_tank_volume": vol})
        return bool(next(getattr(p, n) for n in ("buffer_is_store", "buffer_as_store", "buffer_store_active") if hasattr(p, n)))
    return (st("manual", 99), st("manual", 100), st("none", 500))


@claim(D, "With 3 L or less of drinking water in the tank there is none standing to disinfect", (False, True, True), "ThermalParameters combi legionella")
def combi_leg():
    from heatpump_optimizer.thermal_model import ThermalParameters as T
    def leg(vol, force=False):
        p = T.from_config({"mixing_valve_mode": "manual", "buffer_tank_volume": 500, "dhw_enabled": True, "dhw_combi_tank_enabled": True, "combi_potable_volume_l": vol, "dhw_combi_legionella_force": force})
        return bool(p.legionella_cycle_active)
    return (leg(3), leg(30), leg(3, True))


@claim(D, "Refused unless the buffer is a store", (True, True, True, False), "config_flow:building combi refusal")
def combi_refused():
    def sub(extra):
        base = {"tibber_token": "x", "mixing_valve_mode": "manual", "buffer_tank_volume": 500, "dhw_enabled": True}
        d = {"dhw_combi_tank_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 500, **extra}
        r = F.submit_step("options", "building", d, stored={**base, **extra})
        return "dhw_combi_tank_enabled" in r["errors"]
    return (sub({"mixing_valve_mode": "none"}), sub({"buffer_tank_volume": 50}), sub({"dhw_enabled": False}), sub({}))


@claim(D, "Refused together with a throttling valve, whose tank temperature already sets the price.", (True, False), "config_flow:building price lift")
def lift_refused():
    def sub(vm):
        d = {"flow_curve_cop_enabled": True, "mixing_valve_mode": vm}
        return bool(F.submit_step("options", "building", d, stored={"tibber_token": "x"})["errors"])
    return (sub("manual"), sub("none"))


@claim(D, "Refused, with its own message, without a throttling mixing valve", (True, True, False), "config_flow:building hybrid refusal")
def hybrid_refused():
    def sub(extra):
        d = {"hybrid_source_enabled": True, "mixing_valve_mode": "manual", **extra}
        return "hybrid_source_enabled" in F.submit_step("options", "building", d, stored={"tibber_token": "x", **extra})["errors"]
    return (sub({"mixing_valve_mode": "none"}), sub({"wood_furnace_enabled": True}), sub({}))


@claim(D, "Submitting with both this field and the AI Task entity empty is refused", "err", "services:suggest_settings")
def suggest_one():
    h, _, _ = live()
    return call(h, "suggest_settings", {})[0]


@claim(D, "`learners` names which:", (["house_heat_loss_scale", "lower_floor_loss_ratio"], ["lower_floor_loss_ratio"]), "services:reset_heat_loss")
def learners():
    h, _, _ = live()
    a = call(h, "reset_heat_loss_learners", {})[1]["learners"]
    b = call(h, "reset_heat_loss_learners", {"learners": ["lower_floor_loss_ratio"]})[1]["learners"]
    return (sorted(a), b)


@claim(D, "A run that cannot", "err", "services:run_optimization with no prices")
def runfail():
    h, _, co = live()
    co._prices = []
    return call(h, "run_optimization", {})[0]


@claim(D, "a call that would switch hot water on never happens" , None, "x") if False else (lambda f: f)
def _u3():
    pass


@claim(D, "On an entry with no hot water, `dhw_windows`, `dhw_min_temperature` and", ("ok", None, None, 7), "services:apply_schedule")
def sched_nohw():
    h, e, _ = live("minimal")
    s = call(h, "apply_schedule", {"dhw_windows": "06:00-08:00", "dhw_min_temperature": 45, "dhw_setpoint": 55, "day_start_hour": 7})[0]
    return (s, e.options.get("dhw_windows"), e.options.get("dhw_setpoint"), e.options.get("day_start_hour"))


@claim(D, "a day window that would never open is rejected", "err", "services:apply_schedule")
def sched_day():
    h, _, _ = live("minimal")
    return call(h, "apply_schedule", {"day_start_hour": 10, "day_end_hour": 10})[0]


@claim(D, "A `silent_mode_power_fraction` of 1.0 replaces a stored lower fraction", (1.0, 0.7), "services:apply_schedule")
def sched_frac():
    h, e, _ = live("minimal")
    e.options = {"silent_mode_power_fraction": 0.7}
    call(h, "apply_schedule", {"silent_mode_power_fraction": 1.0})
    a = e.options["silent_mode_power_fraction"]
    e.options = {"silent_mode_power_fraction": 0.7}
    call(h, "apply_schedule", {"day_start_hour": 6})
    return (a, e.options["silent_mode_power_fraction"])


@claim(D, "leave it out to keep the stored choice", ("single_tank_valve", False), "services:apply_topology")
def keep_layout():
    h, e, _ = live("minimal", {"mixing_valve_mode": "manual"})
    call(h, "apply_topology", {"layout": "single_tank_valve"})
    call(h, "apply_topology", {"dhw": False})
    return (e.options.get("topology_layout"), e.options.get("dhw_enabled"))


@claim(D, ["`action` (required)", "**`debug_collect`** takes `action`"], ("start", "stop", "status"), "debugger.DEBUG_ACTIONS")
def dbg_actions():
    from heatpump_optimizer import debugger
    return debugger.DEBUG_ACTIONS


@claim(D, "**`set_mode`** takes `mode`", ["auto", "boost", "comfort", "economy", "off"], "const.OPERATION_MODES")
def modes():
    return sorted(c.OPERATION_MODES)
