"""The room law on the approved design's own plant (spike.py, kernel.c), direct houses: what its figures, starts and judge cost a home.
Arms: P today's code (no thermostat, nameplate emitters, today's water command); R the law with the emitter figure `bel`.
bel is the plan's conductance over the true one (number or one a room). A water pump gets today's command plus the shift (C14)."""
import os, sys, time, json
import numpy as np, spike as sp
from multiprocessing import Pool
K, N, DT = sp.K, sp.N, sp.DT
BASE = dict(OUT=sp.OUT.copy(), SUN=sp.SUN.copy(), PRICE=sp.PRICE.copy())
WX = {"spike": (0, 1, 1), "cold": (-8, .6, 1), "spring": (6, 1.3, 1), "flat": (0, 1, 0), "frost": (-5, 1, 0), "thaw": (3, .4, 1)}
H2 = dict(sp.HOUSES); hs = sp.house
H2.update({"thick slab, short": hs(sun=(1.5, 0, 0, 0), slab=(8., 0, 0, 0)), "slab 4, short": hs(sun=(1.5, 0, 0, 0), slab=(4., 0, 0, 0)),
           "all slabs, sun": hs(sun=(1.5, 0, 0, 0), slab=(4.,) * 4), "two sunny rooms": hs(sun=(1., 1., 0, 0))})


def weather(w):
    d, s, p = WX[w]; sp.OUT, sp.SUN, sp.PRICE = BASE["OUT"] + d, BASE["SUN"] * s, 1 + (BASE["PRICE"] - 1) * p


def believed(h, k): return dict(h, em=h["em"] * np.broadcast_to(np.asarray(k, float), K))


def endgap(h, r, r0):
    """How far a plan ends each room, and its slab, under another plan where that room wants heat, K."""
    (T, S, _), (T0, S0, _) = r[8], r0[8]; sl = h["slab"] > 0
    return T0[0] - T[0], np.where(sl, S0[0] - S[0], 0.)


def worth1(s, d=.05):
    """What a kelvin at the start of this day is worth to the first plan, a node: the model's own cost by the start, heat held."""
    lam, pick, nodes = worth(s, d, one=True); return lam, pick, nodes


def worth(s, d=.05, one=False):
    """What a kelvin at the start of this day is worth to the first plan, a node, if every later day is like this one:
    lam = a + M' lam, a the day's bill and comfort by the start, M the end by the start."""
    cop = s.cop; s.cop = 1e12; h = s.h; sl = h["slab"] > 0
    T, S, tk = (np.array(a[:1], float) for a in (s.at["st"] if s.at["st"] is not None else (h["want"][None], (h["want"] + np.where(sl, h["ua"] * (h["want"] - sp.OUT[0]) / sp.KSLAB, 0))[None], np.array([38.]))))
    nodes = [(0, k) for k in range(K)] + [(1, k) for k in range(K) if sl[k]]
    pick = lambda st: np.array([st[j][0][k] for j, k in nodes])
    def go(t, q): r = s.eval(s.x0, s.free, track=True, st=(t, q, tk)); return r[0][0], pick(r[8])
    a, M = [], []
    for j, k in nodes:
        v = []
        for e in (d, -d):
            q = [T.copy(), S.copy()]; q[j][0, k] += e; v.append(go(*q))
        a.append((v[0][0] - v[1][0]) / (2 * d)); M.append((v[0][1] - v[1][1]) / (2 * d))
    s.cop = cop
    if one:                                                  # the day's end heat at the plan's own price, up to the wanted temperature
        cred = np.array([(h["cap"][k] if j == 0 else h["slab"][k]) * sp.PRICE.mean() / cop for j, k in nodes])
        _, e0 = go(T, S); cap = np.array([h["want"][k] + (h["ua"][k] * (h["want"][k] - sp.OUT[0]) / sp.KSLAB if j else 0) for j, k in nodes])
        return -(np.array(a) - np.array(M) @ (cred * (e0 < cap))), pick, nodes
    return -np.linalg.solve(np.eye(len(nodes)) - np.array(M), np.array(a)), pick, nodes


def choose(s, last, o):
    """The judge: first plan, then candidates; o: starts, margin, guard."""
    J0 = s.open[0][0]; best = (s.open, s.x0, s.free); mar = o.get("margin", 2e-5) * abs(J0)
    first = s.eval(s.x0, s.free, track=True)
    starts = [] if last is None else [("last", *last)]
    starts += [("found", s.x0, None)] + ([] if s.top is None else [("top", s.xtop, s.top)])
    if o.get("starts"): starts = [a for a in starts if a[0] in o["starts"] or len(starts) == 1]
    if not starts: starts = [("found", s.x0, None)]
    got = []
    for name, x, c in starts:
        if name == "last":
            cs = [s.descend(x, c)] + ([s.descend(s.x0, c)] if o.get("lastceil") else []); xs = [x, s.x0][:len(cs)]
        else: cs, xs = [s.ceilings(x, None, s.free if c is None else c)], [x]
        for c1, x1 in zip(cs, xs):
            x2 = s.pump(x1, c1); got.append((name, x2, c1))
    for name, x, c in got:
        r = s.eval(x, c, track=True)
        if o.get("guard") == "end":                              # no room that ends short may end shorter for a ceiling
            a, sl = endgap(s.h, r, first); short = (first[8][0][0] < s.h["want"] - .05).any()
            if short and max(a.max(), sl.max()) > .02: continue
        if o.get("guard") == "short" and (first[8][0][0] < s.h["want"] - .05).any(): continue
        if not (r[0][0] < best[0][0][0] - mar and r[0][0] < J0 - mar): continue
        if o.get("worth"):
            if "lam" not in s.__dict__: s.lam = (worth1 if o['worth'] == 1.5 else worth)(s)
            lam, pick, _ = s.lam; cop, s.cop = s.cop, 1e12
            gain = s.eval(x, c)[0][0] - s.eval(s.x0, s.free)[0][0] - lam @ (pick(r[8]) - pick(first[8])); s.cop = cop
            if o.get("say"): print(round(float(r[0][0] - J0), 3), round(float(gain), 3), np.round(lam, 2))
            if gain > -mar: continue
        if o.get("on") or o.get("guard") in ("again", "twice"):                 # both plans played on, from where they end, over the same day once (twice) more
            def on(x, c, r):
                t = r[0][0]
                for _ in range(o.get("on") or (1 if o["guard"] == "again" else 2)): r = s.eval(x, c, track=True, st=r[8]); t += r[0][0]
                return t
            if on(x, c, r) > on(s.x0, s.free, first) - mar: continue
        if r[0][0] < best[0][0][0] - mar and r[0][0] < J0 - mar: best = (r, x, c)
    return best


