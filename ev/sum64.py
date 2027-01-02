"""The values of the joint that no pair of members gives: is each the sum of the members' own changes?  sum64.py <house>"""
import json, os, sys
from collections import Counter
H = os.environ.get("JOIN_OUT", os.environ["JOIN_OUT"]) + "/h"
house = sys.argv[1]
def load(t, n=""):
    d = json.load(open(f"{H}/{t}__day-{house}__live{n}.json"))
    return {(tag, k): v for tag, _, x in d["rows"] for k, v in x.items()}
R = {x: load(x) for x in ("main", "s", "l", "b", "sl", "sb", "lb", "slb")}
NOISE = {".payload.solve_time_ms", ".payload.peak_threshold_kw", "let_land_first"}
none = "<absent>"
def same(a, b):
    try: return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a)))
    except (TypeError, ValueError): return a == b
left = []
for k in R["main"].keys() | R["slb"].keys():
    if k[1] in NOISE: continue
    g = lambda x: R[x].get(k, none)
    if same(g("slb"), g("main")) or any(same(g("slb"), g(x)) for x in ("s", "l", "b", "sl", "sb", "lb")): continue
    left.append(k)
num, off, text = [], [], []
for k in sorted(left):
    v = {x: R[x].get(k, none) for x in R}
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v.values()):
        m = v["main"]; add = m + sum(v[x] - m for x in "slb"); pair = v["sl"] + v["lb"] - v["l"]
        (num if abs(add - v["slb"]) <= 0.011 * max(1, abs(v["slb"]) ** 0.5) else off).append((k, {x: round(y, 3) for x, y in v.items()}, round(add, 3), round(pair, 3)))
    else: text.append((k, v))
print(house, "values no member and no pair gives:", len(left), "| per step", dict(Counter(k[0][:24] for k in left)))
print("numbers that are the sum of the three changes:", len(num), "| numbers that are not:", len(off), "| texts and lists:", len(text))
for k, v, add, pair in off: print("  NOT", k, v, "sum", add, "sl+lb-l", pair)
for k, v in text: print("  TEXT", k, {x: str(y)[:60] for x, y in v.items() if x in ("main", "s", "l", "b", "slb")})
