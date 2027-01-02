"""The owner's limits of 2 January 2027 on the minute plant of bare.py: a valve that takes a position down to 25 %, an open-or-shut valve
shut before it is proven but never more than half of them, and half the rooms in very cold weather (`most` of valves.c: 2 of 4 rooms).
Not production code; it never merges. Run: [PROCS=4] python3 limits.py <share|crash|edge|reckon|gain|flow|cells|null|need|order|days|slab6> [words that pick rows]"""
import itertools, os, sys
import numpy as np
import spike as sp
import bare
from bare import ALL, K, N, arms, house, lib, sim
from fail import NONE, ROOMS, SUNNY, crash
from multiprocessing import Pool
#: the share of a room's heat behind a lowered valve: shut; equal percentage, linear and quick opening at 25 % (share()); the first is also `least`
SHUT, EQUAL, LINEAR, QUICK = 0., .13, .5, .9
KINDS = (("shut", SHUT), ("25 % equal", EQUAL), ("25 % linear", LINEAR), ("25 % quick", QUICK))
PAIRS = [list(c) for c in itertools.combinations(range(K), 2)]


def room_house(room, loss=.5):
    hs, mass = ROOMS[room]; h = sp.HOUSES[hs] if isinstance(hs, str) else sp.house(**hs)
    return dict(h, cap=h["cap"] * mass, ua=h["ua"] * loss)


def share():
    """Heat share at 25 % and at 75 %, and the position that gives a share, by curve and emitter (the review's formula: the water drop each emitter has at full flow)."""
    eq = lambda R, d=0.: lambda p: np.where(p > d, R ** (np.clip((p - d) / (1 - d), 0, 1) - 1.), 0.)
    curves = {"linear": lambda p: p, "linear, first tenth dead": lambda p: np.clip((p - .1) / .9, 0, 1), "quick opening": np.sqrt, "equal percentage, 50": eq(50.),
              "equal percentage, 100": eq(100.), "eq. percentage 50, first tenth dead": eq(50., .1),
              "ball": lambda p: np.interp(p, np.linspace(0, 1, 11), [0, .01, .04, .09, .16, .26, .38, .54, .74, .92, 1])}
    emit = {"45/35": (45., 35., 1.3), "55/45": (55., 45., 1.3), "55/35": (55., 35., 1.3), "floor": (35., 30., 1.1)}
    def q(em, f):
        s, r, n = em; a, b = s - 21, r - 21; ntu = b ** (1 - n) - a ** (1 - n)
        return np.where(f > 1e-6, f * (a - (a ** (1 - n) + ntu / np.maximum(f, 1e-9)) ** (1 / (1 - n))) / (a - b), 0.)
    p = np.linspace(0, 1, 1001); print(f"{'curve':37s}{'flow at 25 %':>13s}" + "".join(f"{e:>9s}" for e in emit) + f"{'13 %':>8s}{'30 %':>6s}{'50 %':>6s}{'70 %':>6s}" + "\n(heat at 25 % by emitter, % of the heat of an open valve; then the position that gives at least that share on every emitter)")
    for n, c in curves.items():
        lo = np.min([q(e, c(p)) for e in emit.values()], 0)
        print(f"{n:37s}{100 * float(c(np.array(.25))):13.1f}" + "".join(f"{100 * float(q(e, c(np.array(.25)))):9.0f}" for e in emit.values()) + f"{100 * p[np.argmax(lo >= .13)]:8.0f}" + "".join(f"{100 * p[np.argmax(lo >= x)]:6.0f}" for x in (.3, .5, .7)))


def held(h, out, rooms, y, shift, hours=336, trace=False):
    """After a crash: `rooms` stay at share y of their heat, the others open, no sun, the pump on its curve moved by `shift`. Lowest temperature, C, of any room."""
    sp.OUT, sp.SUN = np.full(N, float(out)), np.zeros(N); e = np.ones(K); e[rooms] = y; n = hours * 2
    r = sim(h, "direct", np.zeros(n), np.full((n, K), sp.FREE), NONE, st=bare.start(h), n=n, cmd=3, alive=0, emerr=e, shift=shift, log=trace)
    return r["log"][:, 0].min(1) if trace else r["rooms"][:, 2].min()


