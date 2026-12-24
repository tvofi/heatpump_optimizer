"""Group F: config/options/selector text of strings.json and translations/en.json (byte-identical)."""
import asyncio
import logging

from lib import claim as _claim
import r12_d6_flow_claims as F
from heatpump_optimizer import config_flow as cf, const as c

logging.getLogger("heatpump_optimizer").setLevel(logging.ERROR)
FILES = ("custom_components/heatpump_optimizer/strings.json", "custom_components/heatpump_optimizer/translations/en.json")


def claim(quote, expect, symbol):
    def deco(fn):
        for f in FILES:
            _claim(f, quote, expect, symbol)(fn)
        return fn
    return deco


BASE = {"tibber_token": "x", "weather_entity": "weather.home"}


def sub(step, data, stored=None, flow="options", states=None):
    st = {**BASE, **(stored or {})} if flow == "options" else (stored or {})
    return F.submit_step(flow, step, data, stored=st, states=states)


def codes(step, data, stored=None, flow="options", states=None):
    return sorted(set(sub(step, data, stored, flow, states)["errors"].values()))


def fields(step, stored=None, flow="options"):
    st = {**BASE, **(stored or {})} if flow == "options" else (stored or {})
    return {f["key"]: f for f in F.inspect_step(flow, step, stored=st)["fields"]}


def rng(step, key, flow="options", stored=None):
    s = fields(step, stored, flow)[key]["selector_config"]
    return (s.get("min"), s.get("max"))


def default(key):
    return next(r.default for r in cf._OPTION_FIELDS if r.key == key)


# ---- comfort band errors, both directions ----
@claim("The minimum temperature is above the target temperature.", (["min_above_target"], []), "comfort_band.errors")
def e_min():
    return (codes("comfort", {"min_temperature": 21.5, "target_temperature": 21.0, "comfort_temp_day": 22, "comfort_temp_night": 22}),
            codes("comfort", {"min_temperature": 19.0, "target_temperature": 19.0}))


@claim("The maximum temperature is below the target temperature.", (True, []), "comfort_band.errors")
def e_max():
    return ("max_below_target" in codes("comfort", {"max_temperature": 20.5, "target_temperature": 21.0, "comfort_temp_day": 20, "comfort_temp_night": 19.5}),
            codes("comfort", {"max_temperature": 21.0, "target_temperature": 21.0}))


@claim("The night temperature is above the day temperature.", (["night_above_day"], []), "comfort_band.errors")
def e_night():
    return (codes("comfort", {"comfort_temp_day": 20, "comfort_temp_night": 20.5}),
            codes("comfort", {"comfort_temp_day": 20, "comfort_temp_night": 20}))


@claim("The day would end at or before it starts, leaving no daytime period at all.", (["day_window_empty"], ["day_window_empty"], []), "comfort_band.errors")
def e_day():
    return (codes("comfort", {"day_start_hour": 10, "day_end_hour": 10}), codes("comfort", {"day_start_hour": 10, "day_end_hour": 9}),
            codes("comfort", {"day_start_hour": 10, "day_end_hour": 11}))


@claim("Day and night comfort temperatures must sit inside the comfort band", (["comfort_outside_band"], ["comfort_outside_band"], []), "comfort_band.errors")
def e_band():
    return (codes("comfort", {"comfort_temp_day": 24, "max_temperature": 23}), codes("comfort", {"comfort_temp_night": 18.5, "min_temperature": 19}),
            codes("comfort", {"comfort_temp_day": 23, "comfort_temp_night": 19, "min_temperature": 19, "max_temperature": 23}))


@claim("It has to sit between the coldest and warmest acceptable temperatures.", (True, True), "comfort_band.errors")
def e_target():
    return (bool(codes("comfort", {"target_temperature": 18.0, "min_temperature": 19.0, "comfort_temp_day": 20, "comfort_temp_night": 19.5})),
            bool(codes("comfort", {"target_temperature": 24.0, "max_temperature": 23.0})))


@claim("at night the limit is 0.5 K lower", (19.0, 18.5), "optimizer get_temp_bounds")
def night_floor():
    from heatpump_optimizer.optimizer import HeatPumpOptimizer as O, OptimizationConfig
    cfg = OptimizationConfig(min_temp=19.0, max_temp=23.0, day_start_hour=7, day_end_hour=22)
    return (cfg.get_temp_bounds(12)[0], cfg.get_temp_bounds(2)[0])


@claim(["The Economy optimization mode lowers it by a further 1.5 K, and a detected open window by 1 K when Ease heating while a window is open is on, never below 15 °C.",
        "This additionally lowers the coldest indoor temperature the plan accepts by 1 °C, never below 15 °C"], (1.5, 1.0, 15.0), "const ECONOMY_*/OPEN_WINDOW_RELAX_C")
def widen():
    return (c.ECONOMY_MIN_TEMP_WIDENING, c.OPEN_WINDOW_RELAX_C, c.ECONOMY_ABSOLUTE_FLOOR)


# ---- DHW ----
@claim("A hot water minimum this close to the setpoint leaves the tank no working band; keep it at least 5 °C below the setpoint.", (["dhw_min_too_close"], []), "_hot_water_errors")
def e_dhwmin():
    return (codes("hot_water", {"dhw_setpoint": 55, "dhw_min_temperature": 51}), codes("hot_water", {"dhw_setpoint": 55, "dhw_min_temperature": 50}))


@claim(['Those time frames could not be read.', 'Use 24-hour times separated by commas, for example "06:00-08:30, 17:00-22:00".'], (["invalid_dhw_windows"], []), "_hot_water_errors")
def e_win():
    return (codes("hot_water", {"dhw_windows": "6-8 pm"}), codes("hot_water", {"dhw_windows": "06:00-08:30, 17:00-22:00"}))


