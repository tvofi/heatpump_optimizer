"""Adds the slab, buffer and room end-store credit to the closed-loop logs. METRIC credited gain = bill difference plus (end - start store, arm minus
production) x capacity / COP 3 x mean price / 2 scored days. RUN from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D0-1/v2_credit.py"""
import sys, os, re, glob
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import v2common as v
import numpy as np, dataclasses
p = v.house("flat")[0].model.params
caps = {f.name: getattr(p, f.name) for f in dataclasses.fields(p) if re.search("mass|capac", f.name) and isinstance(getattr(p, f.name), (int, float))}
print("params", caps)
slab = float(p.slab_thermal_mass) if hasattr(p, "slab_thermal_mass") else None
for f in sorted(glob.glob(H + "/logs/q/loop*.log")):
    t = open(f).read()
    if "ARM" not in t: continue
    a, b = (eval(re.search(q + r" *(\{.*\})", t).group(1), {"np": np}) for q in ("PROD", "ARM"))
    vol = 750 if "buf750" in t else 200
    rise = lambda r, c: (r["ends"][1][0] - r["ends"][0][0]) * c + (r["ends"][1][1] - r["ends"][0][1]) * vol * 1.163e-3
    for c in ([slab] if slab else [5, 10]):
        print(os.path.basename(f), f"slab cap {c}: bill {a['paid'] - b['paid']:+.3f} credited {a['paid'] - b['paid'] + (rise(b, c) - rise(a, c)) / 3 * a['price'] / 2:+.3f} SEK/day; room {b['room'] - a['room']:+.3f}; starts {b['starts'] - a['starts']:+.1f}")
