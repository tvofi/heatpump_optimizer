"""D17-s1 contexts, values and states for b_sweep.py (imported, not a harness).

A context is a house in which the option's documented prerequisites hold (strings.json).
"""
from datetime import datetime, timezone
SAT = datetime(2026, 1, 17, 6, 0, tzinfo=timezone.utc)
FRI = datetime(2026, 1, 16, 6, 0, tzinfo=timezone.utc)
SUMMER = datetime(2026, 7, 15, 6, 0, tzinfo=timezone.utc)

METER = {"heat_pump_power_entity": "sensor.pw", "heat_pump_thermal_power_entity": "sensor.th",
         "dhw_temp_entity": "sensor.dhw", "heat_pump_supply_temp_entity": "sensor.sup",
         "heat_pump_return_temp_entity": "sensor.ret", "house_power_entity": "sensor.house"}
METER_ST = {"sensor.pw": "2.0", "sensor.th": "7.0", "sensor.dhw": "42.0", "sensor.sup": "38.0",
            "sensor.ret": "32.0", "sensor.house": "3.0"}
VALVE = {"mixing_valve_mode": "manual", "mixing_valve_target": 21.0, "buffer_tank_volume": 750.0,
         "buffer_tank_temp_entity": "sensor.buf"}
VALVE_ST = {**METER_ST, "sensor.buf": "45.0"}
TWO = {"two_zone_mode": "on", "lower_floor_temp_entity": "sensor.low"}
WOOD = {**VALVE, "wood_furnace_enabled": True, "wood_tank_volume": 750.0, "wood_tank_top_entity": "sensor.wt",
        "wood_tank_bottom_entity": "sensor.wb", "wood_price_sek_m3": 900.0, "wood_type": "birch"}
WOOD_ST = {**VALVE_ST, "sensor.wt": "78.0", "sensor.wb": "60.0"}
DUTY = {**METER, "heat_pump_mode_entity": "select.mode", "pump_duty_mode": "control",
        "space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow",
        "dhw_setpoint_entity": "number.dsp", "heat_pump_switch_entity": "switch.hp"}
