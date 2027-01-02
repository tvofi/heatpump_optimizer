
import nights as N
K = N.E
for name, kw in {"1z rad": dict(lower_floor_emitter="radiators"), "1z slab": {}, "2z rad+slab": dict(two_zone_enabled=True)}.items():
    for target in (60.0, 21.0):
        for sky in ((0., 0.), (8., 0.)):
            k = dict(kw, mixing_valve_mode="manual", mixing_valve_target=target)
            print(name, "valve, indoor target", target, "sky", sky, flush=True)
            for t, v in N.both(told_kw=k, sky=lambda h: sky).items(): print("   ", N.line(t, v), flush=True)
