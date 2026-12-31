G = lambda i: {"group_id": i, "label": i, "thermal_mass_kwh_per_k": 6.5, "ua_share": .5, "emitter_share": .5, "solar_share": .5, "area_share": .5}
P = lambda kw, l, **k: {"heat_pump_max_power": kw, "dhw_tank_volume": l, **k}
COMBI = lambda kind, kw, l, b, **k: P(kw, l, combi_store=kind, mixing_valve_mode="manual", **k, buffer_tank_volume=b, buffer_tank_temp_entity="sensor.buffer")
CASES = {
 "sep_weak": {"data": P(1.5, 300.0)}, "sep_mid": {"data": P(3.0, 200.0)}, "sep_strong": {"data": P(6.0, 200.0)}, "sep_1kw_500": {"data": P(1.0, 500.0), "lead": 14.0},
 "present": {"data": P(1.5, 300.0), "present": True, "tank": 50.0}, "warm_tank": {"data": P(1.5, 300.0), "tank": 50.0}, "no_dhw": {"data": {"dhw_enabled": False, "heat_pump_max_power": 2.0}},
 "slow_real": {"data": P(1.5, 300.0), "eff": 0.75}, "fast_real": {"data": P(1.5, 300.0), "eff": 1.3},
 "cold_day": {"data": P(2.0, 300.0), "room": 17.0, "out": -8.0, "lead": 14.0}, "cold_day_weak": {"data": P(1.5, 300.0), "room": 20.8, "out": -10.0, "lead": 14.0}, "cool_shared": {"data": P(2.0, 300.0), "room": 20.9, "out": 5.0},
 "layered_small": {"data": COMBI("layered", 2.0, 120.0, 150.0)}, "layered_weak": {"data": COMBI("layered", 1.5, 200.0, 300.0)}, "uniform": {"data": COMBI("uniform", 2.0, 200.0, 300.0)},
 "tank_in_tank": {"data": COMBI("tank_in_tank", 2.0, 200.0, 300.0)}, "unasked": {"data": COMBI("unasked", 2.0, 200.0, 300.0)}, "layered_cold": {"data": COMBI("layered", 2.0, 120.0, 150.0), "room": 18.0, "out": -5.0, "lead": 14.0},
 "wood_coil": {"data": P(1.5, 300.0, wood_furnace_enabled=True, wood_tank_top_entity="sensor.wood", dhw_wood_coil_enabled=True, wood_tank_volume=500.0)},
 "two_zone": {"data": P(1.5, 300.0, two_zone_mode="on", lower_floor_temp_entity="sensor.lower")}, "groups": {"data": P(1.5, 300.0, zone_groups=[G("a"), G("b")])},
 "ret_past": {"data": P(1.5, 300.0), "late": 2.0, "lead": 4.0}, "ret_now": {"data": P(1.5, 300.0), "lead": 0.5}, "ret_soon": {"data": P(1.5, 300.0), "lead": 1.5}, "ret_far": {"data": P(1.5, 300.0), "lead": 40.0, "after": -30.0 + 0.0},
 "moved_earlier": {"data": P(1.5, 300.0), "moved_from": 24.0, "moved_at": 2.0}, "moved_later": {"data": P(1.5, 300.0), "lead": 10.0, "moved_from": -7.0, "moved_at": 8.0}, "no_return": {"data": P(1.5, 300.0), "no_return": True},
 "dear": {"data": P(1.5, 300.0), "price": "dear"}, "dear_strong": {"data": P(6.0, 200.0), "price": "dear"}, "quiet": {"data": P(1.5, 300.0, quiet_off_windows="13:00-16:00")}, "quiet_silent": {"data": P(2.0, 300.0, quiet_silent_windows="12:00-17:00", silent_mode_power_fraction=0.5)},
 "hold": {"data": P(1.5, 300.0), "hold_off_h": 6.5}, "hyg_due": {"data": P(1.5, 300.0, dhw_legionella_enabled=True), "legionella_days_ago": 6.9}, "hyg_due_strong": {"data": P(4.0, 200.0, dhw_legionella_enabled=True), "legionella_days_ago": 6.9},
 "night_return": {"data": P(1.5, 300.0), "hour": 23}, "schedule": {"data": P(1.5, 300.0, dhw_schedule_enabled=True, dhw_windows="06:00-08:00, 19:00-22:00")},
}
CASES["ret_far"]["after"] = -36.0

CASES.update({
 "combi_real": {"data": COMBI("layered", 3.0, 135.0, 135.0, combi_charge_below=0.3)}, "combi_below_weak": {"data": COMBI("layered", 1.5, 265.0, 265.0, combi_charge_below=0.5)},
 "uniform_below": {"data": COMBI("uniform", 1.5, 265.0, 265.0, combi_charge_below=0.5), "buffer": 22.0}, "combi_real_cold": {"data": COMBI("layered", 3.0, 135.0, 135.0, combi_charge_below=0.3), "room": 20.8, "out": -8.0, "lead": 14.0},
 "combi_real_dear": {"data": COMBI("layered", 3.0, 135.0, 135.0, combi_charge_below=0.3), "price": "dear"},
})

CASES.update({
 "cold_warm_room": {"data": P(2.0, 300.0), "room": 22.5, "out": -8.0, "lead": 5.0}, "cold_warm_room_weak": {"data": P(1.5, 300.0), "room": 23.5, "out": -5.0, "lead": 5.0}, "cold_warm_combi": {"data": COMBI("layered", 3.0, 135.0, 135.0, combi_charge_below=0.3), "room": 23.0, "out": -5.0, "lead": 5.0},
 "very_fast": {"data": P(1.0, 500.0), "lead": 14.0, "eff": 1.3}, "tank40": {"data": P(1.5, 300.0), "tank": 40.0}, "just_warm": {"data": P(1.5, 300.0), "tank": 45.5},
 "min_power": {"data": P(2.0, 500.0, heat_pump_min_power=1.0), "eff": 1.2, "lead": 12.0},
})

CASES.update({
 "q15_1kw_500": {"data": P(1.0, 500.0, optimization_interval=15), "lead": 7.0, "after": 0.5, "dt": 1}, "q15_weak": {"data": P(1.5, 300.0, optimization_interval=15), "lead": 4.0, "after": 0.5, "dt": 1},
 "q15_fast": {"data": P(1.5, 300.0, optimization_interval=15), "lead": 4.0, "after": 0.5, "dt": 1, "eff": 1.3}, "q15_combi": {"data": COMBI("layered", 1.5, 265.0, 265.0, optimization_interval=15), "lead": 7.0, "after": 0.5, "dt": 1},
})
CASES.update({
 "uniform_flow": {"data": COMBI("uniform", 2.0, 200.0, 200.0, combi_charge_below=0.7), "lead": 9.0, "after": 1.0}, "uniform_flow_big_pump": {"data": COMBI("uniform", 4.0, 200.0, 200.0, combi_charge_below=0.7), "lead": 5.0, "after": 1.0},
 "uniform_flow_out0": {"data": COMBI("uniform", 3.0, 200.0, 200.0, combi_charge_below=0.7), "lead": 8.0, "after": 1.0, "out": 0.0, "room": 24.0},
})
