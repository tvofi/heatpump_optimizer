"""est.py [days] : per-group UA ratio estimators on the physics group's own K-group model.

Truth and learner are two ThermalModels over the same groups. The learner opens every interval at the measured air
(noise sigma) and its own carried slab, replays it on the heat the pump made, and folds each group's residual.
  newton : one bounded Newton step a dark interval, learner_newton_step, as the lower floor today
  joint  : decayed moments per group of the implied power against (dT, delivered heat, 1); UA from the dT column
"""
import sys, math
from dataclasses import replace
sys.path[:0] = ['tests/hastub', 'custom_components']
import numpy as np
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, learner_newton_step
from heatpump_optimizer.zone_groups import ZoneGroupSpec, zone_arrays

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 40
DT = 0.5
def groups(k, emit=None, sun=None, kinds=None, g=0.05):
    out = []
    for i in range(k):
        slab = (kinds or ['direct', 'slab'] * 16)[i] == 'slab'
        out.append(ZoneGroupSpec(
            group_id=f'g{i}', label=f'g{i}', thermal_mass_kwh_per_k=8.0 / k, ua_share=1.0, emitter_share=(emit or [1.0] * k)[i],
            emitter_kind='slab' if slab else 'direct', slab_mass_kwh_per_k=8.0 / k if slab else 0.0,
            slab_transfer_kw_per_k=2.0 / k if slab else 0.0, solar_share=(sun or [1.0] * k)[i], area_share=1.0,
            sensor_entity=f'sensor.g{i}', adjacency=((f'g{i+1}', g),) if i + 1 < k else ()))
    return tuple(out)
def params(gs, ratios, scale=1.0):
    return ThermalParameters(heat_loss_coefficient=0.2, house_heat_loss_scale=scale, internal_gains=0.3, zone_groups=gs, zone_loss_ratios=tuple(ratios))

def run(k, ratios, emit_true=None, emit_told=None, sun_true=None, sigma=0.05, seed=1, separate=True, g_true=0.05, g_told=0.05, scale_true=1.0, kinds=None):
    rng = np.random.default_rng(seed)
    truth = ThermalModel(params(groups(k, emit_true, sun_true, kinds, g_true), ratios, scale_true))
    told = groups(k, emit_told, None, kinds, g_told)
    est = {m: np.ones(k) for m in ('newton', 'joint')}; sc = 1.0
    n = int(DAYS * 24 / DT); state = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0)
    slab_told = {m: None for m in est}; prev = None; M = np.zeros((k, 4, 4)); N = 0; walk = 0.0
    dts, qs = [], []
    zone_c = np.array([gr.thermal_mass_kwh_per_k for gr in told]); share = zone_arrays(told).emitter_share; base = 0.2 / k
    for i in range(n):
        h = (i * DT) % 24; walk = 0.99 * walk + rng.normal(0, 0.35)
        out = -2 + 4 * math.sin(2 * math.pi * (h - 9) / 24) + walk; sun = max(0.0, 250 * math.sin(math.pi * (h - 8) / 8)) if 8 < h < 16 else 0.0
        room = state.room_temperature
        # price-shaped duty: the pump runs hard some hours, rests others, around the hold
        hold = max(0.0, 0.2 * scale_true * float(np.mean(ratios)) * (21 - out) - 0.3)
        q = max(0.0, hold * (1.6 if (int(h) // 3) % 2 == 0 else 0.4) + 1.5 * (21 - room)); q = min(q, 9.0)
        new = truth.simulate_step(state, 0.0, out, 0.0, 0.0, sun, DT, hour_of_day=h, measured_heat_kw=q)
        air0 = np.array(state.zone_temperatures if state.zone_temperatures else [state.room_temperature] * k)
        air1 = np.array(new.zone_temperatures); seen1 = air1 + rng.normal(0, sigma, k)
        seen0 = prev if prev is not None else air0 + rng.normal(0, sigma, k)
        for m in est:
            model = ThermalModel(params(told, est[m], sc))
            slab0 = slab_told[m] if slab_told[m] is not None else np.full(k, 23.0)
            opening = replace(state, zone_temperatures=tuple(seen0), zone_slab_temperatures=tuple(slab0))
            pred = model.simulate_step(opening, 0.0, out, 0.0, 0.0, sun, DT, hour_of_day=h, measured_heat_kw=q)
            slab_told[m] = np.array(pred.zone_slab_temperatures)
            if sun > 0 or i < 48: continue
            res = seen1 - np.array(pred.zone_temperatures); dT = seen0 - out
            if m == 'newton':
                dts.append(dT.copy()); qs.append(share * q)
                for z in range(1, k):
                    if dT[z] < 6 or abs(res[z]) > 1: continue
                    s = learner_newton_step(est[m][z], base * sc, zone_c[z], res[z], dT[z], DT, trust_region=0.5, alpha=0.02)
                    if s: est[m][z] = min(max(s[1], 0.3), 3.0)
            else:
                N = N * 0.9995 + 1; ready = N >= 192
                M *= 0.9995
                ks = np.where([gr.emitter_kind == 'slab' for gr in told], 2.0 / k * (slab0 - seen0), share * q)
                for z in range(k):
                    y = res[z] * zone_c[z] / DT - base * sc * est[m][z] * dT[z]      # = (heat error) - U_true dT
                    v = np.array([1.0, dT[z], ks[z], y]); M[z] += np.outer(v, v)
                    if ready and z and dT[z] >= 6:
                        A, b = M[z][:3, :3], M[z][:3, 3]
                        if np.linalg.cond(A) < 1e10:
                            u = -np.linalg.solve(A, b)[1] / base / sc
                            est[m][z] = min(max(est[m][z] + 0.02 * (min(max(u, 0.3), 3.0) - est[m][z]), 0.3), 3.0)
        prev = seen1; state = new
    dts, qs = np.array(dts), np.array(qs)
    r = [abs(np.corrcoef(dts[:, z], qs[:, z])[0, 1]) for z in range(1, k)]
    return est, max(r)

if __name__ == '__main__':
    T4 = [1.0, 0.7, 1.4, 1.0]
    cases = {
        'told right (null)': dict(k=4, ratios=[1.0] * 4),
        'ratios off': dict(k=4, ratios=T4),
        'K=2 ratios off': dict(k=2, ratios=[1.0, 1.4]),
        'K=8 ratios off': dict(k=8, ratios=T4 * 2),
        'emitter share told 20 % low on g2': dict(k=4, ratios=[1.0] * 4, emit_true=[1, 1, 1.25, 1]),
        'both': dict(k=4, ratios=T4, emit_true=[1, 1, 1.25, 1]),
        'coupling told half': dict(k=4, ratios=T4, g_true=0.10),
        'sun share off': dict(k=4, ratios=T4, sun_true=[1, 2, 1, 1]),
        'level off 1.3, scale not yet learnt': dict(k=4, ratios=[1.0] * 4, scale_true=1.3),
    }
    for name, c in cases.items():
        errs = {'newton': [], 'joint': []}
        for seed in (1, 2, 3):
            e, r = run(seed=seed, **c)
            for m in errs: errs[m].append(e[m][1:] / np.array(c['ratios'][1:]) - 1)
        print(f"{name:38s} |r(dT,Q)|={r:.2f}  " + '  '.join(f"{m} mean {np.round(np.mean(v, 0)[:3], 3)} worst {np.abs(v).max():.3f}" for m, v in errs.items()), flush=True)
