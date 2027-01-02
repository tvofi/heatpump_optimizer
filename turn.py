"""Reviewer's second model of a crash while the weather goes on. Own code: emitter as 60 pieces of pipe (no closed form), rooms and walls stepped exactly
(matrix exponential) with the heat held for 15 min, water from the weather curve. Same meaning of the inputs as before: one room's loss 1 per K (1/3 by air),
air 8 h, wall 40 h, inner wall .2, emitters hold 21 C at -20 C when open, the lowered room's emitter 70 %, last order 6 K low, no sun. Run: turn.py <wx.json>"""
import json, sys, itertools
import numpy as np
from scipy.linalg import expm
from multiprocessing import Pool
EM = {"45/35": (45, 35, 1.3), "55/45": (55, 45, 1.3), "55/35": (55, 35, 1.3), "floor": (35, 30, 1.1)}
X = np.array([v for v in json.load(open(sys.argv[1]))["hourly"]["temperature_2m"] if v is not None], float)
H = 336; A = lambda h: np.lib.stride_tricks.sliding_window_view(X, h + 1).min(1)
ALL = np.arange(0, len(X) - H - 170, 12); ALL = ALL[X[ALL] < 15]


def table(em, f, size):
    """heat (1 = design heat) against water less room, 0..60 K; 60 pieces, each cooled by its own excess"""
    s, r, n = em; d = np.linspace(0, 70, 281); a, b = s - 21., r - 21.
    def out(x, ua, N=60):
        for _ in range(N):
            m = x - .5 * ua / N * x ** n; x = np.maximum(x - ua / N * np.maximum(m, 0) ** n, 0)
        return x
    lo, hi = 0., 2.
    for _ in range(50):
        m = (lo + hi) / 2; lo, hi = (m, hi) if out(np.array([a]), m)[0] > b else (lo, m)
    return d, (f * (d - out(d, lo * size / f)) / (a - b) if f > 0 else 0 * d)


def many(em, f, rooms, ix, door=.2, size=.7, shift=-6., air=8., wall=40., dt=.25, seq=None):
    K = 4; gi, go = 2 / 3 / .35, 2 / 3 / .65; M = np.zeros((10, 10))           # T0..3, W0..3, outdoors, heat is added by B
    G = np.zeros((8, 13)); 
    for k in range(K):
        G[k, k] += -(1 / 3 + gi + door) / air; G[k, 4 + k] = gi / air; G[k, 8] = 1 / 3 / air; G[k, 9 + k] = 1 / air
        for j in range(K):
            if j != k: G[k, j] += door / (K - 1) / air
        G[4 + k, k] = gi / wall; G[4 + k, 4 + k] = -(gi + go) / wall; G[4 + k, 8] = go / wall
    F = expm(np.vstack([G, np.zeros((5, 13))]) * dt)[:8]
    tb = [table(em, f if k < rooms else 1., size if k == 0 else 1.) for k in range(K)]
    o0 = (X[ix] if seq is None else seq[:, 0]); S = len(o0); s = np.full((S, 8), 21.); s[:, 4:] = 21 - .35 * (21 - o0)[:, None]; low = np.full(S, 99.); res = []
    for i in range(int(H / dt)):
        h = int(i * dt); o = X[ix + h] if seq is None else seq[:, h]
        W = 21 + (em[0] - 21) * (np.clip(21 - o, 0, None) / 41) ** (1 / em[2]) + shift
        q = np.stack([np.interp(W - s[:, k], *tb[k]) for k in range(K)], 1) * 41
        s = np.hstack([s, o[:, None], q]) @ F.T; low = np.minimum(low, s[:, 0])
        if (i + 1) * dt in (72, 168, 336): res.append(low.copy())
    return np.array(res)


eq = lambda p: 50. ** (p - 1)
V = {"shut": 0., "eq 25 %": eq(.25), "lin 25 %": .25, "40 % flow": .4, "75 % eq": eq(.75)}


def ok(limit, ahead, bias):
    """may lower: the reading now, and the forecast (too warm by bias) of the next `ahead` hours"""
    return (X[ALL] >= limit) & (A(ahead)[ALL] + bias >= limit)


def row(a):
    name, v, rooms, limit, ahead, bias, kw = a; ix = ALL[ok(limit, ahead, bias)]; r = np.min([many(EM[e], V[v], rooms, ix, **kw) for e in EM], 0)
    cold = np.array([X[i:i + 169].min() for i in ix]) < 0
    return f"{name:46s}{100 * len(ix) / len(ALL):5.0f}" + "".join(f" |{x.min():6.1f}{100 * np.mean(x < 5):6.1f}{100 * np.mean(x < 0):5.1f}" for x in r) + f" | {100 * cold.mean():3.0f}{100 * np.mean(r[1][cold] < 5) if cold.any() else 0:6.1f}"


S, P = ("shut", 5.), ("eq 25 %", 2.)
JOBS = [("shut +5, one room", "shut", 1, 5., 24, 0, {}), ("shut +5, half the rooms", "shut", 2, 5., 24, 0, {}), ("eq 25 % +2, one room", "eq 25 %", 1, 2., 24, 0, {}), ("eq 25 % +2, all rooms", "eq 25 %", 4, 2., 24, 0, {}), ("lin 25 % +2, all rooms", "lin 25 %", 4, 2., 24, 0, {}),
        ("75 % eq always, all rooms", "75 % eq", 4, -99., 24, 0, {}), ("A: 40 % flow always, all rooms", "40 % flow", 4, -99., 24, 0, {}),
        ("B: 7 days ahead, shut +5, half", "shut", 2, 5., 168, 0, {}), ("B: 7 days ahead, eq 25 % +2, all", "eq 25 %", 4, 2., 168, 0, {})]
for n, v, r, l in (("shut, half", "shut", 2, 5.), ("eq 25 %, all", "eq 25 %", 4, 2.)):
    JOBS += [(f"forecast 3 K too warm: {n}", v, r, l, 24, 3, {}), (f"forecast 3 K too warm, 7 days: {n}", v, r, l, 168, 3, {})]
    JOBS += [(f"{n}: {t}", v, r, l, 24, 0, k) for t, k in (("last order as the curve", dict(shift=0.)), ("full-size emitter", dict(size=1.)), ("light house 4/20 h", dict(air=4., wall=20.)), ("heavy house 12/100 h", dict(air=12., wall=100.)), ("inner wall .1", dict(door=.1)), ("inner wall .4", dict(door=.4)), ("door open 1.5", dict(door=1.5)))]
if __name__ == "__main__":
    print(f"{len(X)} h, {len(ALL)} crashes under 15 C. may: % of crashes the rule lets it be lowered. Then within 3 | 7 | 14 days: coldest C, % under 5, % under 0. Last: % of those crashes with frost outdoors within 7 days, and % of these under 5 C in 7 days")
    with Pool(4) as p:
        for l in p.imap(row, JOBS, 1): print(l, flush=True)
    st = lambda v, r, o: " / ".join(f"{x:.1f}" for x in np.min([many(EM[e], V[v], r, None, size=z, seq=np.full((1, H), float(o)))[i, 0] for e in EM for z in (1., .7) for i in (0, 2)] if 0 else [[many(EM[e], V[v], r, None, size=z, seq=np.full((1, H), float(o)))[i, 0] for i in (0, 2)] for e in EM for z in (1., .7)], 0))
    print("steady, 3 / 14 days: shut half +5:", st("shut", 2, 5), "; eq 25 % all +2:", st("eq 25 %", 4, 2), "; eq 75 % all -25:", st("75 % eq", 4, -25), "; 40 % flow all -25:", st("40 % flow", 4, -25))
