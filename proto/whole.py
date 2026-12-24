"""whole.py: the level and the open-window detector on the whole house's heat against the first group's, on groups that
call apart. Truth: the physics step at 5 minutes, each group's loop opened by its own thermostat, 1.3 kW per open loop.
Learner: the same step at 30 minutes with the heat shares as configured, no calling report; ratios are not learned."""
import sys, math
PICK = sys.argv[1:]; sys.argv = sys.argv[:1]
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from est import np, DT, groups, params, ThermalModel, ThermalState, learner_newton_step
from heatpump_optimizer import coordinator as cm
T0 = datetime(2026, 1, 1, tzinfo=timezone.utc); K = 4
cusum = lambda: cm.Cusum(threshold=cm.VENT_CUSUM_THRESHOLD_C, drift=cm.VENT_CUSUM_DRIFT_C, side=-1, clip=cm.VENT_CUSUM_CLIP_C, reference_hours=cm.VENT_CUSUM_REFERENCE_HOURS)
def go(seed, sets, ratios=(1.,) * 4, scale=1.0, window=None, unread=None, days=20):
    rng = np.random.default_rng(seed); sets = np.array(sets); st = ThermalState(room_temperature=21., slab_temperature=24., outdoor_temperature=0., zone_temperatures=tuple(sets), zone_slab_temperatures=(24.,) * K)
    told = groups(K); on = np.ones(K); walk = 0.; seen = sets.copy(); lv = {'first': 1., 'whole': 1.}; slab = {m: np.full(K, 24.) for m in lv}; vent = {m: cusum() for m in lv}; trips = {m: [] for m in lv}
    for i in range(days * 48):
        h = (i * DT) % 24; walk = .99 * walk + rng.normal(0, .35); out = -2 + 4 * math.sin(2 * math.pi * (h - 9) / 24) + walk; want = sets - np.array([0, 1.5, 0, 1.]) * (h >= 22 or h < 5)
        ua = np.array(ratios) * 1.; opened = window is not None and i % 144 in range(20, 26) and i > 480
        if opened: ua[window] *= 8.
        q = 0.
        for _ in range(6):
            t = np.array(st.zone_temperatures) + rng.normal(0, .03, K); on = np.where(t < want - .15, 1., np.where(t > want + .15, 0., on)); kw = 1.3 * on.sum(); q += kw / 6
            st = ThermalModel(params(groups(K, emit=[max(x, 1e-9) for x in (on if on.any() else np.ones(K))]), tuple(ua), scale)).simulate_step(st, 0., out, 0., 0., 0., DT / 6, hour_of_day=h, measured_heat_kw=kw)
        now = np.array(st.zone_temperatures) + rng.normal(0, .05, K); q *= 1 + rng.normal(0, .03)
        for m in lv:
            o = seen.copy()
            if unread is not None: o[unread] = slab_air[m]
            pr = ThermalModel(params(told, (1.,) * K, lv[m])).simulate_step(ThermalState(room_temperature=float(o.mean()), slab_temperature=24., outdoor_temperature=out, zone_temperatures=tuple(o), zone_slab_temperatures=tuple(slab[m])), 0., out, 0., 0., 0., DT, hour_of_day=h, measured_heat_kw=q)
            slab[m] = np.array(pr.zone_slab_temperatures); e = now - np.array(pr.zone_temperatures)
            if unread is not None: slab_air[m] = pr.zone_temperatures[unread]; e = np.delete(e, unread); o = np.delete(o, unread)
            res, dT, U, C = (e[0], o[0] - out, .05, 2.) if m == 'first' else (e.mean(), o.mean() - out, .05 * len(e), 2. * len(e))
            was = vent[m].tripped; vent[m].update(T0 + timedelta(minutes=30 * i), float(res), (q * DT / 3, 0.))
            if vent[m].tripped and not was: trips[m].append(opened or (window is not None and i % 144 in range(26, 30) and i > 480))
            if i >= 48 and not vent[m].tripped and dT >= 6 and abs(res) <= 1:
                s = learner_newton_step(lv[m], U, C, res, dT, DT, trust_region=.5, alpha=.02); lv[m] = min(max(s[1], .3), 3.) if s else lv[m]
        seen = now
    return {m: (lv[m] / (scale * float(np.mean(ratios))) - 1, sum(trips[m]), len(trips[m]) - sum(trips[m])) for m in lv}
slab_air = {'first': 21., 'whole': 21.}
E, W, C_ = (21., 20.5, 21.5, 20.), (22.5, 20., 20., 20.), (19., 21.5, 21.5, 21.5)
CASES = {'first group 4 K warmer': dict(sets=(23.5, 19.5, 19.5, 19.5)), 'first group 4 K warmer, 1.3 leak': dict(sets=(23.5, 19.5, 19.5, 19.5), scale=1.3), 'like set-points (null)': dict(sets=E), 'first group 2.5 K warmer': dict(sets=W), 'first group 2.5 K cooler': dict(sets=C_), 'warmer, level 1.3': dict(sets=W, scale=1.3),
         'like, ratios .7 1.4 1': dict(sets=E, ratios=(1., .7, 1.4, 1.)), 'window in the first group': dict(sets=E, window=0), 'window in the third group': dict(sets=E, window=2), 'warmer, window in the first': dict(sets=W, window=0),
         'warmer, third group unread': dict(sets=W, unread=2), 'warmer, first group unread': dict(sets=W, unread=0)}
for n in PICK or CASES:
    g = [go(s, **CASES[n]) for s in (1, 2, 3)]
    print(f"{n:30s} " + '   '.join(f"{m}: level {np.mean([x[m][0] for x in g]):+.3f} worst {max(abs(x[m][0]) for x in g):.3f}, trips at the window {[x[m][1] for x in g]} false {[x[m][2] for x in g]}" for m in ('first', 'whole')), flush=True)
