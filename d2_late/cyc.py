"""python cyc.py TREE OUT VARIANTS: combi houses whose disinfection cycle comes due within the day, plain, beside an off window, beside a user's hold and with a store already hot."""
import json
import os
import sys
import time
import warnings
D = os.path.dirname(os.path.abspath(__file__)) + "/"
tree, tag, variants = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3])
sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree + "/custom_components"]
import numpy as np
from datetime import datetime
from heatpump_optimizer import optimizer as O, thermal_model as TM
from heatpump_optimizer.optimizer import ForecastSeries, SolveInputs, SolveLimits
warnings.simplefilter("ignore")
BASE = dict(dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=45.0, dhw_setpoint=55.0, dhw_windows=[(6.0, 9.0), (17.0, 22.0)], dhw_daily_consumption=150.0, mixing_valve_mode="smart_write",
            dhw_combi_tank_enabled=True, combi_potable_volume_l=40.0, buffer_tank_volume=500.0, heat_loss_coefficient=0.2, max_electrical_power=6.0,
            dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
t, z = np.arange(96) / 4.0, np.zeros(96)
pin = np.full(96, np.nan)
pin[8:24] = 0.0
KINDS = {"plain": ({}, 45.0, 160.0), "off at night": ({"off_steps": (t >= 22) | (t < 6)}, 45.0, 160.0), "held 2 to 6": ({"dhw_pins": pin}, 45.0, 160.0),
         "hot, off from 0:30": ({"off_steps": (t >= 0.5) & (t < 6)}, 59.9, 167.9)}
prices = 1.0 + 0.8 * np.sin(4 * np.pi * np.arange(96) / 96)
step = np.arange(96)
PX = {"flat": np.ones(96), "night": np.where(step < 32, 0.8, 1.6), "wave": prices}
SEP = "SEP" in os.environ  # a hot-water tank of its own
if SEP:
    BASE = {**BASE, "dhw_combi_tank_enabled": False}
if len(sys.argv) > 4:  # the null houses: no cycle, a store at 45 C, three price shapes
    CASES = [(two, air, limit, px, PX[px], {}, 45.0, 48.0, False) for two in (True, False) for air in (12.0, 7.0, 2.0) for px in PX for limit in (50.0, 55.0)]
else:
    CASES = [(two, air, limit, kind, prices, *what, True) for two in (False, True) for air in (-15.0, -7.0, 2.0, 10.0) for limit in (50.0, 55.0) for kind, what in KINDS.items()]
with open(D + f"out/{tag}.jsonl", "a") as f:
    for two, air, limit, kind, shape, limits, store, since, cycle in CASES:
        for v in range(variants):
            p = TM.ThermalParameters(**{**BASE, "cop_flow_carnot": True, "two_zone_enabled": two, "dhw_setpoint": limit, "dhw_legionella_enabled": cycle})
            px = shape * (1.0 + 1e-6 * (np.random.default_rng(v).uniform(-1.0, 1.0, 96) if v else 0.0))
            o, c = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig()), time.process_time()
            r = o.optimize(inputs=SolveInputs(
                state=TM.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=store, dhw_temperature=store,
                                      outdoor_temperature=air, dhw_hours_since_legionella=since),
                forecast=ForecastSeries(prices=px, outdoor_temps=np.full(96, air), wind_speeds=z, precipitation=z, solar_radiation=z),
                limits=SolveLimits(**{k: np.array(x) for k, x in limits.items()}), start_time=datetime(2026, 1, 15)))
            tank, total = np.asarray(r.dhw_temp_trajectory[1:97]), np.asarray(r.power_schedule) + np.asarray(r.dhw_power_schedule)
            run = best = 0
            for hot in tank >= 59.5:
                run = run + 1 if hot else 0
                best = max(best, run)
            rooms = [np.asarray(x[1:97]) for x in ((r.upper_temp_trajectory, r.lower_temp_trajectory) if two else (r.room_temp_trajectory,))]
            need = np.minimum(np.asarray(o._dhw_requirement)[:96], getattr(p, "dhw_everyday_max_c", max(limit, 10.0 + 35.0 / 0.85)))  # main has no name for the limit; 45 C at the tap takes 51.18
            at = np.flatnonzero(tank >= 59.5)
            row = {"first": int(at[0]) if at.size else None, "row": f"{'two' if two else 'one'} {air:g} {limit:g} {kind}", "v": v, "cpu": round(time.process_time() - c, 2), "evals": getattr(o, "_evaluations", None), "bill": round(float(px @ total) / 4, 3),
                   "over": round(sum(float(np.maximum(x - o.config.max_temp, 0).sum()) for x in rooms) / 4, 3),
                   "under": round(sum(float(np.maximum(o.config.min_temp - x, 0).sum()) for x in rooms) / 4, 3), "missed": round(float(np.maximum(need - tank, 0).sum()) / 4, 3),
                   "price": round(float(r.objective_value + r.dhw_breach_cost), 3), "hold": best}
            print(json.dumps(row), file=f, flush=True)
