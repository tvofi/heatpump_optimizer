"""One history for every tree: the joint run's disk, clock and readings just before the last steps, handed to each tree.  at23.py <house>"""
import json, os, sys
from collections import Counter
H = os.environ.get("JOIN_OUT", os.environ["JOIN_OUT"]) + "/h"; house = sys.argv[1]
def load(t):
    p = f"{H}/{t}__on23-{house}.json"
    if not os.path.exists(p): return None
    d = json.load(open(p)); assert not d["failed"], d["failed"]
    return {(tag, k): v for tag, _, x in d["rows"] for k, v in x.items()}
def same(a, b):
    try: return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a)))
    except (TypeError, ValueError): return a == b
NOISE = {".payload.solve_time_ms", ".payload.peak_threshold_kw"}
J = load("slb"); print(house, "the join:", len(J), "values")
for t in ("sl", "lb", "l", "sb", "s", "b", "main"):
    r = load(t)
    if r is None: print("  ", t, "not run"); continue
    d = [k for k in J.keys() | r.keys() if k[1] not in NOISE and not same(J.get(k, "<absent>"), r.get(k, "<absent>"))]
    print(f"   {t:4s} against the join: {len(d)} values differ", dict(Counter(k[0][:12] for k in d)), ", ".join(f"{k} x{v}" for k, v in Counter(k[1] for k in d).most_common(7))[:330])
for t in ("slb", "sl", "l", "main"):
    r = load(t)
    if r: print("   plan kWh", t, [r.get((s, ".payload.space_plan.total_energy_kwh")) for s in ("24 booted", "25 +1 h")], "slab", [round(r.get((s, ".state.slab_temperature")), 2) for s in ("24 booted", "25 +1 h")], "block", [r.get((s, ".block.held_off.space"), r.get((s, ".block.on"))) for s in ("24 booted", "25 +1 h")])
