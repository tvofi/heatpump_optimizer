"""The share of every simulated house, by step length and drive. COMMAND: python3 table.py <folder> [step_h ...]"""
import glob
import sys
import numpy as np
from judge import instant_share

folder = sys.argv[1]; steps = [float(a) for a in sys.argv[2:]] or [.4, 1.0]
print(f"{'kind of house':28s} {'drive':5s} " + " ".join(f"|{s:4.1f} h: p10  p50  p90  max   t50 " for s in steps))
for f in sorted(glob.glob(folder + "/*.npz")):
    g = np.load(f); g = {k: g[k] for k in g.files}; n = g["read"].shape[1]; name = f.split("/")[-1][:-4].replace("_", " ")
    for x in ("water", "kw"):
        line = ""
        for st in steps:
            s = np.array([instant_share(g["read"][:, j], g[x][:, j], g["out"][:, j] if g["out"].ndim > 1 else g["out"], g["sun"][:, j], 12, st, x in ("kw",)) for j in range(n)])
            p = np.percentile(s[:, 0], [10, 50, 90, 100])
            line += f"|       {p[0]:5.2f}{p[1]:5.2f}{p[2]:5.2f}{p[3]:5.2f}{np.median(s[:, 1]):6.1f} "
        print(f"{name:28s} {x:5s} {line}", flush=True)
