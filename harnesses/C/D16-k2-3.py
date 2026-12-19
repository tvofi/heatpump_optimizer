# D16-k2-3 independent (V2, group C). Run from the worktree root:
#   PYTHONPATH=tests/hastub python3 $S/indep/C/D16-k2-3.py [--perturb none|raise] [--tank C]
# Metric (one line): hot-water kWh measured over plan step 1 and hot-water starts over steps 0..3 of my pump
#   (DHW start only on tank < tank set-point - H_DHW, H_DHW=5 K, set-point 50 C) against
#   dhw_power_schedule[1]*0.25 h and plan_runs(dhw_power_schedule) (plain indexing).
# Perturbation "raise" (in memory): the arbiter's DHW write is lifted to max(target, tank + H_DHW + 0.5),
#   capped at dhw_max_temp. Also prints whether the production planner repair (dhw_start.drop_unstartable)
#   would hand the arbiter such a step at all.
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vc_pump as V  # noqa: E402
from heatpump_optimizer import dhw_start  # noqa: E402

pa = V.pump_arbiter
ap = argparse.ArgumentParser()
ap.add_argument("--perturb", default="none", choices=("none", "raise"))
ap.add_argument("--tank", type=float, default=46.0)
a = ap.parse_args()
H = 5.0
if a.perturb == "raise":
    _t = pa._dhw_target

    def target(inp):
        base = _t(inp)
        tank = float(inp.state.dhw_temperature)
        return min(max(base, tank + H + 0.5), float(inp.params.dhw_max_temp))
    pa._dhw_target = target

DHW = [0.0, 2 * V.F_KW, 0.0, 0.0]
SPACE = [0.0] * 4
plan, pump = V.simulate(SPACE, DHW, tank=a.tank, dhw_hyst=H, water=33.0)
kwh = V.step_mean(pump, 1, "dkw") * 0.25
print("# step1 modes", sorted({r["mode"] for r in pump.log if 15 <= r["m"] < 30}),
      "tank sp", sorted({r["tsp"] for r in pump.log if 15 <= r["m"] < 30}))
print(f"RESULT k23_plan_kwh_step1={plan.dhw_power_schedule[1] * 0.25:.3f}")
print(f"RESULT k23_meas_kwh_step1={kwh:.3f}")
print(f"RESULT k23_dhw_starts={pump.dhw_starts} plan_runs={V.plan_runs(plan.dhw_power_schedule)}")
below = np.full(4, 50.0 - H)
for name, p in (("step1", [0.0, 2.4, 0.0, 0.0]), ("step0", [2.4, 0.0, 0.0, 0.0])):
    for running in (False, True):
        kept = dhw_start.drop_unstartable(np.array(p), below, lambda _p: np.full(4, a.tank), charge_running=running)
        print(f"RESULT k23_planner_keeps_{name}_charge_running_{running}={int(kept.sum() > 0)}")
