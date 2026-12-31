"""known_fault.py N: the ledger row _nzone_pump_heat RETURN_DEL 2d933fc7 (and GUARD_OFF ddec611b), measured on a copy: random unvalved houses walked as batches.
Prints the largest difference between shipped and planted per output, and the time. cwd = tree."""
import json, os, re, shutil, subprocess, sys, tempfile
P = "custom_components/heatpump_optimizer/thermal_model.py"
RUN = r'''
import sys, time; sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import numpy as np, pickle
from heatpump_optimizer import thermal_model as tm
out, spent = [], 0.0
for t in range(int(sys.argv[1])):
    r = np.random.default_rng([77, t]); two = bool(r.integers(2)); n = 24
    p = tm.ThermalParameters(two_zone_enabled=two, mixing_valve_mode="none", buffer_tank_volume=float(r.choice([0., 50., 200., 500.])),
        pump_max_outlet_c=(None, 45., 35.)[r.integers(3)], cop_flow_carnot=bool(r.integers(2)), slab_thermal_mass=float(r.uniform(1, 8)), room_thermal_mass=float(r.uniform(2, 12)))
    s = tm.ThermalState(room_temperature=20., slab_temperature=float(r.uniform(20, 32)), upper_floor_temperature=20., lower_floor_temperature=20.5, buffer_tank_temperature=float(r.uniform(22, 50)))
    power = np.where(r.random((6, n)) < .4, 0., r.uniform(.3, 9., (6, n)))
    if t % 4 == 0: power[:, 5:9] = 0.
    w = tm.WeatherSeries(outdoor_temps=r.uniform(-15, 10, n)); a = time.process_time()
    got = tm.ThermalModel(p).simulate_trajectory_batch(s, power, w, dt_hours=float(r.choice([.25, .5, 1.]))); spent += time.process_time() - a
    out.append({k: np.asarray(v, float) for k, v in got.items() if v is not None})
pickle.dump((out, spent), open(sys.argv[2], "wb"))
'''
import pickle, numpy as np
src = open(P).read(); f = src.index("def _nzone_pump_heat"); body = src[f:]
def ret(b): return b.replace("return direct_heat", "pass", 1)
def guard(b): return re.sub(r"if not throttled:(?=[^\n]*no tank to read)", "if False:", b, count=1)
res = {}
for name, g in (("shipped", lambda b: b), ("RETURN_DEL", ret), ("GUARD_OFF", guard)):
    d = tempfile.mkdtemp()
    for x in ("custom_components", "tests/hastub"): shutil.copytree(x, f"{d}/{x}", ignore=shutil.ignore_patterns("__pycache__"))
    new = src[:f] + g(body); assert name == "shipped" or new != src
    open(f"{d}/{P}", "w").write(new)
    o = subprocess.run([sys.executable, "-c", RUN, sys.argv[1], f"{d}/o"], cwd=d, capture_output=True, text=True); assert o.returncode == 0, o.stderr[-900:]
    res[name] = pickle.load(open(f"{d}/o", "rb")); shutil.rmtree(d)
base, t0 = res["shipped"]
for name, (out, t) in res.items():
    worst = {}
    for a, b in zip(base, out):
        for k in a: worst[k] = max(worst.get(k, 0.), float(np.max(np.abs(a[k] - b[k]))) if a[k].size else 0.)
    print(name, "walks", len(out), "largest difference", max(worst.values()), {k: v for k, v in worst.items() if v}, f"cpu {t:.2f} s against {t0:.2f}")
