"""Alternative A on the designer's minute plant: every unproven position valve keeps 40 % of its flow in all weather (heat behind it: 58 to 76 % by emitter, turn.py's
emitter; run at 58 and 67 %); J and discomfort less today's, two days, by his own gain row. Run: flow40.py <spike folder>"""
import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, limits as L, bare, spike as sp
from multiprocessing import Pool
def row(a):
    room, out = a; h, mod, cop, z = bare.arms(L.room_house(room), "direct", "water", (out + 2., 1., 1.), "as modelled"); p = bare.house(h, "direct", "product", bare.ALL, "water", mod, cop, z)
    return f"{room:20s}{out:5d}  J  {p['J']:9.2f}" + "".join(f"{bare.house(h, 'direct', 'rule', bare.ALL, 'water', mod, cop, z, news=2., least=l, believed=.9)['J'] - p['J']:+17.2f}" for l in (.58, .67, .5))
if __name__ == "__main__":
    bare.lib(); sp._lib(); print(f"{'room':20s}{'out C':>5s}{'today':>14s}{'58 % heat':>17s}{'67 % heat':>17s}{'50 % (his 75eq)':>17s}", flush=True)
    with Pool(4) as p:
        for r in p.imap(row, [(n, o) for o in (-25, -15, -5, 0, 5, 10) for n in L.ROOMS if n != "sun, inner room"], 1): print(r, flush=True)
