#!/usr/bin/env python3
"""rescore.py EVIDENCE TABLE.json OUT.json: the open merges of rounds 10 to 12 under today's table and the proposed one."""
import json, sys
import numpy as np
from s1lib import rows
EV, T, OUT = sys.argv[1:4]; tab = json.load(open(T))["arms"]; R = []
for m in rows(f"{EV}/data/merges.jsonl"):
    b, c = m.get("vector_before"), m.get("vector_after")
    if not b or not c: continue
    d = {a: float(np.log2((b[a] + 1) / (c[a] + 1))) for a in tab if b.get(a) is not None and c.get(a) is not None}
    R.append((m["round"], m["pr"], m["change"], *(round(sum(tab[a][k] * d[a] for a in d), 3) for k in ("today", "proposed")), {a: [b[a], c[a]] for a in d if d[a]}))
out = {"merges": len(R), "sum": {str(r): [round(sum(x[i] for x in R if x[0] == r), 2) for i in (3, 4)] for r in (10, 11, 12)}, "moved": sum(bool(x[5]) for x in R),
       "sign_flips": [x for x in R if x[3] * x[4] < 0 or (x[3] == 0) != (x[4] == 0)], "top_today": sorted(R, key=lambda x: -x[3])[:6], "top_proposed": sorted(R, key=lambda x: -x[4])[:6]}
json.dump(out, open(OUT, "w"), indent=1); print(out["merges"], out["moved"], out["sum"])
for k in ("top_today", "top_proposed"): print(k); [print("  ", x) for x in out[k]]
print("flips", len(out["sign_flips"])); [print("  ", x) for x in out["sign_flips"][:12]]
