"""What goes wrong, on the minute plant of bare.py: a crash, a dead thermometer, a stuck valve, too little flow, heat with no open room.
Not production code; it never merges. Run: [PROCS=2] python3 fail.py <belief|hold|freeze|news|flow|stuck|free>; out/unknown.out: belief with UNKNOWN=1; out/freeze-25.out: before the plan knew of the least opening [words that pick rows]"""
import os, sys
import numpy as np
import spike as sp
import bare
from bare import ALL, K, MIX, N, arms, calm, house, lib, sim
from multiprocessing import Pool
NONE = (0,) * K
SUNNY = [n for n in sp.HOUSES if n not in ("equal rooms", "one leaky room")]


def crash(h, lay, snap, kind, n, **k):
    """`n` half hours from one moment: valves stay, thermostats live on, the pump runs on its own curve."""
    i0, st, vs, z = snap
    return sim(h, lay, np.zeros(n), np.tile(z, (n, 1)), kind, st=st, vs=vs, i0=i0, n=n, cmd=3, alive=0, **k)


ROOMS = {"sun, light": ("sun in one room", 1.), "sun, heavy": ("sun in one room", 3.), "sun, slab": ("two slabs, sun", 1.),
         "wanted at 17": ("one room wanted at 17", 1.), "sun, small emitter": (dict(sun=(1.5, 0, 0, 0), em=(.05, .10, .10, .10)), 1.),
         "sun, inner room": (dict(sun=(1.5, 0, 0, 0), ua=(.02, .06, .06, .06)), 1.)}
FREEZE = (("may shut, no guard", dict(least=0.)), ("shut if 3 days end over 5", dict(coast=(72., 5.), least=0.)), ("shut if 7 days end over 5", dict(coast=(168., 5.), least=0.)),
          ("shut if for ever over 5", dict(coast=(5000., 5.), least=0.)), ("never under 10 % flow", dict(least=.1)), ("never under 20 % flow", dict(least=.2)),
          ("never under 30 % flow", dict(least=.3)), ("never under 50 % flow", dict(least=.5)))


#: 40 % of the heat, and what a linear valve passes where a valve of unknown curve must stand
MORE = (("never under 40 % flow", dict(least=.4)), ("never under 70 % flow", dict(least=.7)), ("never under 90 % flow", dict(least=.9)))


def hold_row(a):
    """No plan and no chosen moment: 14 days at -25 C without sun after a crash, the pump on its own curve, each room in turn held at a
    share of its heat, the others open; then all held at once. The coldest room, C."""
    room, loss = a; hs, mass = ROOMS[room]; h = sp.HOUSES[hs] if isinstance(hs, str) else sp.house(**hs); h = dict(h, cap=h["cap"] * mass, ua=h["ua"] * loss)
    sp.OUT, sp.SUN = np.full(N, -25.), np.zeros(N); st = bare.start(h); out = f"{room:20s}{loss:6.2f}"
    def coldest(held, y):
        e = np.ones(K); e[held] = y
        return sim(h, "direct", np.zeros(672), np.full((672, K), sp.FREE), NONE, st=st, n=672, cmd=3, alive=0, emerr=e)["rooms"][:, 2].min()
    for y in (1., .2, .3, .4, .5, .6):
        out += f"{min(coldest([r], y) for r in range(K)):8.1f}" + (f"{coldest(list(range(K)), y):7.1f}" if y < 1 else "")
    return out


def freeze_row(a):
    """What a house gains whose valves never shut a room that could freeze. Then a crash at each of 12 hours of the day, 14 days long
    and without sun, at the same mean outdoor temperature and at -25: the coldest any room gets; today's house beside it.
    Houses of half the spike's loss, so that its 6 kW carry them at -25: else today's would freeze as well."""
    room, out, g = a; hs, mass = ROOMS[room]; h = sp.HOUSES[hs] if isinstance(hs, str) else sp.house(**hs); h = dict(h, cap=h["cap"] * mass, ua=h["ua"] / 2)
    h, mod, cop, z = arms(h, "direct", "water", (out + 2., 1., 1.), "as modelled"); r = dict(FREEZE + MORE)[g]
    p = house(h, "direct", "product", ALL, "water", mod, cop, z, snaps=True); b = house(h, "direct", "rule", ALL, "water", mod, cop, z, snaps=True, news=2., **r)
    line = f"{room:20s}{out:5d}  {g:27s}{p['J']:9.2f}{b['J'] - p['J']:+9.2f}{(b['mn'] - h['want']).min():+8.2f}{100 * np.mean([(v[:, 1] < .6).any() for _, _, v, _ in b['snaps']]):6.0f}"
    for cold in (out, -25):
        sp.OUT, sp.SUN = np.full(N, float(cold)), np.zeros(N)
        ours = min(crash(h, "direct", s, ALL, 672, **{k: v for k, v in r.items() if k != "coast"})["rooms"][:, 2].min() for s in b["snaps"])
        line += f"{ours:9.1f}{crash(h, 'direct', (p['snaps'][0][0], p['snaps'][0][1], None, np.full(K, sp.FREE)), NONE, 672)['rooms'][:, 2].min():8.1f}"
    return line


