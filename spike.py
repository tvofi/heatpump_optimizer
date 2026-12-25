"""Spike for design/r13-per-room, round 2: the ceiling rule that will be built, with and without a tank and a valve.
Not production code; it never merges. No product import.

Plant: K rooms, radiator or slab each; thermostats that open by clip((ceiling - room) / band + 0.5, 0, 1).
  direct  no tank: the pump's heat fixes the water temperature through the OPEN emitters
  valve   pump -> tank -> throttling valve held at the curve -> rooms: a closed room leaves its heat in the tank
  write   as valve, and the plan also chooses the valve's target, one a block
J = bill + comfort (5 per K2h under the wanted temperature or over the room's maximum), stored heat at the end priced by
one yardstick for every plan of a house: up to the wanted temperature, at the mean price over the open plan's mean COP.
Plans:
  open    today's: thermostats never limit
  naive   every ceiling at the wanted temperature
  rule    what part 1 builds: `open`; ceilings with the pump's heat held; the pump solved again with them; once (`rule 2`: twice).
          Rounded up to 0.5 K. Flow: in the rollout and in the house alike, all commands are lifted by one common amount
          when the open shares would sum to less than `floor`, on the temperatures of that moment; a lift stands to the
          end of its block.
          `open` is kept unless the model's J falls by more than TOL.
  joint   heat and ceilings chosen together from three starts: a yardstick for `rule`, not a proposal
loop: every 6 hours both houses are planned again from the true state, with a model that may be wrong, for two days.
Run: python3 spike.py [main|blocks|plants|flow|loop]
"""
import os, sys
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
C_TANK, TANK_MAX, WATER_MAX, KSLAB = 0.58, 55.0, 45.0, 0.25     # 500 l; kW/K slab to air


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


def run(h, lay, heat, ceil, tgt=None, floor=0.0, copend=3.0, band=1.0, err=(1., 1.), track=False, st=None, i0=0, n=N, nb=4):
    """heat [B,N] kW, ceil [B,N,K], tgt [B,N] -> J, bill, comfort, lowest open share while heated, Kh under."""
    ua, em, cap, want = h["ua"] * err[0], h["em"], h["cap"] * err[1], h["want"]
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
        for _ in range(SUB):
            node = np.where(sl, S, T)
            o = np.clip((ceil[:, i] - T) / band + 0.5, 0, 1)
            if floor and lay == "direct":                      # the common lift: bisection on one number a row
                a, b = np.zeros(B), np.full(B, 12.0)
                for _ in range(14):
                    m = (a + b) / 2
                    ok = (share * np.clip((ceil[:, i] + m[:, None] - T) / band + 0.5, 0, 1)).sum(1) >= floor
                    a, b = np.where(ok, a, m), np.where(ok, m, b)
                up = np.maximum(up, np.where((share * o).sum(1) >= floor, 0, b))
                o = np.clip((ceil[:, i] + up[:, None] - T) / band + 0.5, 0, 1); lift[:, i] = up
            g = o * em; tot = g.sum(1)
            if lay == "direct":
                room = np.maximum(tot * (WATER_MAX - (g * node).sum(1) / np.maximum(tot, 1e-6)), 0)
                q = np.minimum(heat[:, i] + ext, room); p_kw = np.maximum(q - ext, 0)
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


def lbfgs(f, x, lo, hi, it=80):
    def fg(z):
        e = 1e-3; v = f(np.vstack([z, z + e * np.eye(z.size)]))
        return v[0], (v[1:] - v[0]) / e
    r = minimize(fg, np.clip(x, lo, hi), jac=True, method="L-BFGS-B", bounds=list(zip(lo, hi)), options=dict(maxiter=it))
    return r.x


