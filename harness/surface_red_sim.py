"""200 valve houses: sub-step counts and 24 h end temperatures vs a 1-minute reference. cwd = tree."""
import sys, pickle
sys.path.insert(0, '<result>/harness')
import rh
import numpy as np
from heatpump_optimizer import thermal_model as tm, zone_physics as zp, zone_groups as zg
last = {}
orig = tm.simulate_nzone
def spy(*a, **k):
    last['run'] = orig(*a, **k); return last['run']
tm.simulate_nzone = spy
out = []
for seed in range(200):
    rng = np.random.default_rng(seed)
    label, p = rh.house(rng, valves=("manual", "direct", "wood", "joined"))
    s = rh.state(rng, p)
    hourly = rng.uniform(0, p.max_electrical_power, 24)
    z = zg.zone_arrays(p.zones)
    two = zp.two_tank_active(p, s)
    r = dict(label=label, n025=zp.nzone_substeps(p, z, .25, two), n1=zp.nzone_substeps(p, z, 1.0, two), is_slab=np.array(z.is_slab))
    for name, per in (("q", 4), ("h", 1), ("ref", 60)):
        n = 24 * per
        m = tm.ThermalModel(p)
        m.simulate_trajectory_batch(s, np.repeat(hourly, per)[None, :], tm.WeatherSeries(outdoor_temps=np.zeros(n)), dt_hours=1 / per)
        run = last['run']
        r[name] = dict(air=run.air[0].copy(), slab=run.slab[0].copy(), buf=run.buffer[0].copy(),
                       wood=None if run.wood is None else run.wood[0].copy())
    out.append(r)
pickle.dump(out, open(sys.argv[1], 'wb'))
