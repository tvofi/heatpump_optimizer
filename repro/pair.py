"""pair.py <a.jsonl:tree[:store_max]> <b...>: b against a, cell by cell, and the sums."""
import json, sys
D = {"sp": 45.0, "solve_min": 60}
def load(a):
    f, t, *m = a.split(":"); fs = f.split(","); m = float(m[0]) if m else None; o = {}
    for l in (x for g in fs for x in open(g)):
        d = json.loads(l); r = d["r"]
        if isinstance(r, dict) and d["tree"] == t and r["arm"] == "asis" and r["store_max"] == m: o[tuple(r["dhw_max"] if k == "sp" else r.get(k, D.get(k)) for k in ("kind", "zones", "climate", "prices", "days", "seed", "sp", "loss", "solve_min"))] = r
    return o
A, B = load(sys.argv[1]), load(sys.argv[2]); K = ("cost_adj", "kwh", "cold_Kh", "tap_Kh", "starts", "loop_hot_min", "w_max_loop", "low_max"); T = {k: [0, 0] for k in K}
print(f"{'cell':62s}" + "".join(f"{k:>18s}" for k in K))
for c in sorted(set(A) & set(B), key=str):
    a, b = A[c], B[c]; print(f"{' '.join(map(str,c)):62s}" + "".join(f"{str(a[k]):>9s}{str(b[k]):>9s}" for k in K))
    for k in K: T[k][0] += a[k] or 0; T[k][1] += b[k] or 0
print(f"{'sum':62s}" + "".join(f"{T[k][0]:9.1f}{T[k][1]:9.1f}" for k in K))
