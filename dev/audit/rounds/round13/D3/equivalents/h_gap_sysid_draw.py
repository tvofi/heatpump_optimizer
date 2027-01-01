"""h_gap_sysid_draw.py: the 20 draw_range/sysid gap sites, each driven at the input where its mutant differs; one line per site."""
import warnings, math, sys
import numpy as np
warnings.simplefilter("ignore")
from custom_components.heatpump_optimizer import draw_range as D, sysid as S
def show(tag, f):
    try: r = f()
    except Exception as e: r = f"{type(e).__name__}: {e}"
    print(tag, r)
def metered(low):
    d = D.DrawRange(); d.observed = lambda: (low, None); return d._metered_range(0.5, 4.0)
show("S155 low above max", lambda: metered(4.6))
R = lambda rows: D.DrawRange.from_dict({"config": [0.5, 4.0], "samples": rows})
show("S156 four cells", lambda: R([[2.0, 2.0, 40.0, 55.0]]).commands_known)
show("S157 draw on floor", lambda: len(R([[D.RUNNING_FLOOR_KW, 2.0]]).samples))
show("S158 asked 0", lambda: len(R([[2.0, 0.0]]).samples))
show("S159 nan ceiling", lambda: D._command_cells([2.0, 2.0, 40.0, float("nan")]))
show("S402 headroom", lambda: S.TWO_ZONE_SIZING_HEADROOM_C)
h = S.HousePlant(ua=0.2, capacity=8.0, gains=0.3, slab_mass=8.0, slab_transfer=0.8)
for sh, rh in ((2.0, 2.0), (2.1, 2.1)):
    show(f"S406 phases {sh}", lambda: tuple(round(v, 6) for v in S._predict_step_excursion_plant(h, 21.0, 2.0, 6.0, sh, rh)))
# linear error: cost is exactly quadratic in log UA, so the interval is known in closed form
def prof(scale, n=50):
    a = np.linspace(-1, 1, n); e0 = 0.05 * np.cos(np.arange(n) * 2.5)
    err = lambda x: e0 + scale * (a * (x[0]) + 0.3 * (x[1]) + 0.1 * a ** 2 * x[2])
    x, _ = S._lm_solve(S._ridged(err, 0.0, 0.2), np.zeros(3))
    return S._slab_ua_profile_halfwidth(x, err, n, 0.0, 0.2)
for sc in (0.02, 0.1, 0.12, 0.15, 0.2, 0.3): show(f"S407/S408/S413 scale {sc}", lambda: round(prof(sc), 5))
show("S409 clip", lambda: [round(float(v), 4) for v in S._lm_solve(lambda y: np.array([y[0] - 1.0, y[1] - 20.0]), np.zeros(2), clip=(1, -5.0, 10.0))[0]])
show("S410 nan error", lambda: S._ridged(lambda x: np.array([1.0, np.nan]), 0.0, 0.2)(np.zeros(3)).tolist())
def tie():
    err = lambda x: np.zeros(3)
    return S._slab_ua_profile_halfwidth(np.zeros(3), err, 3, 0.0, 0.2)
show("S412 cost equal to threshold", tie)
def one(b2, cov=None):
    g = np.eye(4) if cov is None else cov
    return S._one_state_ua_halfwidth(np.array([0.05, b2, 0.0, 0.0]), g, np.ones(4), 1e-3, np.zeros((5, 4)))
show("S415 beta2=1e-12", lambda: one(1e-12))
show("S416 beta2=0", lambda: one(0.0)); show("S416 beta2<0", lambda: one(-0.1))
show("S417 negative variance", lambda: one(0.1, -np.eye(4)))
show("S418 value", lambda: one(0.1))
c = S.SysIdConfig()
for ua, cr in ((0.2, 8.0), (5e-4, 8.0), (0.2, 5e-3)):
    show(f"S422/S423 ua={ua} cr={cr}", lambda: round(S._declared_night_halfwidth(c, (ua, cr), (8.0, 0.8), None, (21.0, 2.0, 0.5), 2, 2.0), 6))
def size():
    out = []
    for ua in (0.1, 0.2, 0.35):
        for cap in (4.0, 8.0, 20.0):
            for to in (-5.0, 2.0, 10.0):
                v = S.SystemIdentification(c)._size_step_power(6.0, 3.0, 21.0, to, S.HousePlant(ua=ua, capacity=cap, gains=0.3, slab_mass=8.0, slab_transfer=0.8))
                out.append(None if v is None else round(v, 6))
    return out
show("S425 steps", size)
