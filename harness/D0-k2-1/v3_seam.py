"""V3 verifier probe (D0-k2-1): closed loop with the race `seeds` extras added ONLY to _multi_start_minimize calls made
from HeatPumpOptimizer._optimize_space_only (the call fed by _space_only_starts); counts calls by caller.
Usage: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D0/s2/v3_seam.py CELL [--price flat]"""
import os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpc, race
from unittest import mock
import numpy as np
om = mpc.om
COUNT = collections.Counter()
ONLY = os.environ.get("V3_ONLY", "_optimize_space_only")

def solve(rec, arm, prev_plan, replan):
    prices = np.asarray(rec.inputs.forecast.prices, float)
    shifted = None
    if prev_plan is not None:
        shifted = np.concatenate([prev_plan[replan:], np.repeat(prev_plan[-1:], replan)])
    def wrapped(objective, candidates, bounds, args=(), maxiter=300, batch_objective=None, move_starts=lambda c, m: c):
        caller = sys._getframe(1).f_code.co_name
        COUNT[(arm, caller)] += 1
        cands = list(candidates)
        if arm == "seeds" and caller == ONLY:
            cands = cands + race._seeds(cands, bounds, prices, shifted)
        return mpc.REAL_MS(objective, cands, bounds, args, maxiter, batch_objective, move_starts)
    opt = rec.optimizer()
    if prev_plan is not None:
        opt._prev_shipped_plan = np.asarray(prev_plan, float)
    with mock.patch.object(om, "_multi_start_minimize", wrapped):
        return opt.optimize(inputs=rec.inputs)

mpc.solve = solve
cell = sys.argv[1]
price = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--price" else None
p = mpc.loop(cell, "prod", 1, 8, 1.0, price)
s = mpc.loop(cell, "seeds", 1, 8, 1.0, price)
out = {"prod": p, "seeds": s, "calls": {f"{a}:{c}": n for (a, c), n in COUNT.items()},
       "realised_gap_pct": 100 * (p["Jr_day1"] - s["Jr_day1"]) / abs(p["Jr_day1"]),
       "energy_gap_sek": p["energy_sek"] - s["energy_sek"]}
print(json.dumps(out))