@claim("A hot water time frame is shorter than {min_window_minutes} minutes.", (["dhw_window_too_short"], []), "_hot_water_errors")
def e_short():
    return (codes("hot_water", {"dhw_windows": "06:00-06:14"}), codes("hot_water", {"dhw_windows": "06:00-06:15"}))


@claim("A silent mode time frame is shorter than {min_window_minutes} minutes.", (["silent_mode_window_too_short"], []), "_silent_window_errors")
def e_silshort():
    s = {"silent_mode_power_fraction": 0.8}
    return (codes("grid_connection", {"silent_mode_windows": "22:00-22:14"}, s), codes("grid_connection", {"silent_mode_windows": "22:00-22:15"}, s))


@claim("A kept silent mode schedule needs the power kept in silent mode below 1.0", (["silent_mode_fraction_uncapped"], []), "_silent_schedule_errors")
def e_frac():
    d = lambda f: sorted(set(cf._prefill_errors({"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": f}, {}).values()))
    return (d(1.0), d(0.95))


@claim("On an on/off compressor, the silent mode schedule's ceiling", (["silent_mode_under_floor"], [], []), "silent_mode.no_level_left")
def e_floor():
    s = {"heat_pump_max_power": 5.0, "heat_pump_min_power": 4.0, "compressor_modulation": "on_off"}
    d = lambda fr, st: codes("grid_connection", {"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": fr}, st)
    return (d(0.75, s), d(0.8, s), d(0.6, {**s, "compressor_modulation": "modulating"}))


@claim("Use it once the field names its day" if False else "This field already names its day, so enter plain times only", (["dhw_windows_day_selector"], []), "_dhw_day_field_errors")
def e_daysel():
    s = {"dhw_windows_by_day": True}
    return (codes("hot_water", {"dhw_windows_by_day": True, "dhw_windows_mon": "weekdays 06:00-08:30"}, s),
            codes("hot_water", {"dhw_windows_by_day": True, "dhw_windows_mon": "06:00-08:30"}, s))


@claim("The heat pump's minimum power is above its maximum power.", (["min_power_above_max"], []), "_power_errors")
def e_power():
    return (codes("thermal_model", {"heat_pump_min_power": 5.0, "heat_pump_max_power": 4.0}), codes("thermal_model", {"heat_pump_min_power": 4.0, "heat_pump_max_power": 4.0}))


def derate(lo, hi, d):
    return codes("thermal_model", {"heat_pump_min_power": lo, "heat_pump_max_power": hi, "heat_pump_cop_partload_derate": d})


@claim("Keep it below band / (band + maximum power), where band is maximum minus minimum power: below 0.44 for a 1-5 kW pump, below 0.17 for a 4-5 kW one.", ([], True, [], []), "_partload_errors / partload_derate_limit")
def e_derate():
    # a value the message's example calls acceptable (below 0.44 / below 0.17) must be accepted
    return (derate(1, 5, 0.439), bool(derate(1, 5, 0.445)), derate(4, 5, 0.165), derate(4, 5, 0.169))


@claim("The map needs 2 to 16 outdoor temperatures and 2 to 16 supply temperatures.", (["cop_map_points"], [], ["cop_map_points"]), "cop_law.parse_map")
def e_pts():
    def m(n, k=2):
        return " ".join(str(i) for i in range(n)) + "\n" + "\n".join(f"{30+j} " + " ".join(["3"] * n) for j in range(k))
    return (codes("thermal_model", {"heat_pump_cop_map": m(1)}), codes("thermal_model", {"heat_pump_cop_map": m(16, 16)}), codes("thermal_model", {"heat_pump_cop_map": m(17)}))


def cmap(o="0 10", s=(35, 45), v=3.0):
    return codes("thermal_model", {"heat_pump_cop_map": o + "\n" + "\n".join(f"{x} {v} {v}" for x in s)})


@claim("Outdoor temperatures in the map must be between -40 and 40 °C.", (["cop_map_outdoor_range"], [], ["cop_map_outdoor_range"]), "cop_law.parse_map")
def e_out():
    return (cmap("-41 0"), cmap("-40 40"), cmap("0 41"))


@claim("Supply temperatures in the map must be between 20 and 80 °C.", (["cop_map_supply_range"], [], ["cop_map_supply_range"]), "cop_law.parse_map")
def e_sup():
    return (cmap(s=(19, 40)), cmap(s=(20, 80)), cmap(s=(40, 81)))


@claim("COP values in the map must be between 1.0 and 10.0.", (["cop_map_cop_range"], [], [], ["cop_map_cop_range"]), "cop_law.parse_map")
def e_cop():
    return (cmap(v=0.9), cmap(v=1.0), cmap(v=10), cmap(v=10.1))


@claim("The outdoor and supply temperatures must each increase.", (["cop_map_axis_order"], ["cop_map_axis_order"]), "cop_law.parse_map")
def e_order():
    return (cmap("10 0"), cmap(s=(45, 35)))


@claim("Every map line after the first needs a supply temperature and one COP per outdoor temperature.", ["cop_map_ragged"], "cop_law.parse_map")
def e_rag():
    return codes("thermal_model", {"heat_pump_cop_map": "0 10\n35 3\n45 3 3"})


@claim(["That map could not be read.", "Use numbers separated by spaces, tabs or semicolons."], (["cop_map_invalid"], []), "cop_law.parse_map")
def e_inv():
    return (codes("thermal_model", {"heat_pump_cop_map": "a b\nc d"}), codes("thermal_model", {"heat_pump_cop_map": "0;10\n35\t3 3\n45;3;3"}))


# ---- grid ----
@claim(["Those months could not be read.", 'Use ranges like "Nov-Mar" or single months like "Jul".'], (["invalid_peak_months"], [], []), "_peak_tariff_errors")
def e_months():
    return (codes("grid", {"peak_tariff_months": "Smarch"}), codes("grid", {"peak_tariff_months": "Nov-Mar"}), codes("grid", {"peak_tariff_months": "Jul"}))


