"""sun.py: the report's per-group regression with and without a sun column, 14 days of half hours, on the K-group model.
rate = a (out - t) + b call [+ s sun] + c. Truth: group 1 has twice the sun share told; the relative s is what a report could show."""
import sys, math
import est
from est import np, DT, groups, params, ThermalModel, ThermalState
def go(seed, kinds, sun_true):
    rng = np.random.default_rng(seed); k = 4
    truth = None; st = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0)
    rows = {z: [] for z in range(k)}; walk = 0.0; prev = None; cloud = 1.0; calls = np.ones(k)
    for i in range(14 * 48 + 96):
        h = (i * DT) % 24; walk = 0.99 * walk + rng.normal(0, .35)
        if i % 48 == 0: cloud = rng.uniform(0.1, 1.0)
        out = -2 + 4 * math.sin(2 * math.pi * (h - 9) / 24) + walk; sun = max(0.0, 400 * cloud * math.sin(math.pi * (h - 8) / 8)) if 8 < h < 16 else 0.0
        if i % 3 == 0: calls = (rng.random(k) < .5).astype(float)
        tot = calls.sum(); q = min(9.0, max(0.0, 0.2 * (21 - out) - 0.3 + 1.5 * (21 - st.room_temperature))) if tot else 0.0
        m = ThermalModel(params(groups(k, emit=[max(c, 1e-9) for c in (calls if tot else np.ones(k))], sun=sun_true, kinds=kinds), [1.0] * k))
        new = m.simulate_step(st, 0.0, out, 0.0, 0.0, sun, DT, hour_of_day=h, measured_heat_kw=q)
        t0 = np.array(st.zone_temperatures or [21.0] * k) if prev is None else prev; t1 = np.array(new.zone_temperatures) + rng.normal(0, .05, k)
        if i >= 96:
            for z in range(k): rows[z].append((out - t0[z], calls[z], sun / 1000.0, 1.0, (t1[z] - t0[z]) / DT))
        prev, st = t1, new
    r = []
    for z in range(k):
        d = np.array(rows[z]); y = d[:, 4]
        def fit(cols):
            x = d[:, cols]; c, sq, *_ = np.linalg.lstsq(x, y, rcond=None); v = np.diag(np.linalg.inv(x.T @ x)) * sq[0] / (len(y) - len(cols)); return c, c / np.sqrt(v)
        a, b = fit([0, 1, 3]), fit([0, 1, 2, 3]); r.append((a[0][0], a[0][1], a[1][1], b[0][0], b[0][1], b[1][1], b[0][2], b[1][2]))
    return np.array(r)
for name, kinds in (('direct', ['direct'] * 4), ('slab', ['slab'] * 4)):
    for sname, s in (('told', None), ('g1 twice', [1, 2, 1, 1])):
        g = np.mean([go(x, kinds, s) for x in (1, 2, 3, 4)], 0)
        print(name, sname); print('  no sun: a', np.round(g[:, 0], 3), 'b', np.round(g[:, 1], 3), 't', np.round(g[:, 2], 1)); print('  sun   : a', np.round(g[:, 3], 3), 'b', np.round(g[:, 4], 3), 't', np.round(g[:, 5], 1), 's', np.round(g[:, 6], 2), 'ts', np.round(g[:, 7], 1), flush=True)
print('true a (UA/C) = 0.025; coupling and slab not in it')
