"""The kept fit on a drifting, noisy and quantised room sensor: is anything the removed fit refused now adopted?"""

import nights as N, numpy as np
E = N.E
S = N.H["sysid"]
def drifted(tree, kw, drift, noise, seed, sky=(0.0, 0.0), quantum=0.0):
    # the sensor ramp as an offset on the reading: run the night with a wrapped reading
    import types
    real_step = tree["sysid"].SystemIdentification.step
    def step(self, now, room_temp, **k):
        h = (now - N.T0).total_seconds() / 3600.0
        return real_step(self, now=now, room_temp=room_temp + drift * h, **k)
    tree["sysid"].SystemIdentification.step = step
    try: return N.night(tree, told_kw=kw, noise=noise, seed=seed, sky=lambda h: sky, quantum=quantum)
    finally: tree["sysid"].SystemIdentification.step = real_step
for name, kw in {"1z slab": {}, "2z slabs": dict(two_zone_enabled=True), "1z rad C=5": dict(lower_floor_emitter=E.EMITTER_RADIATORS, room_thermal_mass=5.0)}.items():
    for drift, noise, q in ((0.0, 0.0, 0.0), (0.10, 0.0, 0.0), (0.05, 0.02, 0.0), (0.10, 0.02, 0.0), (0.0, 0.05, 0.0), (0.0, 0.0, 0.1)):
        rs = [drifted(N.H, kw, drift, noise, s, quantum=q) for s in range(1 if not noise else 4)]
        ok = [r for r in rs if r.get("admit")]
        print(f"{name:10s} drift {drift} noise {noise} quantum {q}: admitted {len(ok)}/{len(rs)}", [f"{r['bias']*100:+.1f}% w{r['weight']:.2f}" for r in ok], [r["reason"][:40] if "bias" not in r else r["why"][:45] for r in rs if not r.get("admit")][:2], flush=True)
