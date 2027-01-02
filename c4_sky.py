"""Changing and mistold weather: base and head."""

import nights as N
E = N.E
def step(a, b, at): return lambda h: b if h >= at else a
CASES = {
 "calm": dict(sky=lambda h: (0., 0.)),
 "steady 5": dict(sky=lambda h: (5., 0.)),
 "held calm, wind 8 from the start": dict(sky=lambda h: (8., 0.), before=(0., 0.)),
 "held in 8, calm from the start": dict(sky=lambda h: (0., 0.), before=(8., 0.)),
 "wind 2 -> 8 at relax": dict(sky=step((2., 0.), (8., 0.), 3.0)),
 "wind 8 -> 2 at relax": dict(sky=step((8., 0.), (2., 0.), 3.0)),
 "rain 2 mm/h from relax": dict(sky=step((3., 0.), (3., 2.), 3.0)),
 "told 8, real 4": dict(sky=lambda h: (4., 0.), told_sky=lambda h: (8., 0.)),
 "told 4, real 8": dict(sky=lambda h: (8., 0.), told_sky=lambda h: (4., 0.)),
 "told calm (no forecast), real 6": dict(sky=lambda h: (6., 0.), told_sky=lambda h: (0., 0.)),
 "told wind 6+rain, real calm": dict(sky=lambda h: (0., 0.), told_sky=lambda h: (6., 2.)),
}
PL = {"1z slab": {}, "1z rad C=5": dict(lower_floor_emitter=E.EMITTER_RADIATORS, room_thermal_mass=5.0),
      "2z slabs": dict(two_zone_enabled=True)}
for name, kw in PL.items():
    for lab, c in CASES.items():
        print(name, "|", lab, flush=True)
        for k, v in N.both(told_kw=kw, **c).items(): print("   ", N.line(k, v), flush=True)
