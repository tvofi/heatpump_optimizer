"""Spike for design/r13-per-room, round 3: the ceiling rule that will be built, with and without a tank and a valve.
Not production code; it never merges. No product import.

Plant: K rooms, radiator or slab each; thermostats that open by clip((ceiling - room) / band + 0.5, LEAST, 1).
  direct  no tank: the pump's heat fixes the water temperature through the OPEN emitters
  valve   pump -> tank -> throttling valve held at the curve -> rooms: a closed room leaves its heat in the tank
  write   as valve, and the plan also chooses the valve's target, one a block
J = bill + comfort (5 per K2h under the wanted temperature or over the room's maximum), stored heat at the end priced by
one yardstick for every plan of a house: up to the wanted temperature, at the mean price over the open plan's mean COP.
Plans:
  open    the first plan: every thermostat at the setpoint found (`found`; by default never limiting)
  naive   every ceiling at the wanted temperature
  rule    what part 1 builds: `open`; ceilings with the pump's heat held; the pump solved again with them; once (`rule 2`: twice).
          Rounded up to 0.5 K. Flow: in the rollout and in the house alike, all commands are lifted by one common amount
          when the open shares would sum to less than `floor`, on the temperatures of that moment; a lift stands to the
          end of its block.
          `open` is kept unless the model's J falls by more than TOL.
  joint   heat and ceilings chosen together from three starts: a yardstick for `rule`, not a proposal
The pump, without a tank: `heat` gives the planned heat and the water follows; `water` holds, from one half hour to the next,
the temperature the OPEN circuits need for that heat (cmd "open") or the one all circuits would need (cmd "full", today's
command). head: how many kelvin the command can move beyond today's at no heat, falling to 0 at full heat; None: no such limit.
day: one physics for both plans, setpoints found open, at the wanted temperature and 1 K over; then both commands.
loop: every 6 hours each house is planned again from the true state, with a model that may be wrong, for two days, against the
first plan and against today's code (its plan sees no thermostat, its water is for all circuits). edge: limits on the command,
and houses where only some rooms are controlled.
Every arm, today's code too, plans with the loss the product's learner has fitted for each room (LEARN=0: with the wrong one).
cycle: cells that lost, by cause: the wrong loss and commands down to the room's minimum (1.5 K under the wanted temperature);
the loss learned; and then the lowest command at the wanted temperature, and half the band over it (C3).
Run: [EVERY=hours] [LEARN=0] [LOW=kelvin] python3 spike.py [main|blocks|plants|flow|day|loop|edge|cycle|check] [words that pick rows]
"""
import ctypes, os, subprocess, sys, tempfile
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
from multiprocessing import Pool
import numpy as np
from scipy.optimize import minimize

N, DT, SUB, K = 48, 0.5, 2, 4
H = np.arange(N) * DT
OUT = -2 + 4 * np.sin((H - 9) * 2 * np.pi / 24)
PRICE = np.where((H >= 7) & (H < 10) | (H >= 17) & (H < 21), 3.0, 1.0) + np.where((H >= 1) & (H < 5), -0.4, 0)
SUN = np.clip(np.sin((H - 8) * np.pi / 8), 0, None) * ((H >= 8) & (H <= 16))
FIRE = 4.0 * ((H >= 18) & (H < 22))
FREE, TOL, ROUNDS, STEP = 40.0, 2e-5, 1, 0.5
LOW = float(os.environ.get("LOW", "0.5"))                              # the lowest command over the wanted temperature: half the band
LEARN = os.environ.get("LEARN", "1") == "1"                            # the product's learner of each room's loss, in every arm
EVERY = float(os.environ.get("EVERY", "6"))                          # hours between two plans in `loop` and `edge`
PMAX, C_TANK, TANK_MAX, WATER_MAX, KSLAB = 6.0, 0.58, 55.0, 45.0, 0.25     # 500 l; kW/K slab to air


#: bare valves: how far each room's valve stands open at least, in the plan's own law (one addition to the approved spike; 0 is that spike)
LEAST = 0.0


def house(ua=(.06,) * 4, em=(.10,) * 4, sun=(0,) * 4, want=(21.,) * 4, cap=(1.5,) * 4, slab=(0.,) * 4, link=0.03, fire=0.):
    a = {k: np.array(v, float) for k, v in dict(ua=ua, em=em, sun=sun, want=want, cap=cap, slab=slab).items()}
    return dict(a, link=link, fire=fire)


