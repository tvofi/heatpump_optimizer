"""Reviewer's own plant: K groups as plain ODEs stepped a minute at a time, thermostats with hysteresis on their own noisy
thermometer, emitters drawing from one supply line only while open. The learner is the production ThermalModel.
Learned: the level on group 0, a ratio on each other group, exactly as the note splits them."""
import sys, math
from dataclasses import replace
sys.path[:0] = ['tests/hastub', 'custom_components', sys.argv[1]]
ARGS = sys.argv[2:]; sys.argv = sys.argv[:1]
import numpy as np
from est import groups, params, ThermalModel, ThermalState, learner_newton_step
from heatpump_optimizer import room_history as rh
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import coordinator as cm
T_0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
VENT = lambda: cm.Cusum(threshold=cm.VENT_CUSUM_THRESHOLD_C, drift=cm.VENT_CUSUM_DRIFT_C, side=-1, clip=cm.VENT_CUSUM_CLIP_C, reference_hours=cm.VENT_CUSUM_REFERENCE_HOURS)
K = 4; DT = .5; C = 100


def go(seed, ratios, scale=1.0, weigh_level=True, weigh_ratio=True, days=20, sigma=.05, late=None, stuck=None, silent=None,
       wrong=0.0, partial=None, setp=(21., 20.5, 21.5, 20.), freeze_level=False, learn_level=True, whole=False, hold=False, own=False, carry='a', watch=None, gap=None, wait=0):
    rng = np.random.default_rng(seed); kinds = ['direct', 'slab', 'direct', 'slab']; told = groups(K)
    c = np.full(K, 8. / K); slab_c = np.array([8. / K if x == 'slab' else 0. for x in kinds]); ks = np.array([2. / K if x == 'slab' else 0. for x in kinds])
    is_slab = slab_c > 0; ua = .05 * scale * np.array(ratios); gain = .3 / K; G = np.zeros((K, K))
    for i in range(K - 1): G[i, i + 1] = G[i + 1, i] = .05
    # emitter conductances equal, so the configured emitter shares are right
    ue = np.full(K, .12); T = np.full(K, 21.); S = np.full(K, 23.); on = np.ones(K); walk = 0.
    r = np.ones(K); sc = 1.; carried = S.copy(); level_slab = S.copy(); seen0 = T.copy(); names = [f'climate.g{i}' for i in range(K)]
    vent = VENT(); shut = trips = 0
    hist = rh.History(); hist.rooms = {n: {f: [] for f in rh.ROOM_FIELDS} for n in names}; opens = []; lagbuf = [np.ones(K)] * 60
    for i in range(days * 48):
        h = (i * DT) % 24; walk = .99 * walk + rng.normal(0, .35); out = -2 + 4 * math.sin(2 * math.pi * (h - 9) / 24) + walk
        T0, S0 = T.copy(), S.copy(); q_sum = 0.; open_sum = np.zeros(K); rep_sum = np.zeros(K)
        sp = np.array(setp) - np.array([0., 1.5, 0., 1.0]) * (h >= 22 or h < 5)
        supply = 32 + .7 * max(0., 15 - out)
        for m in range(30):
            meas = T + rng.normal(0, .03, K)
            on = np.where(meas < sp - .15, 1., np.where(meas > sp + .15, 0., on))
            flow = on.copy()
            if partial is not None: flow = on * np.where(np.arange(K) == partial, .4 + .6 * (np.sin(i / 7.) > 0), 1.)
            node = np.where(is_slab, S, T); emit = flow * ue * np.maximum(0., supply - node)
            fl = ks * (S - T)
            dT = (-ua * (T - out) + gain + fl + np.where(is_slab, 0., emit) + (G * (T[None] - T[:, None])).sum(1)) / c
            S = S + np.where(is_slab, (emit - fl) / np.maximum(slab_c, 1e-9), 0.) / 60; T = T + dT / 60
            lagbuf.append(on.copy()); lagbuf = lagbuf[-60:]
            said = on.copy()
            if late is not None: said[late[0]] = lagbuf[-1 - late[1]][late[0]]
            if stuck is not None: said[stuck] = 1.
            q_sum += emit.sum() / 30; open_sum += on / 30; rep_sum += said / 30
        seen1 = T + rng.normal(0, sigma, K); q = q_sum * (1 + rng.normal(0, .03)); opens.append(open_sum)
        known = np.clip(rep_sum + (rng.random(K) < wrong) * (1 - 2 * rep_sum) * .5, 0, 1)
        if silent is not None: known[silent] = 1.
        hist.times.append(i * 30); hist.house['outdoor'].append(round(out * C))
        for f in ('return', 'power', 'space'): hist.house[f].append(None)
        for z, n in enumerate(names):
            hist.rooms[n]['t'].append(round(float(seen0[z]) * C)); hist.rooms[n]['target'].append(None); hist.rooms[n]['call'].append(round(100 * C * float(known[z])))
        opening = ThermalState(room_temperature=float(seen0.mean()), slab_temperature=float(S0.mean()), outdoor_temperature=out,
                               zone_temperatures=tuple(seen0), zone_slab_temperatures=tuple(carried))
        def replay(weigh, start=None):
            w = known if weigh and known.sum() > 0 else np.ones(K)
            return ThermalModel(params(groups(K, emit=[max(x, 1e-9) for x in w]), r, sc)).simulate_step(opening if start is None else replace(opening, zone_slab_temperatures=tuple(start)), 0., out, 0., 0., 0., DT, hour_of_day=h, measured_heat_kw=q)
        lost = gap is not None and gap[0] <= i < gap[1]; a = replay(weigh_ratio and not lost); b = a if weigh_level == weigh_ratio or lost else replay(weigh_level, level_slab if own else None); level_slab = np.array(b.zone_slab_temperatures)
        carried = np.array((a if carry == 'a' else b).zone_slab_temperatures)
        was = vent.tripped; vent.update(T_0 + timedelta(minutes=30 * i), float(np.mean(seen1 - np.array(b.zone_temperatures))) if whole else float(seen1[0] - b.zone_temperatures[0]), (q * DT / 3, 0.)); trips += vent.tripped and not was; shut += vent.tripped
        if i >= 48:
            held = sc
            for z in range(K):
                p = b if z == 0 else a; res = seen1[z] - p.zone_temperatures[z]
                if seen0[z] - out < 6 or abs(res) > 1 or (z == 0 and not learn_level): continue
                s = learner_newton_step(sc if z == 0 else r[z], .05 if z == 0 else .05 * held, 2., res, seen0[z] - out, DT, trust_region=.5, alpha=.02)
                if (hold or lost or (gap is not None and gap[1] <= i < gap[1] + wait)) and z: continue
                if watch is not None and z: watch.append(r.copy())
                if whole and z == 0:
                    wr = float(np.mean(seen1 - np.array(b.zone_temperatures))); s = learner_newton_step(sc, .05 * float(r.sum()), 8., wr, float(seen0.mean()) - out, DT, trust_region=.5, alpha=.02)
                if s and z == 0: sc = min(max(s[1], .3), 3.)
                elif s: r[z] = min(max(s[1], .3), 3.)
        seen0 = seen1
    for col in (*hist.rooms.values(), hist.house):
        for f in col: col[f] = col[f][-rh.HISTORY_LENGTH:]
    hist.times = hist.times[-rh.HISTORY_LENGTH:]; rep = rh.identifiability_report(hist)['rooms']
    eff = sc * r / (scale * np.array(ratios)) - 1
    return sc / scale - 1, r[1:] / np.array(ratios[1:]) - 1, eff, [rep[n]['code'][:9] for n in names], np.mean(opens, 0), trips, shut / (days * 48)


