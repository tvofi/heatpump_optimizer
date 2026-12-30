"""scen_table.py A B: scen.py's output of two trees side by side."""
import json, os, sys, glob, numpy as np
PRE = os.environ.get('PRE', 'scen')
rd = lambda t: {d["l"]: d for f in sorted(glob.glob(f"{PRE}_{t}.*")) if not f.endswith("err") for d in map(json.loads, (x for x in open(f) if x.startswith("{")))}
a, b = rd(sys.argv[1]), rd(sys.argv[2])
for l in a:
    if l not in b: continue
    x, y = a[l], b[l]; q = lambda d, k: float(np.sum(d[k])) / 4
    print(f"{l:24s} obj {x['obj']:.3f} > {y['obj']:.3f} ({100*(y['obj']/x['obj']-1):+.2f} %) cost {x['cost']:.3f} > {y['cost']:.3f} breach {x['breach']:.2f} > {y['breach']:.2f} evals {x['evals']} > {y['evals']} cpu {x['cpu']} > {y['cpu']}"
          f" | space kWh {q(x,'p'):.2f} > {q(y,'p'):.2f} hot {q(x,'d'):.2f} > {q(y,'d'):.2f} | room mean {np.mean(x['room']):.2f} > {np.mean(y['room']):.2f} min {min(x['room']):.2f} > {min(y['room']):.2f} | tank end {(x['tank'] or [0])[-1]:.1f} > {(y['tank'] or [0])[-1]:.1f} | {x['status']} {y['status']}")
