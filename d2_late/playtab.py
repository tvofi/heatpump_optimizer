"""playtab.py WORK OUT: hot water missed, K*h, by each tree's plan as published and as one pump gives it, walked on each tree's plant."""
import json, sys
import numpy as np
W, O = sys.argv[1:3]
plans = {}
for t in ("main", "head"):
    for d in map(json.loads, open(f"{W}/{t}.jsonl")):
        if "error" in d:
            print("ERROR", t, d["row"], d["error"])
            continue
        plans[t, d["row"], d["variant"]] = d


def missed(need, tank):
    a, b = np.array(need), np.array(tank)[1:]
    m = min(len(a), len(b))
    return float(np.maximum(a[:m] - b[:m], 0).sum()) / 4


for on in ("main", "head"):
    for p in map(json.loads, open(f"{O}/play-{on}.json")):
        d = plans.get((p["plan"], p["row"], p["variant"]))
        if d is None or "error" in p:
            print("NO WALK", on, p)
            continue
        most = float(np.max(np.array(d["space"]) + np.array(d["hot"])))
        print(f"{p['row'][:34]:34s} price {p['variant']} plan of {p['plan']:4s} asks up to {most:.2f} of {d['pump']:g} kW, published miss {missed(d['need'], d['dhw']):7.2f} | "
              f"cut and walked on {on}'s plant: {missed(d['need'], p['dhw']):7.2f} by its own need, "
              + ", ".join(f"{missed(plans[t, p['row'], p['variant']]['need'], p['dhw']):7.2f} by {t}'s" for t in ("main", "head") if (t, p["row"], p["variant"]) in plans))
