"""The reviewer's own plant for the crash: nothing imported from the designer's spike.
Four rooms, each with an emitter of its own (supply/return at the design temperature, exponent n, size, share of its design flow), a valve
with a flow curve, a loss and a link to the other rooms. After the crash the valves stay; the pump keeps what it was last told.
Heat of an emitter: c m f (th_in - th_out), with th_out from d th/dx = -a th^n: closed form. Loss and emitter are sized for 21 C at the design temperature."""
import itertools, sys
import numpy as np

WANT = 21.0
EMIT = {"radiator 45/35": (45., 35., 1.3), "radiator 55/45": (55., 45., 1.3), "radiator 55/35": (55., 35., 1.3), "floor 35/30": (35., 30., 1.1)}
def eqp(R, dead=0.): return lambda p: np.where(p > dead, R ** (np.clip((p - dead) / (1 - dead), 0, 1) - 1.), 0.)
def dead(f, d): return lambda p: np.where(p > d, f(np.clip((p - d) / (1 - d), 0, 1)), 0.)
BALLP = lambda p: np.interp(p, np.linspace(0, 1, 11), [0, .01, .04, .09, .16, .26, .38, .54, .74, .92, 1])
LIN = lambda p: np.asarray(p, float)
#: what the person names -> (least opening by B1, the curves such a valve can have: textbook first, then worse ones)
CLASS = {"linear": (.25, {"textbook": LIN, "a tenth dead": dead(LIN, .1), "a fifth dead": dead(LIN, .2)}),
         "ball": (.50, {"textbook": BALLP, "a tenth dead": dead(BALLP, .1), "a fifth dead": dead(BALLP, .2)}),
         "equal percentage": (.65, {"textbook": eqp(50.), "range 100": eqp(100.), "a tenth dead": eqp(50., .1), "a fifth dead": eqp(50., .2)}),
         "not known": (.70, {"textbook": eqp(50.), "range 100": eqp(100.), "a tenth dead": eqp(50., .1), "a fifth dead": eqp(50., .2)})}
#: the room behind the valve: size of its emitter, share of its design flow, its link to the rest over its loss
ROOMS = {"as the others": (1., 1., 1.), "door shut, own walls": (1., 1., 0.), "weak emitter": (.6, 1., 1.), "weak emitter, door shut": (.6, 1., 0.),
         "starved of water": (1., .35, 1.), "starved, door shut": (1., .35, 0.)}


def heat(W, T, em, size, f):
    """Share of the design heat an emitter gives with supply W in a room of T, at f of its design flow."""
    s, r, n = em; a, b = s - WANT, r - WANT
    ntu = (b ** (1 - n) - a ** (1 - n))                       # (n-1) a at design flow and size
    th = np.maximum(W - T, 1e-6)
    out = (th ** (1 - n) + ntu * size / np.maximum(f, 1e-9)) ** (1 / (1 - n))
    return np.where((f > 1e-6) & (W > T), f * (th - out) / (a - b), 0.)


def crash(em, rows, hours=336., dt=.5, cap=30., start=WANT):
    """rows: dict of arrays [S]: size, flow, link, f (valve's flow share, room 0), all (1: every valve there), out, des, shift, off.
    cap: hours, heat capacity over loss. Returns the last temperature of room 0, the lowest of any room, and room 0 on the way."""
    S = len(rows["f"]); K = 4
    size = np.ones((S, K)); size[:, 0] = rows["size"]; flow = np.ones((S, K)); flow[:, 0] = rows["flow"]
    fv = np.where(rows["all"][:, None] > 0, rows["f"][:, None], 1.) * np.ones(K); fv[:, 0] = rows["f"]
    f = flow * fv; out, des = rows["out"], rows["des"]; n = em[2]
    W = WANT + (em[0] - WANT) * ((WANT - out) / (WANT - des)) ** (1 / n) + rows["shift"]
    link = rows["link"][:, None]; T = np.full((S, K), float(start)); c = cap / dt; lows = T.copy(); span = (WANT - des)[:, None]
    at = {}
    for i in range(int(hours / dt)):
        q = heat(W[:, None], T, em, size, f) * span * (1 - rows["off"][:, None])      # in units of loss x K
        m = (T.sum(1, keepdims=True) - T) / (K - 1)
        T = (T * c + q + out[:, None] + link * m) / (c + 1 + link); lows = np.minimum(lows, T)
        if (i + 1) * dt in (2., 24., 72., 168.): at[(i + 1) * dt] = T[:, 0].copy()
    return T[:, 0], lows.min(1), at


def grid(**pick):
    keys = ("cls", "curve", "err", "room", "emit", "out", "shift", "all")
    ax = dict(cls=list(CLASS), err=[0., .1, .2], room=list(ROOMS), emit=list(EMIT), out=[-15., -25., -35.], shift=[0.], all=[0, 1]); ax.update(pick)
    for cls in ax["cls"]:
        curves = [c for c in CLASS[cls][1] if "curve" not in ax or c in ax["curve"]]
        for combo in itertools.product(curves, ax["err"], ax["room"], ax["emit"], ax["out"], ax["shift"], ax["all"]):
            yield dict(zip(keys, (cls,) + combo))