def groups(h, out, y, shift, hours=336):
    return (min(held(h, out, [r], y, shift, hours) for r in range(K)), min(held(h, out, p, y, shift, hours) for p in PAIRS), held(h, out, list(range(K)), y, shift, hours))


def crash_row(a):
    """The coldest room after 14 days: one room lowered, half, all. Then hours until the one room alone is under 5 C."""
    room, out, shift = a; h = room_house(room); line = f"{room:20s}{out:5d}{shift:6.1f}{held(h, out, [], 1., shift):8.1f}"
    for _, y in KINDS[:3]:
        g = groups(h, out, y, shift); tr = [held(h, out, [r], y, shift, trace=True) < 5 for r in range(K)]
        t = min((np.argmax(x) / 60 if x.any() else 1e9) for x in tr); line += "".join(f"{v:7.1f}" for v in g) + (f"{t:6.0f}" if t < 1e9 else "     -")
    return line


def edge_row(a):
    """The warmest outdoor temperature (constant) at which a room goes under 5 C within 14 days; does the house's own loss or mass move it?"""
    room, loss, mass, doors = a; h = room_house(room, loss); h = dict(h, cap=h["cap"] * mass, link=h["link"] * (doors == 'open')); line = f"{room:20s}{loss:5.2f}{mass:5.1f}{doors:>6s}"
    for shift in (0., -6.):
        for _, y in KINDS[:3]:
            for j in range(3):
                lo, hi = -40., 20.
                for _ in range(8):
                    m = (lo + hi) / 2; lo, hi = (m, hi) if groups(h, m, y, shift)[j] < 5 else (lo, m)
                line += f"{hi:6.0f}" if hi > -39.5 else "     -"
    return line


def need_row(a):
    """The least share of its heat at which no room goes under 5 C (and under 0 C) within 14 days, the pump left 6 K low: one room lowered, half, all. wall: the rooms share no heat (doors shut, own walls)."""
    room, out, wall = a; h = room_house(room); h = dict(h, link=0. if wall else h["link"]); line = f"{room:20s}{out:5d}{'shut' if wall else 'open':>6s}{held(h, out, [], 1., -6.):8.1f}"
    for y in (SHUT, EQUAL, LINEAR): line += f"{groups(h, out, y, -6.)[0]:7.1f}"
    for goal in (5., 0.):
        for j in range(3):
            lo, hi = 0., 1.
            for _ in range(7):
                m = (lo + hi) / 2; lo, hi = (m, hi) if groups(h, out, m, -6.)[j] < goal else (lo, m)
            line += f"{100 * hi:7.0f}"
    return line


def slab6():
    """The review's house short of heat with one thick slab, flat price, frost, six days: J a day, less today's."""
    lib(); sp._lib(); h, mod, cop, z = arms(sp.house(sun=(1.5, 0, 0, 0), slab=(8., 0, 0, 0)), "direct", "water", (-5., 1., 0.), "as modelled")
    p = house(h, "direct", "product", ALL, "water", mod, cop, z, days=6); print(f"today {p['J'] / 6:.1f} a day; less today's:")
    for n, kind, r in (("thermostats, the approved plan", bare.TH, {}),) + tuple((n, ALL, dict(r, news=2.)) for n, r in ARMS):
        b = house(h, "direct", "rule", kind, "water", mod, cop, z, days=6, **r); print(f"{n:32s}{(b['J'] - p['J']) / 6:+7.2f}", flush=True)


