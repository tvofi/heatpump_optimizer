"""substeps.py OLD_ZONE_PHYSICS LO HI: sub-steps of random houses (rh.py, walks.py's 240: seeds [12,t]) under the head's rate and the old one,
and the time of a 96-step batch walk of 97 plans where they differ. cwd = head."""
from rh import *
import time, json, importlib.util
from heatpump_optimizer import zone_physics as Z
spec = importlib.util.spec_from_file_location("heatpump_optimizer.zone_physics_old", sys.argv[1]); O = importlib.util.module_from_spec(spec); sys.modules[spec.name] = O; spec.loader.exec_module(O)
new_rate, old_rate = Z._worst_substep_rate, O._worst_substep_rate; lo, hi = int(sys.argv[2]), int(sys.argv[3]); LIGHT = float(os.environ.get('LIGHT', 0))
def light(p):  # LIGHT=f: positive control, every room and slab f times as heavy
    return p if not LIGHT else __import__('dataclasses').replace(p, **{k: getattr(p, k) * LIGHT for k in ('room_thermal_mass', 'slab_thermal_mass', 'upper_floor_thermal_mass', 'lower_floor_thermal_mass')})
tally = dict(walked_with_substeps=0, houses=0, valved=0, more=0, slower10=0)
seen = []; real = Z.nzone_substeps
def spy(*a, **k): r = real(*a, **k); seen.append(r); return r
Z.nzone_substeps = spy
def walk(p, s, q, w, rate, dt):
    Z._worst_substep_rate = rate; best = 9.
    for _ in range(5):
        m = tm.ThermalModel(p); seen.clear(); t = time.process_time(); r = m.simulate_trajectory_batch(s, q, w, dt_hours=dt); best = min(best, time.process_time() - t)
    return best, max(seen or [1]), r
for t in range(lo, hi):
    rng = np.random.default_rng([12, t]); label, p = house(rng); p = light(p); s = state(rng, p); n = 96; tally["houses"] += 1; tally["valved"] += p.mixing_valve_mode != "none"
    q = rng.uniform(0, p.max_electrical_power, (97, n)) * (rng.random((97, n)) < .6); z = np.zeros(n)
    w = tm.WeatherSeries(outdoor_temps=np.full(n, -5.), wind_speeds=z, precipitation=z, solar_radiation=z)
    a = walk(p, s, q, w, new_rate, .25); b = walk(p, s, q, w, old_rate, .25)
    tally["walked_with_substeps"] += bool(a[1] > 1); most = max(a[1], globals().get("most", 1))
    if a[1] != b[1]:
        tally["more"] += 1; tally["slower10"] += a[0] > 1.1 * b[0]
        d = max(float(np.abs(a[2][k] - b[2][k]).max()) for k in a[2] if a[2][k] is not None)
        print(t, label, f"sub-steps {b[1]} > {a[1]}, ms {b[0]*1e3:.1f} > {a[0]*1e3:.1f}, largest difference {d:.3f} K", flush=True)
print("# most", most, json.dumps(tally))