HOUSES = {
    "equal rooms": house(),
    "sun in one room": house(sun=(1.5, 0, 0, 0)),
    "one room wanted at 17": house(want=(17., 21., 21., 21.)),
    "one small emitter": house(em=(.05, .10, .10, .10)),
    "one leaky room": house(ua=(.10, .06, .06, .06)),
    "two slabs, sun": house(sun=(1.5, 0, 0, 0), slab=(4., 4., 0, 0)),
    "sun, evening fire": house(sun=(1.5, 0, 0, 0), fire=1.),
}
LAYOUTS = ("direct", "valve", "write")


def run_numpy(h, lay, heat, ceil, tgt=None, floor=0.0, copend=3.0, band=1.0, err=(1., 1.), track=False, st=None, i0=0, n=N, nb=4,
        cmd=None, head=None, emerr=1.0):
    """heat [B,N] kW, ceil [B,N,K], tgt [B,N] -> J, bill, comfort, lowest open share while heated, Kh under."""
    ua, em, cap, want = h["ua"] * err[0], h["em"] * emerr, h["cap"] * err[1], h["want"]
    emb = h["em"]                                              # the emitters as the plan believes them
    B, sl, dt = heat.shape[0], h["slab"] > 0, DT / SUB
    T = np.broadcast_to(want, (B, K)).astype(float).copy()
    cs = np.where(sl, h["slab"], 1.0)
    S = T + np.where(sl, h["ua"] * (want - OUT[0]) / KSLAB, 0); S0 = S.copy()
    curve_loss, share = h["ua"].sum() / h["em"].sum(), em / em.sum()
    tk = np.full(B, 38.0)
    if st is not None:
        T, S, tk = (np.broadcast_to(a, (B,) + a.shape[1:]).copy() for a in st)
    T0, tk0, full, S0 = np.minimum(T, want), tk.copy(), S0, np.minimum(S, S0); up = np.zeros(B)
    bill = np.zeros(B); comf = bill.copy(); under = bill.copy(); low = np.ones(B); used = bill.copy(); el = bill.copy()
    Ts, lift = np.zeros((B, N, K)), np.zeros((B, N))
    for i in range(n):
        w = (i + i0) % N
        if i * nb * 2 % (2 * N) < nb * 2:
            up = np.zeros(B)
        ext = h["fire"] * FIRE[w]
        tcmd = None
        for _ in range(SUB):
            node = np.where(sl, S, T)
            o = np.clip((ceil[:, i] - T) / band + 0.5, LEAST, 1)
            if floor and lay == "direct":                      # the common lift: bisection on one number a row
                a, b = np.zeros(B), np.full(B, 12.0)
                for _ in range(14):
                    m = (a + b) / 2
                    ok = (share * np.clip((ceil[:, i] + m[:, None] - T) / band + 0.5, LEAST, 1)).sum(1) >= floor
                    a, b = np.where(ok, a, m), np.where(ok, m, b)
                up = np.maximum(up, np.where((share * o).sum(1) >= floor, 0, b))
                o = np.clip((ceil[:, i] + up[:, None] - T) / band + 0.5, LEAST, 1); lift[:, i] = up
            g = o * em; tot = g.sum(1)
            if lay == "direct":
                def room_for(t):
                    return np.maximum(tot * t - (g * node).sum(1), 0)
                if head is None:                               # how hot this surface can bring the water at this heat
                    wmax = np.full(B, WATER_MAX)
                else:                                          # all circuits' need, plus what its scale has left
                    wmax = np.minimum((heat[:, i] + ext + (emb * node).sum(1)) / emb.sum() + head * (1 - heat[:, i] / PMAX), WATER_MAX)
                if cmd is None:                                # the plan, and a pump that fixes heat: the water follows
                    q = np.minimum(heat[:, i] + ext, np.maximum(room_for(wmax), np.minimum(ext, room_for(WATER_MAX))))
                else:                                          # a pump that fixes water: set once a step, the heat follows
                    if tcmd is None:
                        gb = emb * (o if cmd == "open" else np.ones((B, K))); tb = gb.sum(1)
                        tcmd = np.minimum(np.where(tb > 1e-6, (heat[:, i] + ext + (gb * node).sum(1)) / np.maximum(tb, 1e-6), wmax), wmax)
                        tcmd = np.where(heat[:, i] < 0.02, 0.0, tcmd)
                    q = np.maximum(np.minimum(room_for(tcmd), PMAX + ext), np.minimum(ext, room_for(WATER_MAX)))
                p_kw = np.maximum(q - ext, 0)
                tw = np.where(tot > 1e-6, (q + (g * node).sum(1)) / np.maximum(tot, 1e-6), WATER_MAX)
                Q = g * (tw[:, None] - node)
            else:
                t = tgt[:, i]
                inlet = np.minimum(tk, t + curve_loss * (t - OUT[w]))
                Q = g * np.maximum(inlet[:, None] - node, 0)
                p_kw = np.minimum(heat[:, i], np.maximum(TANK_MAX - tk, 0) * C_TANK / dt)
                tk = tk + dt * (p_kw + ext - Q.sum(1) - 0.002 * (tk - 20)) / C_TANK
                tw, q = tk, p_kw
            cop = np.clip(0.45 * (tw + 276) / np.maximum(tw + 8 - OUT[w], 12), 1, 7)
            air = np.where(sl, KSLAB * (S - T), Q)
            S = np.where(sl, S + dt * (Q - KSLAB * (S - T)) / cs, S)
            T = T + dt * (air - ua * (T - OUT[w]) + h["sun"] * SUN[w] + h["link"] * (T.mean(1, keepdims=True) - T)) / cap
            p = p_kw / cop
            bill += dt * PRICE[w] * p; el += dt * p; used += dt * p_kw
            low = np.where(q > 0.2, np.minimum(low, (share * o).sum(1)), low)
            d = np.clip(want - T, 0, None); u = np.clip(T - want - 2.0, 0, None)
            comf += 5 * dt * (d ** 2 + u ** 2).sum(1) / K; under += dt * d.sum(1) / K
        Ts[:, i] = T
    left = ((T0 - np.minimum(T, want)) * cap).sum(1) + ((S0 - np.minimum(S, full)) * h["slab"]).sum(1)
    if lay != "direct":
        left += (tk0 - tk) * C_TANK
    end = left * PRICE.mean() / copend
    out = (bill + end + comf, bill + end, comf, low, under)
    return out + (Ts, lift, used / np.maximum(el, 1e-9), (T, S, tk)) if track else out