def roll_last(last, s, i0, step):
    """The last plan moved on by `step` half hours: its heat, and its ceilings block by clock block."""
    x, c, blk, j0 = last; x = np.roll(x, -step); clock = {((j0 + i) % N) * 4 // N: c[b] for i, b in enumerate(blk)}
    cc = np.array([clock[((i0 + int(np.argmax(s.blk == b))) % N) * 4 // N] for b in range(s.nb)])
    return x, cc


def loop(h0, arm, bel, pump, days=2, every=2., err=(1., 1.), found="open", loss=1., warm=False, own=None, ctl=(1,) * K, floor=0., real=1., **o):
    h = believed(h0, bel); k = dict(emerr=np.broadcast_to(real / np.asarray(bel, float), K), err=err)
    if pump == "water": k["cmd"] = "today" if arm == "P" else o.get("cmd", "shift")
    f = sp.found_of(h, found); cop = own; part = int(round(every / DT)); st = stand = last = None
    z, acc, dr = np.ones(K) * loss, np.zeros(K), np.zeros(K); J = bill = comf = under = 0.; took = 0; mn = 99.
    st0 = None
    for b in range(int(days * N // part)):
        i0 = b * part % N
        if i0 % (N // 4) == 0: stand = None
        s = sp.Case(h, "direct", st=st, i0=i0, cop=cop, stand=stand, loss=z, found=sp.FREE if arm == "P" else f, ctl=ctl, floor=floor if arm != "P" else 0.)
        if arm == "R":
            r, x, c = choose(s, None if last is None or o.get("nolast") else roll_last(last, s, i0, part), o); took += c is not s.free
            c = np.array(c, float); last = (x, c.copy(), s.blk, i0)
            c[0] = c[0] if stand is None else np.maximum(c[0], stand); stand = c[0]
        else: x, c = s.x0, (np.tile(f, (s.nb, 1)) if arm == "P" else s.free)
        r = s.eval(x, c, track=True, n=part, **k); m = s.eval(x, c, track=True, n=part, **({"cmd": k["cmd"]} if "cmd" in k else {}))
        acc += (r[5] - m[5])[0, part - 1] * h["cap"]; dr += (h["ua"] * (r[5][0, :part] - sp.OUT[(np.arange(part) + i0) % N][:, None])).sum(0) * DT
        if (b + 1) * part % (N // 4) == 0: z = np.clip(z - acc / np.maximum(dr, 1e-6), .3, 3.); acc[:] = 0; dr[:] = 0
        bill += float(r[1][0]); comf += float(r[2][0]); under += float(r[4][0]); st = r[8]; mn = min(mn, float((r[5][0, :part] - h["want"]).min()))
    if warm: return z
    return dict(J=(bill + comf) / days, bill=bill / days, comf=comf / days, under=under / days, took=took, mn=mn)


def row(a):
    """name, weather, pump, found, nameplate error, {arm: (bel, opts)}, loop kwargs"""
    n, w, pump, found, name, arms, kw = a; t = time.time(); weather(w); h = H2[n]
    cop = sp.Case(believed(h, 1.), "direct").cop
    def one(arm, bel, o):
        z = loop(h, "P", bel, pump, found=found, own=cop, warm=True, **{**kw, "days": 2}); return loop(h, arm, bel, pump, found=found, own=cop, loss=z, **kw, **o)
    P = one("P", name, {}); out = dict(house=n, weather=w, pump=pump, found=found, P=round(P["J"], 2), **{k: v for k, v in kw.items()})
    for tag, (arm, bel, o) in arms.items():
        r = one(arm, bel, o); out[tag] = dict(d=round(r["J"] - P["J"], 2), bill=round(r["bill"] - P["bill"], 2), under=round(r["under"] - P["under"], 2), mn=round(r["mn"] - P["mn"], 2), took=r["took"])
    out["s"] = round(time.time() - t); return out


def table(jobs, procs=4):
    sp._lib(); got = []
    with Pool(procs) as p:
        for r in p.imap_unordered(row, jobs): got.append(r); print(json.dumps(r), flush=True)
    for t in [k for k, v in got[0].items() if isinstance(v, dict) and "d" in v]:
        d = np.array([r[t]["d"] for r in got]); q = d / np.array([r["P"] for r in got])
        print(f"# {t:12s} {len(d)} rows: mean {d.mean():+.2f} median {np.median(d):+.2f} worst {d.max():+.2f} ({100 * q.max():+.1f} %), worse by over 1: {(d > 1).sum()}")
