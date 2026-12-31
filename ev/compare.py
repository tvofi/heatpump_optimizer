"""One plan, one day: the tap's temperature by the plan, by the engine review's layered store (review/store.py, 6f79c7c950, sized to this setup),
by the test plant before (old_plant.py) and after. The review's store gets the plan's own balance below, so only the hot part is compared."""
import os, pickle, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['tests/hastub', 'tests', 'custom_components', here, here + '/review']
import numpy as np
import house_plant as new, old_plant as old, store
from heatpump_optimizer import thermal_model as TM
from profiles import weather
g = pickle.load(open(sys.argv[1], 'rb')); p = TM.ThermalParameters.from_config(g['cfg']); st = g['state']; hs = p.dhw_store
ot, _, _, so = (np.asarray(x, float) for x in weather(g['climate'], old.DEFAULT_START_DATE))
d, b = st['dhw_temperature'], st['buffer_tank_temperature']
def start(m, both):
    s = m.House(g['cfg'], p, 1, 40.0); s.T = [st['room_temperature']]; s.slab = st['slab_temperature']; s.S[0] = both; return s
o = start(old, [d, max(18.0, 2 * b - d)]); n = start(new, [d, b])
v = p.dhw_tank_volume + p.buffer_tank_volume
r = store.Store(litres=v, height=1.75, hot_return=0.1 + 1.75 * p.buffer_tank_volume / v, coil_eps=p.dhw_effectiveness, coil_low=0.0)
r.t[:] = np.where(np.arange(len(r.t)) < r.cut, b, d)
low, first, miss = [b, *g['buf'][1:]], {}, dict(plan=0.0, review=0.0, old=0.0, new=0.0)
print('step time  drawn | plan  review  old   new  (tap, C) | old plant: rooms and taps have taken from the hot part')
for i in range(96):
    t = g['ts'][i]; h = t.hour + t.minute / 60; tap = None
    for m in range(15):
        c = h + m / 60; k = int(c * 4) % 96; q = float(n.draw[k])
        stop = max(g['buf'][i:i + 2])
        o.minute(g['pw'][i] + g['dq'][i], 0, 0, ot[k], so[k], c, 21.0)
        n.minute(g['pw'][i] if n.S[0][1] < stop else 0.0, g['dq'][i], 0, ot[k], so[k], c, 21.0)
        r.step(hot_kw=g['dq'][i] * n.cop(ot[k], r.t[-1]), heating_kw=(low[i + 1] - low[i]) * p.buffer_tank_thermal_mass * 4)
        got = r.tap(q / (60 * store.KWH_PER_L_K * 35.0)); tap = got if got is not None else hs.tap_temp_for_store(float(r.t[-1]))
        if q > 0: miss['review'] += (tap < 45) / 60
    f = hs.tap_temp_for_store
    row = dict(plan=f(g['dhw'][i + 1]), review=tap, old=f(o.S[0][0]), new=f(n.S[0][0]))
    if q > 0: miss['plan'] += .25 * (row['plan'] < 44.95)
    for a in ('review', 'old', 'new'):
        if a not in first and abs(row[a] - row['plan']) > 2.0: first[a] = (i, f"{t:%H:%M}", round(row[a] - row['plan'], 1))
    print(f"{i:3d} {t:%H:%M} {q:5.2f} | " + ' '.join(f"{x:5.1f}" for x in row.values()))
miss.update(old=o.missed, new=n.missed)
print('missed hours', {a: round(float(x), 2) for a, x in miss.items()}, '| first step more than 2 K from the plan', first)