def solve(cells, hours=336., off=0, cap=30., open_=False, start=WANT, least=None):
    T, low, at = np.zeros(len(cells)), np.zeros(len(cells)), {}
    for e, em in EMIT.items():
        ix = [i for i, c in enumerate(cells) if c["emit"]==e]
        if not ix: continue
        g = lambda f: np.array([f(cells[i]) for i in ix], float)
        pos = g(lambda c: 1. if open_ else max((CLASS[c["cls"]][0] if least is None else least) - c["err"], 0.))
        fl = np.array([float(CLASS[cells[i]["cls"]][1][cells[i]["curve"]](np.array(p))) for i, p in zip(ix, pos)])
        rows = dict(size=g(lambda c: ROOMS[c["room"]][0]), flow=g(lambda c: ROOMS[c["room"]][1]), link=g(lambda c: ROOMS[c["room"]][2]), f=fl, all=g(lambda c: c["all"]),
                    out=g(lambda c: c["out"]), des=g(lambda c: min(c["out"], -25.)), shift=g(lambda c: c["shift"]), off=np.full(len(ix), float(off)))
        t, l, a = crash(em, rows, hours, cap=cap, start=start); T[ix], low[ix] = t, l
        for k, v in a.items(): at.setdefault(k, np.zeros(len(cells)))[ix] = v
    return T, low, at


def share_table():
    print("heat of the emitter in a room of 21 C at the least opening, % of its heat with the valve open (the valve decides alone); each emitter: where it says, 10 and 20 points lower")
    print(f"{'named':18s}{'real curve':15s}" + "".join(f"{e:>20s}" for e in EMIT))
    for cls, (p0, cs) in CLASS.items():
        for cn, c in cs.items():
            line = f"{cls:18s}{cn:15s}"
            for e, em in EMIT.items():
                v = [100 * float(heat(em[0], WANT, em, 1., float(c(np.array(max(p0 - d, 0.)))))) / float(heat(em[0], WANT, em, 1., 1.)) for d in (0., .1, .2)]
                line += f"{' / '.join(f'{x:.0f}' for x in v):>20s}"
            print(line)


if __name__=="__main__":
    what = sys.argv[1]
    if what=="share": share_table()
    if what=="textbook":            # the note's own case: textbook curve, valve where it says, pump on its own curve
        cells = list(grid(curve=["textbook"], err=[0.])); T, low, at = solve(cells); To, _, _ = solve(cells, open_=True)
        print("textbook curves, position right, the pump on its own curve, 14 days: room behind the valve, C: ours / today's")
        print(f"{'room':26s}{'emitter':16s}{'out':>5s}" + "".join(f"{c + ' ' + a:>21s}" for c in CLASS for a in ("one", "all")))
        key = {(c["cls"], c["room"], c["emit"], c["out"], c["all"]): i for i, c in enumerate(cells)}
        for r in ROOMS:
            for e in EMIT:
                for o in (-15., -25., -35.):
                    print(f"{r:26s}{e:16s}{o:5.0f}" + "".join(f"{f'{T[key[k]]:.1f} / {To[key[k]]:.1f}':>21s}" for k in ((cls, r, e, o, a) for cls in CLASS for a in (0, 1))))
    if what=="count":               # every cell, by what the pump was last told
        cells = list(grid(shift=[0., -5., -10., -20.])); T, low, at = solve(cells); To, _, _ = solve(cells, open_=True)
        A = lambda k: np.array([c[k] for c in cells]); print(f"{len(cells)} cells; 14 days; share of cells (%) whose room ends under 5 C and under 0 C, and today's house in the same crash")
        print(f"{'curve moved':>12s}{'out':>5s}{'curve':>10s}{'error':>6s}{'cells':>7s}{'<5':>6s}{'<0':>6s}{'today <5':>9s}{'today <0':>9s}{'worst':>7s}{'today there':>12s}")
        for s in (0., -5., -10., -20.):
            for o in (-15., -25., -35.):
                for cu in ("textbook", "worse"):
                    for d in (0., .1, .2):
                        m = (A("shift")==s) & (A("out")==o) & ((A("curve")=="textbook")==(cu=="textbook")) & (A("err")==d); j = np.nonzero(m)[0][np.argmin(T[m])]
                        print(f"{s:12.0f}{o:5.0f}{cu:>10s}{100 * d:6.0f}{m.sum():7d}{100 * np.mean(T[m] < 5):6.0f}{100 * np.mean(T[m] < 0):6.0f}{100 * np.mean(To[m] < 5):9.0f}{100 * np.mean(To[m] < 0):9.0f}{T[j]:7.1f}{To[j]:12.1f}")
