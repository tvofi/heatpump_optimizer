"""D17-s1 second contexts: the documented prerequisite each option left SILENT by the first pass needs (imported by ctx.py)."""
from datetime import datetime, timedelta, timezone
def add(CTX, FIELD_CTX, FIELD_VALUE, STATE_FOR, M, MS, V, VS, W, WS, D, DS):
    def rain(co):
        for w in co._weather_forecast: w["precipitation"] = 3.0
    def due(co): co._legionella.last_cycle = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc) - timedelta(days=6, hours=20)
    def early(co): co._legionella.last_cycle = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc) - timedelta(days=5, hours=20)
    def short(co): co._prices = co._prices[:12]
    C = {
        "holcfg": {"options": {"holiday_comfort_temp_day": 18.5, "holiday_comfort_temp_night": 17.5}},
        "station": {"prep": due, "options": {**M, **V, "combi_store": "layered", "dhw_combi_tank_type": "custom", "combi_dhw_effectiveness": 0.75, "combi_potable_volume_l": 2.0}, "states": VS},
        "station0": {"prep": due, "options": {**M, **V, "combi_store": "layered", "dhw_combi_tank_type": "custom", "combi_dhw_effectiveness": 0.75, "combi_potable_volume_l": 0.0}, "states": VS},
        "wet": {"prep": rain},
        "pre": {"options": {"building_preset_enabled": True}},
        "pre2": {"options": {"building_preset_enabled": True, "two_zone_mode": "on"}},
        "pre_kinds": {"options": {"building_preset_enabled": True, "two_zone_mode": "on", "upper_emitter_kinds": ["radiators", "floor", "fan_convectors"],
                                  "lower_emitter_kinds": ["radiators", "floor", "fan_convectors"], "upper_radiators_size": 3000, "upper_floor_size": 40,
                                  "upper_fan_convectors_size": 1000, "lower_radiators_size": 3000, "lower_floor_size": 40, "lower_fan_convectors_size": 1000}},
        "nohum": {"options": {"mold_guard_enabled": True}},
        "moldlow": {"options": {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh"}, "states": {"sensor.rh": "78", "sensor.indoor": "19.6"}},
        "mold60": {"options": {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh"}, "states": {"sensor.rh": "60"}, "prep": "swing"},
        "fan": {"options": {**M, "two_zone_mode": "on", "upper_emitter_kinds": ["fan_convectors"], "lower_emitter_kinds": ["fan_convectors"]}, "states": MS},
        "a2a": {"options": {**M, "room_source_a_kind": "air-to-air", "room_source_a_power_entity": "sensor.pw_a", "room_source_b_kind": "air-to-air",
                            "room_source_b_power_entity": "sensor.pw_b"}, "states": {**MS, "sensor.pw_a": "1.0", "sensor.pw_b": "0.5"}},
        "stove0": {"options": {**M, "room_source_a_kind": "stove", "room_source_a_surface_entity": "sensor.srf", "room_source_b_kind": "stove", "room_source_b_surface_entity": "sensor.srf2"},
                   "states": {**MS, "sensor.srf": "80.0", "sensor.srf2": "80.0"}},
        "flowm": {"cycles": 3, "options": {k: v for k, v in M.items() if "thermal" not in k}, "states": MS},
        "dhwrun": {"cycles": 4, "options": M, "states": {**MS, "sensor.outdoor": "9.0"}},
        "copm": {"cycles": 3, "options": {**M, "heat_pump_cop_entity": "sensor.cop"}, "states": {**MS, "sensor.outdoor": "9.0", "sensor.cop": "3.4"}},
        "nometer": {"cycles": 2, "options": {}},
        "hzsensor": {"cycles": 3, "options": {**M, "compressor_freq_sensor": "sensor.hz", "freq_control_mode": "observe"}, "states": {**MS, "sensor.outdoor": "9.0", "sensor.hz": "50"}},
        "fuse13": {"options": {**M, "main_fuse_amperes": 13.0}, "states": {**MS, "sensor.house": "8.0"}},
        "noret": {"cycles": 2, "options": {k: v for k, v in M.items() if "return" not in k}, "states": MS},
        "bydayset": {"options": {"dhw_windows_by_day": True, "dhw_windows_thu": "10:00-12:00", "dhw_windows_fri": "10:00-12:00"}},
        "bydayfri": {"now": datetime(2026, 1, 16, 6, 0, tzinfo=timezone.utc), "options": {"dhw_windows_by_day": True}},
        "elastic": {"prep": early, "options": {**M, "dhw_legionella_min_interval_days": 5.0}, "states": MS},
        "elastic_on": {"prep": early, "options": {**M, "dhw_elastic_legionella_enabled": True}, "states": MS},
        "scaled": {"cycles": 3, "options": {**M, "scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "scaled_spot"}, "states": MS},
        "shorth": {"prep": short, "options": {"price_prior_enabled": True, "price_risk_lambda": 0.0}},
        "stale": {"options": M, "states": MS, "stale_h": 3},
        "map": {"options": {"heat_pump_cop_map": "-15, -5, 5\n35: 2.0, 2.4, 3.0\n50: 1.5, 1.8, 2.2"}},
        "feed": {"options": {"dhw_schedule_enabled": True}},
        "nodhw": {"data": {"dhw_tank_volume": 0.0}},
    }
    CTX.update(C)
    b = lambda c, fs: FIELD_CTX.update({f: c for f in fs.split()})
    b(["holcfg"], "away.holiday_calendar_entity"); b(["station", "station0"], "building.combi_potable_volume_l building.dhw_combi_legionella_force")
    b(["pre", "pre2"], " ".join("building_preset." + x for x in "building_era building_foundation building_structure heated_area_m2".split()))
    b(["pre2"], "building_preset.upper_emitter_kinds building_preset.lower_emitter_kinds")
    b(["pre_kinds"], " ".join(f"building_preset.{a}_{k}_size" for a in ("upper", "lower") for k in ("radiators", "floor", "fan_convectors")))
    b(["wet"], "building_preset.rain_heat_loss_multiplier"); b(["nohum"], "comfort.indoor_humidity_entity"); b(["moldlow"], "comfort.mold_floor_breach_margin")
    b(["mold60"], "comfort.thermal_bridge_frsi"); b(["fan"], "building.upper_fan_entity building.lower_fan_entity")
    b(["a2a"], "building.room_source_a_factor building.room_source_a_power_entity building.room_source_b_factor building.room_source_b_power_entity")
    b(["stove0"], "building.room_source_a_surface_coeff building.room_source_b_surface_coeff building.room_source_a_flag_entity building.room_source_b_flag_entity "
      "building.room_source_a_rated_kw building.room_source_b_rated_kw")
    b(["flowm"], "entities_metering.flow_meter_entity"); b(["dhwrun"], "entities_metering.heat_meter_sees_dhw")
    b(["copm"], "entities_metering.heat_pump_cop_sees_dhw entities_metering.heat_pump_cop_source")
    b(["nometer"], "entities_metering.house_flow_meter_entity"); b(["hzsensor"], "entities_metering.compressor_freq_min_hz entities_metering.compressor_freq_max_hz")
    b(["fuse13"], "grid_connection.fuse_guard_enabled"); b(["noret"], "entities_pump.heat_pump_return_temp_entity")
    b(["bydayset"], "hot_water.dhw_windows_by_day"); b(["bydayfri"], "hot_water.dhw_windows_fri hot_water.dhw_windows_sat")
    b(["elastic"], "hot_water_tank.dhw_elastic_legionella_enabled"); b(["elastic_on"], "hot_water_tank.dhw_legionella_min_interval_days")
    b(["scaled"], "scenario_savings.scenario_offset scenario_savings.scenario_scale"); b(["shorth"], "tuning.price_risk_lambda learning.price_prior_enabled")
    b(["stale"], "learning.staleness_watchdog_enabled learning.staleness_max_age_scale"); b(["map"], "thermal_model.heat_pump_cop_map_includes_defrost")
    b(["zone"], "building.mixing_valve_write_target_kind"); b(["nodhw", "base"], "quick_setup.dhw_tank")
    b(["base", "fuse"], "grid_connection.silent_mode_windows"); b(["base", "feed"], "grid_fees.grid_fee_rules")
    FIELD_VALUE.update({"thermal_model.heat_pump_cop_map": "-15, -5, 5\n35: 2.0, 2.4, 3.0\n50: 1.5, 1.8, 2.2", "comfort.target_temperature": 22.0,
                        "comfort.comfort_temp_night": 18.0, "comfort.comfort_temp_night_weekend": 18.0, "upper_emitter_kinds": [["radiators"], ["floor", "radiators"]],
                        "lower_emitter_kinds": [["radiators"], ["floor", "radiators"]], "upper_floor_size": 120, "lower_floor_size": 120,
                        "staleness_max_age_scale": 5.0, "silent_mode_windows": "05:00-12:00", "building.dhw_combi_legionella_force": True})
    STATE_FOR.update({"flow_meter_entity": "20", "house_flow_meter_entity": "20", "room_source_a_power_entity": "3.0", "room_source_b_power_entity": "3.0", "room_source_a_surface_entity": "80",
                      "room_source_b_surface_entity": "80", "holiday_calendar_entity": "on"})
