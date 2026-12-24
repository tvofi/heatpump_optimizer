"""houses.py TREE OUT [cells|houses|all]: 20 cells and 31 combi houses solved in TREE, one JSON line each, processor seconds.

Equal prices are ranked late first, the order that showed the fault. The 31 houses are drawn once from the seed: 250 to
1000 L, heat loss 0.18 to 0.22, -3 to 9 C, five price days, 12 and 24 h, the outlet limit entered in most.
"""
import json, os, random, sys, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
os.chdir(sys.argv[1])
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from datetime import datetime
import numpy as np
from plant_cells import cell_plant, cell_state
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM

ranked = O._price_ranked_start
O._price_ranked_start = lambda prices, *a: ranked(prices - 1e-9 * np.arange(len(prices)), *a)


def day(kind, n):
    t = np.arange(n) / 4
    return {"steps": np.where(t % 24 < 4, 0.5, 1.5), "wide steps": np.where(t % 24 < 4, 0.1, 6.0), "wave": 1.0 + 0.6 * np.sin(2 * np.pi * (t - 3) / 12),
            "two dips": np.where((t % 12 > 2) & (t % 12 < 5), 0.4, 1.4), "flat": np.full(n, 1.2)}[kind]


def solve(volume, loss, out, kind, hours, ceiling, outlet, prices=None):
    n = hours * 4
    o = O.HeatPumpOptimizer(
        TM.ThermalModel(cell_plant("pump outlet 55 C, combi", buffer_tank_volume=volume, buffer_max_temp=70.0, pump_max_outlet_c=outlet, heat_loss_coefficient=loss)),
        O.OptimizationConfig(horizon_hours=hours, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=ceiling))
    t = time.process_time()
    r = o.optimize(inputs=solve_inputs(
        initial_state=cell_state(50.0, None), prices=day(kind, n) if prices is None else prices, outdoor_temps=np.full(n, out), wind_speeds=np.zeros(n),
        precipitation=np.zeros(n), solar_radiation=np.zeros(n), start_time=datetime(2026, 1, 15)))
    t = time.process_time() - t
    hot = np.flatnonzero(np.asarray(r.dhw_power_schedule) > 1e-6)
    late = float(np.sum(np.asarray(r.power_schedule)[hot[-1] + 1:]) / 4) if len(hot) else 0.0
    return {"cpu": round(t, 2), "obj": round(float(r.objective_value), 4), "cost": round(float(r.predicted_cost), 3), "miss": round(float(r.dhw_breach_cost), 1), "late": round(late, 2)}


rng = random.Random(4871)
HOUSES = [(rng.choice((250.0, 300.0, 500.0, 750.0, 1000.0)), rng.choice((0.18, 0.20, 0.22)), rng.choice((-3.0, 0.0, 3.0, 5.0, 9.0)),
           rng.choice(("steps", "wide steps", "wave", "two dips", "flat")), 12 if i % 3 else 24, rng.choice((21.2, 21.3, 21.5, 23.0)), 55.0 if i % 4 else None) for i in range(31)]
CELLS = [(300.0, 0.2, 0.0, k, 12, c, lim) for lim in (55.0, None) for k in ("steps", "wide steps") for c in (21.1, 21.2, 21.3, 21.5, 23.0)]
what = sys.argv[3] if len(sys.argv) > 3 else "all"
with open(sys.argv[2], "a") as f:
    for name, rows in (("cell", CELLS), ("house", HOUSES)):
        if what not in ("all", name + "s"):
            continue
        for i, row in enumerate(rows):
            print(json.dumps({"set": name, "i": i, "what": row, **solve(*row)}), file=f, flush=True)
