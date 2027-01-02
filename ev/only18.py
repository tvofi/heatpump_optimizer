"""The values that change only in the join on an update house, and whether the pair l+b already gives them.  only18.py <house>"""
import json, os, sys
H = os.environ.get("JOIN_OUT", os.environ["JOIN_OUT"]) + "/h"; house = sys.argv[1]
def load(t):
    d = json.load(open(f"{H}/{t}__update-{house}__live.json")); return {(tag, k): v for tag, _, x in d["rows"] for k, v in x.items()}
def same(a, b):
    try: return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a)))
    except (TypeError, ValueError): return a == b
R = {t: load(t) for t in ("main", "s", "l", "b", "lb", "slb")}; NOISE = {".payload.solve_time_ms", ".payload.peak_threshold_kw", "let_land_first"}
g = lambda t, k: R[t].get(k, "<absent>")
keys = [k for k in R["main"].keys() | R["slb"].keys() if k[1] not in NOISE and not same(g("main", k), g("slb", k)) and all(same(g("main", k), g(m, k)) for m in "slb")]
print(house, len(keys), "only in the join;", sum(same(g("lb", k), g("slb", k)) for k in keys), "of them equal to the pair l+b")
for k in sorted(keys): print("  ", k[0][:14], k[1], {t: str(g(t, k))[:44] for t in ("main", "l", "b", "lb", "slb")})
d = [k for k in R["lb"].keys() | R["slb"].keys() if k[1] not in NOISE and not same(g("lb", k), g("slb", k))]
print("the join against the pair l+b:", len(d), "values", sorted({k[1] for k in d})[:14])
