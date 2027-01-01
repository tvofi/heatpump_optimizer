"""Round 3, reviewer's own: v12.0.0 zone-group records from daily use in shapes rounds 1 and 2 did not use. cwd = a tree, PYTHONPATH=tests:custom_components:tests/hastub.
argv: <record prefix> save|load. save on the merge base, load on a head. Straight true emitters, as the plan runs groups. Zero error = 1.000."""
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
H = house(); D = house(bypasses_valve=True)
# name: house, [(outlet by hour, tank low/high, pump always on, windows to take or None, days to take or None)]
def flat(c): return lambda h: float(c)
CASES = {f"days only, water {c}": (H, [(flat(c), c + 2, c + 2, True, None, 1)]) for c in (25, 30, 35, 40, 45, 50, 55)}
CASES |= {
  "days only, 30 to 50 by the day": (H, [(lambda h: 30.0 + 5.0 * ((h // 24) % 5), 52, 52, True, None, 1)]),
  "days only, b from a tank of 50": (D, [(flat(30), 50, 50, True, None, 1)]),
  "2 windows at 30, then days at 45": (H, [(flat(30), 33, 40, False, 2, None), (flat(45), 47, 47, True, None, 1)]),
}
def use(lr, p):
    if hasattr(lr, "in_use"): return lr.in_use(p)[0]
    return lr.strengths(p) if lr.count > 0 or any(lr.zone_counts) or lr.seeded_from_evidence else ()
def model(lr, p): return em.zone_conductances(replace(p, emitter_output=use(lr, p)))
def run(case, truth, days, lr, hr=0.0, only_last=False):
    p, parts = CASES[case]; ua = [truth * u for u in em.zone_conductances(p)]; specs = el.zone_specs(p)
    for outlet, lo, hi, always, nw, nd in (parts[-1:] if only_last else parts):
        want_w, want_d = lr.count + (nw or 0), (min(lr.zone_counts or [0]) + days if nd else 0)
        tank, on, heat, end = float(hi), always, 0.0, hr + 24 * 420
        while hr < end and (lr.count < want_w if nw else min(lr.zone_counts or [0]) < want_d):
            out = min(tank, outlet(hr)); w = [tank if s.direct_to_tank else out for s in specs]; q = [u * (x - ROOM) for u, x in zip(ua, w)]
            o = sum(ROOM - (k + s.internal_gain_kw) / s.configured_loss_kw_per_k / p.house_heat_loss_scale for k, s in zip(q, specs)) / len(q)
            lr.observe(p, el.make_sample(p, hr, tank_c=tank, outlet_c=out, rooms_c=(ROOM, ROOM), outdoor_c=o, pump_heat_kw=heat, pump_on=on,
                                         has_heat_meter=not always, has_outlet=True, separable=(always, always)))
            if always: heat = sum(q)
            else:
                on = tank < lo or (on and tank < hi); heat = sum(q) + 6.0 if on else 0.0
                tank += (heat - sum(q) - float(el.buffer_loss_kw(p, tank))) * .25 / el.buffer_capacity(p)
            hr += .25
    return ua, hr
def main():
    g = lambda m, ua: sum(m) / sum(ua)
    for case in CASES:
        for truth in (1.0, 0.5):
            for n in (1, 10, 100):
                p = CASES[case][0]; f = f"{sys.argv[1]}.{list(CASES).index(case)}.{truth}.{n}"; lr = el.EmitterLearner()
                if sys.argv[2] == "save":
                    ua, hr = run(case, truth, n, lr); json.dump([lr.as_dict(), hr], open(f, "w"))
                    print(f"{case:33} truth {truth} n={n:3} windows {lr.count} days {lr.zone_counts} excess {lr.excess_avg_k:.1f} on v12.0.0 {g(model(lr, p), ua):.3f}", flush=True); continue
                r, hr = json.load(open(f)); ua, _ = run(case, truth, n, lr); fresh = g(model(lr, p), ua)
                l2 = el.EmitterLearner(); l2.load(r, p, None, metered=True); at = g(model(l2, p), ua)
                l3 = el.EmitterLearner(); l3.load(json.loads(json.dumps(l2.as_dict())), p, None, metered=True); again = model(l2, p) == model(l3, p)
                later = []
                for more in (10, 30):  # ten, then thirty more days
                    _, hr = run(case, truth, more, l3, hr, True); later.append(f"{g(model(l3, p), ua):.3f}")
                print(f"{case:33} truth {truth} n={n:3} updated {at:.3f} fresh {fresh:.3f} again={again} after 10 and 40 more days {' '.join(later)}", flush=True)
if __name__ == "__main__": main()
