"""times.py TREE OUT [K/N]: the work of one solve in 24 combi houses, counted. Limits 50, 55, 60 and 70 C, one and two zones,
-8, 0 and 6 C outdoors, the two-level price day of the combi checks. One JSON line per house: plans the space
search evaluated (rows, one walked day each), single walks, hot-water builds, processor seconds, objective, store's top."""
import json
import os
import sys
import time

tree, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
part, of = map(int, (sys.argv[3] if len(sys.argv) > 3 else "0/1").split("/"))
os.chdir(tree)
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from datetime import datetime  # noqa: E402

import numpy as np  # noqa: E402
from plants import _ct_params  # noqa: E402
from profiles import solve_inputs  # noqa: E402
from heatpump_optimizer import dhw_planner as DP, optimizer as O, thermal_model as TM  # noqa: E402

got = {"rows": 0, "walks": 0, "builds": 0}


def count(owner, name, key, size=lambda *a, **k: 1):
    real = getattr(owner, name)

    def counted(self, *a, **k):
        got[key] += size(*a, **k)
        return real(self, *a, **k)
    setattr(owner, name, counted)


count(TM.ThermalModel, "simulate_trajectory_batch", "rows", lambda *a, **k: len(a[1] if len(a) > 1 else next(v for n, v in k.items() if "power" in n)))
for name in ("simulate_trajectory", "simulate_trajectory_with_dhw"):
    count(TM.ThermalModel, name, "walks")
count(DP.DhwPlanner, "_build_dhw_requirements", "builds")
prices = np.full(96, 1.5)
prices[:20], prices[64:80] = 0.8, 4.0
houses = [(limit, two, air) for limit in (50.0, 55.0, 60.0, 70.0) for two in (False, True) for air in (-8.0, 0.0, 6.0)]
with open(out, "w") as f:
    for limit, two, air in houses[part::of]:
        got.update(rows=0, walks=0, builds=0)
        row = {"limit": limit, "zones": 2 if two else 1, "air": air}
        try:
            opt = O.HeatPumpOptimizer(TM.ThermalModel(_ct_params(dhw_setpoint=limit, two_zone_enabled=two)), O.OptimizationConfig(
                horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0))
            state = TM.ThermalState(room_temperature=21.0, slab_temperature=23.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                    buffer_tank_temperature=50.0, dhw_temperature=50.0, outdoor_temperature=air)
            t = time.process_time()
            r = opt.optimize(inputs=solve_inputs(
                initial_state=state, prices=prices, outdoor_temps=np.full(96, air), wind_speeds=np.zeros(96), precipitation=np.zeros(96),
                solar_radiation=np.zeros(96), start_time=datetime(2026, 1, 15)))
            row |= {"cpu": round(time.process_time() - t, 2), **got, "status": r.status,
                    "objective": round(float(r.objective_value), 4), "miss": round(float(r.dhw_breach_cost), 2), "top": round(float(max(r.buffer_temp_trajectory)), 2),
                    "plan": [round(float(x), 4) for x in (*r.power_schedule, *r.dhw_power_schedule)]}
        except Exception as err:  # noqa: BLE001 -- a house that fails is a row of the table
            row["error"] = f"{type(err).__name__}: {err}"[:200]
        print(json.dumps(row), file=f, flush=True)