_LIB = None


def _lib():
    global _LIB
    if _LIB is None:
        d = tempfile.mkdtemp(); so = os.path.join(d, "kernel.so")
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kernel.c")
        subprocess.run(["cc", "-O3", "-march=native", "-ffp-contract=off", "-shared", "-fPIC", "-o", so, src, "-lm"], check=True)
        _LIB = ctypes.CDLL(so)
    return _LIB


def run(h, lay, heat, ceil, tgt=None, floor=0.0, copend=3.0, band=1.0, err=(1., 1.), track=False, st=None, i0=0, n=N, nb=4,
        cmd=None, head=None, emerr=1.0):
    """`run_numpy` through kernel.c, about thirty times as fast; `check` compares the two."""
    B, f = heat.shape[0], lambda a: np.ascontiguousarray(a, float)
    ua, em, cap = h["ua"] * err[0], h["em"] * emerr, h["cap"] * err[1]
    T = np.broadcast_to(h["want"], (B, K)).astype(float).copy()
    S = T + np.where(h["slab"] > 0, h["ua"] * (h["want"] - OUT[0]) / KSLAB, 0); tk = np.full(B, 38.0)
    if st is not None:
        T, S, tk = (np.broadcast_to(a, (B,) + a.shape[1:]).copy() for a in st)
    out, Ts, lift = np.zeros((B, 6)), np.zeros((B, N, K)) if track else None, np.zeros((B, N)) if track else None
    cs = np.array([DT, PMAX, C_TANK, TANK_MAX, WATER_MAX, KSLAB, copend, band, floor, h["link"], h["fire"],
                   h["ua"].sum() / h["em"].sum(), PRICE.mean(), *np.broadcast_to(LEAST, K)])
    ds = [f(a) for a in (cs, OUT, PRICE, SUN, FIRE, ua, h["ua"], em, h["em"], cap, h["want"], h["slab"], h["sun"], heat,
                         np.broadcast_to(ceil, (B, N, K)), np.zeros((B, N)) if tgt is None else np.broadcast_to(tgt, (B, N)))]
    p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)
    _lib().roll(B, N, K, SUB, n, int(i0), nb, int(lay != "direct"), {None: 0, "open": 1, "full": 2, "shift": 3, "today": 4}[cmd], int(head is not None),
                ctypes.c_double(head or 0.0), *map(p, ds), p(T), p(S), p(tk), p(out), p(Ts), p(lift))
    r = tuple(out[:, j].copy() for j in range(5))
    return r + (Ts, lift, out[:, 5].copy(), (T, S, tk)) if track else r


