"""Which middle of the steps survives an airing: houses warned (of 40) by statistic, and the highest good value. COMMAND: python3 middles.py <folder>"""
import sys
import numpy as np
import stream
from events import mid

S = {"middle half": mid, "median": lambda v: float(np.median(v)), "lower third": lambda v: float(np.quantile(v, 1 / 3)),
     "middle half, and the lower quarter over half the ceiling": None}
NAMES = ("true airing", "light airing", "true airing with the heat", "true 1 K sensor", "light 1 K sensor", "light blocks", "true stove with the heat", "fan", "fan light",
         "bad 0.05", "bad 0.1", "bad 0.15", "bad .15 1 K sensor", "bad .15 0.5 K sensor", "bad .15 blocks tank", "bad .15 onoff", "bad .15 cold", "fan bad .2")
for c, cf in ((.14, .18), (.14, .21), (.13, .2), (.12, .2)):
    print(f"ceiling {c}, fan {cf}: " + " | ".join(S))
    for n in NAMES:
        g = np.load(f"{sys.argv[1]}/{n.replace(' ', '_')}.npz"); g = {k: g[k] for k in g.files}; lim = cf if n.startswith("fan") else c; got = []
        E = [stream.rows(g, j, "tank" not in n, 60, span=1.0) for j in range(40)]
        for label, f in S.items():
            stream.mid = f or (lambda v, lim=lim: mid(v) if np.quantile(v, .25) > lim / 2 else min(mid(v), lim / 2)); r = [stream.verdicts(e, lim, 24) for e in E]
            got.append(f"{sum(any(s for _, s in v) for v, _ in r):3d} {max(t for _, t in r):.3f}")
        print(f"   {n:28s} " + " | ".join(got), flush=True)