DUTY_ST = {**METER_ST, "select.mode": "Heating", "number.sp": "35.0", "number.dsp": "50.0", "switch.hp": "on"}
CTX = {
    "base": {},
    "meter": {"options": METER, "states": METER_ST},
    "zone": {"options": {**METER, **TWO}, "states": {**METER_ST, "sensor.low": "20.0"}},
    "valve": {"options": {**METER, **VALVE}, "states": VALVE_ST},
    "wood": {"options": {**METER, **WOOD}, "states": WOOD_ST},
    "hybrid": {"options": {**METER, **VALVE, "hybrid_source_enabled": True, "hybrid_source_cost": 0.3,
                           "hybrid_source_capacity_kw": 6.0}, "states": VALVE_ST},
    "combi": {"options": {**METER, **VALVE, "combi_store": "layered", "dhw_combi_tank_type": "custom",
                          "combi_dhw_effectiveness": 0.8, "combi_potable_volume_l": 100.0}, "states": VALVE_ST},
    "room": {"options": {**METER, "room_source_a_kind": "stove", "room_source_a_flag_entity": "binary_sensor.fire",
                         "room_source_b_kind": "stove", "room_source_b_flag_entity": "binary_sensor.fire2"},
             "states": {**METER_ST, "binary_sensor.fire": "on", "binary_sensor.fire2": "on"}},
    "duty": {"options": DUTY, "states": DUTY_ST},
    "freq": {"options": {**METER, "compressor_freq_entity": "number.hz", "compressor_freq_sensor": "sensor.hz",
                         "freq_control_mode": "control"}, "states": {**METER_ST, "number.hz": "50", "sensor.hz": "50"}},
    "tariff": {"options": {**METER, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 80.0,
                           "peak_tariff_offpeak_factor": 0.5}, "states": METER_ST},
    "tariff_sat": {"now": SAT, "options": {**METER, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 80.0,
                                           "peak_tariff_offpeak_factor": 0.0}, "states": METER_ST},
    "fuse": {"options": {**METER, "main_fuse_amperes": 16.0, "fuse_guard_enabled": True, "peak_guard_enabled": True,
                         "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 80.0,
                         "silent_mode_windows": "05:00-12:00", "silent_mode_power_fraction": 0.5},
             "states": {**METER_ST, "sensor.house": "8.0"}},
    "fee": {"options": {"grid_fee_mode": "rules", "grid_fee_rules": "06:00-22:00 = 0.60"}},
    "fee_ent": {"options": {"grid_fee_mode": "entity", "grid_fee_entity": "sensor.fee"}, "states": {"sensor.fee": "0.4"}},
    "curve": {"options": {"heat_curve_displace_entity": "number.curve"}, "states": {"number.curve": "0"}},
    "curve_p": {"options": {"heat_curve_displace_entity": "number.curve", "heat_curve_target_kind": "persistent",
                            "heat_curve_persistent_writes_per_day": 6}, "states": {"number.curve": "0"}},
    "mqtt": {"options": {"ecl110_displace_set_topic": "ecl/set", "ecl110_command_topic": "ecl/cmd"}},
    "away": {"options": {"away_presence_entity": "person.me", "away_temperature": 17.0,
                         "away_dhw_min_temperature": 30.0}, "states": {"person.me": "not_home"}},
    "weekend": {"now": SAT},
    "friday": {"now": FRI},
    "holiday": {"options": {"holiday_calendar_entity": "calendar.hol"}, "states": {"calendar.hol": "on"}},
    "byday": {"options": {"dhw_windows_by_day": True}},
    "mold": {"options": {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh"}, "states": {"sensor.rh": "72"}},
    "vvc": {"options": {"vvc_pump_entity": "switch.vvc"}, "states": {"switch.vvc": "off"}},
    "disinf": {"options": {"dhw_disinfection_mode": "control", "dhw_disinfection_switch_entity": "switch.dis"},
               "states": {"switch.dis": "off"}},
    "pv": {"now": SUMMER, "options": {"pv_enabled": True, "pv_peak_kw": 8.0, "pv_production_entity": "sensor.pv",
                                      "pv_export_price": 0.2}, "states": {"sensor.pv": "3000"}},
    "scen": {"options": {"scenario_savings_enabled": True, "scenario_source": "flat", "scenario_flat_price": 1.0}},
    "quiet": {"now": datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc), "options": METER,
              "states": {**METER_ST, "sensor.outdoor": "2.0"}},
}
_g = lambda ctxs, *fs: {f: ctxs for f in fs}
FIELD_CTX = {}
FIELD_VALUE = {
    "dhw_windows": "10:00-12:00", "holiday_dhw_windows": "10:00-12:00", "silent_mode_windows": "05:00-12:00",
    **{f"dhw_windows_{d}": "10:00-12:00" for d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun")},
    "peak_tariff_months": "Jun-Aug", "peak_tariff_hours": "07:00-09:00",
    "grid_fee_rules": "06:00-22:00 = 0.60", "ecl110_displace_set_topic": "ecl/set2",
    "ecl110_command_topic": "ecl/cmd2", "ecl110_state_topic": "ecl/state",
    "heat_pump_cop_map": "-15,35,2.0\n-5,35,2.4\n5,35,3.0\n-5,50,1.8", "zone_label": "Z",
}
STATE_FOR = {k: v for vs, ks in {
    "on": "heat_pump_backup_heater_entity heat_pump_capacity_limited_entity heat_pump_dhw_booster_entity "
          "heat_pump_defrost_entity heat_pump_fault_entity external_heat_entity holiday_calendar_entity "
          "room_source_a_flag_entity room_source_b_flag_entity",
    "off": "heat_pump_online_entity upper_fan_entity lower_fan_entity vvc_pump_entity space_circulation_pump_entity "
           "dhw_disinfection_switch_entity heat_pump_switch_entity hybrid_source_availability_entity",
    "not_home": "away_presence_entity", "Cooling": "heat_pump_mode_entity", "hot_water": "heat_pump_duty_entity",
    "E12": "heat_pump_fault_text_entities", "72": "indoor_humidity_entity", "55": "valve_outlet_temp_entity",
    "18.0": "room_temperature_entities lower_floor_temp_entity outdoor_temp_entity indoor_temp_entity buffer_room_temp_entity "
            "dhw_inlet_entity", "30.0": "floor_return_temp_entity heat_pump_return_temp_entity house_return_temp_entity",
    "50.0": "dhw_temp_entity buffer_tank_temp_entity heat_pump_supply_temp_entity house_supply_temp_entity "
            "dhw_setpoint_entity wood_tank_top_entity compressor_freq_entity compressor_freq_sensor",
    "40.0": "wood_tank_bottom_entity space_setpoint_high_limit_entity", "3.0": "heat_pump_cop_entity",
    "0.9": "grid_fee_entity hybrid_source_cost_entity pv_export_price_entity", "5.0": "space_hysteresis_entity dhw_hysteresis_entity",
}.items() for v in [vs] for k in ks.split()}

STEP_CTX = {
    "away": ["away", "base"], "building": ["valve", "meter", "base"], "building_preset": ["base", "zone"],
    "comfort": ["base", "weekend", "holiday", "mold"], "entities": ["meter", "duty", "zone", "base"],
    "entities_metering": ["meter", "base", "freq"], "entities_pump": ["meter", "duty", "base"],
    "grid": ["tariff", "tariff_sat"], "grid_connection": ["fuse", "tariff", "meter"], "grid_fees": ["fee", "base"],
    "heat_curve": ["curve", "curve_p", "mqtt"], "hot_water": ["base", "holiday", "byday"],
    "hot_water_pumps": ["vvc"], "hot_water_tank": ["base", "meter", "disinf"], "learning": ["base", "meter"],
    "learning_features": ["meter", "base", "curve"], "modbus_prefill": ["base", "meter"], "quick_setup": ["base", "wood", "zone"],
    "rooms": ["base"], "scenario_savings": ["scen"], "solar_pv": ["pv"], "thermal_model": ["base", "meter"],
    "thermal_model_zones": ["zone", "base"], "tuning": ["base", "tariff"], "assistant": ["base", "zone", "wood", "pv"],
}
def by(ctxs, fields): FIELD_CTX.update({f: ctxs for f in fields.split()})
by(["combi", "valve"], "building.combi_store building.combi_dhw_effectiveness building.combi_potable_volume_l "
   "building.dhw_combi_tank_type building.dhw_combi_legionella_force combi_dhw_effectiveness")
by(["wood"], "building.wood_furnace_efficiency building.wood_lighting_lead_minutes building.wood_packing building.wood_price_sek_m3 "
   "building.wood_tank_bottom_entity building.wood_tank_top_entity building.wood_tank_volume building.wood_type building.dhw_wood_coil_enabled "
   "building.external_heat_entity building.external_heat_decay_minutes building.external_heat_min_rise building.external_heat_detection_enabled "
   "wood_furnace_efficiency wood_lighting_lead_minutes external_heat_min_rise external_heat_decay_minutes")
by(["hybrid"], " ".join(f"building.hybrid_source_{x}" for x in "availability_entity capacity_kw cost cost_entity design_spread hold_temp owns_dhw".split()))
by(["room"], " ".join(f"building.room_source_{s}_{x}" for s in "ab" for x in
   "burn_hours decay_hours factor firing_kwh flag_entity kind power_entity rated_kw surface_coeff surface_entity zone".split()))
by(["duty"], "entities.space_setpoint_entity entities.space_setpoint_unit entities.flow_heat_c entities.flow_min_lift_k entities.space_setpoint_power_feedback "
   "entities.space_setpoint_high_limit_c entities.space_setpoint_high_limit_entity entities.space_setpoint_low_limit_entity entities.frost_hold entities.frost_hold_below_c "
   "entities_pump.dhw_hysteresis_entity entities_pump.space_hysteresis_entity entities_pump.mode_leg_dhw_min_minutes entities_pump.mode_leg_heat_min_minutes "
   "entities_pump.no_cooling_circuit entities_pump.pump_duty_mode entities_pump.heat_pump_duty_entity entities_pump.fault_hold hot_water.dhw_setpoint_entity")
by(["freq"], "entities_metering.compressor_freq_entity entities_metering.compressor_freq_sensor entities_metering.freq_control_mode "
   "entities_metering.compressor_freq_min_hz entities_metering.compressor_freq_max_hz")
by(["tariff_sat"], "grid.peak_tariff_weekdays_only grid.peak_tariff_hours")
by(["fee_ent"], "grid_fees.grid_fee_entity")
by(["mqtt"], " ".join(f"heat_curve.ecl110_{x}" for x in "command_topic displace_max displace_min displace_set_topic mqtt_qos mqtt_retain pid_time_constant_hours state_topic".split()))
by(["curve_p"], "heat_curve.heat_curve_persistent_band_k heat_curve.heat_curve_persistent_min_dwell_minutes heat_curve.heat_curve_persistent_writes_per_day")
by(["weekend"], "comfort.comfort_temp_day_weekend comfort.comfort_temp_night_weekend comfort.day_start_hour_weekend comfort.day_end_hour_weekend")
by(["holiday"], "comfort.holiday_comfort_temp_day comfort.holiday_comfort_temp_night comfort.holiday_day_start_hour comfort.holiday_day_end_hour hot_water.holiday_dhw_windows")
by(["mold"], "comfort.indoor_humidity_entity comfort.mold_floor_breach_margin comfort.mold_guard_enabled comfort.thermal_bridge_frsi")
by(["byday"], " ".join(f"hot_water.dhw_windows_{d}" for d in "mon tue wed thu fri sat sun by_day".split()))
by(["friday"], "hot_water.dhw_windows_fri hot_water.dhw_windows_sat")
by(["disinf"], "hot_water_tank.dhw_disinfection_mode hot_water_tank.dhw_disinfection_switch_entity")
by(["vvc"], "vvc_lead_minutes vvc_pump_entity")
by(["pv"], "assistant.pv_system_efficiency")

def _peaks(co):
    co._peak_tracker.month = "2026-01"; co._peak_tracker._keep_ranked([(4.0, "2026-01-03"), (3.5, "2026-01-05"), (3.0, "2026-01-08")])
def _sun(co):
    for w in co._weather_forecast:
        w["solar_irradiance"] = 600.0 if 8 <= datetime.fromisoformat(w["datetime"]).hour < 17 else 0.0
    co._solar_radiation_forecast = [w["solar_irradiance"] for w in co._weather_forecast]
CTX["tariff"]["prep"] = CTX["tariff_sat"]["prep"] = CTX["fuse"]["prep"] = _peaks
CTX["pv"]["prep"] = _sun
CTX["sunny"] = {"prep": _sun}
CTX["wear"] = {"options": {"wear_autotune_enabled": True, "compressor_rated_starts": 1000, "compressor_replacement_cost": 50000}}
by(["sunny"], "building_preset.window_area building_preset.solar_heat_gain_coefficient assistant.window_area assistant.solar_heat_gain_coefficient "
   "assistant.solar_orientation_factor thermal_model_zones.solar_orientation_factor")
by(["wear"], "tuning.compressor_rated_starts tuning.compressor_replacement_cost tuning.wear_autotune_enabled")
import ctx2
ctx2.add(CTX, FIELD_CTX, FIELD_VALUE, STATE_FOR, METER, METER_ST, VALVE, VALVE_ST, WOOD, WOOD_ST, DUTY, DUTY_ST)
CTX["silent1"] = {"options": {"silent_mode_power_fraction": 0.5}}
by(["silent1"], "grid_connection.silent_mode_windows")
CTX["fee0"] = {"options": {"grid_fee_mode": "rules", "grid_fee_rules": "06:00-22:00 = 0.10"}}
by(["fee0"], "grid_fees.grid_fee_rules")
