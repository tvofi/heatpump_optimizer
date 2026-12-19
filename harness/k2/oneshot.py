"""V2 one-shot check: shipped-plan objective_value and plan-priced SEK, production vs ladder arm(s), per cell.

Metric: dJ_pct = 100*(J_prod - J_arm)/|J_prod| on OptimizationResult.objective_value of the SHIPPED plan (cold start),
  plus planned energy SEK. Positive = arm better.
Run from worktree root: PYTHONPATH=tests/hastub python3 ../v2k2/oneshot.py --arms ladder:0.8 [--price P] CELL ...
"""
import os, sys, json, argparse, time
os.environ.pop("HPO_LADDER_ADD", None)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loop2  # noqa
import numpy as np  # noqa

ap = argparse.ArgumentParser(); ap.add_argument("cells", nargs="+"); ap.add_argument("--arms", default="ladder:0.8")
ap.add_argument("--price"); ap.add_argument("--out")
a = ap.parse_args()
for line in a.cells:
    out = {"cell": line, "price": a.price or "cell"}
    for arm in ["prod"] + a.arms.split(";"):
        rec, _ = loop2.cells.any_record(line, a.price)
        t = time.process_time()
        res = loop2.solve(rec, arm, None, 8)
        pw = np.asarray(res.power_schedule, float); d = loop2.race._dhw_of(res, pw)
        pr = np.asarray(rec.inputs.forecast.prices, float)[:pw.size]
        out[arm] = {"J": float(res.objective_value), "sek": float(np.sum(pr * (pw + d)) * 0.25),
                    "cpu": round(time.process_time() - t, 1)}
    for arm in a.arms.split(";"):
        out["dJ_pct_" + arm] = 100 * (out["prod"]["J"] - out[arm]["J"]) / max(abs(out["prod"]["J"]), 1e-9)
    out["load1"] = os.getloadavg()[0]
    print("RESULT", json.dumps(out), flush=True)
    if a.out:
        with open(a.out, "a") as f: f.write(json.dumps(out) + "\n")
