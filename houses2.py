"""Second review's houses on the first reviewer's two-room simulator (own.py) with three more ways a thermometer can hang: a window's cold
(wnd: part of the lift to outdoors), a stove's radiation (nst K while it burns), the sun (nsun K). 30-minute interval as Home Assistant runs it,
21 days, 40 houses a kind, each judged by round 2's room_trust.py at 0.14 and 0.21. COMMAND: houses2.py <part 0-3>"""
import sys
import numpy as np
import own, run5
L = dict(heavy=(0., .1), ua=(.7, 2.0)); M = dict(); F = dict(conv=1.0, lag=(2 / 60, 5 / 60), hc=(2.8, 4.))
D = lambda *s: dict(scale=s)     # entered W/m2 over true W/m2 of the floor
K = [
 ("well placed", dict(M)), ("well placed, light", dict(L)), ("well placed, cold spell light", dict(L, ua=(1.2, 2.5))),
 ("by a window, 5-15 % of the lift", dict(M, wnd=(.05, .15))), ("by a window, light", dict(L, wnd=(.05, .15))), ("by a window, sun on it", dict(L, wnd=(.05, .15), nsun=6., sunny=.15)),
 ("window over its radiator +.02", dict(M, wnd=(.05, .15), near=.02)), ("window over its radiator +.08", dict(M, wnd=(.05, .15), near=.08)),
 ("near a stove, 6 days of 10, +5 K", dict(M, stove=.6, nst=5.)), ("near a stove, light, daily, with the heat", dict(L, stove=.95, stove_sync=1., nst=5.)), ("near a stove, daily at any hour, +10 K", dict(M, stove=.95, nst=10.)),
 ("room without heating", dict(M, share=.02, door=(.5, 3.))), ("room without heating, light, open door", dict(L, share=.02, door=(5., 15.))), ("room without heating, stove in it", dict(M, share=.02, stove=.6, nst=5.)),
 ("fans, evenly", dict(M, **F)), ("fans, room gets 1.3", dict(M, **F, share=1.3)), ("fans light, room gets 1.3", dict(L, **F, share=1.3)), ("fans, room gets 1.6", dict(M, **F, share=1.6)),
 ("floor entered 15 % too dense", dict(M, **D(.85, .87))), ("entered .6 to .9 of true density", dict(M, **D(.6, .9))), ("light, entered .6 to .9", dict(L, **D(.6, .9))), ("entered .5 to .7", dict(M, **D(.5, .7))), ("light, entered .5 to .7", dict(L, **D(.5, .7))),
 ("bad +.06", dict(M, near=.06)), ("bad +.1", dict(M, near=.1)), ("bad +.15", dict(M, near=.15)), ("bad +.1 light", dict(L, near=.1)), ("bad +.1 by a window", dict(M, near=.1, wnd=(.05, .15)))]
if __name__ == "__main__":
    part = int(sys.argv[1]); mine = dict(K[part::4]); names, n, o = own.sim(mine, 40, 21, seed=910 + part); rng = np.random.default_rng(part)
    for i, k in enumerate(names):
        row = []
        offs = [(float(rng.uniform(0, 30)), float(rng.uniform(3 / 60, 15 / 60)), float(rng.uniform(*mine[k]["scale"])) if "scale" in mine[k] else 1.0) for _ in range(n)]
        for c in (.14, .21):
            v = [run5.judge((o["read"][:, i * n + h], o["sun"], o["kw"][:, i * n + h], None, sc, c, off, late, 30.)) for h, (off, late, sc) in enumerate(offs)]
            row.append((sum(bool(x[0]) for x in v), v))
        t = [x[1] for x in row[0][1] if x[1] is not None]; f = [x[0][0] for x in row[0][1] if x[0]]
        print(f"{k:44s} warned at .14: {row[0][0]:2d}, at .21: {row[1][0]:2d} | judged {len(t)} | jump p50 max " + ("%.3f %.3f" % (np.median(t), max(t)) if t else "-") + f" | first day {np.median(f) if f else float('nan'):.1f}", flush=True)
