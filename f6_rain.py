"""Heavy rain and no wind: a house whose loss the rain does not raise, or a shower that missed it. What the gate admits and the interval it publishes."""
import nights as N, numpy as np
def pub(r):
    if "bias" not in r: return r["end"] + " " + r["reason"][:70]
    a, b, c, d = r["hw"]; h = float(np.hypot(np.hypot(a, b), c) + d)
    return f"bias {r['bias']*100:+6.1f} %  published +-{np.expm1(h)*100:4.1f} % told term {c:.3f} admit {r['admit']} weight {r['weight']:.2f}"
for name, kw in {"1z slab": {}, "2z rad+slab": dict(two_zone_enabled=True)}.items():
    for rain in (1.0, 2.0, 4.0, 6.0):
        truth = dict(kw, rain_heat_loss_multiplier=1.0)
        for tag, tree in (("base", N.B), ("head", N.H)):
            print(name, "told rain", rain, "mm/h, the house feels none:", tag, pub(N.night(tree, told_kw=kw, truth_kw=truth, sky=lambda h: (0.0, rain))), flush=True)
