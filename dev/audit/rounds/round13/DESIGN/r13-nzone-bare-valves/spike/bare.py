"""Spike for R13-NZONE-BARE-VALVES: rooms whose valve has no thermostat, on a minute plant (valves.c).
Not production code; it never merges. The plan, the houses, the learner of losses and today's code are `spike.py` of the
approved design of rooms (design/r13-per-room-r5), with a least opening in the plan's law (0: unchanged); the house between two plans is new.
Run: [EVERY=hours] [PROCS=2] python3 bare.py <check|loop|news|flow|crash|guards|pulse|free> [words that pick rows]"""
import ctypes, os, subprocess, sys, tempfile, time
import numpy as np
import spike as sp
from multiprocessing import Pool
K, N = sp.K, sp.N
EVERY = float(os.environ.get("EVERY", "2"))
BASE = dict(OUT=sp.OUT.copy(), SUN=sp.SUN.copy(), PRICE=sp.PRICE.copy())
#: outdoor offset K, sun, price shape
WEATHER = {"as spike": (0., 1., 1.), "cold": (-8., .6, 1.), "spring": (6., 1.3, 1.), "flat price": (0., 1., 0.)}


def weather(name):
    d, s, p = WEATHER[name] if isinstance(name, str) else name
    sp.OUT = BASE["OUT"] + d; sp.SUN = BASE["SUN"] * s; sp.PRICE = 1 + (BASE["PRICE"] - 1) * p


PF = "pmax ct tmax wmax ks band link fire cl need res news travel tick standing head reserve every pulse least most shift order".split()
class P(ctypes.Structure):
    _fields_ = [(n, ctypes.c_double) for n in PF]


_L = None
def lib():
    global _L
    if _L is None:
        so = os.path.join(tempfile.mkdtemp(), "v.so"); src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "valves.c")
        subprocess.run(["cc", "-O3", "-march=native", "-shared", "-fPIC", "-o", so, src, "-lm"], check=True); _L = ctypes.CDLL(so)
    return _L


RULES = dict(need=0., res=.1, news=0., travel=3., tick=1, standing=1, reserve=0, every=0., pulse=0., least=float(os.environ.get("LEAST", ".5")), most=0., shift=0., order=1.)
NEVER = 1e9


def valves(T):
    """told, position, reading, its age, sensor dead from, stuck from, silent from, minutes shut, minutes still open for the flow; one row a room, found open."""
    return np.array([[1, 1, t, 0, NEVER, NEVER, NEVER, 0, 0] for t in np.ravel(T)], float)


def sim(h, lay, heat, ceil, kind, st=None, vs=None, i0=0, n=N, tgt=None, cmd=1, alive=1, err=(1., 1.), emerr=1., head=None, band=1.,
        log=False, **rules):
    r = {**RULES, **rules}; f = lambda a: np.ascontiguousarray(a, float).copy()
    T, S, tk = (f(np.ravel(a)) for a in (start(h) if st is None else st))
    vs = valves(T) if vs is None else f(vs)
    c = P(pmax=sp.PMAX, ct=sp.C_TANK, tmax=sp.TANK_MAX, wmax=sp.WATER_MAX, ks=sp.KSLAB, band=band, link=h["link"], fire=h["fire"],
          cl=h["ua"].sum() / h["em"].sum(), head=-1. if head is None else head, **{k: float(v) for k, v in r.items()})
    out, rm = np.zeros(10), np.tile([0., 0., 99., 0.], (K, 1)); lg = np.zeros((n * 30, 2, K)) if log else None
    ce = np.broadcast_to(ceil, (n, K)) if np.ndim(ceil) < 2 else np.asarray(ceil)[:n]
    ds = [f(a) for a in (sp.OUT, sp.PRICE, sp.SUN, sp.FIRE, h["ua"] * err[0], h["ua"], h["em"] * emerr, h["em"], h["cap"] * err[1], h["want"],
                         h["slab"], h["sun"], np.ravel(heat), ce, np.full(n, h["want"].max() + 2) if tgt is None else np.ravel(tgt))]
    p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)
    kd = np.array(kind, np.int32)
    lib().sim(K, N, int(n), int(i0), int(lay != "direct"), int(cmd), int(alive), ctypes.byref(c), p(kd), *map(p, ds), p(T), p(S), p(tk), p(vs), p(out), p(rm), p(lg))
    vs[:, 4:7] = np.where(vs[:, 4:7] >= NEVER, NEVER, np.maximum(vs[:, 4:7] - n * 30, 0))
    return dict(bill=out[0], comf=out[1], under=out[2], low=out[3], lowm=out[4], refused=out[5], cop=out[7] / max(out[6], 1e-9), water=out[9],
                rooms=rm, st=(T[None], S[None], tk), vs=vs, log=lg)