def days():
    """After 1, 3 and 14 days: the coldest of the six kinds of room, C; one room lowered, half of them, all; and one room with the doors shut."""
    lib(); sp._lib(); print(f"{'out C':>5s}{'pump':>6s}  {'valve':12s}" + "".join(f"{t:>21s}" for t in ("one room", "half", "all", "one, doors shut")) + "\n(each: after 1, 3 and 14 days)")
    hs = [room_house(r) for r in ROOMS]
    for out, shift in itertools.product((-25, -15, -5), (0., -6.)):
        for n, y in (("open", 1.),) + KINDS[:3]:
            line = f"{out:5d}{shift:6.1f}  {n:12s}"
            for j, link in ((0, 1.), (1, 1.), (2, 1.), (0, 0.)):
                line += "".join(f"{min(groups(dict(h, link=h['link'] * link), out, y, shift, d)[j] for h in hs):7.1f}" for d in (24, 72, 336))
            print(line, flush=True)


def order_row(a):
    """Which room opens first at the limit: the coolest against its ceiling, or the warmest. J minus today's, and the coldest room after a crash."""
    room, out = a; h, mod, cop, z = arms(room_house(room), "direct", "water", (out + 2., 1., 1.), "as modelled"); p = house(h, "direct", "product", ALL, "water", mod, cop, z); line = f"{room:20s}{out:5d}{p['J']:9.2f}"
    for least, bel in ((SHUT, 0.), (EQUAL, B), (LINEAR, B)):
        for o in (1., -1.):
            sp.OUT, sp.SUN = (bare.BASE["OUT"] + out + 2., bare.BASE["SUN"]); g = house(h, "direct", "rule", ALL, "water", mod, cop, z, news=2., snaps=True, least=least, believed=bel, most=HALF, order=o)
            sp.OUT, sp.SUN = np.full(N, float(out)), np.zeros(N)
            line += f"{g['J'] - p['J']:+9.2f}{min(crash(h, 'direct', s, ALL, 672, shift=-6., least=least)['rooms'][:, 2].min() for s in g['snaps']):6.1f}{g['moves'].max():5.1f}"
    return line


RECKON = ((.3, EQUAL), (.5, EQUAL), (.9, EQUAL), (.3, LINEAR), (.5, LINEAR), (.9, LINEAR), (.3, QUICK), (.5, QUICK), (.9, QUICK))


def reckon_row(a):
    room, out = a; h, mod, cop, z = arms(room_house(room), "direct", "water", (out + 2., 1., 1.), "as modelled"); p = house(h, "direct", "product", ALL, "water", mod, cop, z)
    return f"{room:20s}{out:5d}{p['J']:9.2f}" + "".join(f"{house(h, 'direct', 'rule', ALL, 'water', mod, cop, z, news=2., believed=b, least=t)['J'] - p['J']:+10.2f}" for b, t in RECKON)


B = float(os.environ.get("RECKON", ".7"))
HALF = K // 2
#: the note of round 2, then the owner's limits; `half` as in very cold weather; an unproven valve always half
ARMS = (("75 %, half heat", dict(least=.5, believed=.9)), ("75 %, 90 % heat", dict(least=.9, believed=.9)),
        ("25 % equal", dict(least=EQUAL, believed=B)), ("same, half", dict(least=EQUAL, believed=B, most=HALF)),
        ("25 % linear", dict(least=LINEAR, believed=B)), ("same, half", dict(least=LINEAR, believed=B, most=HALF)),
        ("25 % quick", dict(least=QUICK, believed=B)),
        ("proven", dict(least=SHUT, believed=0.)), ("unproven, half", dict(least=SHUT, believed=0., most=HALF)))


