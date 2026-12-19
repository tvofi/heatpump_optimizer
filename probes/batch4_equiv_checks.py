"""Equivalence spot-checks for batch4 mutants judged equivalent by reading (thermal_model.py).
Command (wt root): OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <this>
Each line compares orig vs mutant on the boundary input the mutant changes; EQUAL=True supports the verdict.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa
import numpy as np
F = "custom_components/heatpump_optimizer/thermal_model.py"
def pair(line, old, new):
    return _mut.load(F, line, old, None), _mut.load(F, line, old, new)
rng = np.random.default_rng(3)
# 2779 wood_share at hp_temp == flow_set
o, m = pair(2779, "    if hp_temp > flow_set:", "    if hp_temp >= flow_set:")
ok = True
for _ in range(2000):
    fs = rng.uniform(25, 60); wt = fs - rng.uniform(0.0, 30); fl = rng.uniform(15, 30)
    a, b = o.wood_share(wt, fs, fs, fl), m.wood_share(wt, fs, fs, fl)
    ok &= (np.float64(a).tobytes() == np.float64(b).tobytes())
print("RESULT 2779 wood_share(hp==flow) bitwise EQUAL=", ok)
# 3284 flow_lift_factor at flow == ref
o, m = pair(3284, "        if not flow_temp > ref:", "        if not flow_temp >= ref:")
ok = True
for out in np.linspace(-30, 20, 51):
    for mod in (o, m):
        pass
    to = o.ThermalModel(o.ThermalParameters()); tm = m.ThermalModel(m.ThermalParameters())
    ref = to.params.cop_flow_reference_temp
    ok &= to.flow_lift_factor(float(out), ref) == tm.flow_lift_factor(float(out), ref) == 1.0
print("RESULT 3284 flow_lift_factor(flow==ref) EQUAL(both 1.0)=", ok)
# 3535 / 3546 dhw_coast_hours
L3535 = "        if to_temp >= from_temp:"
o = _mut.load(F, 3535, L3535, None)
m1 = _mut.load(F, 3535, L3535, "        if to_temp > from_temp:")
m2 = _mut.load(F, 3535, L3535, "        if False:")
m3 = _mut.load(F, 3546, "        if cold <= 0.0 or ua <= 0.0:", "        if cold <= 0.0 or ua < 0.0:")
ok1 = ok2 = ok3 = True
for vol in (50.0, 200.0, 1500.0):
    for rate in (0.0, 0.05, 0.5, 5.0):
        ps = [mod.ThermalParameters(dhw_tank_volume=vol, dhw_cooling_rate=rate) for mod in (o, m1, m2, m3)]
        ts = [mod.ThermalModel(p) for mod, p in zip((o, m1, m2, m3), ps)]
        for a_ in np.linspace(5, 80, 16):
            for b_ in np.linspace(5, 80, 16):
                r = [t.dhw_coast_hours(float(a_), float(b_)) for t in ts]
                ok1 &= r[0] == r[1]; ok2 &= r[0] == r[2]; ok3 &= r[0] == r[3]
        ua = ps[0].dhw_store.ua_kw_per_c
print("RESULT 3535cmp EQUAL=", ok1, " 3535guard EQUAL=", ok2, " 3546 EQUAL=", ok3, " (ua>0 over vol 50-1500 L, rate 0-5; last ua", ua, ")")
# 4002 simulate_step n_sub==1 two-zone
o, m = pair(4002, "            if n_sub == 1:", "            if False:")
same = True
for arm in (o, m):
    pass
outs = []
for mod in (o, m):
    p = mod.ThermalParameters(two_zone_enabled=True)
    t = mod.ThermalModel(p)
    st = mod.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=-5.0)
    res = []
    for pw in (0.0, 1.0, 2.5):
        s2 = t.simulate_step(st, pw, -5.0, 3.0, 0.0, 100.0, 0.25)
        res.append((s2.room_temperature, s2.slab_temperature, getattr(s2, 'upper_floor_temperature', None),
                    getattr(s2, 'lower_floor_temperature', None), t._step_buffer_refused, t._step_source_kw))
    outs.append(res)
print("RESULT 4002 simulate_step two-zone n_sub==1 EQUAL=", outs[0] == outs[1], outs[0][1][:2])
