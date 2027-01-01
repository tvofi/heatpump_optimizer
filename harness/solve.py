"""Reviewer's instrument: one winter solve with hot water; calls of hot_water_gaps, how many of them below scipy, their time, and the plan's digest."""
import sys, os, time, hashlib
sys.path.insert(0, os.path.abspath("tests")); import harness
from datetime import datetime
import numpy as np
from profiles import DT, house, prices, weather, solve_inputs
import heatpump_optimizer.dhw_planner as dp, heatpump_optimizer.optimizer as om
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
c = {"calls": 0, "scipy": 0, "ns": 0}; real = dp.hot_water_gaps
def spy(*a, **k):
    f = sys._getframe(1)
    while f:
        if "/scipy/" in f.f_code.co_filename: c["scipy"] += 1; break
        f = f.f_back
    c["calls"] += 1; t = time.perf_counter_ns(); r = real(*a, **k); c["ns"] += time.perf_counter_ns() - t; return r
dp.hot_water_gaps = om.hot_water_gaps = spy
START = datetime(2026, 1, 15); cfg = house(two_zone=sys.argv[1] == "2", dhw=True)
p = ThermalParameters.from_config(cfg); p.dhw_enabled = True
o = om.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=cfg["target_temperature"], min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"])
n = int(24 / DT); price = np.resize(np.asarray(prices("winter_typical", START), float), n)
out, wind, rain, solar = (np.resize(np.asarray(a, float), n) for a in weather("winter_cold", START))
s = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]), upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                 dhw_temperature=44.0, dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
t = time.perf_counter()
r = om.HeatPumpOptimizer(ThermalModel(p), o).optimize(inputs=solve_inputs(initial_state=s, prices=price, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=solar, start_time=START))
el = time.perf_counter() - t; h = hashlib.sha256()
for k, v in sorted(vars(r).items()):
    if isinstance(v, (list, np.ndarray)) and len(v):
        try: h.update(k.encode() + np.asarray(v, float).tobytes())
        except (TypeError, ValueError): pass
print(f"zones {sys.argv[1]}: solve {el:.2f} s, hot_water_gaps {c}, plan {h.hexdigest()[:16]}")
