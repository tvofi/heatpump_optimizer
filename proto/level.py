"""level.py: the level on group 0 and the ratios on the others, learned at once as the house learner and this group do."""
import sys, math
from dataclasses import replace
from est import np, DT, groups, params, ThermalModel, ThermalState, learner_newton_step
def go(seed, days, scale_true, ratios, seen_groups, k=4):
    rng = np.random.default_rng(seed); truth = ThermalModel(params(groups(k), ratios, scale_true)); told = groups(k)
    r = np.ones(k); sc = 1.0; st = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0); slab = np.full(k, 23.0); prev = None; walk = 0.0; out_ = []
    for i in range(days * 48):
        h = (i * DT) % 24; walk = 0.99 * walk + rng.normal(0, .35); out = -2 + 4 * math.sin(2 * math.pi * (h - 9) / 24) + walk
        sun = max(0.0, 250 * math.sin(math.pi * (h - 8) / 8)) if 8 < h < 16 else 0.0
        q = min(9.0, max(0.0, 0.2 * scale_true * float(np.mean(ratios)) * (21 - out) - .3 + 1.5 * (21 - st.room_temperature)))
        new = truth.simulate_step(st, 0.0, out, 0.0, 0.0, sun, DT, hour_of_day=h, measured_heat_kw=q)
        a0 = np.array(st.zone_temperatures or [21.0] * k); s0 = prev if prev is not None else a0 + rng.normal(0, .05, k); s1 = np.array(new.zone_temperatures) + rng.normal(0, .05, k)
        # a group without a thermometer opens at the model's own carried figure, not a reading
        if i and not all(seen_groups): s0 = np.where(seen_groups, s0, carried)
        pred = ThermalModel(params(told, r, sc)).simulate_step(replace(st, zone_temperatures=tuple(s0), zone_slab_temperatures=tuple(slab)), 0.0, out, 0.0, 0.0, sun, DT, hour_of_day=h, measured_heat_kw=q)
        slab = np.array(pred.zone_slab_temperatures); carried = np.array(pred.zone_temperatures); res = s1 - carried
        if sun <= 0 and i >= 48:
            held = sc
            for z in range(k):
                if not seen_groups[z] or s0[z] - out < 6 or abs(res[z]) > 1: continue
                s = learner_newton_step(sc if z == 0 else r[z], .05 if z == 0 else .05 * held, 2.0, res[z], s0[z] - out, DT, trust_region=.5, alpha=.02)
                if s and z == 0: sc = min(max(s[1], .3), 3.0)
                elif s: r[z] = min(max(s[1], .3), 3.0)
        prev, st = s1, new
    return sc / scale_true - 1, sc * r / (scale_true * np.array(ratios)) - 1
T = [1.0, 0.7, 1.4, 1.0]
for name, sc, ra, seen in (('null: told right', 1.0, [1.0] * 4, [1] * 4), ('level 1.3, ratios right', 1.3, [1.0] * 4, [1] * 4), ('level 1.3 and ratios off', 1.3, T, [1] * 4), ('same, group 2 has no thermometer', 1.3, T, [1, 1, 0, 1])):
    for d in (10, 30):
        g = [go(s, d, sc, ra, seen) for s in (1, 2, 3)]
        print(f"{name:34s} {d} d  level err {np.mean([x[0] for x in g]):+.3f}  effective loss err per group {np.round(np.mean([x[1] for x in g], 0), 3)}", flush=True)
