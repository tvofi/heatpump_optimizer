import sys, pickle, math
sys.path.insert(0, '<result>/harness')
import rh
import numpy as np
from heatpump_optimizer import thermal_model as tm, zone_physics as zp, zone_groups as zg
last = {}
orig = tm.simulate_nzone
def spy(*a, **k):
    last['run'] = orig(*a, **k); return last['run']
tm.simulate_nzone = spy
def sim(p, s, power, per):
    n = 24 * per
    tm.ThermalModel(p).simulate_trajectory_batch(s, np.repeat(power, per)[None, :], tm.WeatherSeries(outdoor_temps=np.zeros(n)), dt_hours=1 / per)
    r = last['run']
    return r.air[0], r.slab[0], r.buffer[0], None if r.wood is None else r.wood[0]
def zig(rows):
    best = 0
    for y in rows:
        d = np.diff(y); run = 0
        for a, b in zip(d[:-1], d[1:]):
            run = run + 1 if abs(a) > .5 and abs(b) > .5 and a * b < 0 else 0
            best = max(best, run)
    return best
rates, res = [], {1: [], 4: [], 60: []}
for seed in range(200):
    rng = np.random.default_rng(seed)
    label, p = rh.house(rng, valves=("manual", "direct", "wood", "joined"))
    s = rh.state(rng, p); hourly = rng.uniform(0, p.max_electrical_power, 24)
    z = zg.zone_arrays(p.zones)
    rates.append(zp._worst_substep_rate(p, z, zp.two_tank_active(p, s)))
    for per in res:  # constant power: an input that does not move by itself
        a, sl, b, w = sim(p, s, np.full(24, hourly.mean()), per)
        res[per].append(zig(list(a) + list(sl[z.is_slab]) + [b] + ([] if w is None else [w])))
# the check's stiff house, 5000 l tank behind a manual valve
stiff = tuple(zg.ZoneGroupSpec(f"r{k}", f"r{k}", thermal_mass_kwh_per_k=0.01, emitter_kind="slab" if k % 2 else "direct",
    slab_mass_kwh_per_k=0.02 if k % 2 else 0.0, slab_transfer_kw_per_k=0.5 if k % 2 else 0.0,
    adjacency=tuple((f"r{j}", 5.0) for j in range(k))) for k in range(32))
p = tm.ThermalParameters(zone_groups=stiff, mixing_valve_mode="manual", buffer_tank_volume=5000.0)
s = tm.ThermalState(room_temperature=20., slab_temperature=24., buffer_tank_temperature=40., outdoor_temperature=0.,
                    zone_temperatures=(20.,) * 32, zone_slab_temperatures=(24.,) * 32)
st = {}
for per in (1, 4, 60):
    a, sl, b, w = sim(p, s, np.full(24, 1.0), per)
    z = zg.zone_arrays(stiff)
    water = np.maximum(b[:-1], b[1:])
    nodes = np.concatenate([a, sl[z.is_slab]])
    st[per] = dict(n=zp.nzone_substeps(p, z, 1 / per, False), air=a[:, -1], slab=sl[z.is_slab, -1], tank=b[-1],
                   over=float((nodes[:, 1:] - water).max()), zig=zig(list(nodes) + [b]), lo=float(nodes.min()), hi=float(nodes.max()))
pickle.dump(dict(rates=np.array(rates), zig=res, stiff=st), open(sys.argv[1], 'wb'))
