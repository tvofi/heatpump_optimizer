"""gate.py [days]: what the mandated room gate admits, against what the per-group Newton step then learns.

The truth's heat follows each group's calling (share x call, renormalised); the learner's plant has fixed shares, as
the model does. Verdicts are room_history.identifiability_report's own, on the ring those rooms leave.
"""
import sys, math
from dataclasses import replace
DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
import est
from est import np, DT, groups, params, ThermalModel, ThermalState, learner_newton_step
from heatpump_optimizer import room_history as rh
C = 100


def go(mode, ratios, seed, duty=(0.5,) * 4, k=4, weigh=False, misread=0.0, emit=None, noisy=0):
    rng = np.random.default_rng(seed); told = groups(k)
    learner = np.ones(k); state = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0)
    slab = np.full(k, 23.0); prev = None; walk = 0.0; hist = rh.History(); calls = np.ones(k)
    names = [f'climate.g{i}' for i in range(k)]
    hist.rooms = {n: {f: [] for f in rh.ROOM_FIELDS} for n in names}
    for i in range(DAYS * 48):
        h = (i * DT) % 24; walk = 0.99 * walk + rng.normal(0, 0.35)
        out = -2 + 4 * math.sin(2 * math.pi * (h - 9) / 24) + walk
        sun = max(0.0, 250 * math.sin(math.pi * (h - 8) / 8)) if 8 < h < 16 else 0.0
        if mode == 'together' and i % 3 == 0:
            calls = np.full(k, float(rng.random() < 0.5))
        elif mode == 'apart' and i % 3 == 0:
            calls = (rng.random(k) < np.array(duty)).astype(float)
        share = calls * np.array(emit or [1.0] * k) / k; tot = share.sum()
        need = (0.2 * float(np.mean(ratios)) * (21 - out) - 0.3) * (2.0 if mode == 'together' else 1.0) + 1.5 * (21 - state.room_temperature)
        q = min(9.0, max(0.0, need)) if tot else 0.0
        true_share = share / tot if tot else np.full(k, 1.0 / k)
        truth = ThermalModel(params(groups(k, emit=[max(s, 1e-9) for s in true_share]), ratios))
        air0 = np.array(state.zone_temperatures or [21.0] * k)
        seen0 = prev if prev is not None else air0 + rng.normal(0, .05, k)
        new = truth.simulate_step(state, 0.0, out, 0.0, 0.0, sun, DT, hour_of_day=h, measured_heat_kw=q)
        seen1 = np.array(new.zone_temperatures) + rng.normal(0, .05, k)
        hist.times.append(i * 30); hist.house['outdoor'].append(round(out * C))
        for f in ('return', 'power', 'space'):
            hist.house[f].append(None)
        for z, n in enumerate(names):
            hist.rooms[n]['t'].append(round(float(seen0[z]) * C)); hist.rooms[n]['target'].append(None)
            hist.rooms[n]['call'].append(None if mode == 'none' else round(100 * C * float(calls[z])))
        opening = replace(state, zone_temperatures=tuple(seen0), zone_slab_temperatures=tuple(slab))
        # what the learner is told of the calling: the share of samples that called, some of them misread, some groups silent
        known = np.clip(calls + (rng.random(k) < misread) * (1 - 2 * calls) * 0.5, 0, 1)
        if noisy: known[noisy] = 1.0
        w = known if weigh and known.sum() else np.ones(k)
        gs = groups(k, emit=[max(x, 1e-9) for x in w])
        pred = ThermalModel(params(gs, learner)).simulate_step(opening, 0.0, out, 0.0, 0.0, sun, DT, hour_of_day=h, measured_heat_kw=q)
        slab = np.array(pred.zone_slab_temperatures)
        if sun <= 0 and i >= 48:
            res = seen1 - np.array(pred.zone_temperatures)
            for z in range(1, k):
                if seen0[z] - out < 6 or abs(res[z]) > 1:
                    continue
                s = learner_newton_step(learner[z], 0.05, 2.0, res[z], seen0[z] - out, DT, trust_region=0.5, alpha=0.02)
                if s:
                    learner[z] = min(max(s[1], 0.3), 3.0)
        prev, state = seen1, new
    for col in (*hist.rooms.values(), hist.house):
        for f in col:
            col[f] = col[f][-rh.HISTORY_LENGTH:]
    hist.times = hist.times[-rh.HISTORY_LENGTH:]
    rep = rh.identifiability_report(hist)['rooms']
    return [rep[n]['code'] for n in names[1:]], learner[1:] / np.array(ratios[1:]) - 1


T4 = [1.0, 0.7, 1.4, 1.0]
D = (.5, .3, .7, .5)
CASES = {
    'fixed shares, duties apart': (('apart', T4, D), {}),
    'call-weighted, duties apart': (('apart', T4, D), dict(weigh=True)),
    'call-weighted, equal duty': (('apart', T4), dict(weigh=True)),
    'call-weighted, together (null)': (('together', T4), dict(weigh=True)),
    'call-weighted, always (null)': (('always', T4), dict(weigh=True)),
    'call-weighted, 10 % of calls half misread': (('apart', T4, D), dict(weigh=True, misread=0.1)),
    'call-weighted, g2 reports no calling': (('apart', T4, D), dict(weigh=True, noisy=2)),
    'call-weighted, g2 emitter told 20 % low': (('apart', T4, D), dict(weigh=True, emit=[1, 1, 1.25, 1])),
}
for name, (a, kw) in CASES.items():
    got = [go(a[0], a[1], s, *a[2:], **kw) for s in (1, 2, 3)]
    print(f"{name:42s} {got[0][0][0]:14s} mean err {np.round(np.mean([g[1] for g in got], 0), 3)} worst {max(np.abs(g[1]).max() for g in got):.3f}", flush=True)
