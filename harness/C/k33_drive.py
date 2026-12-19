"""Verifier C, D9-k3-3: per-tree measurement driver.  Run with cwd = tree root:
  OMP/OPENBLAS/MKL=1 PYTHONPATH=tests/hastub python3 k33_drive.py OUT.json [labels-filter: all|tariff] [calls]
Per sweep scenario: calibration.sample() beside the solve (stress's own Calibration, window 7), then stress.build_case;
records solve_cpu_ms, unit_ms, sample_ms, evals, simulate, kernel_ms, objective. With 'calls', a separate pass counts
production calls (stress.production_calls) on stress.calls_population members.
"""
import os, sys, json
root = os.getcwd()
for p in ("custom_components", "tests/hastub", "tests"):
    sys.path.insert(0, os.path.join(root, p))
out, filt = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "all")
docalls = "calls" in sys.argv[3:]
sys.argv = [sys.argv[0]]
import stress
from heatpump_optimizer import optimizer as _opt
combos = stress.sweep_combinations()
table = json.load(open(os.path.join(root, "tests/stress_budgets.json")))
cal = stress.Calibration(stress.CALIBRATION_WINDOW); cal.warm_up()
rows = {}
popl = {c["label"] for c in stress.calls_population(combos, table)}
for c in combos:
    if filt == "tariff" and not c.get("tariff"):
        continue
    if filt == "pop" and c["label"] not in popl:
        continue
    spec = {k: v for k, v in c.items() if k != "label"}
    s = cal.sample(); u = max(cal.unit_ms, 1e-6)
    run = stress.build_case(**spec)
    rows[c["label"]] = dict(solve_cpu_ms=float(run["solve_cpu_ms"]), unit_ms=u, sample_ms=s,
        evals=int(run["solver_evals"]), simulate=int(run.get("solver_simulate_steps", 0)),
        kernel_ms=float(run.get("solver_kernel_ms", 0.0)), objective=float(run["result"].objective_value),
        tariff=bool(c.get("tariff")))
    print(c["label"], round(rows[c["label"]]["solve_cpu_ms"]/u, 2), flush=True)
calls = {}
if docalls:
    pkg = os.path.dirname(os.path.abspath(_opt.__file__))
    for c in stress.calls_population(combos, table):
        if filt == "tariff" and not c.get("tariff"):
            continue
        spec = {k: v for k, v in c.items() if k != "label"}
        run, files = stress.production_calls(lambda: stress.build_case(**spec), pkg)
        calls[c["label"]] = dict(calls=files, evals=int(run["solver_evals"]),
            simulate=int(run.get("solver_simulate_steps") or 0), objective=float(run["result"].objective_value))
json.dump(dict(rows=rows, calls=calls, load1=os.getloadavg()[0], thread_factor=cal.parallelism,
               threads=os.environ.get("OPENBLAS_NUM_THREADS")), open(out, "w"), indent=1)
print("load1", os.getloadavg()[0], "thread_factor", cal.parallelism)