def news_row(a):
    """A thermometer that reports only a change of `res`. It dies at each of 12 hours, if that room's valve is shut then; the
    valve opens after `news` hours without a new value (0: never)."""
    n, res, x = a; h, mod, cop, z = arms(n, "direct", "water", "as spike", "as modelled"); k = dict(res=res, news=x, snaps=True)
    run = lambda **e: house(h, "direct", "rule", ALL, "water", mod, cop, z, days=3, **k, **e)
    p = house(h, "direct", "product", ALL, "water", mod, cop, z); b = house(h, "direct", "rule", ALL, "water", mod, cop, z, **k); g = run(); L = g["log"]
    drop, under, cases = 0., 0., 0
    for hr in range(24, 48, 2):
        for room in np.nonzero(L[hr * 60, 1] < .75)[0]:
            d = run(events={(room, 4): hr})["log"][hr * 60:hr * 60 + 1440, 0, room]; cases += 1
            drop = max(drop, (L[hr * 60:hr * 60 + 1440, 0, room] - d).max()); under = min(under, d.min() - h["want"][room])
    return f"{n:23s}{res:5.1f}{x:6.1f}{b['J'] - p['J']:+9.2f}{b['moves'].max():6.1f}{100 * b['shut'].max():6.1f}{cases:6d}{drop:8.2f}{under:+8.2f}"


def flow_row(a):
    """Minimum flow as a share of all circuits. live: a thermostat counts as open as it stands; standing: it counts 0, as it can
    close by itself; spare: besides, the largest open one counts 0. Then a crash of 24 h at each of 12 hours."""
    n, need, houses = a; kind = dict(bare=ALL, mixed=MIX)[houses]; h, mod, cop, z = arms(n, "direct", "water", "as spike", "as modelled")
    p = house(h, "direct", "product", ALL, "water", mod, cop, z); out = f"{n:23s}{houses:7s}{need:5.2f}{p['J']:9.2f}"; share = h["em"] / h["em"].sum()
    for r in (dict(standing=0), dict(standing=1), dict(standing=1, reserve=1)):
        b = house(h, "direct", "rule", kind, "water", mod, cop, z, snaps=True, news=2., need=need, **r); low, hours, lost = 1., 0., 0
        for s in b["snaps"]:
            c = crash(h, "direct", s, kind, N, need=need); low = min(low, c["low"]); hours = max(hours, c["lowm"] / 60)
            op = [share[j] * (s[2][j, 1] > .5) for j in range(K) if kind[j] == 2]; lost += sum(op) >= need - 1e-9 and sum(op) - max(op) < need - 1e-9
        out += f"{b['J'] - p['J']:+9.2f}{b['low']:6.2f}{b['moves'].max():6.1f}{low:6.2f}{hours:6.1f}{lost:5d}"
    return out


def stuck_row(a):
    """One shut valve sticks (it does not answer) at the first hour of the third day at which it is shut; the others make up for its
    share. quiet: our side does not know and goes on counting what it told the valve."""
    n, need = a; h, mod, cop, z = arms(n, "direct", "water", "as spike", "as modelled"); out = f"{n:23s}{need:5.2f}"
    k = dict(news=2., need=need, days=4, snaps=True)
    p = house(h, "direct", "product", ALL, "water", mod, cop, z, days=4); g = house(h, "direct", "rule", ALL, "water", mod, cop, z, **k); L = g["log"]
    at = [(hr, r) for hr in range(48, 72) for r in range(K) if L[hr * 60, 1, r] < .75]
    if not at: return out + "   never lowered"
    hr, r = at[0]
    for col in (6, 5):
        d = house(h, "direct", "rule", ALL, "water", mod, cop, z, events={(r, col): hr}, **k); D = d["log"][hr * 60:]; o = [j for j in range(K) if j != r]
        out += f"{d['J'] - g['J']:+9.2f}{D[:, 0, r].min() - h['want'][r]:+8.1f}{(D[:, 0, o] - h['want'][o]).min():+8.1f}{d['low']:7.2f}{d['lowm'] / 60:7.1f}"
    return out + f"   room {r + 1} at {hr} h"


BELIEF = ((.5, .5), (.5, .7), (.5, .9), (.7, .7), (.9, .9), (0., .5), (0., 0.))


if os.environ.get("UNKNOWN"): BELIEF = ((.9, .5), (.9, .7), (.9, .9))   # the curve is not known: reckon with little


def belief_row(a):
    """The plan reckons with one least opening, the valve has another. J minus today's, for each pair."""
    room, out = a; hs, mass = ROOMS[room]; h = sp.HOUSES[hs] if isinstance(hs, str) else sp.house(**hs); h = dict(h, cap=h["cap"] * mass, ua=h["ua"] / 2)
    h, mod, cop, z = arms(h, "direct", "water", (out + 2., 1., 1.), "as modelled"); p = house(h, "direct", "product", ALL, "water", mod, cop, z)
    return f"{room:20s}{out:5d}{p['J']:9.2f}" + "".join(f"{house(h, 'direct', 'rule', ALL, 'water', mod, cop, z, news=2., believed=b, least=t)['J'] - p['J']:+10.2f}" for b, t in BELIEF)


