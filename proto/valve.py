"""valve.py: (1) call-weighted learning behind a mixing valve, with and without the closed circuits' conductance taken out;
(2) a two-floor house on today's own step, its lower floor learned by the group learner over the same house stated as two groups."""
import sys, math
PART = sys.argv.pop(1) if len(sys.argv) > 1 else 'fixed'  # one part per run: fixed, shares, both, null, floors
from dataclasses import replace
from est import np, DT, groups, params, ThermalModel, ThermalParameters, ThermalState, learner_newton_step
from heatpump_optimizer import mixing_valve
from heatpump_optimizer.zone_groups import legacy_zone_groups
MODE = next(m for m in (getattr(mixing_valve, 'MODES', None) or ('manual', 'fixed', 'weather', 'smart', 'curve')) if mixing_valve.is_throttling(m))
K = 4; T = [1.0, 0.7, 1.4, 1.0]
def plant(ratios, w, scale_ua):
    f = float(np.mean(w)); p = params(groups(K, emit=[max(x, 1e-9) for x in w]), ratios)
    return replace(p, mixing_valve_mode=MODE, mixing_valve_target=22.0, emitter_design_delta_t=p.emitter_design_delta_t / (max(f, 1e-6) if scale_ua else 1.0))
def go(seed, how, ratios=T, duty=(.5, .3, .7, .5), days=20):
    rng = np.random.default_rng(seed); r = np.ones(K); st = ThermalState(room_temperature=21., slab_temperature=23., outdoor_temperature=0., buffer_tank_temperature=32.); slab = np.full(K, 23.); prev = None; walk = 0.; calls = np.ones(K)
    for i in range(days * 48):
        h = (i * DT) % 24; walk = .99 * walk + rng.normal(0, .35); out = -2 + 4 * math.sin(2 * math.pi * (h - 9) / 24) + walk
        if i % 3 == 0: calls = (rng.random(K) < np.array(duty)).astype(float)
        q = min(9., max(0., .2 * (21 - out) - .3 + 1.5 * (21 - st.room_temperature) + .3 * (32 - st.buffer_tank_temperature)))
        new = ThermalModel(plant(ratios, calls, True)).simulate_step(st, 0., out, 0., 0., 0., DT, hour_of_day=h, measured_heat_kw=q)
        a0 = np.array(st.zone_temperatures or [21.] * K); s0 = prev if prev is not None else a0; s1 = np.array(new.zone_temperatures) + rng.normal(0, .05, K)
        w, s = {'fixed': (np.ones(K), False), 'shares': (calls if calls.any() else np.ones(K), False), 'both': (calls, True)}[how]
        pred = ThermalModel(plant(r, w, s)).simulate_step(replace(st, zone_temperatures=tuple(s0), zone_slab_temperatures=tuple(slab)), 0., out, 0., 0., 0., DT, hour_of_day=h, measured_heat_kw=q)
        slab = np.array(pred.zone_slab_temperatures); res = s1 - np.array(pred.zone_temperatures)
        if i >= 48:
            for z in range(1, K):
                if s0[z] - out < 6 or abs(res[z]) > 1: continue
                n = learner_newton_step(r[z], .05, 2., res[z], s0[z] - out, DT, trust_region=.5, alpha=.02)
                if n: r[z] = min(max(n[1], .3), 3.)
        prev, st = s1, new
    return r[1:] / np.array(ratios[1:]) - 1
for how in [PART] if PART in ('fixed', 'shares', 'both') else []:
    e = [go(s, how) for s in (1, 2, 3)]; print(f"valve, {how:7s} mean err {np.round(np.mean(e, 0), 3)} worst {np.abs(e).max():.3f}", flush=True)
if PART == 'null': e = [go(s, 'both', [1.] * 4) for s in (1, 2, 3)]; print(f"valve, both, ratios right (null) worst {np.abs(e).max():.3f}", flush=True)
def floors(seed, true, days=30):
    rng = np.random.default_rng(seed); base = ThermalParameters(two_zone_enabled=True); true_p = replace(base, lower_floor_loss_ratio=true)
    gs = legacy_zone_groups(base); U = base.lower_floor_heat_loss; C = base.lower_floor_thermal_mass
    r = {'floors': 1., 'groups': 1.}; st = ThermalState(room_temperature=21., upper_floor_temperature=21., lower_floor_temperature=21., slab_temperature=25., outdoor_temperature=0.); sl = {'floors': 25., 'groups': 25.}; walk = 0.; n0 = (21., 21.)
    for i in range(days * 48):
        h = (i * DT) % 24; walk = .99 * walk + rng.normal(0, .35); out = -2 + 4 * math.sin(2 * math.pi * (h - 9) / 24) + walk
        q = min(9., max(0., .2 * (21 - out) * (1.6 if (int(h) // 3) % 2 == 0 else .4) + 1.5 * (21 - st.upper_floor_temperature)))
        new = ThermalModel(true_p).simulate_step(st, 0., out, 0., 0., 0., DT, hour_of_day=h, measured_heat_kw=q); n1 = (new.upper_floor_temperature + rng.normal(0, .05), new.lower_floor_temperature + rng.normal(0, .05))
        for m in r:
            o = replace(st, upper_floor_temperature=n0[0], room_temperature=n0[0], lower_floor_temperature=n0[1], slab_temperature=sl[m])
            if m == 'floors': pr = ThermalModel(replace(base, lower_floor_loss_ratio=r[m])).simulate_step(o, 0., out, 0., 0., 0., DT, hour_of_day=h, measured_heat_kw=q); low = pr.lower_floor_temperature; sl[m] = pr.slab_temperature
            else:
                pr = ThermalModel(replace(base, zone_groups=gs, zone_loss_ratios=(1., r[m]))).simulate_step(replace(o, zone_temperatures=n0, zone_slab_temperatures=(n0[0], sl[m])), 0., out, 0., 0., 0., DT, hour_of_day=h, measured_heat_kw=q); low = pr.zone_temperatures[1]; sl[m] = pr.zone_slab_temperatures[1]
            if i >= 48 and n0[1] - out >= 6 and abs(n1[1] - low) <= 1:
                s = learner_newton_step(r[m], U, C, n1[1] - low, n0[1] - out, DT, trust_region=.5, alpha=.02)
                if s: r[m] = min(max(s[1], .3), 3.)
        n0, st = n1, new
    return r['floors'], r['groups']
for true in (1.0, 1.4) if PART == 'floors' else ():
    g = np.array([floors(s, true) for s in (1, 2, 3)]); print(f"two floors, true ratio {true}: learned as floors {np.round(g[:, 0], 3)}, as two groups {np.round(g[:, 1], 3)}", flush=True)
