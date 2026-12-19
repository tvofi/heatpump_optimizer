"""Verifier C, D9-k3-4: warm vs cold cost, own instrument.  cwd = tree root, PYTHONPATH=tests/hastub, threads=1.
  python3 k34_warm.py OUT.json
Metric (own): per scenario of stress.calls_population, the number of scipy.optimize.minimize runs and the sum of their
res.nit (L-BFGS-B iterations) and res.nfev, collected by wrapping optimizer.minimize (module global) -- not stress.SolverWork --
plus process CPU ms of the optimize() call. Cold = stress.build_case as the gate runs it (and a probe counts how often
_warm_start_starts is entered and returns non-None during it). Warm = a fresh optimizer on the same case with
_prev_shipped_plan set the way coordinator._warm_seeded sets it (previous result.power_schedule copy), solved via the
same solve_inputs the gate builds.
"""
import os, sys, json, time
root = os.getcwd()
for p in ("custom_components", "tests/hastub", "tests"):
    sys.path.insert(0, os.path.join(root, p))
out = sys.argv[1]; sys.argv = [sys.argv[0]]
import numpy as np, stress
from profiles import solve_inputs
from heatpump_optimizer import optimizer as om
from heatpump_optimizer.thermal_model import ThermalModel
acc = {"runs": 0, "nit": 0, "nfev": 0}
_min = om.minimize
def counting_minimize(*a, **k):
    r = _min(*a, **k); acc["runs"] += 1; acc["nit"] += int(getattr(r, "nit", 0)); acc["nfev"] += int(getattr(r, "nfev", 0)); return r
om.minimize = counting_minimize
wss = {"entered": 0, "nonnone": 0}
_w = om.HeatPumpOptimizer._warm_start_starts
def probe(self, n):
    r = _w(self, n); wss["entered"] += 1; wss["nonnone"] += r is not None; return r
om.HeatPumpOptimizer._warm_start_starts = probe
def snap(): return dict(acc)
def diff(a, b): return {k: b[k] - a[k] for k in a}
rows = {}
for c in stress.calls_population(stress.sweep_combinations(), stress.load_budget_table()):
    spec = {k: v for k, v in c.items() if k != "label"}
    w0 = dict(wss); a0 = snap(); t0 = time.process_time()
    case = stress.build_case(**spec)
    cold_cpu = (time.process_time() - t0) * 1000; cold = diff(a0, snap()); cold_w = diff(w0, dict(wss))
    opt = om.HeatPumpOptimizer(ThermalModel(case["params"]), case["config"])
    opt._prev_shipped_plan = np.asarray(case["result"].power_schedule, dtype=float).copy()
    a1 = snap(); t1 = time.process_time()
    res = opt.optimize(inputs=solve_inputs(initial_state=case["initial"], prices=case["prices"], outdoor_temps=case["outdoor"],
        wind_speeds=case["wind"], precipitation=case["rain"], solar_radiation=case["solar"], start_time=stress.START,
        pv_surplus=case["surplus"], space_pins=case["space_pins"], power_caps_extra=case["power_caps_extra"]))
    warm_cpu = (time.process_time() - t1) * 1000; warm = diff(a1, snap())
    rows[c["label"]] = dict(cold=cold, warm=warm, cold_cpu_ms=cold_cpu, warm_cpu_ms=warm_cpu, cold_wss=cold_w,
        cold_obj=float(case["result"].objective_value), warm_obj=float(res.objective_value),
        cold_evals_stress=int(case["solver_evals"]), cold_sim_stress=int(case["solver_simulate_steps"]))
    print(f"{c['label']:34s} cold runs/nit/nfev={cold['runs']}/{cold['nit']}/{cold['nfev']} warm={warm['runs']}/{warm['nit']}/{warm['nfev']} "
          f"nfev w/c={warm['nfev']/max(cold['nfev'],1):.4f} cpu w/c={warm_cpu/cold_cpu:.3f} cold _warm_start_starts entered={cold_w['entered']} nonNone={cold_w['nonnone']}", flush=True)
def med(v): v = sorted(v); n = len(v); return v[n//2] if n % 2 else (v[n//2-1] + v[n//2]) / 2
for key in ("runs", "nit", "nfev"):
    r = [x["warm"][key] / max(x["cold"][key], 1) for x in rows.values()]
    print(f"RESULT warm/cold {key}: median={med(r):.4f} min={min(r):.4f} max={max(r):.4f} pooled={sum(x['warm'][key] for x in rows.values())/sum(x['cold'][key] for x in rows.values()):.4f}")
r = [x["warm_cpu_ms"] / x["cold_cpu_ms"] for x in rows.values()]
print(f"RESULT warm/cold cpu (provisional; cold includes build_case setup): median={med(r):.3f}")
print("RESULT cold_build_case _warm_start_starts entered", sum(x["cold_wss"]["entered"] for x in rows.values()), "non-None", sum(x["cold_wss"]["nonnone"] for x in rows.values()))
print("RESULT load1", os.getloadavg()[0])
json.dump(rows, open(out, "w"), indent=1)