def check():
    """kernel.c against run_numpy on random plans over every argument: the greatest difference in any output."""
    g, worst, m = np.random.default_rng(1), 0.0, 0
    for name, h in HOUSES.items():
        for lay in LAYOUTS:
            for cmd in (None, "open", "full"):
                for head in (None, 0.0, 30.0):
                    for floor in (0.0, 0.6):
                        q, c, t = g.uniform(0, 6, (5, N)), g.uniform(17, 24, (5, N, K)), g.uniform(19, 24, (5, N))
                        k = dict(floor=floor, cmd=cmd, head=head, band=g.uniform(.1, 2), err=(1.15, .85), emerr=.85, track=True,
                                 i0=int(g.integers(N)), n=int(g.choice([4, 12, N])), nb=int(g.choice([1, 2, 4, 8])),
                                 st=(g.uniform(17, 23, (1, K)), g.uniform(20, 30, (1, K)), g.uniform(25, 50, 1)))
                        a, b = run_numpy(h, lay, q, c, t, **k), run(h, lay, q, c, t, **k)
                        flat = lambda r: [*r[:8], *r[8]]
                        worst = max([worst] + [float(np.abs(x - y).max()) for x, y in zip(flat(a), flat(b))]); m += 1
    print(f"kernel against numpy, {m} random cases of 5 plans: greatest difference {worst:.1e}")


def lbfgs(f, x, lo, hi, it=80):
    def fg(z):
        e = 1e-3; v = f(np.vstack([z, z + e * np.eye(z.size)]))
        return v[0], (v[1:] - v[0]) / e
    r = minimize(fg, np.clip(x, lo, hi), jac=True, method="L-BFGS-B", bounds=list(zip(lo, hi)), options=dict(maxiter=it))
    return r.x