def gain_row(a):
    """J minus today's; comfort: Kh under the wish minus today's; and of a crash at each of 12 hours of the day, the coldest room after 14 days without sun at the same weather, the pump left 6 K low."""
    room, out = a; h, mod, cop, z = arms(room_house(room), "direct", "water", (out + 2., 1., 1.), "as modelled"); p = house(h, "direct", "product", ALL, "water", mod, cop, z)
    a, b, c = (f"{room:20s}{out:5d}  {n:9s}" for n in ("J", "Kh under", "crash C")); a += f"{p['J']:9.2f}"; b += f"{p['under']:9.2f}"; c += f"{held(h, out, [], 1., -6.):9.1f}"; keep = sp.OUT, sp.SUN
    for _, r in ARMS:
        sp.OUT, sp.SUN = (bare.BASE["OUT"] + out + 2., bare.BASE["SUN"]); g = house(h, "direct", "rule", ALL, "water", mod, cop, z, news=2., snaps=True, **r)
        sp.OUT, sp.SUN = np.full(N, float(out)), np.zeros(N)
        t = min(crash(h, "direct", s, ALL, 672, shift=-6., least=r["least"])["rooms"][:, 2].min() for s in g["snaps"])
        a += f"{g['J'] - p['J']:+17.2f}"; b += f"{g['under'] - p['under']:+17.2f}"; c += f"{t:17.1f}"
    return "\n".join((a, b, c))


def flow_row(a):
    """B4 at the new limits: a lowered valve counts 0. Least open share (of heat) while we run and in 24 h after a crash at each of 12 hours, hours of them under the need, moves a day."""
    n, need, houses = a; kind = dict(bare=ALL, mixed=bare.MIX)[houses]; h, mod, cop, z = arms(n, "direct", "water", "as spike", "as modelled")
    p = house(h, "direct", "product", ALL, "water", mod, cop, z); out = f"{n:23s}{houses:7s}{need:5.2f}{p['J']:9.2f}"
    share = h['em'] / h['em'].sum(); bare_ = np.array(kind) == 2; able = [not b or (share * bare_).sum() - share[j] >= need - 1e-9 for j, b in enumerate(bare_)]
    for r in (ARMS[0][1], ARMS[2][1], ARMS[7][1], ARMS[8][1]):
        b = house(h, "direct", "rule", kind, "water", mod, cop, z, snaps=True, news=2., need=need, able=able, **r)
        c = [crash(h, "direct", s, kind, N, need=need, least=r["least"], shift=-6.) for s in b["snaps"]]
        out += f"{b['J'] - p['J']:+9.2f}{b['low']:6.2f}{b['moves'].max():5.1f}{min(x['low'] for x in c):6.2f}{max(x['lowm'] for x in c) / 60:5.1f}"
    return out


def cells_row(a):
    n, lay, cmd, w = a; h, mod, cop, z = arms(n, lay, cmd, w, "as modelled"); p = house(h, lay, "product", ALL, cmd, mod, cop, z); out = f"{n:23s}{lay:7s}{cmd:6s}{w:11s}{p['J']:9.2f}"
    for i in (0, 2, 4, 6, 7, 8):
        b = house(h, lay, "rule", ALL, cmd, mod, cop, z, news=2., **ARMS[i][1]); out += f"{b['J'] - p['J']:+17.2f}"
    return out


def null_row(a):
    """A home without bare valves (thermostats, or nothing of ours): the same with and without the limits, to the last bit."""
    n, w = a; h, mod, cop, z = arms(n, "direct", "water", w, "as modelled"); line = f"{n:23s}{w:11s}"
    for kind in (bare.TH, NONE):
        x, *ys = (house(h, "direct", "rule", kind, "water", mod, cop, z, snaps=True, **r) for r in ({}, dict(most=HALF, least=SHUT), dict(least=EQUAL), dict(least=.5)))   # every state of round 4's rule
        line += f"{'same' if all(x['J'] == y['J'] and (x['log'] == y['log']).all() for y in ys) else 'DIFFERENT':>12s}"
    return line


