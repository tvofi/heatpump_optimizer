"""D0-s2 round 12, D0.md step 4's plant questions, from race.py's recorded SHIPPED production plans.

Metric: per (price, weather, topo, dhw, horizon) group, max |plan_a - plan_b| (kW) between plants' shipped
  power schedules; and for flow-setpoint-behind-valve the share of steps above the plan's minimum level.
Command: python3 dev/audit/rounds/round12/D0/s2/plants.py
"""
import glob, json, os, collections, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
R = {}
for f in glob.glob(os.path.join(HERE, "results", "race_*.jsonl")) + glob.glob(os.path.join(HERE, "results", "flat_*.jsonl")):
    for l in open(f):
        r = json.loads(l)
        if "error" not in r: R[r["cell"]] = r
g = collections.defaultdict(dict)
for c, r in R.items():
    p, w, t, d, pl, h = c.split("/"); g[(p, w, t, d, h)][pl] = r["arms"]["prod"]
pairs = [("flow-setpoint-behind-valve", "valve-storage"), ("manual-valve-buffer", "plain"),
         ("manual-valve-buffer", "valve-storage"), ("wood", "manual-valve-buffer")]
for a, b in pairs:
    n = same = 0
    for k, v in g.items():
        if a in v and b in v:
            n += 1
            same += np.max(np.abs(np.subtract(v[a]["plan"], v[b]["plan"]))) < 1e-3 and abs(v[a]["J"] - v[b]["J"]) < 1e-6
    print(f"RESULT identical_plans[{a}~{b}]={same}/{n}")
lv = []
for c, r in R.items():
    if "/flow-setpoint-behind-valve/" in c:
        pw = np.asarray(r["arms"]["prod"]["plan"]); lo = pw.min()
        lv.append((c, float(np.mean(pw > lo + 1e-3)), float(np.ptp(pw))))
print(f"RESULT fsbv_cells={len(lv)} fsbv_cells_leaving_min={sum(1 for _, s, _ in lv if s > 0)}")
for c, s, pt in sorted(lv)[:0]: print(c, s, pt)
