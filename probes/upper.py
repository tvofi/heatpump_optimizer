"""Two-zone houses with a slab upstairs (#5348): each tree's plan, and both plans in the later tree's objective, which counts that slab's heat.

usage: upper.py <tree> > base.out          each house's plan, cost and settled cost
       upper.py <tree> <base.out> > head.out   the same, and the earlier plan beside it in this tree's own objective
24 h at 30 min, each house twice: the day as it is, and every price moved by about one part in a million (the solver's own spread).
"""
import json, os, sys, time
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[n] = "1"
tree = sys.argv[1]
for p in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, os.path.join(tree, p))
import logging
logging.disable(logging.CRITICAL)
from datetime import datetime, timezone
import numpy as np
from heatpump_optimizer import optimizer as om, thermal_model as tm
from profiles import prices, solve_inputs, weather

START = datetime(2026, 1, 15, tzinfo=timezone.utc)
before = {}
if len(sys.argv) > 2:
    before = {tuple(r["key"]): r for r in map(json.loads, open(sys.argv[2]))}


def solve(lower, valve, dhw, day, draw):
    params = tm.ThermalParameters.from_config({
        "two_zone_mode": "on", "upper_floor_emitter": "floor", "lower_floor_emitter": lower, "dhw_enabled": dhw, "mixing_valve_mode": valve,
        "buffer_tank_volume": 500.0 if valve != "none" else 0.0})
    out, wind, rain, sun = (np.asarray(x, dtype=float)[::2][:48] for x in weather(day, START))
    price = np.asarray(prices("winter_typical", START), dtype=float)[::2][:48]
    if draw:
        price = price * (1.0 + 1e-6 * np.random.default_rng(draw).uniform(-1, 1, 48))
    opt = om.HeatPumpOptimizer(tm.ThermalModel(params), om.OptimizationConfig(horizon_hours=24, time_step_minutes=30, target_temp=21.0, min_temp=19.0, max_temp=23.0))
    seen, real = [], opt._solve_objectives
    opt._solve_objectives = lambda h: seen.append(real(h)) or seen[-1]
    res = opt.optimize(inputs=solve_inputs(
        initial_state=tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                      outdoor_temperature=float(out[0]), dhw_temperature=50.0),
        prices=price, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun, start_time=START))
    return res, seen[-1][1]


def score(objective, space, hot):
    return float(objective(np.asarray(space, dtype=float), *(() if hot is None else (np.asarray(hot, dtype=float), None))))


for lower in ("floor", "radiators"):
    for valve in ("none", "manual"):
        for dhw in (False, True):
            for day in ("winter_cold", "shoulder"):
                for draw in (0, 1):
                    began = time.process_time()
                    key = (lower, valve, dhw, day, draw)
                    res, objective = solve(*key)
                    hot = [float(v) for v in res.dhw_power_schedule] if dhw else None
                    space = [float(v) for v in res.power_schedule]
                    airs = [res.upper_temp_trajectory, res.lower_temp_trajectory]
                    row = {"key": key, "space": space, "hot": hot, "objective": float(res.objective_value), "own": score(objective, space, hot),
                           "cost": float(res.predicted_cost), "settled": float(res.predicted_cost + res.deferred_energy_cost), "saving": float(res.predicted_savings),
                           "mean": [float(np.mean(a)) for a in airs], "low": [float(np.min(a)) for a in airs]}
                    if key in before:
                        was = before[key]
                        row["earlier"] = score(objective, was["space"], was["hot"])
                        row["moved"] = float(np.max(np.abs(np.asarray(space) - np.asarray(was["space"]))))
                        row["settled_by"], row["saving_by"], row["cost_by"] = (row[k] - was[k] for k in ("settled", "saving", "cost"))
                        row["warmer"] = [a - b for a, b in zip(row["mean"], was["mean"])]
                    row["cpu"] = time.process_time() - began
                    print(json.dumps(row), flush=True)
                    if "earlier" in row:
                        print(f"{key}: this tree's objective: earlier plan {row['earlier']:.3f}, own plan {row['own']:.3f} ({row['own'] - row['earlier']:+.3f}; published {row['objective']:.3f}); "
                              f"cost {row['cost_by']:+.3f}, settled cost {row['settled_by']:+.3f} of {row['settled']:.2f}, saving {row['saving_by']:+.3f}; mean air {row['warmer'][0]:+.3f} up {row['warmer'][1]:+.3f} down", file=sys.stderr, flush=True)