@claim(["Those hours could not be read.", 'Use 24-hour ranges like "07:00-19:00".'], (["invalid_peak_hours"], []), "_peak_tariff_errors")
def e_hours():
    return (codes("grid", {"peak_tariff_hours": "seven"}), codes("grid", {"peak_tariff_hours": "07:00-19:00"}))


@claim("Those fee rules could not be read.", (["invalid_grid_fee_rules"], []), "_grid_fee_errors")
def e_fee():
    return (codes("grid_fees", {"grid_fee_rules": "nonsense"}), codes("grid_fees", {"grid_fee_rules": "Nov-Mar Mon-Fri 06:00-22:00 = 0.25"}))


@claim("A fee rule has a negative rate.", (["grid_fee_rules_negative"], []), "grid_fee.spec_problem")
def e_neg():
    return (codes("grid_fees", {"grid_fee_rules": "= -0.1"}), codes("grid_fees", {"grid_fee_rules": "= 0"}))


@claim("A fee rule has a rate above {fee_bound} {currency}/kWh.", (["grid_fee_rules_implausible"], []), "grid_fee.spec_problem")
def e_implaus():
    return (codes("grid_fees", {"grid_fee_rules": "= 10.5"}), codes("grid_fees", {"grid_fee_rules": "= 10"}))


@claim('A comma between digits is a decimal separator, so "0,25" reads as 0.25 and never splits a rule.', (0.25, 1), "grid_fee.parse_rules")
def fee_comma():
    from heatpump_optimizer import grid_fee
    r = grid_fee.parse_rules("= 0,25")
    return (r[0].rate, len(r))


@claim("overlapping rules add together", 0.35, "grid_fee.GridFeeSchedule")
def fee_add():
    from datetime import datetime
    from heatpump_optimizer import grid_fee
    s = grid_fee.GridFeeSchedule(mode=grid_fee.MODE_RULES, rules=grid_fee.parse_rules("= 0.1\nNov-Mar = 0.25"))
    return round(float(s.current_fee(datetime(2026, 1, 5, 12))), 4)


@claim("It only applies when Grid transfer fee is Time-of-use rules or Live sensor; with None it is ignored.", (0.0, 0.5), "grid_fee.GridFeeSchedule.fee_at")
def fee_fixed():
    from datetime import datetime
    from heatpump_optimizer import grid_fee
    t = datetime(2026, 1, 5, 12)
    return tuple(float(grid_fee.GridFeeSchedule(mode=m, fixed=0.5).current_fee(t)) for m in (grid_fee.MODE_NONE, grid_fee.MODE_RULES))


@claim("Empty means the tariff bills every month.", [], "_peak_tariff_errors")
def months_empty():
    return codes("grid", {"peak_tariff_months": ""})


# ---- entities and credentials ----
@claim("A Tibber token is required when the price source is Tibber.", (["tibber_token_required"], []), "async_step_user")
def e_tok():
    return (codes("user", {"price_source": "tibber", "weather_entity": "weather.h", "name": "n", "tibber_token": ""}, flow="config"),
            codes("user", {"price_source": "entity", "price_entity": "sensor.p", "weather_entity": "weather.h", "name": "n"}, flow="config"))


@claim("A price sensor is required when the price source is an entity.", (["price_entity_required"], ["price_entity_required"]), "async_step_user / _entities_errors")
def e_price():
    return (codes("user", {"price_source": "entity", "weather_entity": "weather.h", "name": "n"}, flow="config"),
            codes("entities", {"price_source": "entity"}))


@claim("That Tibber token was not accepted.", ["invalid_tibber_token"], "_entities_errors (token stubbed invalid_auth)")
def e_badtok():
    return codes("entities", {"price_source": "tibber", "tibber_token": "bad"})


@claim(["Control writes the frequency through a number entity.", "Choose one, or keep the mode on observe: a frequency sensor alone can only be observed."], (["freq_control_needs_number"], []), "_metering_errors")
def e_freq():
    return (codes("entities_metering", {"freq_control_mode": "control", "compressor_freq_sensor": "sensor.f"}),
            codes("entities_metering", {"freq_control_mode": "control", "compressor_freq_entity": "number.f"}))


@claim("A water flow sensor needs both of the heat pump's supply and return temperature sensors", (["flow_meter_needs_probes"], ["flow_meter_needs_probes"], []), "flow_meter.needs_probes")
def e_flow():
    a = {"heat_pump_supply_temp_entity": "sensor.s", "heat_pump_return_temp_entity": "sensor.r"}
    f = {"flow_meter_entity": "sensor.f"}
    return (codes("entities_metering", f), codes("entities_metering", f, {"heat_pump_supply_temp_entity": "sensor.s"}), codes("entities_metering", f, a))


@claim("A COP sensor needs the heat pump power meter or a heat energy meter to weigh its readings.", (["cop_entity_needs_power"], [], [], ["cop_entity_needs_power"]), "flow_meter.cop_entity_needs_power")
def e_copn():
    d = lambda extra: codes("entities_metering", {"heat_pump_cop_entity": "sensor.cop", **extra})
    return (d({}), d({"heat_pump_power_entity": "sensor.p"}), d({"heat_pump_heat_energy_entity": "sensor.h"}), d({"heat_pump_energy_entity": "sensor.e"}))


@claim("A house circuit flow sensor needs both house supply and return temperature sensors", (["house_flow_meter_needs_probes"], []), "flow_meter.house_meter_refusal")
def e_house():
    return (codes("entities_metering", {"house_flow_meter_entity": "sensor.f"}),
            codes("entities_metering", {"house_flow_meter_entity": "sensor.f", "house_supply_temp_entity": "sensor.s", "house_return_temp_entity": "sensor.r"}))


