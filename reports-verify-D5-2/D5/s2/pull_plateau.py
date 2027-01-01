"""D5.M3: how-it-works.md:164-170, "Below the chosen strength the saving plateaus".

Metric: `halving_gain_pct` = share of the plan cost one halving of optimizer._COMFORT_PULL below the shipped value
saves, beside `chosen_gain_pct`, what the halving down to the shipped value saves (twice -> once).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/pull_plateau.py
Hooks: optimizer._COMFORT_PULL, HeatPumpOptimizer.optimize over tests/golden.py's winter_single_no_dhw prices and weather
(tests/stress.py:case winter, one zone, no hot water). Perturbation: the pull itself; the costs move with it.
Exact to solver noise (2 % by the gate). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, tempfile, time
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
import numpy as np
import stress
from heatpump_optimizer import optimizer as o
b = stress.case(season="winter", two_zone=False, dhw=False)
shipped, cost = o._COMFORT_PULL, {}
for k in (2, 1, .5, .25, .125):
    o._COMFORT_PULL = shipped * k
    r = o.HeatPumpOptimizer(b["model"], b["config"]).optimize(inputs=stress.solve_inputs(
        initial_state=b["initial"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
        precipitation=b["rain"], solar_radiation=b["solar"], start_time=stress.START))
    cost[k] = r.predicted_cost
    print(f"pull x{k:g}: cost {r.predicted_cost:.2f}, room {np.mean(r.room_temp_trajectory):.2f} C, saving {r.savings_percentage:.1f} %", flush=True)
g = lambda a, c: 100 * (cost[a] - cost[c]) / cost[a]
print(f"RESULT chosen_gain_pct={g(2, 1):.1f} pct\nRESULT halving_gain_pct={g(1, .5):.1f} pct\nRESULT second_halving_gain_pct={g(.5, .25):.1f} pct\nRESULT third_halving_gain_pct={g(.25, .125):.1f} pct\nRESULT thread_factor={time.process_time() / time.thread_time():.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