T4 = (1., .7, 1.4, 1.); N = (1.,) * 4; W = (22.5, 20., 20., 20.); L = (19., 21.5, 21.5, 21.5)
CASES = {
    'null weighed both': dict(ratios=N), 'null fixed both': dict(ratios=N, weigh_level=False, weigh_ratio=False),
    'weighed both': dict(ratios=T4), 'fixed both': dict(ratios=T4, weigh_level=False, weigh_ratio=False),
    'ratios weighed, level fixed': dict(ratios=T4, weigh_level=False), 'null, ratios weighed, level fixed': dict(ratios=N, weigh_level=False),
    'g2 reports 15 min late': dict(ratios=T4, late=(2, 15)), 'g2 reports 45 min late': dict(ratios=T4, late=(2, 45)),
    'one in ten half misread': dict(ratios=T4, wrong=.1), 'g2 always says heating': dict(ratios=T4, stuck=2),
    'g2 has no rooms, taken as open': dict(ratios=T4, silent=2), 'g0 has no rooms, taken as open': dict(ratios=T4, silent=0),
    'no group has rooms': dict(ratios=T4, weigh_level=False, weigh_ratio=False), 'g2 valve 40-100 % while heating': dict(ratios=T4, partial=2),
    'g0 warm, null, level fixed': dict(ratios=N, weigh_level=False, setp=W), 'g0 warm, null, weighed both': dict(ratios=N, setp=W),
    'g0 cool, null, level fixed': dict(ratios=N, weigh_level=False, setp=L), 'g0 cool, null, weighed both': dict(ratios=N, setp=L),
    'silent, T4, level on g0': dict(ratios=T4, weigh_level=False, weigh_ratio=False, hold=True),
    'silent, T4, level on the whole': dict(ratios=T4, weigh_level=False, weigh_ratio=False, hold=True, whole=True),
    'silent, g0 warm, level on g0': dict(ratios=N, setp=W, weigh_level=False, weigh_ratio=False, hold=True),
    'silent, g0 warm, level on the whole': dict(ratios=N, setp=W, weigh_level=False, weigh_ratio=False, hold=True, whole=True),
    'silent, g0 cool, level on g0': dict(ratios=N, setp=L, weigh_level=False, weigh_ratio=False, hold=True),
    'silent, g0 cool, level on the whole': dict(ratios=N, setp=L, weigh_level=False, weigh_ratio=False, hold=True, whole=True),
    'rev2: T4, level whole, ratios weighed': dict(ratios=T4, weigh_level=False, whole=True),
    'rev2: T4, g0 warm, level whole, ratios weighed': dict(ratios=T4, setp=W, weigh_level=False, whole=True),
    'rev2: T4, g0 cool, level whole, ratios weighed': dict(ratios=T4, setp=L, weigh_level=False, whole=True),
    'rev2: null, g0 warm, level whole, ratios weighed': dict(ratios=N, setp=W, weigh_level=False, whole=True),
    'rev2: silent, g0 warm, level and detector whole': dict(ratios=N, weigh_level=False, weigh_ratio=False, hold=True, whole=True, setp=W),
    'v5: T4, level fixed shares, slab of the ratio replay': dict(ratios=T4, weigh_level=False, whole=True),
    'v5: T4, level fixed shares, its own slab': dict(ratios=T4, weigh_level=False, whole=True, own=True),
    'v5: T4, level fixed shares, its slab for both': dict(ratios=T4, weigh_level=False, whole=True, carry='b'),
    'v5: T4, both weighed, level whole': dict(ratios=T4, whole=True),
    'v5: T4, g0 warm, level fixed shares, slab of the ratio replay': dict(ratios=T4, setp=W, weigh_level=False, whole=True),
    'v5: T4, g0 warm, level fixed shares, its own slab': dict(ratios=T4, setp=W, weigh_level=False, whole=True, own=True),
    'v5: T4, g0 warm, level fixed shares, its slab for both': dict(ratios=T4, setp=W, weigh_level=False, whole=True, carry='b'),
    'v5: T4, g0 warm, both weighed, level whole': dict(ratios=T4, setp=W, whole=True),
    'v5: null, g0 warm, level fixed shares, slab of the ratio replay': dict(ratios=N, setp=W, weigh_level=False, whole=True),
    'v5: null, g0 warm, level fixed shares, its own slab': dict(ratios=N, setp=W, weigh_level=False, whole=True, own=True),
    'v5: null, g0 warm, level fixed shares, its slab for both': dict(ratios=N, setp=W, weigh_level=False, whole=True, carry='b'),
    'v5: null, g0 warm, both weighed, level whole': dict(ratios=N, setp=W, whole=True),
    'v6: T4, g0 warm, no gap': dict(ratios=T4, setp=W, whole=True, days=13),
    'v6: T4, g0 warm, day 11 without calling, ratios wait 0 h': dict(ratios=T4, setp=W, whole=True, days=13, gap=(480, 528), wait=0),
    'v6: T4, g0 warm, day 11 without calling, ratios wait 12 h': dict(ratios=T4, setp=W, whole=True, days=13, gap=(480, 528), wait=24),
    'v6: null, g0 warm, no gap': dict(ratios=N, setp=W, whole=True, days=13),
    'v6: null, g0 warm, day 11 without calling, ratios wait 0 h': dict(ratios=N, setp=W, whole=True, days=13, gap=(480, 528), wait=0),
    'v6: null, g0 warm, day 11 without calling, ratios wait 12 h': dict(ratios=N, setp=W, whole=True, days=13, gap=(480, 528), wait=24),
    'noise 0.1 K': dict(ratios=T4, sigma=.1), 'noise 0.2 K': dict(ratios=T4, sigma=.2),
}
pick = ARGS or list(CASES)
for name in pick:
    g = [go(s, **CASES[name]) for s in (1, 2, 3)]
    print(f"{name:36s} level {np.mean([x[0] for x in g]):+.3f}  ratios {np.round(np.mean([x[1] for x in g], 0), 3)} worst {max(np.abs(x[1]).max() for x in g):.3f}  loss per group {np.round(np.mean([x[2] for x in g], 0), 3)}  {g[0][3]} duty {np.round(g[0][4], 2)}  open-window trips {[x[5] for x in g]} share of time {np.mean([x[6] for x in g]):.2f}", flush=True)
