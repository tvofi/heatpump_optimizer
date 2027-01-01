"""How fast the learner finds a house's true strength from either start, one zone of radiators with a heat meter.

python3 learn.py  (from the root of the tree, PYTHONPATH=tests/hastub)"""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
from first_figures import houses
from custom_components.heatpump_optimizer import emitter_learning as L, emitters as E

HOURS = (1, 3, 6, 12, 24, 48)
real_specs = L.zone_specs
print(f"{'house':38} {'start at':9} {'true':>5} " + " ".join(f"{h:>5}h" for h in HOURS) + "   (strength, 1 = first figure; rooms frozen: store windows alone)")
for name, p in houses():
    if p.two_zone_enabled:
        continue
    for start in ("nameplate", "first"):
        L.zone_specs = real_specs if start == "nameplate" else (lambda q: tuple(s._replace(start=1.0) for s in real_specs(q)))
        for true in (0.5, 1.0, 2.0):
            lr, got, spec = L.EmitterLearner(), {}, real_specs(p)[0]
            load = E.configured_loss(p) * 26.0
            lo, hi = 21.0, 90.0
            slab = 21.0 + load / spec.slab_transfer_kw_per_k if spec.has_slab else None
            for _ in range(60):  # the water that carries the true house at -5
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if true * L._zone_unit_draw(spec, mid, 21.0, slab, 1.0)[0] < load else (lo, mid)
            for q in range(4 * HOURS[-1] + 2):
                h, water = q / 4.0, hi
                tank_loss = float(L.buffer_loss_kw(p, water))
                lr.observe(p, L.make_sample(p, h, tank_c=water, outlet_c=water, rooms_c=(21.0,), outdoor_c=-5.0,
                                            pump_heat_kw=load + tank_loss, pump_on=True, has_heat_meter=True, has_outlet=True, room_frozen=True))
                if h - 0.25 in HOURS:
                    got[h - 0.25] = float(lr.scales[0])
            print(f"{name:38} {start:9} {true:5.1f} " + " ".join(f"{got[h]:6.2f}" for h in HOURS))
