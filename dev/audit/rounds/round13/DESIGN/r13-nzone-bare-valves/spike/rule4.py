"""Round 4, the lead's limits: an unproven open-or-shut valve is lowered from +5 C only, an unproven position valve to 25 % from +2 C and else not under 75 %,
both by the reading and by the coldest hour of the next 24 (the forecast is taken as perfect). A proven valve has no limit. Not production code; it never merges.
The house is the second review's own model (reviewhouse.py, its ownhouse.py unchanged): four rooms, no sun, no people, the pump left 6 K low.
Weather: ten Stockholm years by the hour, wx/stockholm.json of probe/pre-t-review-design-r13-nzone-bare-valves-3.
Run: python3 rule4.py <steady|proven|turn|year> [<weather.json>]"""
import json, sys
import numpy as np
from multiprocessing import Pool
from reviewhouse import EMIT, SIZE, WANT, DES, eq, emitter, crash
#: THE TWO NUMBERS the owner may move, outdoors C
LOWER_FROM_C = dict(switch=5., position=2.)
AHEAD_H = 24
WALL = .2                                                      # reviewhouse.DOOR: door shut, an inner wall to warm rooms
F = {"shut": 0., "equal percentage, 25 %": float(eq(np.array(.25))), "linear, 25 %": .25, "equal percentage, 75 %": float(eq(np.array(.75))), "linear, 75 %": .75, "open": 1.}


def run(em, f, door, out, rooms, size=.7, shift=-6., dt=.5, opens=None, air=8., wall=40., marks=(72, 168, 336)):
    """out: [starts, hours]. Lowest temperature of the first room up to each mark, [marks, starts]. opens: hours after which the lowered valves open by themselves."""
    S, K = len(out), 4; fl = np.ones((1, K)); fl[:, :rooms] = f; sz = np.ones((1, K)); sz[:, 0] = size; T = np.full((S, K), WANT); M = T - .35 * (T - out[:, :1])
    low = np.full(S, 99.); res = []; gi, go = 2 / 3 / .35, 2 / 3 / .65
    for i in range(int(marks[-1] / dt)):
        o = out[:, int(i * dt)][:, None]; W = WANT + (em[0] - WANT) * (np.clip(WANT - o, 0, None) / (WANT - min(DES, out.min()))) ** (1 / em[2]) + shift
        if opens is not None and i * dt >= opens: fl = np.ones((1, K))
        q = emitter(W, T, em, sz, fl) * (WANT - min(DES, out.min())); mean = (T.sum(1, keepdims=True) - T) / (K - 1)
        T = T + dt / air * (q - (T - o) / 3 - gi * (T - M) + door * (mean - T)); M = M + dt / wall * (gi * (T - M) - go * (M - o)); low = np.minimum(low, T[:, 0])
        if (i + 1) * dt in marks: res.append(low.copy())
    return np.array(res)


def steady():
    print("steady weather, door shut with an inner wall; coldest lowered room after 1 / 3 / 14 days, C; worst of four emitters and two sizes\n" + f"{'outdoors':>8s}  {'valve stands':26s}{'one room':>22s}{'as many as the rule allows':>32s}")
    def w(n, r, o): return " / ".join(f"{x:.1f}" for x in min((crash(EMIT[e], F[n], WALL, s, o, -6., r) for e in EMIT for s in SIZE), key=lambda x: x[2]))
    for n, outs, r in (("open", (-25, -15, -5, 2, 5), 1), ("shut", (LOWER_FROM_C["switch"], 8), 2), ("equal percentage, 25 %", (LOWER_FROM_C["position"], 5), 4), ("linear, 25 %", (LOWER_FROM_C["position"], 5), 4), ("equal percentage, 75 %", (-25, -15, -5, 0), 4), ("linear, 75 %", (-25, -15, -5, 0), 4)):
        for o in outs: print(f"{o:8.0f}  {n:26s}{w(n, 1, o):>22s}{w(n, r, o) + f' ({r} of 4)':>32s}", flush=True)


def proven():
    print("a proven valve that opens by itself 2 h after the crash; lowest in 14 days, C, and in brackets the same room never lowered; worst of emitters and sizes, door shut, all four rooms")
    for o in (-25, -15, -5, 5):
        out = np.full((1, 337), float(o)); g = lambda f, h: min(run(EMIT[e], f, WALL, out, 4, s, opens=h, dt=.25)[-1, 0] for e in EMIT for s in SIZE)
        print(f"{o:5d}  shut {g(0., 2):5.1f}   at 25 %, equal percentage {g(F['equal percentage, 25 %'], 2):5.1f}   ({g(1., 0):.1f});   if its timer breaks: shut {g(0., None):.1f}, 25 % {g(F['equal percentage, 25 %'], None):.1f}", flush=True)


def load():
    X = np.array([np.nan if v is None else v for v in json.load(open(sys.argv[2]))["hourly"]["temperature_2m"]]); return X[~np.isnan(X)]


def ahead(X): return np.lib.stride_tricks.sliding_window_view(X, AHEAD_H + 1).min(1)


