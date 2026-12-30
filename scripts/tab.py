"""tab.py <files>: per arm and house, how often the check holds, and off-minus-on objective per draw."""
import json, sys, statistics as st
from collections import defaultdict
D = defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f):
        x = json.loads(l); D[x["run"], tuple(x["house"])].setdefault(x["draw"], {})[x["how"]] = x
for (run, h), ds in sorted(D.items()):
    free = [d["free"] for d in ds.values()]
    J = [x["J"] for x in free]
    s = f"{run:18} {h} c1 {sum(x['c1'] for x in free)}/{len(free)} c2 {sum(x['c2'] for x in free)}/{len(free)} p0 {min(x['p0'] for x in free):.3f}..{max(x['p0'] for x in free):.3f} J {st.mean(J):.4f} range {max(J)-min(J):.4f}"
    # the best plan known with the first step on: forced on, or free where it heats; off likewise
    g = []
    for d in ds.values():
        on = [x["J"] for x in d.values() if x["p0"] > 0.05]; off = [x["J"] for x in d.values() if x["p0"] <= 0.05]
        if on and off: g.append(min(off) - min(on))
    if g: s += f" | off-on min {min(g):+.4f} mean {st.mean(g):+.4f} max {max(g):+.4f}"
    why = {x["why"] for x in free}
    print(s, why)
