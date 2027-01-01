"""Round 2, reviewer's own: v12.0.0 zone-group records in shapes round 1 did not use. cwd = a tree, PYTHONPATH=tests:custom_components:tests/hastub.
argv: <record prefix> save|load. save on the merge base, load on a head. Straight true emitters, as the plan runs groups. No figure is printed without its counts."""
import json, logging, sys
logging.disable(logging.ERROR)
import golden
from dataclasses import replace
from heatpump_optimizer import emitter_learning as el, emitters as em
from heatpump_optimizer.zone_groups import ZoneGroupSpec as G
ROOM = 21.0
base = golden.make(two_zone=False, dhw=False, config_overrides={"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "lower_floor_emitter": "radiators"})["optimizer"].model.params
def house(**b):
    return replace(base, zone_groups=(G("a", "a", emitter_share=.5, ua_share=.5, area_share=.5), G("b", "b", emitter_share=.5, ua_share=.5, area_share=.5, **b)))
SLAB = dict(emitter_kind="slab", slab_mass_kwh_per_k=3.0, slab_transfer_kw_per_k=0.5)
CASES = {  # house, pump heat metered, outlet by hour, tank low/high, pump always on, separable
  "store windows, steady 30": (house(), True, lambda h: 30.0, 33, 40, False, False),
  "store windows, 26 to 38": (house(), True, lambda h: 26.0 + 12.0 * ((h // 24) % 2), 41, 48, False, False),
  "b straight from the tank": (house(bypasses_valve=True), True, lambda h: 30.0, 43, 50, False, False),
  "days only, no heat meter, 30": (house(), False, lambda h: 30.0, 35, 35, True, True),
  "days only, no heat meter, 40": (house(), False, lambda h: 40.0, 42, 42, True, True),
  "days only, rad/slab, 30": (house(**SLAB), False, lambda h: 30.0, 35, 35, True, True),
}
def use(lr, p):
    if hasattr(lr, "in_use"): return lr.in_use(p)
    return (lr.strengths(p) if lr.count > 0 or any(lr.zone_counts) or lr.seeded_from_evidence else ()), None
def model(lr, p):
    s, e = use(lr, p); q = replace(p, emitter_output=s); return em.zone_conductances(q)
def run(case, truth, n, lr):
    p, metered, outlet, lo, hi, always, sep = CASES[case]
    ua = [truth * u for u in em.zone_conductances(p)]; specs = el.zone_specs(p)
    tank, hr, on, heat = float(hi), 0.0, always, 0.0
    while (lr.count if not sep else min(lr.zone_counts or [0])) < n and hr < 24 * 420:
        out = min(tank, outlet(hr)); w = [tank if s.direct_to_tank else out for s in specs]
        # a slab at rest: heat in = transfer * (slab - room)
        q = [u * (x - ROOM) * (s.slab_transfer_kw_per_k / (s.slab_transfer_kw_per_k + u) if s.has_slab else 1.0) for u, x, s in zip(ua, w, specs)]
        # the house whose loss is what its emitters give (steady rooms): only used where both zones need the same outdoor figure
        o = [ROOM - (k + s.internal_gain_kw) / s.configured_loss_kw_per_k / p.house_heat_loss_scale for k, s in zip(q, specs)]
        lr.observe(p, el.make_sample(p, hr, tank_c=tank, outlet_c=out, rooms_c=(ROOM, ROOM), outdoor_c=sum(o) / 2, pump_heat_kw=heat, pump_on=on,
                                     has_heat_meter=metered, has_outlet=True, separable=(sep, sep)))
        if not always:
            on = tank < lo or (on and tank < hi); heat = sum(q) + 6.0 if on else 0.0
            tank += (heat - sum(q) - float(el.buffer_loss_kw(p, tank))) * .25 / el.buffer_capacity(p)
        else: heat = sum(q)
        hr += .25
    return ua
g = lambda m, ua: sum(m) / sum(ua)
for case in CASES:
    for truth in (1.0, 0.5):
        for n in (1, 10, 100):
            p = CASES[case][0]; lr = el.EmitterLearner(); ua = run(case, truth, n, lr); f = f"{sys.argv[1]}.{list(CASES).index(case)}.{truth}.{n}"
            line = f"{case:30} truth {truth} n={n:3} windows {lr.count} days {lr.zone_counts} excess {lr.excess_avg_k:.1f}  modelled/true {g(model(lr, p), ua):.3f}"
            if sys.argv[2] == "save": json.dump(lr.as_dict(), open(f, "w"))
            else:
                r = json.load(open(f)); l2 = el.EmitterLearner(); l2.load(r, p, None, metered=CASES[case][1]); l3 = el.EmitterLearner(); l3.load(json.loads(json.dumps(l2.as_dict())), p, None, metered=CASES[case][1])
                line += f" | old record after the update {g(model(l2, p), ua):.3f} zones {[round(x / y, 3) for x, y in zip(model(l2, p), ua)]} n={l2.count},{l2.zone_counts} again={model(l2, p) == model(l3, p)}"
            print(line, flush=True)
