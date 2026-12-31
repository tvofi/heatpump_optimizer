"""Reviewer's own: hold_to_the_hour of base and head on the same random tanks, no solver between. direct.py <head-tree> <shard> <n>"""
import os, sys, importlib.util, collections
os.environ["OPENBLAS_NUM_THREADS"] = "1"; tree, shard, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); base = os.path.expanduser("~/w/base")
sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree + "/custom_components"]
import numpy as np
from heatpump_optimizer import dhw_charges as new
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
sp = importlib.util.spec_from_file_location("heatpump_optimizer.dhw_charges_base", base + "/custom_components/heatpump_optimizer/dhw_charges.py")
old = importlib.util.module_from_spec(sp); sys.modules[sp.name] = old; sp.loader.exec_module(old)
C = collections.Counter(); inner = new._hold_hour
def watched(plan, walk, temps, hour, *a):
    got = inner(plan, walk, temps, hour, *a); b = np.flatnonzero(plan[:hour] > 0)
    C["searched"] += 1; C["charge before cut to part"] += bool(b.size and 0 < got[b[-1]] < plan[b[-1]]); C["charge before given up"] += bool(b.size and got[b[-1]] == 0)
    return got
new._hold_hour = watched
stores = [dict(), dict(combi_store="layered", topology_layout="single_tank_valve"), dict(combi_store="uniform", topology_layout="single_tank_valve"),
          dict(combi_store="tank_in_tank", topology_layout="valve_upper_direct_slab"), dict(dhw_exchanger="jacket"), dict(heat_pump_max_outlet_temp=55.0)]
for i in range(N):
    r = np.random.default_rng([99173, shard, i]); n = int(r.choice([24, 48, 96])); dt = float(r.choice([0.25, 0.5, 1.0]))
    p = ThermalParameters.from_config({"dhw_enabled": True, "mixing_valve_mode": "manual", "dhw_tank_volume": float(r.choice([80, 150, 200, 300, 500])), "buffer_tank_volume": 300.0, **stores[i % len(stores)]})
    p.cop_partload_derate = float(r.choice([0, 0.1, 0.3])); p.charge_offset_dhw_k = float(r.choice([0, 0, 4]))
    m = ThermalModel(p); out = r.uniform(-15, 12) + r.normal(0, 2, n); draws = np.where(r.random(n) < 0.35, r.uniform(0, 3, n), r.uniform(0, 0.3, n))
    hum = r.uniform(50, 100, n) if r.random() < 0.5 else None; beside = r.uniform(0, 3, n) if r.random() < 0.5 else None; t0 = float(r.uniform(38, 58))
    ceil = np.full(n, float(r.uniform(48, 60))) + (r.normal(0, 1, n) if r.random() < 0.3 else 0); need = np.minimum(np.where(r.random(n) < 0.6, ceil - r.uniform(0, 6), 20.0), ceil)
    low = float(r.uniform(0.3, 1.5)); high = low + float(r.uniform(0, 5)); kw = {} if beside is None else {"beside_kw": beside}
    def full(x): return np.asarray(m.simulate_dhw_only(t0, x, out, draws, dt, hum, **kw))
    def walk(x, known=(t0,), step=0):
        t = np.empty(x.size + 1); t[:step + 1] = known[:step + 1]; return m.extend_dhw_temps(t, step, x, out, draws, dt, hum, **kw)
    def clamp(x):
        x = x.copy(); t = t0
        for j in range(n):
            one = lambda v: float(m.extend_dhw_temps(np.array([t] + [0.0]), 0, np.array([v]), out[j:j+1], draws[j:j+1], dt, None if hum is None else hum[j:j+1], **({} if beside is None else {"beside_kw": beside[j:j+1]}))[1])
            while x[j] > 0 and one(x[j]) > ceil[j]: x[j] = x[j] * 0.7 if x[j] > 0.05 else 0.0
            t = one(x[j])
        return x
    plan = clamp(np.where(r.random(n) < r.uniform(0.05, 0.4), r.uniform(low, high, n), 0.0)); plan[plan < low] = 0.0
    off = r.random(n) < 0.15 if r.random() < 0.5 else None; below = float(r.uniform(44, 60))
    may = lambda x, t, h: bool(t[h] < below)
    a = old.hold_to_the_hour(plan, full, need, ceil, low, low, lambda x, t, h: (off is None or not off[h]) and may(x, t, h), clamp, high)
    b = new.hold_to_the_hour(plan, walk, need, ceil, low, low, may, clamp, high, off)
    C["cases"] += 1; C["plan moved by the hold"] += not np.array_equal(a, plan); C["several hours served"] += int(np.sum((a > 0) & (plan <= 0))) > 1
    if a.tobytes() != b.tobytes(): C["DIFFERENT"] += 1
print(dict(C))
