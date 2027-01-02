"""The designer's own plant and rooms, with what the product leaves in the pump after a crash: its curve moved by the last order (hold),
or the last water temperature (crash at each of 12 hours). Reviewer's file; valves.c carries three knobs more, all off by default."""
import ctypes, os, sys
import numpy as np
import spike as sp, bare, fail
from bare import ALL, K, MIX, N, arms, house, lib, sim
from fail import NONE, ROOMS


def knobs(a=0., b=-1., c=-1.): lib().knobs(ctypes.c_double(a), ctypes.c_double(b), ctypes.c_double(c))


def hold():
    print("14 days at -25 C without sun, houses of half the spike's loss, the pump's curve left where the last order put it. Coldest room, C: today (all open) | one room at half heat | all at half | one at 30 % | all at 30 %")
    print(f"{'room':20s}" + "".join(f"{f'curve {s:+d} K':>36s}" for s in (0, -5, -10, -15, -20)))
    for room, (hs, mass) in ROOMS.items():
        h = sp.HOUSES[hs] if isinstance(hs, str) else sp.house(**hs); h = dict(h, cap=h["cap"] * mass, ua=h["ua"] * .5)
        sp.OUT, sp.SUN = np.full(N, -25.), np.zeros(N); st = bare.start(h); line = f"{room:20s}"
        def coldest(held, y):
            e = np.ones(K); e[held] = y
            return sim(h, "direct", np.zeros(672), np.full((672, K), sp.FREE), NONE, st=st, n=672, cmd=3, alive=0, emerr=e)["rooms"][:, 2].min()
        for s in (0, -5, -10, -15, -20):
            knobs(float(s)); every = list(range(K))
            line += f"{coldest([], 1.):12.1f}{min(coldest([r], .5) for r in every):6.1f}{coldest(every, .5):6.1f}{min(coldest([r], .3) for r in every):6.1f}{coldest(every, .3):6.1f}"
        print(line, flush=True)
    knobs()


def water():
    """A house whose pump holds the water temperature it was last told. Planned at a mild day, crash at each of 12 hours, then 14 days at `cold`."""
    print("crash at each of 12 hours of a mild day (mean 0 C), the pump keeps the water it was last told, then 14 days at -15 C without sun: coldest room, C, over the hours (median, worst); in brackets hours without any order for heat")
    print(f"{'room':20s}{'today: median':>15s}{'worst':>8s}{'ours: median':>15s}{'worst':>8s}{'hours with a valve down':>25s}{'ours less today, worst hour':>29s}")
    for room, (hs, mass) in ROOMS.items():
        h0 = sp.HOUSES[hs] if isinstance(hs, str) else sp.house(**hs); h0 = dict(h0, cap=h0["cap"] * mass, ua=h0["ua"] / 2)
        h, mod, cop, z = arms(h0, "direct", "water", (2., 1., 1.), "as modelled")
        p = house(h, "direct", "product", ALL, "water", mod, cop, z, snaps=True); b = house(h, "direct", "rule", ALL, "water", mod, cop, z, snaps=True, news=2.)
        res = []
        for sn, kd in ((p["snaps"], NONE), (b["snaps"], ALL)):
            out = []
            for i0, st, vs, zc in sn:
                sp.OUT, sp.SUN = np.full(N, -15.), np.zeros(N)
                a = (h["ua"] * np.maximum(h["want"] - 0., 0)).sum(); W0 = (a + (h["em"] * h["want"]).sum()) / h["em"].sum()   # the curve's own water at 0 C
                knobs(0., W0); r = sim(h, "direct", np.zeros(672), np.tile(zc, (672, 1)), kd, st=st, vs=vs, i0=i0, n=672, cmd=3, alive=0)
                out.append(r["rooms"][:, 2].min())
            res.append(np.array(out))
        knobs(); down = sum((v[:, 1] < .6).any() for _, _, v, _ in b["snaps"])
        print(f"{room:20s}{np.median(res[0]):15.1f}{res[0].min():8.1f}{np.median(res[1]):15.1f}{res[1].min():8.1f}{f'{down} of 12':>25s}{(res[1] - res[0]).min():29.1f}", flush=True)


def flow():
    """Houses with two bare valves and two thermostats: hours under the pump's least flow after a crash of 24 h, a lowered valve counted with the flow it passes."""
    print("two bare valves and two thermostats; a crash of 24 h at each of 12 hours; least open share and most hours of 24 under the need: a lowered valve counted at its heat (0.50, the note) | at its flow (0.25)")
    print(f"{'house':23s}{'weather':>10s}{'need':>6s}{'as the note':>18s}{'by its flow':>18s}{'today':>12s}")
    for n in fail.SUNNY:
        for w in ("as spike", "spring"):
            for need in (.25, .4, .6):
                h, mod, cop, z = arms(n, "direct", "water", w, "as modelled")
                b = house(h, "direct", "rule", MIX, "water", mod, cop, z, snaps=True, news=2., need=need, standing=0); line = f"{n:23s}{w:>10s}{need:6.2f}"
                for lf in (-1., .25):
                    knobs(0., -1., lf); c = [fail.crash(h, "direct", s, MIX, N, need=need) for s in b["snaps"]]; line += f"{min(x['low'] for x in c):10.2f}{max(x['lowm'] for x in c) / 60:8.1f}"
                knobs(); th = [fail.crash(h, "direct", (s[0], s[1], s[2], np.full(K, sp.FREE)), NONE, N, need=need) for s in b["snaps"]]
                print(line + f"{max(x['lowm'] for x in th) / 60:12.1f}", flush=True)


if __name__=="__main__":
    lib(); sp._lib(); {"hold": hold, "water": water, "flow": flow}[sys.argv[1]]()
