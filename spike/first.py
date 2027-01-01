import sys
import numpy as np
from rooms_sim import house, run, cycles
from judge import instant_share

N = 40
STEP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
MIN = int(sys.argv[2]) if len(sys.argv) > 2 else 30


def show(name, h, days=14, xs=("water", "kw"), **k):
    o = run(h, days, **k); g = cycles(o, MIN); n = len(h["ua"])
    for x in xs:
        s = np.array([instant_share(g["read"][:, j], g[x][:, j], g["out"][:, j], g["sun"][:, j], MIN, STEP, x in ("kw",)) for j in range(n)])
        sw = np.ptp(o["read"][-7 * 720:], axis=0).mean()
        print(f"{name:34s} {x:5s} share p10/50/90/max {np.percentile(s[:, 0], [10, 50, 90, 100]).round(3)} t med {np.median(s[:, 1]):6.1f} swing {sw:.1f}", flush=True)


rng = np.random.default_rng(1)
for near in (0, .05, .1, .15, .25):
    show(f"radiator near={near}", house(N, rng, near=near))
for lo, hi in ((50, 80), (80, 140), (140, 260)):
    for u in ((.4, .8), (.8, 1.5), (1.5, 2.5)):
        show(f"true room mass {lo}-{hi} ua {u}", house(N, rng, ua=u, mass=(lo, hi)))
for e in ("floor", "fan"):
    show(e, house(N, rng, emitter=e))
