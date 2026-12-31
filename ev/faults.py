"""Leave hot-water charges out of a stored plan and replay it: the repaired plant beside the product's own walk of the upper part.
A block is a run of steps that charge; one row per block left out, then all of them. `stop` = the pump stops at the store's own limit."""
import pickle, sys, types
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
import setup_outcomes as so
from heatpump_optimizer import thermal_model as TM
g = pickle.load(open(sys.argv[1], 'rb')); p = TM.ThermalParameters.from_config(g['cfg'])
st = types.SimpleNamespace(**g['state']); M = TM.ThermalModel(p); store = p.dhw_store
def replay(pw, dq):
    r = types.SimpleNamespace(power_schedule=pw, dhw_power_schedule=dq, source_kw_schedule=g['sq'], timestamps=g['ts'],
                              buffer_temp_trajectory=list(g['buf']), dhw_temp_trajectory=list(g['dhw']))
    c = so.check_plant_and_dhw_floor(g['cfg'], p, g['climate'], r, initial_state=st)
    return c['missed_hw_h'], c['plant_max_buf_c']
from profiles import weather
import house_plant
ot = np.asarray(weather(g['climate'], house_plant.DEFAULT_START_DATE)[0], float)
def model(dq):
    t, miss, lo = g['state']['dhw_temperature'], 0.0, 99.0
    for i, q in enumerate(dq):
        h = g['ts'][i].hour + g['ts'][i].minute / 60
        dr = float(M.dhw_draw_rate(h))
        t = TM.store_step(store, t, TM.dhw_charge_kw(M, t, float(q), float(ot[int(h * 4) % 96])), dr, store.ambient_c, .25)[0]
        if dr > 0: miss += .25 * (store.tap_temp_for_store(t) < p.dhw_min_temp - 0.05); lo = min(lo, store.tap_temp_for_store(t))
    return miss, lo
dq = g['dq']; on = dq > 0.01; ed = np.flatnonzero(np.diff(np.r_[0, on, 0])); blocks = list(zip(ed[::2], ed[1::2]))
print(sys.argv[1].split('new-')[-1], 'plan charges', [(int(a), int(b), round(float(dq[a:b].sum() / 4), 2)) for a, b in blocks])
for name, cut in [('none', [])] + [(f'{a}-{b}', [(a, b)]) for a, b in blocks] + [('all', blocks)]:
    d = dq.copy()
    for a, b in cut: d[a:b] = 0
    r = replay(g['pw'], d); m = model(d)
    print(f"  left out {name:7s} plant missed {r[0]:5.2f} h, warmest {r[1]:5.1f} C | product's walk {m[0]:5.2f} h, coldest tap {m[1]:5.1f} C")
