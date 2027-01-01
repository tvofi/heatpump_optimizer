"""How the ceiling grows with the length of one look. Highest judged value at any moment of 21 days. COMMAND: python3 looks.py <folder>"""
import sys
import numpy as np
from stream import rows, verdicts

GOOD = ("true blocks", "light blocks", "leaky light", "true onoff", "light onoff", "light 1 K sensor", "true stove with the heat", "light sun with the heat", "true blocks tank", "light airing with the heat", "floor")
SETS = (("radiators, good place", GOOD), ("fan coils, good place", ("fan", "fan light")), ("near .1", ("bad 0.1",)), ("near .15", ("bad 0.15",)), ("near .2", ("bad 0.2",)), ("fan near .2", ("fan bad .2",)))
LIM = lambda h: .045 + .075 * h
print("look (min) | set: p50, p90, max of the highest value; share warned at the line LIMIT(h) = .045 + .075 h")
for look in (12, 24, 36, 48, 60):
    for label, names in SETS:
        top = []
        for n in names:
            g = np.load(f"{sys.argv[1]}/{n.replace(' ', '_')}.npz"); g = {k: g[k] for k in g.files}
            for j in range(40):
                e = rows(g, j, "tank" not in n, look, span=look / 60); top.append(verdicts(e, 9., 24)[1])
        top = np.array(top); print(f"{look:3d} {label:24s} {np.median(top):.3f} {np.percentile(top, 90):.3f} {top.max():.3f}   {(top > LIM(look / 60)).mean():.2f} of {len(top)}   line {LIM(look / 60):.3f}", flush=True)
