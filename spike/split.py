"""Splits a --rows log by outlet limit and weather. Command: python3 split.py LOG ARM"""
import ast, collections, sys
import numpy as np
rows = {}
for l in open(sys.argv[1]):
    if l.startswith("('"):
        i = l.index(") {"); k = ast.literal_eval(l[:i + 1]); rows[k] = ast.literal_eval(l[i + 2:].replace("nan", "None"))
g = collections.defaultdict(list)
for (a, h, s), m in rows.items():
    if a == sys.argv[2]:
        b = rows["base", h, s]; g[h[0], h[1], h[5], h[6]].append([m[k] - b[k] for k in ("miss", "cold", "sek", "dhw_kwh", "space_kwh")] + [b["miss"], b["cold"], b["sek"]])
for k, v in sorted(g.items(), key=str):
    print(*k, "d miss/cold/sek/dhw/space", np.round(np.mean(v, 0)[:5], 2), "base miss/cold/sek", np.round(np.mean(v, 0)[5:], 2))
