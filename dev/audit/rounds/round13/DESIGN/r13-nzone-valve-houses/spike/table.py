"""Reads the outputs of valve_houses.py: per cell and arm the rise over today's code (P main), against the null pair."""
import os, re, sys
import numpy as np
J, U = {}, {}
for name in filter(os.path.exists, sys.argv[1:]):
    for line in open(name):
        m = re.match(r"(.+) w(\d+) ([PRNMDWF]) (\w+) +J +([\d.]+) under +([\d.]+)", line)
        if m:
            c, w, a, r = m[1], int(m[2]), m[3], m[4]
            J.setdefault(c, {}).setdefault((a, r), {})[w] = float(m[5]); U.setdefault(c, {}).setdefault((a, r), {})[w] = float(m[6])
print(f"{'cell':44s}{'arm':11s}{'weathers':>9s}{'today':>9s}{'rise':>8s}{'s.e.':>7s}{'worse':>7s}{'max':>8s}{'null':>7s}{'Kh under':>10s}")
for c, arms in J.items():
    base = arms.get(("P", "main"), {}); null = arms.get(("N", "main"), {})
    noise = np.mean([abs(null[w] - base[w]) for w in null if w in base]) if null else float("nan")
    for a, got in arms.items():
        ws = sorted(w for w in got if w in base)
        if a in (("P", "main"), ("N", "main")) or not ws:
            continue
        d = np.array([got[w] - base[w] for w in ws]); u = np.array([U[c][a][w] - U[c][("P", "main")][w] for w in ws])
        se = d.std(ddof=1) / len(d) ** .5 if len(d) > 1 else float("nan")
        print(f"{c:44s}{' '.join(a):11s}{len(ws):9d}{np.mean([base[w] for w in ws]):9.2f}{d.mean():+8.2f}{se:7.2f}{(d > max(noise, 0) if noise == noise else d > 0).sum():5d}/{len(d)}{d.max():+8.2f}{noise:7.2f}{u.mean():+10.2f}")