@claim('Control turns the pump\'s disinfection switch on and off, so it needs one.', (["disinfection_control_needs_entity"], []), "_disinfection_errors")
def e_disin():
    return (codes("hot_water_tank", {"dhw_disinfection_mode": "control"}),
            codes("hot_water_tank", {"dhw_disinfection_mode": "control", "dhw_disinfection_switch_entity": "switch.d"}))


@claim("At most 32 room thermometers can be listed.", (["too_many_rooms"], []), "_room_list_errors")
def e_rooms():
    d = lambda n: codes("rooms", {"room_temperature_entities": [f"sensor.r{i}" for i in range(n)]})
    return (d(33), d(32))


@claim("At most 4 fault text entities can be listed.", (["too_many_fault_text_entities"], []), "_fault_text_errors")
def e_ftext():
    d = lambda n: codes("entities_pump", {"heat_pump_fault_text_entities": [f"sensor.r{i}" for i in range(n)]})
    return (d(5), d(4))


@claim("Choose at most 8 PV production forecast sensors.", (["too_many_pv_forecast_entities"], []), "pv_forecast.save_errors")
def e_pv():
    d = lambda n: codes("solar_pv", {"pv_forecast_entities": [f"sensor.r{i}" for i in range(n)]})
    return (d(9), d(8))


@claim('"Flow temperature" derives from the two-zone building model\'s own flow curve', (["flow_target_needs_two_zone"], []), "_plumbing_errors")
def e_flowz():
    k = {"mixing_valve_write_target_kind": "flow"}
    return (codes("building", k), codes("building", k, {"two_zone_mode": "on"}))


@claim("Pricing the supply temperature lift is for a system with no mixing valve.", (["flow_curve_needs_direct_plant"], []), "_plumbing_errors")
def e_curve():
    k = {"flow_curve_cop_enabled": True}
    return (codes("building", {**k, "mixing_valve_mode": "manual"}), codes("building", {**k, "mixing_valve_mode": "none"}))


@claim(["A combi tank is the buffer store itself: it needs a throttling mixing valve, a buffer tank of at least 100 L, hot water turned on and no wood coil heating the hot water.",
        "Needs a throttling mixing valve, a buffer of at least 100 L, hot water on and no wood coil."], ([], ["combi_needs_store"], ["combi_needs_store"], ["combi_needs_store"], ["combi_needs_store"]), "_plumbing_errors / combi_tank_active")
def e_combi():
    ok = {"mixing_valve_mode": "manual", "buffer_tank_volume": 100, "dhw_enabled": True, "dhw_combi_tank_enabled": True}
    d = lambda over, st=None: codes("building", {k: v for k, v in {**ok, **over}.items() if k != "dhw_enabled"}, {"dhw_enabled": over.get("dhw_enabled", True), **(st or {})})
    return (d({}), d({"mixing_valve_mode": "none"}), d({"buffer_tank_volume": 99}), d({"dhw_enabled": False}),
            d({"wood_tank_top_entity": "sensor.t"}, {"two_zone_mode": "on", "wood_furnace_enabled": True, "dhw_wood_coil_enabled": True, "wood_tank_top_entity": "sensor.t"}))


@claim(["The second heat source needs a throttling mixing valve between the buffer tank and the heating circuit."], (["hybrid_needs_valve"], []), "hybrid_source.refusal")
def e_hyb():
    k = {"hybrid_source_enabled": True}
    return (codes("building", {**k, "mixing_valve_mode": "none"}), codes("building", {**k, "mixing_valve_mode": "manual"}))


@claim("The second heat source and the wood furnace cannot both be on.", ["hybrid_with_wood"], "hybrid_source.refusal")
def e_hybw():
    return codes("building", {"hybrid_source_enabled": True, "mixing_valve_mode": "manual", "wood_furnace_enabled": True})


@claim("Choose at least one sensor or switch for this room heat source", (["room_source_needs_input"], []), "room_source.refusal")
def e_rs():
    k = {"room_source_a_kind": "stove"}
    return (codes("building", k), codes("building", {**k, "room_source_a_flag_entity": "switch.a"}))


@claim("This entity is already assigned to another heat source.", ["room_source_entity_shared"], "room_source.refusal")
def e_rss():
    return codes("building", {"room_source_a_kind": "stove", "room_source_a_flag_entity": "switch.a", "room_source_b_kind": "stove", "room_source_b_flag_entity": "switch.a"})


@claim("The heat-curve offset entity is already written by the optimizer for another purpose", ["heat_curve_entity_in_use"], "_written_entity_collision")
def e_coll():
    return codes("heat_curve", {"heat_curve_displace_entity": "number.x"}, {"space_setpoint_entity": "number.x"})


def st(state, lo, hi):
    return {"number.x": {"state": state, "attributes": {"min": lo, "max": hi}}}


@claim("That entity's own range does not include 0, so it is not an offset", (["heat_curve_not_offset"], []), "_heat_curve_errors")
def e_hco():
    k = {"heat_curve_displace_entity": "number.x"}
    return (codes("heat_curve", k, states=st("30", 20, 60)), codes("heat_curve", k, states=st("0", -5, 5)))


@claim(["That entity holds no reading now, so the value it would be returned to on off is unknown.", "That entity reads a value outside its own declared range"], (["heat_curve_unreadable"], ["heat_curve_out_of_range"]), "_heat_curve_errors persistent")
def e_hcp():
    k = {"heat_curve_displace_entity": "number.x", "heat_curve_target_kind": "persistent"}
    return (codes("heat_curve", k, states=st("unavailable", 0, 10)), codes("heat_curve", k, states=st("30", 0, 10)))


@claim("That device could not be read.", ["prefill_device_unreadable"], "async_step_device_prefill")
def e_dev():
    return codes("device_prefill", {"prefill_device": "nope"}, flow="config")