def free_row(a):
    """Heat the pump does not make (a fire in the water circuit, 18 to 22 h): a crash at each of 12 hours; heat that finds no open room."""
    n, need, size = a; fire = sp.FIRE.copy(); sp.FIRE = fire * size; h, mod, cop, z = arms(dict(sp.HOUSES[n], fire=1.), "direct", "water", "as spike", "as modelled")
    p = house(h, "direct", "product", ALL, "water", mod, cop, z, snaps=True); b = house(h, "direct", "rule", ALL, "water", mod, cop, z, snaps=True, news=2., need=need)
    out = f"{n:23s}{4 * size:5.1f}{need:6.2f}{b['J'] - p['J']:+9.2f}"
    for got, kd in ((p["snaps"], NONE), (b["snaps"], ALL)):
        r = [crash(h, "direct", s, kd, N) for s in got]; out += f"{max(x['refused'] for x in r):9.2f}{max(x['water'] for x in r):8.1f}"
    sp.FIRE = fire
    return out


if __name__ == "__main__":
    what, pick = sys.argv[1], sys.argv[2:]; lib(); sp._lib()
    fn, jobs, head = dict(
        belief=(belief_row, [(n, o) for o in (-25, 0, -15) for n in ROOMS], f"{'room':20s}{'out C':>5s}{'J today':>9s}" + "".join(f"{f'{b:g}/{t:g}':>10s}" for b, t in BELIEF)
                + "\n(J minus today's; least share of the heat the plan reckons with / the valve has)"),
        hold=(hold_row, [(n, x) for n in ROOMS for x in (.3, .5)], f"{'room':20s}{'loss':>6s}{'open':>8s}" + "".join(f"{f'{y} %: one':>8s}{'all':>7s}" for y in (20, 30, 40, 50, 60))),
        freeze=(freeze_row, [(n, o, g) for o in (-25, -15, 0) for n in ROOMS for g, _ in FREEZE],
                f"{'room':20s}{'out C':>5s}  {'rule':27s}{'J today':>9s}{'J-today':>9s}{'lowest':>8s}{'shut%':>6s}{'crash':>9s}{'today':>8s}{'then -25':>9s}{'today':>8s}"
                + "\n(lowest: under its wish while we run, K; shut%: of 12 moments of a day, those with a valve shut; then the coldest room, C, after a crash of 14 days without sun)"),
        news=(news_row, [(n, r, x) for n in SUNNY for r in (.1, .5) for x in (0., 2., 6.)],
              f"{'house':23s}{'step':>5s}{'news':>6s}{'J-today':>9s}{'moves':>6s}{'shut%':>6s}{'cases':>6s}{'drop K':>8s}{'lowest':>8s}"
              + "\n(step: the change a thermometer reports, K; news: hours without a new value after which the valve opens; drop: the room against the same house with a live thermometer, 24 h)"),
        flow=(flow_row, [(n, f, k) for n in SUNNY for k in ("bare", "mixed") for f in (.25, .4, .6)],
              f"{'house':23s}{'valves':7s}{'need':>5s}{'J today':>9s}" + "".join(f"{t:>38s}" for t in ("live", "standing", "standing + a spare"))
              + "\n(each: J minus today's, least open share, moves a day; after a crash the least open share, most hours of 24 under the need; of 12 moments, those at which one more valve failing takes the flow under)"),
        stuck=(stuck_row, [(n, f) for n in SUNNY for f in (0., .4, .6)],
               f"{'house':23s}{'need':>5s}{'the valve is known not to answer':>39s}{'it lies: says what it was told':>39s}"
               + "\n(each: J minus the same house whole, four days; its room and the coldest other room under their wish, K; least open share; hours under the need)"),
        free=(free_row, [(n, f, s) for n in ("sun in one room", "one room wanted at 17") for s in (1., 2.) for f in (0., .25, .4, .6)],
              f"{'house':23s}{'fire':>5s}{'need':>6s}{'J-today':>9s}{'today':>17s}{'bare valves':>17s}\n(each: kWh that found no room, hottest water C)"),
    )[what]
    if what == "freeze" and "more" in pick: jobs = [(n, o, g) for n, o, g in jobs if g == "may shut, no guard"]; jobs = [(n, o, g) for n, o, _ in jobs for g, _ in MORE]; pick.remove("more")
    jobs = [j for j in jobs if what != "news" or j[1] < .5 or j[2] == 2.]
    jobs = [j for j in jobs if all(int(x) in j if x.lstrip("-").isdigit() else x in " ".join(map(str, j)) for x in pick)]; print(head, flush=True)
    with Pool(int(os.environ.get("PROCS", "2"))) as pool:
        for r in pool.imap(calm, [(fn, j) for j in jobs]): print(r, flush=True)
