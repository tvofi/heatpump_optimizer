"""The change from mild to cold on the designer's minute plant (his bare.py loop, copied with weather that does not repeat), which his note names as not run.
Three mild days at +10 C +-4, a fall of 14 K in 18 h, three days at -4 C +-4; or a real Stockholm stretch. Plans every 2 h. The plan and B1 see the forecast: true, or 3 K too warm
(the reading is always true). B1 is judged every 2 h here, each cycle in the design. In the plan the lowest opening is that of the moment, not of each step (B3). A crash at every
plan in which a valve is lowered: no sun, pump 6 K low, the true weather goes on for 7 days more (the last day repeated). Run: change.py <spike folder> <wx.json>"""
import json, sys; sys.path.insert(0, sys.argv[1])
import numpy as np, limits as L, bare, spike as sp
from bare import K, N, ALL
from fail import NONE
from multiprocessing import Pool
LIM = dict(switch=5., position=2.)
KIND = {"open or shut": ("switch", dict(least=0., believed=0., most=2), None), "equal percentage": ("position", dict(least=.13, believed=.7), dict(least=.5, believed=.9)), "linear": ("position", dict(least=.5, believed=.7), dict(least=.9, believed=.9))}
DAY = 4 * np.sin((np.arange(N) * .5 - 9) * 2 * np.pi / 24)


def series(name):
    if name == "synthetic":
        t = np.arange(9 * N) / 2; lev = np.interp(t, [0, 72, 90, 216], [10, 10, -4, -4]); return lev + np.tile(DAY, 9)
    X = np.array([v for v in json.load(open(sys.argv[2]))["hourly"]["temperature_2m"] if v is not None], float)
    d = X[:len(X) // 24 * 24].reshape(-1, 24); lo, me = d.min(1), d.mean(1)
    # the sharpest real change: two days never under +5, then the coldest mean of the fourth to sixth day
    i = min((j for j in range(len(d) - 9) if lo[j:j + 2].min() >= 5 and me[j] < 15), key=lambda j: me[j + 3:j + 6].mean())
    x = d[i - 1:i + 8].ravel(); return np.interp(np.arange(9 * N) / 2, np.arange(len(x)), x)


def put(x, t):
    o = np.empty(N); j = t + np.arange(N); o[j % N] = x[np.minimum(j, len(x) - N + j % N)]; sp.OUT = o


def go(h, mod, cop, z0, x, arm, kind, bias, days=7, every=2):
    part = every * 2; put(x, 0); st, vs, stand, z = bare.start(h), None, None, np.ones(K) * z0; who, mild_r, cold_r = KIND[kind]; J = under = 0.; mn = np.full(K, 99.); snaps = []; lows = 0
    for b in range(days * N // part):
        t = b * part; i0 = t % N; fc = x + bias; fc = np.r_[x[:t + 1], fc[t + 1:]]                # now is known
        if t % (N // 4) == 0: stand = None
        free = arm == "no limit" or min(x[t], fc[t:t + N + 1].min()) >= LIM[who]; r = mild_r if free else cold_r; rule = arm != "today"
        act = rule and r is not None; kd = np.array(ALL if act else NONE); sp.LEAST = np.where(kd == 2, r["believed"], 0.) if act else 0.
        put(fc, t); s = sp.Case(h, "direct", floor=0., st=st, i0=i0, cop=cop, stand=stand, loss=z, found=np.full(K, sp.FREE), ctl=(kd > 0).astype(int))
        _, px, c = s.rule() if act else (0, s.x0, s.free)
        if act: c = np.array(c, float); c[0] = c[0] if stand is None else np.maximum(c[0], stand); stand = c[0]
        else: stand = None
        q, tg = s.split(px[None]); ce = np.asarray(c)[s.blk]; v = bare.valves(st[0]) if vs is None else vs
        if not act: v = v.copy(); v[:, 0] = v[:, 1] = 1                                          # open where it may not be lowered
        put(x, t); rr = dict(least=r["least"], most=r.get("most", 0), news=2.) if act else {}
        o = bare.sim(h, "direct", q[0], ce, kd, st=st, vs=v, i0=i0, n=part, tgt=tg[0], cmd=1 if rule else 2, **rr, **mod)
        J += o["bill"] + o["comf"] + bare.endheat(h, "direct", st, o["st"], cop); under += o["under"]; mn = np.minimum(mn, o["rooms"][:, 2]); st, vs = o["st"], o["vs"]
        if act and free and (vs[:, 0] < .5).any(): snaps.append((t + part, st, vs.copy(), np.array(c)[0], r["least"])); lows += 1
    sp.LEAST = 0.; worst, at = 99., None; sun = sp.SUN; sp.SUN = np.zeros(N); cnt = 0
    for t0, s0, v0, c0, least in snaps[::2]:
        s1, v1, low = s0, v0.copy(), 99.
        for d in range(7):
            t = t0 + d * N; put(x, min(t, len(x) - N + t % N - N) if t + N > len(x) else t); m = bare.sim(h, "direct", np.zeros(N), np.tile(c0, (N, 1)), np.array(ALL), st=s1, vs=v1, i0=t % N, n=N, cmd=3, alive=0, shift=-6., least=least); s1, v1 = m["st"], m["vs"]; low = min(low, m["rooms"][:, 2].min())
        cnt += low < 5
        if low < worst: worst, at = low, t0 / 2
    sp.SUN = sun
    return J, under, mn, worst, at, cnt, len(snaps[::2])


def row(a):
    w, room, kind = a; x = series(w); h, mod, cop, z = bare.arms(L.room_house(room), "direct", "water", (7., 1., 1.), "as modelled"); bare.weather((7., 1., 1.))
    p = go(h, mod, cop, z, x, "today", kind, 0.); out = f"{w:10s}{room:20s}{kind:17s}{p[0]:8.1f}{p[1]:6.1f}{(p[2] - h['want']).min():6.1f}"
    for arm, bias in (("rule", 0.), ("rule", 3.), ("no limit", 0.)):
        g = go(h, mod, cop, z, x, arm, kind, bias); p = go(h, mod, cop, z, x, "today", kind, bias) if bias else go(h, mod, cop, z, x, "today", kind, 0.); out += f" |{g[0] - p[0]:+8.1f}{g[1] - p[1]:+6.1f}{(g[2] - h['want']).min():6.1f}{g[3]:6.1f}{'-' if g[4] is None else f'{g[4]:.0f}':>5s}{g[5]:4d}/{g[6]:<3d}"
    return out


if __name__ == "__main__":
    bare.lib(); sp._lib(); x = series("real"); print("real stretch, daily means:", " ".join(f"{v:.0f}" for v in x.reshape(-1, N).mean(1)))
    print("seven days. today: J, Kh under, coldest against the wish. Then the rule with a true forecast | a forecast 3 K too warm | no limit: J and Kh less today's with the same forecast, coldest against the wish, K; and after a crash: coldest room C, the hour of that crash, crashes that end under 5 C of those tried", flush=True)
    jobs = [(w, r, k) for w in ("synthetic", "real") for r in ("sun, light", "wanted at 17", "sun, slab", "sun, small emitter") for k in KIND]
    if len(sys.argv) > 3: jobs = jobs[:int(sys.argv[3])]
    with Pool(4) as p:
        for r in p.imap(row, jobs, 1): print(r, flush=True)
