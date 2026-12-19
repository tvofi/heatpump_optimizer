"""Per-arm table of D0-s1 gaps (reads out/*.json written by race.py). Run: python3 table.py [challenger,...]"""
import json, sys, glob, os
from cells import cells, ARMS, PROFILES
HERE = os.path.dirname(os.path.abspath(__file__))
only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
def g(d):
    best = None
    for r in d["calls"]:
        fp = r["f_prod"]
        ok = [v["f"] for k, v in r["challengers"].items() if v.get("feasible") and (only is None or k in only)]
        if not ok: continue
        gap = fp - min(ok); rel = gap / max(abs(fp), 1e-9)
        key = (r.get("shipped"), rel)
        if best is None or key > best[0]: best = (key, gap, rel, fp, r.get("shipped"))
    return best
print(f"{'arm':28s}" + "".join(f"{p[:10]:>11s}" for p in PROFILES))
for f in sorted(ARMS):
    for a in ARMS[f]:
        line = f"{f[:6]+'/'+a:28s}"
        for p in PROFILES:
            d = json.load(open(f"{HERE}/out/{f}__{p}__{a}.json"))
            b = g(d)
            line += f"{(b[2]*100 if b else float('nan')):10.3f}{'' if (b and b[4]) else '*'}"
        print(line)
print("percent; * = gap is on a non-shipped call")
