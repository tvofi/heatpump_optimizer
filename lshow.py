#!/usr/bin/env python3
"""The replanned day, before and after: lshow.py BASE.json SET.json (from kinds.py --mode loop).

Paid = electricity + gas + the day's own peak bill (25 per kW of the highest hour over 3 kW, 1 kW of household load; tariff day only).
Settled = paid less the heat in store at the end, at COP 3 and the day's mean price (and, second, its 25th percentile).
"""
import json, sys
import numpy as np
A, B = (json.load(open(p)) for p in sys.argv[1:3])
h = np.arange(48) / 2.0
pr = np.select([h < 5, h < 7, h < 10, h < 16, h < 20, h < 23], [.62, .95, 2.35, 1.15, 2.85, 1.30], .78)  # profiles.prices("winter_typical")
def read(r, day):
    n = len(r["sched"]) // 2
    p = np.array(r["sched"][:n]) + np.array(r["sched"][n:])
    top = float(np.max(p.reshape(-1, 2).mean(axis=1))) + 1.0
    peak = 25.0 * max(0.0, top - 3.0) if day == "tariff" else 0.0
    starts = int(np.sum((p > 1e-6) & (np.r_[0.0, p[:-1]] <= 1e-6)))
    paid = r["cost"] + r["fuel"] + peak
    return dict(el=r["cost"], gas=r["fuel"], peak=peak, paid=paid, kw=top, cold=r["under"], miss=r["miss"], starts=starts, cpu=r["cpu"], obj=r["obj"],
                sm=paid - r["stored"] * pr.mean() / 3, sq=paid - r["stored"] * np.percentile(pr, 25) / 3)
for day in ("tariff", "cold"):
    T = {}
    cells = [k for k in A if k in B and k.endswith("|" + day)]
    print(f"\n{day}: house | paid before, change | settled change (mean price; cheap price) | peak kW | cold K h | hot water K h | starts | CPU s")
    for k in cells:
        a, b = read(A[k], day), read(B[k], day)
        d = {m: b[m] - a[m] for m in a}
        for m in d:
            T.setdefault(m, []).append((a[m], d[m]))
        print(f"{k.split('|')[0]:26s} {a['paid']:7.1f} {d['paid']:+6.2f} | {d['sm']:+6.2f} {d['sq']:+6.2f} | {a['kw']:.2f} {b['kw']:.2f} | {a['cold']:.2f} {b['cold']:.2f} | "
              f"{a['miss']:.2f} {b['miss']:.2f} | {a['starts']} {b['starts']} | {a['cpu']:.0f} {b['cpu']:.0f} | first plan's score {d['obj']:+.2f}")
    if T:
        s = {m: (sum(x for x, _ in v), sum(y for _, y in v)) for m, v in T.items()}
        print(f"SUM of {len(cells)}: " + ", ".join(f"{m} {x:.1f} {y:+.2f}" for m, (x, y) in s.items()))
        print(f"settled at the mean price: {sum(y < -0.01 for _, y in T['sm'])} better, {sum(y > 0.01 for _, y in T['sm'])} worse")
