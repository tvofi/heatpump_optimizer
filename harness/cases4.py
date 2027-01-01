"""Round 4 reviewer's own houses; the review's rig and house2.py."""
P = lambda kw, l, **k: {"heat_pump_max_power": kw, "dhw_tank_volume": l, **k}
C = lambda kind, kw, l, b, **k: P(kw, l, combi_store=kind, mixing_valve_mode="manual", **k, buffer_tank_volume=b, buffer_tank_temp_entity="sensor.buffer")
U = lambda kw, l, **k: C("uniform", kw, l, l, combi_charge_below=0.7, **k)
R = lambda **k: C("layered", 3.0, 135.0, 135.0, combi_charge_below=0.3, **k)
CASES = {
 # the blocking point, houses of this review
 "u400_25_m5": {"data": U(2.5, 400.0), "out": -5.0, "room": 23.0, "lead": 15.0, "after": 0.5},
 "u250_15_0": {"data": U(1.5, 250.0), "out": 0.0, "room": 24.0, "lead": 15.0, "after": 0.5},
 "u300_2_5_night": {"data": U(2.0, 300.0), "out": 5.0, "room": 23.0, "lead": 13.0, "after": 0.5, "hour": 23},
 "u300_2_5_morning": {"data": U(2.0, 300.0), "out": 5.0, "room": 23.0, "lead": 13.0, "after": 0.5, "hour": 9},
 "tit500_2_m5": {"data": C("tank_in_tank", 2.0, 500.0, 300.0, combi_charge_below=0.0), "out": -5.0, "room": 23.0, "lead": 14.0, "after": 0.5},
 "sep500_15_m15": {"data": P(1.5, 500.0), "out": -15.0, "room": 24.0, "lead": 11.0, "after": 0.5},
 "sep300_minfloor": {"data": P(2.0, 300.0, heat_pump_min_power=1.9), "out": 0.0, "room": 23.0, "lead": 7.0, "after": 0.5},
 # a cap under 0.8 the estimate does not see
 "u300_silent_long": {"data": U(2.0, 300.0, silent_mode_windows="00:00-23:59", silent_mode_power_fraction=0.5), "out": 5.0, "room": 23.0, "lead": 16.0, "after": 0.5},
 "sep500_silent": {"data": P(1.5, 500.0, silent_mode_windows="00:00-23:59", silent_mode_power_fraction=0.5), "out": 5.0, "room": 23.0, "lead": 13.0, "after": 0.5},
 # question 2: neighbours of combi_real, fast_real, min_power
 "cr_m2kw": {"data": {**R(), "heat_pump_max_power": 2.0}}, "cr_5kw": {"data": {**R(), "heat_pump_max_power": 5.0}},
 "cr_lead5": {"data": R(), "lead": 5.0}, "cr_out0": {"data": R(), "out": 0.0, "room": 24.0}, "cr_eff08": {"data": R(), "eff": 0.8}, "cr_night": {"data": R(), "hour": 23}, "cr_morning": {"data": R(), "hour": 8},
 "fr_16": {"data": P(1.5, 300.0), "eff": 1.6}, "fr_night": {"data": P(1.5, 300.0), "eff": 1.3, "hour": 23}, "fr_morning": {"data": P(1.5, 300.0), "eff": 1.3, "hour": 8}, "fr_500": {"data": P(1.5, 500.0), "eff": 1.6, "lead": 10.0},
 "mp_eff1": {"data": P(2.0, 500.0, heat_pump_min_power=1.0), "lead": 12.0}, "mp_night": {"data": P(2.0, 500.0, heat_pump_min_power=1.0), "eff": 1.2, "lead": 12.0, "hour": 23},
 "mp_16": {"data": P(2.0, 500.0, heat_pump_min_power=1.0), "eff": 1.6, "lead": 12.0},
}
NULL = {
 "null_u300_5": {"data": U(2.0, 300.0), "present": True, "tank": 45.0, "lead": 4.0, "after": 1.0, "out": 5.0},
 "null_sep500_m10": {"data": P(1.5, 500.0), "present": True, "tank": 38.0, "lead": 4.0, "after": 1.0, "out": -10.0, "room": 21.0},
 "null_tit_2z": {"data": C("tank_in_tank", 2.0, 200.0, 200.0, combi_charge_below=0.0, two_zone_mode="on", lower_floor_temp_entity="sensor.lower"), "present": True, "tank": 47.0, "lead": 4.0, "after": 1.0, "out": 3.0},
 "null_minp": {"data": P(2.0, 300.0, heat_pump_min_power=1.9), "present": True, "tank": 42.0, "lead": 4.0, "after": 1.0, "out": 0.0},
}
CASES.update(NULL)
