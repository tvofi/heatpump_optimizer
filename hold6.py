"""The designer's table `hold` with the offset the tree really leaves (mine/displace.py): 0, -3.3, -6.0 K; -15 and -25 C."""
import numpy as np, spike as sp, bare
from bare import K, N, lib, sim
from fail import NONE, ROOMS
from last import knobs
lib(); sp._lib()
print("14 days without sun, the designer's plant; coldest room, C: today | one room at half heat | all at half")
print(f"{'room':20s}" + "".join(f"{f'{o:.0f} C, curve {s:+.1f} K':>25s}" for o in (-15, -25) for s in (0, -3.3, -6)))
for room, (hs, mass) in ROOMS.items():
    h = sp.HOUSES[hs] if isinstance(hs, str) else sp.house(**hs); h = dict(h, cap=h["cap"] * mass, ua=h["ua"] * .5); line = f"{room:20s}"
    for o in (-15., -25.):
        sp.OUT, sp.SUN = np.full(N, o), np.zeros(N); st = bare.start(h)
        def coldest(held, y):
            e = np.ones(K); e[held] = y
            return sim(h, "direct", np.zeros(672), np.full((672, K), sp.FREE), NONE, st=st, n=672, cmd=3, alive=0, emerr=e)["rooms"][:, 2].min()
        for s in (0., -3.3, -6.):
            knobs(s); line += f"{coldest([], 1.):11.1f}{min(coldest([r], .5) for r in range(K)):7.1f}{coldest(list(range(K)), .5):7.1f}"
    print(line)
knobs()