class Case:
    def __init__(s, h, lay, floor=0.0, nb=4, st=None, i0=0, cop=None, found=FREE, ctl=(1,) * K, head=None, stand=None, loss=1.0):
        s.h, s.lay, s.floor, s.nb, s.at = h, lay, floor, nb, dict(st=st, i0=i0, nb=nb, head=head, err=(loss, 1.0))
        c0 = i0 % N * nb // N; s.blk = (np.arange(N) + i0 % N) * nb // N - c0; s.nb = nb = int(s.blk[-1]) + 1   # blocks of the clock
        s.stand = stand                                          # the commands of the running block: it may not go under them
        s.tb = (H // 6).astype(int)
        s.nt = 4 if lay == "write" else 0; s.cop = 3.0
        s.clo, s.chi = h["want"] + LOW, h["want"] + 2.0          # C3: the thermostat stands fully open at the wanted temperature
        x = np.concatenate([np.full(N, 1.6), np.full(s.nt, h["want"].max() + 2.0)])
        s.ctl = np.array(ctl, bool); s.free = np.tile(np.broadcast_to(np.asarray(found, float), (K,)), (nb, 1))
        top = np.where(s.ctl, np.maximum(s.chi, s.free), s.free)  # our rooms open, the others as found
        for _ in range(2 if cop is None else 1):                 # the yardstick's COP is the first plan's own
            s.today = s.pump(x, np.full((nb, K), FREE))          # today's code: it sees no thermostat. The start of both
            s.xtop, s.top = (s.today, None) if (s.free >= FREE).all() else (s.pump(s.today, top), top)
            x = s.pump(s.pump(s.today, s.free), s.free)          # solved out, so that solving again is no gain of ours
            s.cop = cop or float(s.eval(x, s.free, track=True)[7][0])
        s.x0, s.open = x, s.eval(x, s.free)

    def split(s, X):
        t = X[:, N:][:, s.tb] if s.nt else np.full((len(X), N), s.h["want"].max() + 2.0)   # unwritten: top of the band
        return X[:, :N], t

    def eval(s, x, c, **k):
        X = np.atleast_2d(x); C = c if c.ndim == 3 else np.broadcast_to(c, (len(X), s.nb, K))
        q, t = s.split(X)
        return run(s.h, s.lay, q, C[:, s.blk], t, copend=s.cop, **{'floor': s.floor, **s.at, **k})

    def pump(s, x, c, **k):
        lo = np.concatenate([np.zeros(N), np.full(s.nt, s.h["want"].max() - 1.5)])
        hi = np.concatenate([np.full(N, 6.), np.full(s.nt, s.h["want"].max() + 2.0)])
        return lbfgs(lambda X: s.eval(X, c, **k)[0], x, lo, hi)

    def ceilings(s, x, c, frm):
        """The first round starts from where each room's thermostat begins to limit, and from the setpoints found."""
        if c is not None:
            return s.descend(x, c)
        T = s.eval(x, frm, track=True)[5][0]
        zs = [np.stack([T[s.blk == b].max(0) for b in range(s.nb)])] + ([s.free] if frm is s.free else [])
        return min((s.descend(x, z) for z in zs), key=lambda c: s.eval(x, c)[0][0])

    def descend(s, x, c):
        """The step part 1 builds: heat held, one ceiling a room and block, by descent through the thermostat's opening."""
        on = np.tile(s.ctl, s.nb)
        lo, hi = np.where(on, np.tile(s.clo, s.nb), s.free.ravel()), np.where(on, np.tile(s.chi, s.nb), s.free.ravel())
        if s.stand is not None:
            on0 = s.ctl; lo[:K] = np.where(on0, np.maximum(lo[:K], s.stand), lo[:K]); hi[:K] = np.maximum(hi[:K], lo[:K])
        top = hi.reshape(s.nb, K)
        f = lambda Z: s.eval(np.broadcast_to(x, (len(Z), x.size)), Z.reshape(-1, s.nb, K))[0]
        c = lbfgs(f, c.ravel(), lo, hi).reshape(s.nb, K)
        c = np.where(s.ctl, np.minimum(np.ceil(c / STEP - 1e-9) * STEP, top), s.free)
        if s.h["fire"]:                                          # heat the pump does not make has to go somewhere
            for b in range(s.nb):
                if (np.roll(FIRE, -s.at['i0'])[s.blk == b] > 0).any():
                    c[b] = np.where(s.ctl, top[b], s.free[b])
        return c

    def rule(s, rounds=ROUNDS):
        best = (s.open, s.x0, s.free)
        for x, frm in [(s.x0, s.free)] + ([] if s.top is None else [(s.xtop, s.top)]):   # as found; and all our rooms open
            c = None
            for _ in range(rounds):
                c = s.ceilings(x, c, frm); x = s.pump(x, c); r = s.eval(x, c)
                if r[0][0] < best[0][0][0] - TOL * abs(s.open[0][0]):
                    best = (r, x, c)
        return best

    def joint(s):
        n = N + s.nt
        def f(Z):
            return s.eval(Z[:, :n], Z[:, n:].reshape(-1, s.nb, K))[0]
        lo = np.concatenate([np.zeros(N), np.full(s.nt, s.h["want"].max() - 1.5), np.tile(s.clo, s.nb)])
        hi = np.concatenate([np.full(N, 6.), np.full(s.nt, s.h["want"].max() + 2.0), np.tile(s.chi, s.nb)])
        zs = [lbfgs(f, np.concatenate([s.x0, np.tile(s.h["want"] + a, s.nb)]), lo, hi, 120) for a in (1.9, 0.8, 0.0)]
        z = min(zs, key=lambda z: f(z[None])[0])
        return s.eval(z[:n], z[n:].reshape(s.nb, K)), z[:n], z[n:].reshape(s.nb, K)


def main_row(a):
    n, lay = a; s = Case(HOUSES[n], lay); w = np.tile(s.h["want"], (s.nb, 1))
    xn = s.pump(s.x0, w); r1, r2 = s.rule()[0], s.rule(2)[0]
    rows = [("open", s.open), ("naive", s.eval(xn, w)), ("rule", r1), ("rule 2", r2), ("joint", s.joint()[0])]
    return [f"{n:23s}{lay:8s}{p:8s}" + "".join(f"{float(v[0]):9.2f}" for v in r) for p, r in rows]


def block_row(a):
    n, lay = a
    return [f"{n:23s}{lay:8s}{Case(HOUSES[n], lay).open[0][0]:9.2f}" + "".join(f"{Case(HOUSES[n], lay, nb=b).rule()[0][0][0]:9.2f}" for b in (1, 2, 4, 8))]


PLANTS = (("as modelled", {}), ("leaky light", dict(err=(1.15, .85))), ("tight heavy", dict(err=(.85, 1.15))), ("band 2 K", dict(band=2.)), ("on/off", dict(band=.1)))


def plant_row(a):
    n, lay = a; s = Case(HOUSES[n], lay); r, x, c = s.rule(); out = f"{n:23s}{lay:8s}"
    for _, k in PLANTS:                                          # the pump is planned again on what is measured, as every cycle does
        jo = s.eval(s.pump(s.x0, s.free, **k), s.free, **k)[0][0]; jc = s.eval(s.pump(x, c, **k), c, **k)[0][0]
        out += f"{jo:9.2f}{jc - jo:+8.2f}"
    return [out]


def writes(s, c, lift):                                          # commands a day, busiest room, lifts rounded up to a step
    cmd = np.ceil((c[s.blk] + lift[0][:, None]) / STEP - 1e-9)
    return int((np.diff(cmd, axis=0, prepend=cmd[-1:]) != 0).sum(0).max())


def flow_row(a):
    n, lay = a; out = []
    for fl in (0.0, 0.4, 0.6, 0.8):
        s = Case(HOUSES[n], lay, floor=fl); r, x, c = s.rule()
        out.append(f"{n:23s}{fl:6.1f}" + "".join(f"{float(v[0]):9.2f}" for v in (s.open[0], r[0], r[3])) + f"{writes(s, c, s.eval(x, c, track=True)[6]) if c is not s.free else 0:9d}")
    return out


def found_of(h, kind):
    return {"open": np.full(K, FREE), "at wanted": h["want"], "1 K over": h["want"] + 1.0}[kind]


FOUND = ("open", "at wanted", "1 K over")
MODELS = (("as modelled", {}), ("leaky light", dict(err=(1.15, .85))), ("tight heavy", dict(err=(.85, 1.15))),
          ("emitters -15%", dict(emerr=.85)))
PUMPS = {"heat": None, "water": "open", "water, old command": "full"}


def house_loop(h, lay, arm, found, cmd, model, head=None, ctl=(1,) * K, own=None, every=EVERY, loss=1.0, warm=False):
    """Two days, planned anew every `every` hours from the true state. arm: product (today's code: the plan sees no
    thermostat, the water is for all emitters), first (one physics, found setpoints), rule. loss: each room's learned
    factor on its loss, fitted on over every block; warm: return that factor. -> bill + comfort, Kh under."""
    st, J, under, part, stand = None, 0.0, 0.0, int(round(every / DT)), None
    z, acc, drive = np.ones(K) * loss, np.zeros(K), np.zeros(K)
    f = found_of(h, found); cop = own or Case(h, lay, head=head, found=f).cop
    for b in range(2 * N // part):
        i0 = b * part % N
        if b * part % (N // 4) == 0:
            stand = None                                         # a new block: a command may fall
        s = Case(h, lay, st=st, i0=i0, cop=cop, stand=stand, loss=z, found=FREE if arm == "product" else f, ctl=ctl, head=head)
        _, x, c = s.rule() if arm == "rule" else (0, s.x0, s.free)
        c = np.tile(f, (s.nb, 1)) if arm == "product" else c
        if arm == "rule":                                        # rises at once, drops wait for the block (C4)
            c = np.array(c); c[0] = c[0] if stand is None else np.maximum(c[0], stand); stand = c[0]
        k = dict(dict(err=(1., 1.)), **model)
        if lay == "direct" and cmd:
            k["cmd"] = "full" if arm == "product" else cmd
        r = s.eval(x, c, track=True, n=part, **k)
        if LEARN:                                                # the learner replays the block as the pump was told
            m = s.eval(x, c, track=True, n=part, **{q: v for q, v in k.items() if q == "cmd"})
            acc = acc + (r[5] - m[5])[0, part - 1] * h["cap"]
            drive = drive + (h["ua"] * (r[5][0, :part] - OUT[(np.arange(part) + i0) % N][:, None])).sum(0) * DT
            if (b + 1) * part % (N // 4) == 0:                   # over a whole block
                z, acc, drive = np.clip(z - acc / np.maximum(drive, 1e-6), .3, 3.), np.zeros(K), np.zeros(K)
        J, under, st = J + float(r[1][0] + r[2][0]), under + float(r[4][0]), r[8]
    return z if warm else (J, under)


def three(h, lay, found, cmd, k, cop, **kw):
    """The three arms, each starting from the loss factors two days of today's code have taught the learner (E7 asks for more)."""
    z = house_loop(h, lay, "product", found, cmd, k, own=cop, warm=True, **kw) if LEARN else 1.0
    return [house_loop(h, lay, arm, found, cmd, k, own=cop, loss=z, **kw) for arm in ("product", "first", "rule")]


def cycle_row(a):
    """J of the first plan, rule minus first, rule minus today's code, Kh under: one column a cause."""
    n, lay, found, pump, model, ctl = a; h = HOUSES[n]; k = dict(MODELS)[model]; out = f"{n:23s}{lay:7s}{found:10s}{pump:6s}{model:14s}{ctl:18s}"
    kw = {"every room": {}, "only the first": dict(ctl=(1, 0, 0, 0)), "all but the first": dict(ctl=(0, 1, 1, 1))}[ctl]
    cop = Case(h, lay, found=found_of(h, found)).cop
    global LEARN, LOW
    for e, LEARN, LOW in ((6, False, -1.5), (2, True, -1.5), (2, True, 0.0), (2, True, 0.5)):
        p, f, r = three(h, lay, found, PUMPS[pump], k, cop, every=e, **kw)
        out += f"{f[0]:9.2f}{r[0] - f[0]:+8.2f}{r[0] - p[0]:+8.2f}{r[1] - f[1]:+6.1f}"
    return [out]


LOST = [("one room wanted at 17", "direct", "at wanted", "heat", "leaky light", "every room"),
        ("one room wanted at 17", "valve", "at wanted", "heat", "leaky light", "every room"),
        ("one small emitter", "valve", "at wanted", "heat", "leaky light", "every room"),
        ("one small emitter", "direct", "at wanted", "heat", "emitters -15%", "every room"),
        ("one small emitter", "direct", "at wanted", "water", "emitters -15%", "all but the first"),
        ("equal rooms", "valve", "open", "heat", "emitters -15%", "every room"),
        ("equal rooms", "valve", "1 K over", "heat", "emitters -15%", "every room"),
        ("equal rooms", "valve", "at wanted", "heat", "leaky light", "every room"),
        ("sun in one room", "valve", "1 K over", "heat", "emitters -15%", "every room"),
        ("sun, evening fire", "direct", "1 K over", "heat", "tight heavy", "every room"),
        ("one leaky room", "direct", "at wanted", "water", "tight heavy", "all but the first"),
        ("one room wanted at 17", "direct", "at wanted", "water", "as modelled", "only the first")]


def loop_row(a):
    """J of the first plan's house, rule minus first, rule minus product."""
    n, lay, found, pump = a; h, out = HOUSES[n], f"{n:23s}{lay:7s}{found:10s}{pump:7s}"
    cop = Case(h, lay, found=found_of(h, found)).cop
    for _, k in MODELS:
        p, f, r = three(h, lay, found, PUMPS[pump], k, cop)
        out += f"{f[0]:9.2f}{r[0] - f[0]:+8.2f}{r[0] - p[0]:+8.2f}{r[1] - f[1]:+6.1f}"
    return [out]


def edge_row(a):
    """No tank, setpoints at the wanted temperature. A command whose scale of 30 K stands for no to full heat, so that
    less of it is left the more heat is planned; a pump on its own curve, whose water no command of ours can raise; and
    houses where only some rooms are controlled. Rule minus first, two days, water fixed."""
    n, kind = a; h, out = HOUSES[n], f"{n:23s}{kind:18s}"
    kw = {"scale of 30 K": dict(head=30.0), "own curve": dict(head=0.0), "only the first": dict(ctl=(1, 0, 0, 0)),
          "all but the first": dict(ctl=(0, 1, 1, 1))}[kind]
    cop = Case(h, "direct", found=h["want"], head=kw.get("head")).cop
    for _, k in MODELS:
        p, f, r = three(h, "direct", "at wanted", "open", k, cop, **kw)
        out += f"{f[0]:9.2f}{r[0] - f[0]:+8.2f}{r[0] - p[0]:+8.2f}{r[1] - f[1]:+6.1f}"
    return [out]


def day_row(a):
    """One day, one physics: today's plan with the setpoints found, and the rule; then both carried out by a pump that fixes water."""
    n, lay, found = a; h = HOUSES[n]; s = Case(h, lay, found=found_of(h, found)); r, x, c = s.rule()
    again = s.eval(s.pump(s.x0, s.free), s.free)[0][0]          # planning again without a ceiling must gain nothing
    out = f"{n:23s}{lay:7s}{found:10s}{s.open[0][0]:9.2f}{again - s.open[0][0]:+8.2f}{r[0][0]:9.2f}"
    if lay == "direct":
        out += "".join(f"{s.eval(x, c, cmd=m)[0][0]:9.2f}" for m in ("full", "open"))
    return [out]


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "main"
    if what == "check":
        sys.exit(check())
    _lib()
    pairs = [(n, l) for n in HOUSES for l in (("direct",) if what == "flow" else LAYOUTS)]
    fn, jobs, head = dict(
        main=(main_row, pairs, f"{'house':23s}{'layout':8s}{'plan':8s}" + "".join(f"{t:>9s}" for t in ("J", "bill", "comfort", "min open", "Kh under"))),
        blocks=(block_row, pairs, f"{'house':23s}{'layout':8s}{'open':>9s}" + "".join(f"{b:>9s}" for b in ("1 a day", "2", "4", "8"))),
        plants=(plant_row, pairs, f"{'house':23s}{'layout':8s}" + "".join(f"{t:>17s}" for t, _ in PLANTS) + "   (J open, rule minus open)"),
        flow=(flow_row, pairs, f"{'house':23s}{'floor':>6s}{'J open':>9s}{'J rule':>9s}{'min open':>9s}{'writes':>9s}"),
        day=(day_row, [(n, l, f) for n in HOUSES for l in LAYOUTS[:2] for f in FOUND],
             f"{'house':23s}{'layout':7s}{'found':10s}{'J first':>9s}{'again':>8s}{'J rule':>9s}{'old cmd':>9s}{'new cmd':>9s}"),
        edge=(edge_row, [(n, k) for n in HOUSES for k in ("scale of 30 K", "own curve", "only the first", "all but the first")],
              f"{'house':23s}{'case':18s}" + "".join(f"{t:>31s}" for t, _ in MODELS) + "\n(each: as in loop)"),
        loop=(loop_row, [(n, "direct", f, p) for n in HOUSES for f in FOUND for p in ("heat", "water")] + [(n, "valve", f, "heat") for n in HOUSES for f in FOUND],
              f"{'house':23s}{'layout':7s}{'found':10s}{'pump':7s}" + "".join(f"{t:>31s}" for t, _ in MODELS)
              + "\n(each: J first plan, rule minus first, rule minus today's code, Kh under rule minus first; two days)"),
        cycle=(cycle_row, LOST, f"{'house':23s}{'layout':7s}{'found':10s}{'pump':6s}{'plant':14s}{'controlled':18s}" + "".join(f"{t:>31s}" for t in ("6 h, wrong loss, low", "2 h, loss learned, low", "bound at wanted", "wanted + half band"))
               + "\n(each: J first plan, rule minus first, rule minus today's code, Kh under rule minus first; two days)"),
    )[what]
    jobs = [j for j in jobs if all(w in " ".join(j) for w in sys.argv[2:])]     # further words pick rows
    print(head, flush=True)
    with Pool() as p:
        for rows in p.imap(fn, jobs):
            print("\n".join(rows), flush=True)
