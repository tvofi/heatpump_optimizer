"""The judgement as designed: one-hour looks, ceiling by emitter, every kind of house, asked at every moment of 21 days.
COMMAND: python3 final.py <folder> [look_min]"""
import glob
import sys
import numpy as np
import stream
from stream import rows, verdicts

stream.mid = lambda v: sorted(v)[len(v) // 3]      # what two steps in three pass

look = int(sys.argv[2]) if len(sys.argv) > 2 else 60
ceiling = lambda name, r=.14, f=.21: f if name.startswith("fan") else r
area = {}
print(f"look {look} min, 24 kept each way, ceiling .14 (fan coils .21), clears under 85 % of it")
print("kind of house (40 each)     warned | highest value p50, max | days to the first verdict p50 p90 | floor area entered 15 %, 30 % too large: warned | no evidence")
for f in sorted(glob.glob(sys.argv[1] + "/*.npz")):
    g = np.load(f); g = {k: g[k] for k in g.files}; name = f.split("/")[-1][:-4].replace("_", " "); lim = ceiling(name)
    top, first, gone, wide, none = [], [], [], [0, 0], 0
    for j in range(40):
        e = rows(g, j, "tank" not in name, look, span=look / 60); v, t = verdicts(e, lim, 24); top.append(t); none += t < -1
        on = [d for d, s in v if s]; first += on[:1]
        for i, x in enumerate((1.15, 1.3)): wide[i] += any(s for _, s in verdicts([(d, u, y * x) for d, u, y in e], lim, 24)[0])
        if name.startswith("moved") and on and min(on) < 10: gone.append(max(on) - 10)
    top = [t for t in top if t > -1]
    q = np.percentile(first, [50, 90]).round(1) if first else ("-", "-")
    print(f"{name:28s} {len(first):3d} | {np.median(top) if top else 0:.3f} {max(top, default=0):.3f} | {q[0]} {q[1]} | {wide[0]:3d} {wide[1]:3d} | {none}" + (f" | days to clear p50 {np.median(gone):.1f} max {max(gone):.1f}" if gone else ""), flush=True)
