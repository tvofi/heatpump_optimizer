"""The told weather a little wrong: what the gate admits, and the interval it publishes for it."""

import nights as N, numpy as np
def pub(r):
    if "bias" not in r: return r["end"] + " " + r["reason"][:60]
    a, b, c, d = r["hw"]; h = float(np.hypot(np.hypot(a, b), c) + d)
    return f"bias {r['bias']*100:+6.1f} %  published +-{np.expm1(h)*100:4.1f} %  admit {r['admit']} weight {r['weight']:.2f}"
PL = {"1z slab": {}, "2z rad+slab": dict(two_zone_enabled=True)}
for name, kw in PL.items():
    for tag, told, sky, sens in (("forecast 2 m/s high", (8., 0.), (6., 0.), None), ("forecast 4 m/s high", (8., 0.), (4., 0.), None), ("half the told sensitivity", (8., 0.), (8., 0.), 0.015), ("a third of it", (8., 0.), (8., 0.), 0.01)):
        truth = kw if sens is None else dict(kw, wind_sensitivity=sens)
        for k, t in (("base", N.B), ("head", N.H)):
            print(name, tag, k, pub(N.night(t, told_kw=kw, truth_kw=truth, sky=lambda h: sky, told_sky=lambda h: told)), flush=True)
