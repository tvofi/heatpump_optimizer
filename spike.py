"""Spike for design/r13-per-room: what room ceilings are worth, and where they cost. Not production code; it never merges.

An own plant (no product import): K rooms on one pump circuit without a tank, radiators with proportional thermostats
(open = clip(ceiling + 0.5 - room, 0, 1) over 1 K). The pump's heat fixes the water temperature through the OPEN emitters,
so closing rooms raises the water and lowers the COP. J = bill + comfort (5 per K2h under the wanted temperature, 5 over
the room's maximum), end heat priced at the mean price over the mean COP.
  open    ceilings far above the room: today's plan, pump power chosen alone
  naive   every ceiling at the room's wanted temperature, pump power chosen again
  ceil    pump power and 6-hour ceilings chosen together, started at `open`; kept only if J falls by more than NOISE
Run: python3 spike.py     (about a minute, one thread)
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np
from scipy.optimize import minimize

N, DT, K = 48, 0.5, 4
H = np.arange(N) * DT
OUT = -2 + 4 * np.sin((H - 9) * 2 * np.pi / 24)
PRICE = np.where((H >= 7) & (H < 10) | (H >= 17) & (H < 21), 3.0, 1.0) + np.where((H >= 1) & (H < 5), -0.4, 0)
SUN = np.clip(np.sin((H - 8) * np.pi / 8), 0, None) * ((H >= 8) & (H <= 16))
OPEN = 40.0
NOISE = 0.10


def house(ua=(.06,) * 4, em=(.10,) * 4, sun=(0,) * 4, want=(21.,) * 4, cap=(1.5,) * 4, link=0.03):
    return dict(ua=np.array(ua), em=np.array(em), sun=np.array(sun), want=np.array(want), cap=np.array(cap), link=link)


HOUSES = {
    "equal rooms": house(),
    "sun in one room": house(sun=(1.5, 0, 0, 0)),
    "one room wanted at 17": house(want=(17., 21., 21., 21.)),
    "one small emitter": house(em=(.05, .10, .10, .10)),
    "one leaky room": house(ua=(.10, .06, .06, .06)),
}


def run(h, heat, ceil, err=None):
    """heat [B,N] kW, ceil [B,N,K] C -> J, bill, comfort, lowest open share, degree hours under."""
    e = err or {}
    ua, em, cap = h["ua"] * e.get("ua", 1), h["em"], h["cap"] * e.get("cap", 1)
    B = heat.shape[0]
    T = np.broadcast_to(h["want"], (B, K)).astype(float).copy()
    T0 = T.copy()
    bill = np.zeros(B); comf = np.zeros(B); under = np.zeros(B); low = np.ones(B); used = np.zeros(B); el = np.zeros(B)
    for i in range(N):
        for _ in range(2):
            o = np.clip(ceil[:, i] + 0.5 - T, 0, 1)
            g = o * em
            tot = g.sum(1)
            q = np.minimum(heat[:, i], tot * 45.0)            # the water stops at 45 K over the rooms
            tw = np.where(tot > 1e-6, (q + (g * T).sum(1)) / np.maximum(tot, 1e-6), 35.0)
            cop = np.clip(0.45 * (tw + 276) / np.maximum(tw + 8 - OUT[i], 12), 1, 7)
            Q = g * (tw[:, None] - T)
            T = T + DT / 2 * (Q - ua * (T - OUT[i]) + h["sun"] * SUN[i] + h["link"] * (T.mean(1, keepdims=True) - T)) / cap
            p = q / cop
            bill += DT / 2 * PRICE[i] * p; el += DT / 2 * p; used += DT / 2 * q
            on = q > 0.2
            low = np.where(on, np.minimum(low, tot / em.sum()), low)
            d = np.clip(h["want"] - T, 0, None); u = np.clip(T - h["want"] - 2.0, 0, None)
            comf += 5 * DT / 2 * (d ** 2 + u ** 2).sum(1) / K; under += DT / 2 * d.sum(1) / K
    end = ((T0 - T) * cap).sum(1) * PRICE.mean() / np.maximum(used / np.maximum(el, 1e-9), 1)
    return bill + end + comf, bill + end, comf, low, under


def fd(f, x, eps):
    X = np.vstack([x, x + np.diag(eps)])
    v = f(X)
    return v[0], (v[1:] - v[0]) / eps


def solve(h, mode, x0=None, floor=0.0):
    nb = 4
    blk = np.minimum((H // 6).astype(int), nb - 1)

    def ceil_of(X):
        B = X.shape[0]
        if mode == "open":
            return np.full((B, N, K), OPEN)
        if mode == "naive":
            return np.broadcast_to(h["want"], (B, N, K))
        return X[:, N:].reshape(B, nb, K)[:, blk]

    def f(X):
        J, _, _, low, _ = run(h, X[:, :N], ceil_of(X))
        return J + 200 * np.clip(floor - low, 0, None)
    x = np.full(N, 1.6) if x0 is None else x0
    if mode == "ceil" and x.size == N:
        x = np.concatenate([x, np.tile(h["want"] + 1.5, nb)])
    lo = np.concatenate([np.zeros(N), np.tile(h["want"] - 0.5, nb)])[:x.size]
    hi = np.concatenate([np.full(N, 6.), np.tile(h["want"] + 3.0, nb)])[:x.size]
    r = minimize(lambda z: fd(f, z, np.full(z.size, 1e-3)), x, jac=True, method="L-BFGS-B", bounds=list(zip(lo, hi)),
                 options=dict(maxiter=120))
    X = r.x[None]
    return r.x, ceil_of(X), [float(a[0]) for a in run(h, X[:, :N], ceil_of(X))]


if __name__ == "__main__":
    print(f"{'house':24s}{'plan':8s}{'J':>8s}{'bill':>8s}{'comfort':>9s}{'min open':>10s}{'Kh under':>10s}   J in a plant 15 % leakier, 15 % lighter")
    for name, h in HOUSES.items():
        xo, co, ro = solve(h, "open")
        xn, cn, rn = solve(h, "naive", xo)
        # three starts: loose ceilings, near the wanted temperature, and the naive plan
        starts = [np.concatenate([x0, np.tile(h["want"] + a, 4)]) for x0, a in ((xo, 2.9), (xo, 0.8), (xn, 0.0))]
        best = {}
        for floor in (0.0, 0.6):
            ok = [r for r in (solve(h, "ceil", s, floor) for s in starts) if r[2][3] >= floor - 1e-3]
            r = min(ok, key=lambda r: r[2][0], default=(xo, co, ro))
            best[floor] = r if r[2][0] < ro[0] - NOISE else (xo, co, ro)   # else today's plan
        (xc, cc, rc), (xg, cg, rg) = best[0.0], best[0.6]
        for plan, x, c, r in (("open", xo, co, ro), ("naive", xn, cn, rn), ("ceil", xc, cc, rc), ("ceil>=.6", xg, cg, rg)):
            off = run(h, x[None, :N], c, dict(ua=1.15, cap=0.85))[0][0]
            print(f"{name:24s}{plan:8s}{r[0]:8.2f}{r[1]:8.2f}{r[2]:9.2f}{r[3]:10.2f}{r[4]:10.2f}   {off:8.2f}")