if __name__ == "__main__":
    what, pick = sys.argv[1], sys.argv[2:]
    if what in ("share", "days", "slab6"): sys.exit(dict(share=share, days=days, slab6=slab6)[what]())
    lib(); sp._lib(); three = f"{'one':>7s}{'half':>7s}{'all':>7s}"; ahead = "".join(f"{n:>17s}" for n, _ in ARMS)
    fn, jobs, head = dict(
        crash=(crash_row, [(n, o, s) for o in (-25, -15, -5) for s in (0., -6.) for n in ROOMS], f"{'room':20s}{'out C':>5s}{'pump':>6s}{'today':>8s}" + "".join(f"{f'{n} ({100 * y:.0f} % heat)':>27s}" for n, y in KINDS[:3]) + f"\n{'':39s}" + (three + f"{'h':>6s}") * 3
               + "\n(14 days without sun; coldest room, C; pump: its curve moved by our last order, K; h: hours until the one lowered room is under 5 C)"),
        edge=(edge_row, [(n, *c) for c in ((.5, 1., 'open'), (.5, 1., 'shut'), (.3, 1., 'open'), (.5, 3., 'open')) for n in ROOMS], f"{'room':20s}{'loss':>5s}{'mass':>5s}{'doors':>6s}" + "".join(f"{f'{n}, pump {s:+.0f}':>18s}" for s in (0, -6) for n, _ in KINDS[:3]) + f"\n{'':36s}" + f"{'one':>6s}{'half':>6s}{'all':>6s}" * 6 + "\n(outdoors, C, under which a room goes under 5 C within 14 days)"),
        need=(need_row, [(n, o, w) for o in (-25, -15, -5) for w in (False, True) for n in ROOMS], f"{'room':20s}{'out C':>5s}{'doors':>6s}{'today':>8s}{'one lowered, C':>21s}{'least heat %, 5 C':>21s}{'least heat %, 0 C':>21s}\n{'':39s}{'shut':>7s}{'equal':>7s}{'linear':>7s}" + f"{'one':>7s}{'half':>7s}{'all':>7s}" * 2),
        order=(order_row, [(n, o) for o in (-25, -15, -5) for n in ROOMS], f"{'room':20s}{'out C':>5s}{'J today':>9s}" + "".join(f"{t:>20s}" for n in ("shut", "equal", "linear") for t in (n + ", coolest", n + ", warmest")) + "\n(each: J minus today's, coldest room after a crash, moves a day)"),
        reckon=(reckon_row, [(n, o) for o in (-25, -5) for n in ROOMS], f"{'room':20s}{'out C':>5s}{'J today':>9s}" + "".join(f"{f'{b:g}/{t:g}':>10s}" for b, t in RECKON) + "\n(J minus today's; share of the heat the plan reckons with / the valve has)"),
        gain=(gain_row, [(n, o) for o in (-25, -15, -5, 0) for n in ROOMS], f"{'room':20s}{'out C':>5s}{'':11s}{'today':>9s}" + ahead),
        flow=(flow_row, [(n, f, k) for n in SUNNY for k in ("bare", "mixed") for f in (.25, .4, .6)], f"{'house':23s}{'valves':7s}{'need':>5s}{'J today':>9s}" + "".join(f"{t:>31s}" for t in ("75 %, half heat", "25 % equal", "proven", "unproven, half"))
              + "\n(each: J minus today's, least open share, moves a day; after a crash the least open share and most hours of 24 under the need)"),
        cells=(cells_row, [(*d, w) for d in bare.DIRECT + bare.VALVE for w in bare.WEATHER], f"{'house':23s}{'layout':7s}{'pump':6s}{'weather':11s}{'J today':>9s}" + "".join(f"{ARMS[i][0]:>17s}" for i in (0, 2, 4, 6, 7, 8))),
        null=(null_row, [(n, w) for n in sp.HOUSES for w in bare.WEATHER], f"{'house':23s}{'weather':11s}{'thermostats':>12s}{'no valves':>12s}"),
    )[what]
    jobs = [j for j in jobs if all(int(x) in j if x.lstrip("-").isdigit() else x in " ".join(map(str, j)) for x in pick)]; print(head, flush=True)
    with Pool(int(os.environ.get("PROCS", "4"))) as pool:
        for r in pool.imap(fn, jobs, chunksize=1): print(r, flush=True)