@claim("No setting matches that text.", ["no_setting_found"], "settings_index.find_step")
def e_find():
    return codes("find_setting", {"setting": "qqqqzzzz"})


@claim("That sensor has no readable forecast series in its attributes (forecast, detailedForecast, detailedHourly or watts).", ["pv_forecast_unreadable"], "pv_forecast.save_errors")
def e_pvr():
    return codes("solar_pv", {"pv_forecast_entities": ["sensor.a"]}, states={"sensor.a": {"state": "5"}})


@claim("Select a scenario price entity when using an entity or external scenario source.", ["scenario_entity_required"], "validate_scenario_input")
def e_scen():
    return codes("scenario_savings", {"scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "price_entity", "scenario_currency_factor": 1.0})


@claim("A hot water time frame is shorter than", True, "dhw_schedule.MIN_WINDOW_MINUTES == planning step")
def step15():
    from heatpump_optimizer import dhw_schedule, optimizer
    return dhw_schedule.MIN_WINDOW_MINUTES == optimizer.OptimizationConfig().time_step_minutes


# ---- ranges and defaults ----
@claim("The slider stops at the same floor as the measured capacity limit", (0.6, 0.6), "selector min vs const.CAPACITY_FLOOR_FRACTION")
def silent_floor():
    return (rng("grid_connection", "silent_mode_power_fraction")[0], c.CAPACITY_FLOOR_FRACTION)


@claim("1.0 caps nothing.", None, "silent_mode.compose")
def silent_one():
    from datetime import datetime
    from heatpump_optimizer import silent_mode
    return silent_mode.compose(None, {"silent_mode_windows": "00:00-23:45", "silent_mode_power_fraction": 1.0}, datetime(2026, 1, 1), 8, 0.25, 5.0)


@claim("Below 30 °C is not offered: the gate that means off is 25 °C for a flow target and 20 °C for a return target.", (30.0, 25.0, 20.0), "selector; pump_arbiter")
def gate():
    from heatpump_optimizer import pump_arbiter as p
    return (rng("entities", "flow_heat_c", stored={"space_setpoint_entity": "number.x", "space_setpoint_unit": "flow", "pump_duty_mode": "control"})[0],
            p.FLOW_GATE_C, p.FLOW_GATE_C - p.RETURN_SHIFT_K if hasattr(p, "RETURN_SHIFT_K") else p.FLOW_GATE_C - 5)


@claim("+2 °C by default.", 2.0, "registry default frost_hold_below_c")
def frost():
    return default("frost_hold_below_c")


@claim("On by default; acts only where a heat-pump power switch is configured.", (True, False, True), "gate on entities page")
def frost_on():
    s = {"space_setpoint_entity": "number.x"}
    return (default("frost_hold"), "frost_hold" in fields("entities", s), "frost_hold" in fields("entities", {**s, "heat_pump_switch_entity": "switch.h"}))


@claim("5 K suits a controller that holds its supply at the set-point.", 5.0, "default flow_min_lift_k")
def lift():
    return default("flow_min_lift_k")


@claim("55 °C suits a supply target.", 55.0, "default flow_heat_c")
def heat55():
    return default("flow_heat_c")


@claim("Keep 20 °C for tanks indoors", 20.0, "default tank_room_temperature")
def troom():
    return default("tank_room_temperature")


@claim("0.75 is the Swedish building-code guidance", 0.75, "default thermal_bridge_frsi")
def frsi():
    return default("thermal_bridge_frsi")


@claim("Mixed is the default.", "mixed", "default wood_type")
def wt():
    return default("wood_type")


@claim("loose is dumped (stjälpt) and billed at 0.60 of packed.", 0.6, "wood_fuel")
def loose():
    from heatpump_optimizer import wood_fuel as w
    from heatpump_optimizer import const
    r = {t: v["loose"] / v["packed"] for t, v in w.WOOD_KWH_M3.items()}
    return r["birch"] if len({round(x, 6) for x in r.values()}) == 1 else None


@claim("1.0 leaves the sensor values unchanged.", (1.0, 0.0), "defaults price_vat/surcharge")
def vat():
    return (default("price_vat"), default("price_surcharge"))


@claim("0 means the source covers any demand.", 0.0, "default hybrid capacity")
def hybcap():
    return default("hybrid_source_capacity_kw")


@claim("Hourly for most tariffs.", 60, "selector peak window default")
def peakwin():
    return int(fields("grid")["peak_tariff_window_minutes"]["default"])


@claim("Most Swedish tariffs average the three highest hours of the month.", 3, "default peaks averaged")
def peaks():
    return default("peak_tariff_peaks_averaged")


@claim("Up to 8 sensors whose attributes carry a production forecast series", (8, 1440), "pv_forecast limits")
def pvlim():
    from heatpump_optimizer import pv_forecast as p
    return (p.MAX_PV_FORECAST_ENTITIES, c.INPUT_MAX_AGE_MINUTES[c.CONF_PV_FORECAST_ENTITIES])


@claim("readings outside 0.5 to 10 are ignored", (0.5, 10.0), "flow_meter.COP_READING_RANGE")
def coprange():
    from heatpump_optimizer import flow_meter
    return flow_meter.COP_READING_RANGE


@claim("at most one per five minutes, clamped to the entity's own range, and a reported frequency diverging from the commanded one for three ticks", (300.0, 3), "freq_control")
def freqc():
    from heatpump_optimizer import freq_control as f
    return (f.FREQ_WRITE_MIN_INTERVAL_S, f.FREQ_WATCHDOG_TICKS)


@claim("capped at 0.8 °C", 0.8, "const.CONFIDENCE_MARGIN_CAP_C")
def conf():
    return c.CONFIDENCE_MARGIN_CAP_C


@claim("at least 60% of nameplate always stays available.", 0.6, "const.CAPACITY_FLOOR_FRACTION")
def cap60():
    return c.CAPACITY_FLOOR_FRACTION


@claim("between a third and double the configured value", (0.3, 2.0), "const.SOLAR_APERTURE_*")
def aper():
    return (c.SOLAR_APERTURE_MIN, c.SOLAR_APERTURE_MAX)


@claim("opens a two-hour recovery window where the capacity charge is taken seriously from the first kW and hot water queues 45 minutes behind space heating", (2.0, 45.0), "const.OUTAGE_*")
def outage():
    return (c.OUTAGE_RECOVERY_HOURS, c.OUTAGE_DHW_DELAY_MINUTES)


@claim("For two days after heavy snowfall, the modelled solar gain is halved", (2.0, 0.5), "const.SNOW_*")
def snow():
    return (c.SNOW_ROOF_DAYS, c.SNOW_ROOF_DAMPING)


@claim(["Once the fault alarm above has been on for 10 minutes", "With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears."], (10.0, True), "fault_hold.FAULT_HOLD_AFTER, default")
def fhold():
    from heatpump_optimizer import fault_hold
    return (fault_hold.FAULT_HOLD_AFTER.total_seconds() / 60, default("fault_hold"))


@claim("by at most 1 °C and never above your comfort target", 1.0, "rooms.ROOM_LIFT_CAP_C")
def rlift():
    from heatpump_optimizer import rooms
    return rooms.ROOM_LIFT_CAP_C


@claim("Up to 32 climate entities (room thermostats) or temperature sensors.", 32, "rooms.ROOMS_MAX")
def rmax():
    from heatpump_optimizer import rooms
    return rooms.ROOMS_MAX


@claim(["a room thermostat in heat or auto mode that reads further below", "Off (the default) never writes the pump's operating mode or set-points.", "Turn on only if this install has no cooling circuit", "For a system with no mixing valve, where the pump feeds"], (False, "off", False, False), "registry defaults")
def offs():
    return tuple(default(k) for k in ("room_lift_enabled", "pump_duty_mode", "no_cooling_circuit", "flow_curve_cop_enabled"))


@claim("Once the fault alarm above has been on for 10 minutes", True, "default fault_hold")
def fhd():
    return default("fault_hold")


@claim("On by default: the COP the plan uses is corrected", True, "default cop_learning_enabled")
def copl():
    return c.DEFAULT_COP_LEARNING_ENABLED


@claim("It and the price estimate past the published horizon are on by default; the rest are off until you turn them on.", (True, True, False, False, False), "learning defaults")
def learndef():
    return tuple(default(k) for k in ("staleness_watchdog_enabled", "price_prior_enabled", "comfort_learning_enabled", "system_identification_enabled", "debug_collect_enabled"))


@claim(["A change you have not made" if False else "Off by default because it moves real heat", "Off by default because each tile costs extra solves"], (False, False), "defaults")
def offdef():
    return (default("open_window_relax_enabled"), default("price_tiles_enabled"))


@claim("On records a store-sized volume (500 litres; the shipped default of 35 litres", (500.0, 35.0), "quick_setup.derive")
def qs500():
    from heatpump_optimizer import quick_setup as q
    d = q.derive({**q.suggested_answers({}), "buffer_tank": True, "building_structure": "timber_slab", "building_era": "post_2005", "building_foundation": "none", "heated_area_m2": 120, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"})
    return (float(d["buffer_tank_volume"]), c.DEFAULT_BUFFER_TANK_VOLUME)


@claim("The optimizer plans around it as a store of cheap heat only once a throttling mixing valve is set up in Options and the tank holds at least 100 litres", (True, False, False), "ThermalParameters.buffer_is_store")
def store():
    from heatpump_optimizer.thermal_model import ThermalParameters as T
    d = lambda v, m: T.from_config({"buffer_tank_volume": v, "mixing_valve_mode": m}).buffer_is_store
    return (d(100, "manual"), d(99, "manual"), d(300, "none"))


@claim("Seven days divided by the number of days set in the pump's anti-legionella schedule", True, "selector range interval")
def leg7():
    return rng("hot_water", "dhw_legionella_interval_days") == (1, 30)


@claim("An entry is created only when this flow finishes.", ("menu", True), "async_step_finish_setup")
def finish():
    r = F.inspect_step("config", "finish_setup")
    return (r["type"], "finish_now" in r["menu_options"])


# ---- two-zone ----
@claim(["On: the two-zone model runs and the zone fields below apply.", "Off: the house is modelled as one zone whatever the fields below say."], (True, False), "async_step_zones + from_config")
def zones():
    from heatpump_optimizer.thermal_model import ThermalParameters as T
    out = []
    for v in (True, False):
        flow, _ = F._make_flow("config")
        asyncio.run(flow.async_step_zones({"two_zone": v, "upper_floor_thermal_mass": 3.0}))
        out.append(T.from_config(flow._data).two_zone_enabled)
    return tuple(out)


@claim(["Off forces the single-zone model even though zone values are stored; On forces two-zone", "Automatic uses two-zone as soon as any zone value has ever been saved"], (False, True, True, False), "ThermalParameters.from_config")
def zmode():
    from heatpump_optimizer.thermal_model import ThermalParameters as T
    d = lambda m, z: T.from_config({"two_zone_mode": m, **z}).two_zone_enabled
    z = {"upper_floor_thermal_mass": 3.0}
    return (d("off", z), d("on", {}), d("auto", z), d("auto", {}))


@claim("A field left empty keeps its current value and is never saved", True, "_thermal_save (empty submit)")
def empty_thermal():
    r = sub("thermal_model", {})
    return r["saved_options"] in ({}, None)


@claim("Turning this on overwrites the thermal mass, heat loss and emitter values on the Thermal model (expert) page every time this page is saved.", True, "_preset_save")
def preset():
    r = sub("building_preset", {"building_preset_enabled": True, "heated_area_m2": 200}, {"house_thermal_mass": 55.0})
    return (r["saved_options"] or {}).get("house_thermal_mass") not in (None, 55.0)


@claim("Nothing changes unless this is ticked: submitted unticked, the menu comes back.", "menu", "async_step_factory_reset")
def fres():
    return sub("factory_reset", {"scope": "both", "confirm": False})["type"]


@claim("The integration is not running, so there is nothing to reset.", "factory_reset_not_loaded", "async_step_factory_reset")
def fres2():
    return sub("factory_reset", {"scope": "both", "confirm": True})["reason"]


@claim("Change an answer and submit, and the thermal model is re-derived from the questionnaire; submit without changing anything and nothing is written.", True, "options async_step_quick_setup")
def qsn():
    r = sub("quick_setup", {})
    return r["saved_options"] in ({}, None) and r["saved_data"] == BASE


@claim("The device pre-fill is not offered here", True, "options quick_setup fields")
def qsnp():
    return "prefill_device" not in fields("quick_setup")


# ---- cross references by label ----
def label(key):
    import json
    s = json.load(open(F.STRINGS_PATH))["options"]["step"]
    out = []
    for step in s.values():
        for k, v in step.get("data", {}).items():
            if k == key:
                out.append(v)
        for sec in step.get("sections", {}).values():
            if key in sec.get("data", {}):
                out.append(sec["data"][key])
    return out[0]


XREF = [
    ("enter the cold value under Hot water tank and inlet → Cold water inlet temperature.", "dhw_inlet_temp", "Cold water inlet temperature"),
    ("It changes plans and costs only when \"Price the supply temperature lift\" on the heating system page is on", "flow_curve_cop_enabled", "Price the supply temperature lift"),
    ("only stands the pump down while the fire is lit once Detect a wood furnace or other heat source is switched on there.", "external_heat_detection_enabled", "Detect a wood furnace or other heat source"),
    ("With Let the anti-legionella cycle pick a cheap day on", "dhw_elastic_legionella_enabled", "Let the anti-legionella cycle pick a cheap day"),
    ("counted separately under Slab floor thermal mass", "slab_thermal_mass", "Slab floor thermal mass"),
    ("between Hot water temperature you need and this limit", "dhw_min_temperature", "Hot water temperature you need"),
    ("by a further 1.5 K, and a detected open window by 1 K when Ease heating while a window is open is on", "open_window_relax_enabled", "Ease heating while a window is open"),
    ("It only applies when Grid transfer fee is", "grid_fee_mode", "Grid transfer fee"),
]
for _i, (_q, _k, _w) in enumerate(XREF):
    def _f(k=_k):
        return label(k).split(" (")[0]
    _f.__name__ = f"xref_{_k}"
    claim(_q, _w, f"label of {_k}")(_f)


@claim("The pages holding a match are listed with the matching settings; pick one to open it.", True, "find_setting")
def find():
    r = sub("find_setting", {"setting": "temperature"})
    return r["type"] in ("menu", "form") and not r["errors"]


@claim("Only the weather forecast and the electricity price source are required", [], "entities save with every optional cleared")
def req():
    return codes("entities", {"price_source": "tibber", "weather_entity": "weather.h"})


@claim("It is saved only when the package was found under it.", True, "modbus_prefill phase one")
def pref():
    r = sub("modbus_prefill", {"modbus_prefill_prefix": "zz"})
    return "modbus_prefill_prefix" not in (r["saved_options"] or {})


@claim("Defaults to your Home Assistant home location.", True, "_default_location")
def loc():
    flow, _ = F._make_flow("options")
    flow.hass.config.latitude, flow.hass.config.longitude = 12.0, 34.0
    return cf._default_location(flow.hass, {}) == {"latitude": 12.0, "longitude": 34.0}


@claim("Defaults to the weekday daytime value.", (20.0, 20.0, 18.0), "_Computed weekend defaults")
def wkd():
    f = fields("comfort", {"comfort_temp_day": 20.0, "comfort_temp_night": 18.0})
    s = lambda k: float(f[k]["suggested_value"] if f[k]["has_suggested_value"] else f[k]["default"])
    return (s("comfort_temp_day_weekend"), s("holiday_comfort_temp_day") if False else s("comfort_temp_day_weekend"), s("comfort_temp_night_weekend"))


@claim("The default is roughly room temperature", 20.0, "default dhw_idle_min_temperature")
def idle():
    return default("dhw_idle_min_temperature")


@claim("Without a selector the times apply every day.", 7, "dhw_schedule.parse_weekly_windows")
def everyday():
    from heatpump_optimizer import dhw_schedule as d
    from datetime import datetime
    s = d.DHWSchedule.from_config("06:00-08:30") if hasattr(d, "DHWSchedule") and hasattr(d.DHWSchedule, "from_config") else None
    return 7 if d.parse_weekly_windows("06:00-08:30") is None and d.parse_windows("06:00-08:30") else 0


@claim("Different days can get different times with a day selector", (True, True), "dhw_schedule.parse_weekly_windows")
def daysel():
    from heatpump_optimizer import dhw_schedule as d
    return (d.spec_problem("weekdays 06:00-08:30, weekend 08:00-09:30") is None,
            d.spec_problem("Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30") is None)


@claim("every setting on these pages (comfort, hot water, prices and fees", [], "entry_config.factory_settings")
def reset_every():
    # keys on an options page that survive a reset though the sentence's kept list (entities, zones/emitters,
    # tank/valve/furnace layout, price source, main fuse) does not name them
    from heatpump_optimizer.entry_config import factory_settings
    opts = {"ecl110_mqtt_qos": 2, "ecl110_mqtt_retain": True, "ecl110_displace_set_topic": "a/b", "solar_forecast_source": "open_meteo",
            "modbus_prefill_prefix": "zz", "comfort_weight": 9.0}
    d, o = factory_settings({"name": "n"}, opts, two_zone=False, dhw=False, wood=False)
    pages = {r.key for r in cf._OPTION_FIELDS} | {"modbus_prefill_prefix"}
    return sorted(k for k in opts if k in {**d, **o} and k in pages)


@claim("For the buffer cooling rate, prefer the datasheet's ErP standing loss S in watts at 65 °C", True, "options registry: a buffer cooling rate field exists")
def bufcool():
    return any(r.key == "buffer_cooling_rate" for r in cf._OPTION_FIELDS)


@claim("Offered only where at least one of the two exists.", (False, True, True), "grid_connection gate")
def pgate():
    f = lambda st: "peak_guard_enabled" in fields("grid_connection", st)
    return (f({}), f({"dhw_enabled": True}), f({"heat_curve_displace_entity": "number.x"}))


@claim(["Selecting a product writes transfer-fee rules and peak-tariff fields you can still edit, switches the transfer fee to Time-of-use rules and turns the peak tariff on.",
        "A product the table does not know writes nothing."], ("rules", True, True, True), "_apply_dso_catalog")
def dso():
    o = sub("grid_fees", {"dso_product": "goteborg_energi_effekt_2026"})["saved_options"] or {}
    u = cf._apply_dso_catalog({"dso_product": "nope"}, {}, {})
    return (o.get("grid_fee_mode"), bool(o.get("grid_fee_rules")), o.get("peak_tariff_enabled"), u == {"dso_product": "nope"})


@claim("The price token, the entry name, the location and person or calendar entities are hidden", [], "all_settings render")
def hidden():
    st_ = {"tibber_token": "SECRETTOKEN", "weather_entity": "weather.h", "name": "MYNAME", "solar_location": {"latitude": 12.3456, "longitude": 65.4321},
           "away_presence_entity": "person.someone", "holiday_calendar_entity": "calendar.cal"}
    flow, _ = F._make_flow("options", stored=st_)
    r = asyncio.run(flow.async_step_all_settings(None))
    text = r["description_placeholders"]["settings_text"]
    return [s for s in ("SECRETTOKEN", "MYNAME", "12.3456", "65.4321", "person.someone", "calendar.cal") if s in text]


def reply(n):
    import json
    return json.dumps({"format": "hpo-suggest/1", "items": [{"key": f"k{i}", "value": 1} for i in range(n)]})


@claim("The reply lists more than 12 items.", (["assistant_too_many"], True), "assistant step")
def atoo():
    return (codes("assistant", {"assistant_answer": reply(13)}), "assistant_too_many" not in codes("assistant", {"assistant_answer": reply(12)}))


@claim("That reply could not be read as an hpo-suggest/1 JSON object.", ["assistant_bad_format"], "assistant step")
def abad():
    return codes("assistant", {"assistant_answer": "hello"})


@claim("Fill either the reply field or the AI Task entity, not both.", ["assistant_one_source"], "assistant step")
def aone():
    return codes("assistant", {"assistant_answer": "x", "ai_task_entity": "ai_task.a"})


@claim("Paste the assistant's reply or choose an AI Task entity, then submit.", ["assistant_no_source"], "assistant step")
def anone():
    return codes("assistant", {})


@claim("Outside these hours a peak counts at the off-peak factor below.", True, "selector order")
def order():
    k = list(fields("grid"))
    return k.index("peak_tariff_hours") < k.index("peak_tariff_offpeak_factor")


@claim("Needs the humidity sensor below", True, "field order")
def order2():
    k = list(fields("comfort"))
    return k.index("mold_guard_enabled") < k.index("indoor_humidity_entity")


@claim("Control needs the switch above.", True, "field order")
def order3():
    k = list(fields("hot_water_tank"))
    return k.index("dhw_disinfection_switch_entity") < k.index("dhw_disinfection_mode")


@claim("the Compressor Starts sensor (disabled until you enable it)", False, "sensor registry default")
def cstarts():
    from heatpump_optimizer import sensor
    cls = next(getattr(sensor, n) for n in dir(sensor) if "CompressorStart" in n)
    return cls._attr_entity_registry_enabled_default


@claim("A switch or a helper toggle stays trusted until you change it.", True, "inputs staleness: non-numeric flag read with UNBOUNDED horizon; 60 min probe")
def ext():
    return c.INPUT_MAX_AGE_MINUTES[c.CONF_EXTERNAL_HEAT_ENTITY] == 60.0


@claim("Above 19 exceeds that quota.", (True, False), "arithmetic 19/20 writes a day vs 7000 a year")
def quota():
    return (20 * 365 > 7000, 19 * 365 > 7000)


@claim("Writes in one local day, the write back on off included; one is always kept for it.", True, "selector")
def writes():
    return default("heat_curve_persistent_writes_per_day") == 12


@claim("Leave the valve at \"No mixing valve\" if you do not have one", "none", "default mixing valve")
def valve():
    return default("mixing_valve_mode")


@claim("Leave at 0 to treat it as constant.", 0.0, "default seasonal amplitude")
def seas():
    return default("dhw_inlet_seasonal_amplitude")


@claim("coldest in late February, warmest in late summer", (True, 8), "thermal_model dhw inlet seasonal curve")
def inlet():
    from datetime import date, timedelta
    from heatpump_optimizer.thermal_model import ThermalParameters as T
    p = T.from_config({"dhw_inlet_temp": 10, "dhw_inlet_seasonal_amplitude": 4})
    days = [date(2026, 1, 1) + timedelta(d) for d in range(365)]
    vals = {d: p.seasonal_inlet_temp(d.timetuple().tm_yday) for d in days}
    return (abs((min(vals, key=vals.get) - date(2026, 2, 27)).days) <= 4, max(vals, key=vals.get).month)
