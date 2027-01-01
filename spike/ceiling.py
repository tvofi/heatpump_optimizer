"""The instant rise per W/m2 of floor: bounded for a room's air whatever its mass or insulation. COMMAND: python3 ceiling.py <folder> [step_h ...]"""
import glob, sys
import numpy as np
from judge import instant_share
AREA = 120.0
folder = sys.argv[1]; steps = [float(a) for a in sys.argv[2:]] or [.4, 1.0]
print("instant K per W/m2 of floor. " + " ".join(f"| {s:3.1f} h: min  p10   p50   p90   max " for s in steps))
for f in sorted(glob.glob(folder + "/*.npz")):
    g = np.load(f); g = {k: g[k] for k in g.files}; n = g["read"].shape[1]; name = f.split("/")[-1][:-4].replace("_", " ")
    for x in ("water", "kw"):
        line = ""
        for st in steps:
            v = []
            for j in range(n):
                o = g["out"][:, j]; r = g["read"][:, j]; s, t, _ = instant_share(r, g[x][:, j], o, g["sun"][:, j], 12, st, x in ("kw",))
                v.append(s * np.mean(r - o) / (np.mean(g["kw"][:, j]) * 1000 / AREA))
            p = np.percentile(v, [0, 10, 50, 90, 100]); line += "|     " + "".join(f"{q:6.3f}" for q in p) + " "
        print(f"{name:26s} {x:5s} {line}", flush=True)