def start(h):
    T = h["want"].copy()
    return (T[None], (T + np.where(h["slab"] > 0, h["ua"] * (T - sp.OUT[0]) / sp.KSLAB, 0))[None], np.array([38.]))


def endheat(h, lay, a, b, cop):
    """Stored heat used up between two states, priced as spike.py does."""
    w = h["want"]; full = w + np.where(h["slab"] > 0, h["ua"] * (w - sp.OUT[0]) / sp.KSLAB, 0)
    left = ((np.minimum(a[0][0], w) - np.minimum(b[0][0], w)) * h["cap"]).sum() + ((np.minimum(a[1][0], full) - np.minimum(b[1][0], full)) * h["slab"]).sum()
    return (left + (0 if lay == "direct" else (a[2][0] - b[2][0]) * sp.C_TANK)) * sp.PRICE.mean() / cop


def house(h, lay, arm, kind, cmd, model, cop, loss=1., days=2, every=None, snaps=False, need=0., warm=False, events=None, coast=None, believed=None, able=None, **rules):
    """Planned again every `every` hours from the true state, as spike.house_loop. arm product: today's code, every valve open.
    arm rule: the approved plan, its ceilings held by thermostats (kind 1) or by our open-or-shut law (kind 2).
    coast: (hours, C): a bare valve may be shut only if its room, left shut for so long from the lowest temperature at which we
    shut it, would stay above C by the learned loss and the forecast. Asked at each plan, so the plan knows it: else the room is open.
    able: rooms a limit would open even if they alone were lowered are open rooms in the plan.
    believed: the least opening the plan reckons with; None: 0.9 for a valve that never shuts, 0 for one that may.
    events: {(room, column of vs): hour} at which a sensor dies, a valve sticks or falls silent."""
    every = every or EVERY; part = int(round(every / sp.DT)); kind = np.array(kind); rule = arm == "rule"
    f = np.full(K, sp.FREE); st, vs, stand, z = start(h), None, None, np.ones(K) * loss
    sp.LEAST = np.where(kind == 2, (.9 if rules.get("least", RULES["least"]) > 0 else 0.) if believed is None else believed, 0.) if rule else 0.
    acc, drive = np.zeros(K), np.zeros(K); J = dict(bill=0., comf=0., under=0., end=0., lowm=0., refused=0.)
    low, moves, shut, mn, got, logs = 1., np.zeros(K), np.zeros(K), np.full(K, 99.), [], []
    for b in range(days * N // part):
        i0 = b * part % N
        if b * part % (N // 4) == 0: stand = None
        can = (kind > 0) & (True if able is None else np.array(able, bool))
        if coast:
            o = sp.OUT[(i0 + np.arange(int(coast[0] * 2))) % N].mean()
            can = can & ((kind == 1) | (o + (h["want"] + 1 - o) * np.exp(-coast[0] * h["ua"] * z / h["cap"]) >= coast[1]))
        s = sp.Case(h, lay, floor=need if rule else 0., st=st, i0=i0, cop=cop, stand=stand, loss=z, found=f, ctl=can.astype(int))
        _, x, c = s.rule() if rule else (0, s.x0, s.free)
        if rule:
            c = np.array(c, float); c[0] = c[0] if stand is None else np.maximum(c[0], np.where(kind > 0, stand, c[0])); stand = c[0]
        ce = np.asarray(c)[s.blk]; q, tg = s.split(x[None])
        k = dict(cmd=(1 if rule else 2) if cmd == "water" else 0, kind=kind if rule else np.zeros(K, int), i0=i0, n=part, need=need, st=st, tgt=tg[0], **rules)
        v = valves(st[0]) if vs is None else vs
        for (room, col), hour in (events or {}).items():
            if b * every <= hour < (b + 1) * every: v[room, col] = (hour - b * every) * 60
        r = sim(h, lay, q[0], ce, vs=v, log=snaps, **k, **model); m = sim(h, lay, q[0], ce, vs=v, **k)
        acc += (r["st"][0] - m["st"][0])[0] * h["cap"]; drive += h["ua"] * (r["st"][0][0] - sp.OUT[(np.arange(part) + i0) % N].mean()) * every
        if (b + 1) * part % (N // 4) == 0:
            z = np.clip(z - acc / np.maximum(drive, 1e-6), .3, 3.); acc[:] = 0; drive[:] = 0
        J["end"] += endheat(h, lay, st, r["st"], cop)
        for a in ("bill", "comf", "under", "lowm", "refused"): J[a] += r[a]
        low = min(low, r["low"]); moves += r["rooms"][:, 0]; shut += r["rooms"][:, 1]; mn = np.minimum(mn, r["rooms"][:, 2])
        st, vs = r["st"], r["vs"]
        if snaps: logs.append(r["log"])
        if snaps and b * part >= N * (days - 1): got.append(((i0 + part) % N, st, vs.copy(), ce[-1]))
    sp.LEAST = 0.
    if warm: return z
    return dict(J=J["bill"] + J["comf"] + J["end"], low=low, moves=moves / days, shut=shut / (days * 1440), mn=mn, snaps=got,
                log=np.concatenate(logs) if logs else None, **J)


MODELS = sp.MODELS
ALL, TH, MIX = (2,) * K, (1,) * K, (2, 2, 1, 1)


def arms(hn, lay, cmd, w, m):
    """The house, its yardstick, and the loss the learner has fitted after two days of today's code."""
    weather(w); h = sp.HOUSES[hn] if isinstance(hn, str) else hn; mod = dict(MODELS)[m]; cop = sp.Case(h, lay).cop
    return h, mod, cop, house(h, lay, "product", ALL, cmd, mod, cop, warm=True)


def calm(a):
    """One row, once the machine has room for it: a shared server, where others go first."""
    while os.getloadavg()[0] > float(os.environ.get("LOAD", "32")): time.sleep(20)
    return a[0](a[1])


def check():
    """The minute plant against the 15-minute one: thermostats, the same plan, one day."""
    print(f"{'house':23s}{'layout':8s}{'J spike':>9s}{'J minute':>9s}")
    for n, h in sp.HOUSES.items():
        for lay in ("direct", "valve"):
            s = sp.Case(h, lay); r, x, c = s.rule(); q, t = s.split(x[None]); a = start(h)
            m = sim(h, lay, q[0], c[s.blk], TH, st=a, tgt=t[0], cmd=0, res=0.)
            print(f"{n:23s}{lay:8s}{r[0][0]:9.2f}{m['bill'] + m['comf'] + endheat(h, lay, a, m['st'], s.cop):9.2f}")


DIRECT = [(n, "direct", c) for n in sp.HOUSES for c in ("heat", "water")]
VALVE = [(n, "valve", "heat") for n in sp.HOUSES]


def loop_row(a):
    n, lay, cmd, w, m = a; h, mod, cop, z = arms(n, lay, cmd, w, m)
    p = house(h, lay, "product", ALL, cmd, mod, cop, z); t = house(h, lay, "rule", TH, cmd, mod, cop, z)
    out = f"{n:23s}{lay:7s}{cmd:6s}{w:11s}{m:14s}{p['J']:9.2f}{t['J'] - p['J']:+9.2f}"
    for r in (dict(news=2.), dict(news=2., tick=30)):
        b = house(h, lay, "rule", ALL, cmd, mod, cop, z, **r)
        out += f"{b['J'] - p['J']:+9.2f}{b['under'] - p['under']:+7.2f}{(b['mn'] - h['want']).min():+7.2f}{b['moves'].max():6.1f}{100 * b['shut'].max():5.0f}"
    return out


LOOP_HEAD = (f"{'house':23s}{'layout':7s}{'pump':6s}{'weather':11s}{'plant':14s}{'J today':>9s}{'thermost':>9s}"
             + "".join(f"{t:>34s}" for t in ("valves, heard at once", "valves, every 30 min"))
             + "\n(J minus today's; for the valves also Kh under minus today's, lowest room under its wish K, moves a day and share shut % of the busiest)")


if __name__ == "__main__":
    what, pick = sys.argv[1], sys.argv[2:]
    if what == "check":
        check(); sys.exit()
    lib(); sp._lib()
    fn, jobs, head = dict(
        loop=(loop_row, [(*d, w, m) for d in DIRECT + VALVE for w in WEATHER for m, _ in MODELS], LOOP_HEAD),
    )[what]
    jobs = [j for j in jobs if all(x in " ".join(map(str, j)) for x in pick)]; print(head, flush=True)
    with Pool(int(os.environ.get("PROCS", "2"))) as pool:
        for r in pool.imap(calm, [(fn, j) for j in jobs]): print(r, flush=True)
