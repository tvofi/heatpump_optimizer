P = lambda kw, l, **k: {"heat_pump_max_power": kw, "dhw_tank_volume": l, **k}
COMBI = lambda kind, kw, l, b, **k: P(kw, l, combi_store=kind, mixing_valve_mode="manual", **k, buffer_tank_volume=b, buffer_tank_temp_entity="sensor.buffer")
U = COMBI("uniform", 2.0, 200.0, 200.0, combi_charge_below=0.7); W = P(1.5, 300.0); SW = {"fixed_cal": 0}
CASES = {
 # long reheats: the estimate is at full power, the plan charges at 0.8 of it
 "long_sep": {"data": P(1.0, 500.0), "out": -10.0, "room": 24.0, "lead": 12.0, "after": 1.0},
 "long_uni": {"data": COMBI("uniform", 2.0, 300.0, 300.0, combi_charge_below=0.7), "out": -10.0, "room": 24.0, "lead": 14.0, "after": 1.0},
 "long_uni_mild": {"data": COMBI("uniform", 1.5, 300.0, 300.0, combi_charge_below=0.7), "out": 5.0, "room": 24.0, "lead": 13.0, "after": 1.0},
 "uni_silent": {"data": {**U, "silent_mode_windows": "08:00-17:00", "silent_mode_power_fraction": 0.5}, "lead": 9.0, "after": 1.0},
 # my own ordinary houses
 "uni_rad": {"data": {**U, "upper_floor_emitter": "radiators", "lower_floor_emitter": "radiators"}, "lead": 8.0, "after": 1.0, "out": 5.0},
 "uni_fan2z": {"data": {**U, "upper_floor_emitter": "fan_convectors", "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.lower"}, "lead": 8.0, "after": 1.0},
 "uni_outlet58": {"data": {**U, "heat_pump_max_outlet_temp": 58.0}, "lead": 8.0, "after": 1.0},
 "tit_3kw": {"data": COMBI("tank_in_tank", 3.0, 300.0, 200.0, combi_charge_below=0.0), "lead": 6.0, "after": 1.0, "out": 3.0},
 # the held signal: away by the switch, start of the reheat about 2.7 h (W) before the return
 "sw_plain": {"data": W, **SW, "lead": 6.0, "after": 2.0, "ev": [(6.0, "return", 0)]},
 "sw_earlier": {"data": W, **SW, "lead": 6.0, "after": 1.0, "ev": [(6.0, "return", 1.0), (1.5, "return", 0)]},
 "sw_later": {"data": W, **SW, "lead": 6.0, "after": 1.0, "ev": [(6.0, "return", 0), (1.5, "return", 10)]},
 "sw_later_little": {"data": W, **SW, "lead": 6.0, "after": 3.0, "ev": [(6.0, "return", 0), (1.0, "return", 2)]},
 "sw_cleared": {"data": W, **SW, "lead": 6.0, "after": 3.0, "ev": [(6.0, "return", 0), (1.5, "clear", 0)]},
 "sw_past": {"data": W, **SW, "lead": 6.0, "after": 1.0, "ev": [(6.0, "return", 0), (1.5, "return", -4)]},
 "sw_home": {"data": W, **SW, "lead": 6.0, "after": 1.0, "ev": [(6.0, "return", 0), (1.5, "home", 0)]},
 "restart_mid": {"data": W, "lead": 6.0, "after": 1.0, "ev": [(1.0, "restart", 0)]},
 "restart_fast": {"data": P(1.0, 500.0), "eff": 1.3, "lead": 7.0, "after": 1.0, "ev": [(2.0, "restart", 0)]},
 "offline": {"data": W, "lead": 6.0, "after": 2.0, "ev": [(2.5, "offline", True), (1.0, "offline", False)]},
 "sensor_out": {"data": W, "lead": 6.0, "after": 1.0, "ev": [(2.0, "sensor_out", 0)]},
 "glitch": {"data": W, "tank": 46.0, "lead": 7.0, "after": 1.0, "ev": [(5.0, "glitch", -40.0)]},
 "stale_cal": {"data": W, "late": 6.0, "lead": 5.0, "after": 6.0},
 # null controls
 "null_home": {"data": U, "present": True, "tank": 50.0, "lead": 5.0, "after": 1.0},
 "null_home_sep": {"data": P(2.0, 200.0), "present": True, "tank": 40.0, "lead": 5.0, "after": 1.0, "out": -3.0},
}
CASES.update({
 "uni500_3kw_0": {"data": COMBI("uniform", 3.0, 500.0, 500.0, combi_charge_below=0.7), "out": 0.0, "room": 23.0, "lead": 14.0, "after": 0.5},
 "uni500_3kw_m10": {"data": COMBI("uniform", 3.0, 500.0, 500.0, combi_charge_below=0.7), "out": -10.0, "room": 23.0, "lead": 16.0, "after": 0.5},
 "uni500_2kw_5": {"data": COMBI("uniform", 2.0, 500.0, 500.0, combi_charge_below=0.7), "out": 5.0, "room": 23.0, "lead": 16.0, "after": 0.5},
 "uni300_3kw_m5": {"data": COMBI("uniform", 3.0, 300.0, 300.0, combi_charge_below=0.7), "out": -5.0, "room": 23.0, "lead": 11.0, "after": 0.5},
})