def turn_row(a):
    n, limit, rooms, door = a; X = load(); A = ahead(X); H = 336; st = np.arange(0, len(X) - H - AHEAD_H - 1, 12); heat = X[st] < 15; ix = st[heat & (A[st] >= limit)]
    out = np.lib.stride_tricks.sliding_window_view(X, H)[ix]; r = np.array([run(EMIT[e], F[n], door, out, rooms) for e in EMIT]).min(0); all_ = heat.sum()
    return f"{n:26s}{'none' if limit < -90 else f'{limit:+.0f}':>6s}{rooms:4d} {'shut' if door == WALL else 'open':5s}{100 * len(ix) / all_:7.0f}" + "".join(f"{x.min():8.1f}{100 * np.mean(x < 5):6.1f}{100 * (x < 5).sum() / all_:6.1f}{100 * np.mean(x < 0):6.1f}" for x in r)


def turn():
    s, p = LOWER_FROM_C["switch"], LOWER_FROM_C["position"]; e, l = "equal percentage, 25 %", "linear, 25 %"
    print("a crash every 12 h of the heating season (under 15 C) of ten years, the weather goes on; worst of four emitters, 70 % size; within 3, 7, 14 days:\ncoldest C, % of the crashes with this valve lowered that bring the room under 5 C, the same in % of all crashes, % under 0 C; 'may': % of the crashes at which the limit lets the valve be lowered")
    print(f"{'valve stands':26s}{'from':>6s}{'of 4':>4s} {'door':5s}{'may':>7s}" + "".join(f"{f'{d} days: C':>8s}{'<5':>6s}{'all':>6s}{'<0':>6s}" for d in (3, 7, 14)))
    jobs = [("shut", s, 1, WALL), ("shut", s, 2, WALL), ("shut", s, 2, 1.5), ("shut", s + 3, 2, WALL), (e, p, 1, WALL), (e, p, 4, WALL), (e, p, 2, 1.5), (e, p + 3, 4, WALL), (l, p, 4, WALL), ("equal percentage, 75 %", -99., 4, WALL), ("linear, 75 %", -99., 4, WALL), ("open", -99., 1, WALL)]
    with Pool(4) as q:
        for r in q.imap(turn_row, jobs, 1): print(r, flush=True)


def year():
    """The plant's gain rows (out/gain-limits.out, out/gain-warm.out) over the days of the ten years; a day is split by the share of its hours in which the rule lets the valve be lowered."""
    import os
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); G = {}; ARM = ("75eq", "75lin", "25eq", "25eq half", "25lin", "25lin half", "25quick", "proven", "unproven half")
    for f in ("gain-limits.out", "gain-warm.out"):
        for x in open(os.path.join(here, f)):
            if "  J  " in x and not x.startswith("room"): G[x[:20].strip(), int(x[20:25])] = [float(v) for v in x.split(" J ")[1].split()]
    T = sorted({o for _, o in G}); rooms = [r for r in dict.fromkeys(r for r, _ in G) if r != "sun, inner room"]; X = load(); A = ahead(X); D = len(A) // 24; mean = X[:D * 24].reshape(D, 24).mean(1); yrs = D / 365.25
    val = lambda r, i: np.interp(mean, T + [15], [G[r, t][i] for t in T] + [0.]) / 2; free = lambda l: (A[:D * 24].reshape(D, 24) >= l).mean(1)
    def g(rs, warm, cold, l): w = free(l); return 100 * sum((w * val(r, 1 + ARM.index(warm)) + (0 if cold is None else (1 - w) * val(r, 1 + ARM.index(cold)))).sum() for r in rs) / sum(val(r, 0).sum() for r in rs)
    s, p = LOWER_FROM_C["switch"], LOWER_FROM_C["position"]; cases = (("open or shut, unproven", "unproven half", None, s), ("open or shut, proven", "proven", None, -99), ("equal percentage, unproven", "25eq", "75eq", p), ("equal percentage, proven", "25eq", None, -99), ("linear, unproven", "25lin", "75lin", p), ("linear, proven", "25lin", None, -99))
    print("what a year gives, % of today's cost plus discomfort (proven position valves: 25 % in all weather)\n" + f"{'valve':30s}{'five rooms':>11s}{'without 17':>11s}" + "".join(f"{r:>20s}" for r in rooms))
    for n, w, c, l in cases: print(f"{n:30s}{g(rooms, w, c, l):11.1f}{g([r for r in rooms if r != 'wanted at 17'], w, c, l):11.1f}" + "".join(f"{g([r], w, c, l):20.1f}" for r in rooms))
    print("\nthe two numbers moved, five rooms\n  open or shut, unproven, from: " + ", ".join(f"{l:+d} C {g(rooms, 'unproven half', None, l):.1f}" for l in (-5, 0, 2, 5, 8)))
    for n, a, b in (("equal percentage", "25eq", "75eq"), ("linear", "25lin", "75lin")): print(f"  {n}, 25 % from: " + ", ".join(f"{l:+d} C {g(rooms, a, b, l):.1f}" for l in (-5, 0, 2, 5)) + f", never {g(rooms, b, b, 0):.1f}")
    warm = X[:len(A)] < 15
    for n, l in LOWER_FROM_C.items():
        on = A >= l; back = np.empty(len(A), bool); z = False
        for i, v in enumerate(A): z = v >= l + (0 if z else 1); back[i] = z
        print(f"  {n}: {100 * on[warm].mean():.0f} % of the heating hours are free; the rule changes its mind {np.abs(np.diff(on.astype(int))).sum() / yrs:.0f} times a year, {np.abs(np.diff(back.astype(int))).sum() / yrs:.0f} if it frees only 1 K over the limit")


if __name__ == "__main__": dict(steady=steady, proven=proven, turn=turn, year=year)[sys.argv[1]]()
