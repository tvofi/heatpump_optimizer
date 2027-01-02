"""One law for every position valve, no curve asked: lowered to 75 %, then 50, then 25 %, each step only after an hour and only while the room still reads
at or over the lowering line. On the designer's plant (valves.c and bare.py with that one addition; step=0 is his). Run: steps.py"""
import limits as L, bare, spike as sp
from limits import *
EQ, LI = dict(l1=.50, l2=.30), dict(l1=.90, l2=.75)          # share of the heat at 75 and 50 %
A = (("equal 25, his", dict(least=EQUAL, believed=.7)), ("equal steps", dict(least=EQUAL, believed=.7, step=60., **EQ)), ("equal 75", dict(least=.5, believed=.7)),
     ("linear 25, his", dict(least=LINEAR, believed=.7)), ("linear steps", dict(least=LINEAR, believed=.7, step=60., **LI)), ("linear 75", dict(least=.9, believed=.7)))


def row(a):
    room, out = a; h, mod, cop, z = arms(room_house(room), "direct", "water", (out + 2., 1., 1.), "as modelled"); p = house(h, "direct", "product", ALL, "water", mod, cop, z)
    line = f"{room:20s}{out:5d}{p['J']:9.2f}"
    for _, r in A:
        sp.OUT, sp.SUN = (bare.BASE["OUT"] + out + 2., bare.BASE["SUN"]); g = house(h, "direct", "rule", ALL, "water", mod, cop, z, news=2., snaps=True, **r)
        sp.OUT, sp.SUN = np.full(N, float(out)), np.zeros(N); t = min(crash(h, "direct", s, ALL, 672, shift=-6., **{k: v for k, v in r.items() if k != "believed"})["rooms"][:, 2].min() for s in g["snaps"])
        deep = 100 * np.mean([(v[:, 1] < (.2 if r["least"] < .2 else .6)).any() for _, _, v, _ in g["snaps"]])
        line += f"{g['J'] - p['J']:+9.2f}{t:6.1f}{deep:4.0f}{g['moves'].max():4.0f}"
    return line


if __name__ == "__main__":
    lib(); sp._lib(); print(f"{'room':20s}{'out C':>5s}{'J today':>9s}" + "".join(f"{n:>23s}" for n, _ in A) + "\n(each: J less today's, two days; coldest room after a crash at each of 12 hours, 14 days; % of those hours with a valve at its lowest; openings and closings a day)", flush=True)
    with Pool(4) as pool:
        for r in pool.imap(row, [(n, o) for o in (-15, -5, 0, 5, -25, 10) for n in ROOMS], 1): print(r, flush=True)