class Case:
    def __init__(s, h, lay, floor=0.0, nb=4, st=None, i0=0, cop=None):
        s.h, s.lay, s.floor, s.nb, s.at = h, lay, floor, nb, dict(st=st, i0=i0, nb=nb)
        s.blk = (H * nb // 24).astype(int); s.tb = (H // 6).astype(int)
        s.nt = 4 if lay == "write" else 0; s.cop = 3.0
        s.clo, s.chi = h["want"] - 1.5, h["want"] + 2.0          # the room's minimum for a command, and its maximum
        x = np.concatenate([np.full(N, 1.6), np.full(s.nt, h["want"].max() + 2.0)])
        s.free = np.full((nb, K), FREE)
        for _ in range(2 if cop is None else 1):                 # the yardstick's COP is the open plan's own
            x = s.pump(x, s.free)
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

    def ceilings(s, x, c):
        """The step part 1 builds: heat held, one ceiling a room and block, by descent through the thermostat's opening."""
        if c is None:                                            # start: where each room's thermostat begins to limit
            T = s.eval(x, s.free, track=True)[5][0]
            c = np.stack([T[s.blk == b].max(0) for b in range(s.nb)])
        lo, hi = np.tile(s.clo, s.nb), np.tile(s.chi, s.nb)
        f = lambda Z: s.eval(np.broadcast_to(x, (len(Z), x.size)), Z.reshape(-1, s.nb, K))[0]
        c = lbfgs(f, c.ravel(), lo, hi).reshape(s.nb, K)
        c = np.minimum(np.ceil(c / STEP - 1e-9) * STEP, s.chi)
        if s.h["fire"]:                                          # heat the pump does not make has to go somewhere
            for b in range(s.nb):
                if (np.roll(FIRE, -s.at['i0'])[s.blk == b] > 0).any():
                    c[b] = s.chi
        return c

    def rule(s, rounds=ROUNDS):
        best, x, c = (s.open, s.x0, s.free), s.x0, None
        for _ in range(rounds):
            c = s.ceilings(x, c); x = s.pump(x, c); r = s.eval(x, c)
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


def loop_row(a):
    n, lay = a; h, out = HOUSES[n], f"{n:23s}{lay:8s}"
    cop = Case(h, lay).cop
    for _, k in PLANTS[:3]:
        J = []
        for arm in ("open", "rule"):
            st, bill, comf, part = None, 0.0, 0.0, N // 4
            for b in range(8):
                s = Case(h, lay, st=st, i0=b * part % N, cop=cop)
                _, x, c = s.rule() if arm == "rule" else (0, s.x0, s.free)
                r = s.eval(x, c, track=True, n=part, **k)         # what is left in the house is settled part by part
                bill, comf, st = bill + r[1][0], comf + r[2][0], r[8]
            J.append(float(bill + comf))
        out += f"{J[0]:9.2f}{J[1] - J[0]:+8.2f}"
    return [out]


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "main"
    fn = dict(main=main_row, blocks=block_row, plants=plant_row, flow=flow_row, loop=loop_row)[what]
    lays = ("direct",) if what == "flow" else LAYOUTS[:2] if what == "loop" else LAYOUTS
    print(dict(main=f"{'house':23s}{'layout':8s}{'plan':8s}" + "".join(f"{t:>9s}" for t in ("J", "bill", "comfort", "min open", "Kh under")),
               blocks=f"{'house':23s}{'layout':8s}{'open':>9s}" + "".join(f"{b:>9s}" for b in ("1 a day", "2", "4", "8")),
               plants=f"{'house':23s}{'layout':8s}" + "".join(f"{t:>17s}" for t, _ in PLANTS) + "   (J open, rule minus open)",
               flow=f"{'house':23s}{'floor':>6s}{'J open':>9s}{'J rule':>9s}{'min open':>9s}{'writes':>9s}",
               loop=f"{'house':23s}{'layout':8s}" + "".join(f"{t:>17s}" for t, _ in PLANTS[:3]) + "   (J open, rule minus open, two days)")[what])
    with Pool() as p:
        for rows in p.imap(fn, [(n, l) for n in HOUSES for l in lays]):
            print("\n".join(rows), flush=True)
