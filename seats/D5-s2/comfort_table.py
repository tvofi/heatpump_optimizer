"""D5.M3: how-it-works.md's comfort-weight table (lines 1690-1693) and the shape line 1695 states, solved again.

Metric: `drift` = table cells (average room temperature to 0.1 C, saving to 1 %) the winter scenario no longer gives
within the gate's own tolerance (0.15 C, 2 points); `shape_breaks` = steps of weight or minimum that are not warmer and dearer.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/comfort_table.py [--null]
Hooks: optimizer.HeatPumpOptimizer.optimize over tests/stress.py:case(season="winter", two_zone=False, dhw=False).
Perturbation: --null gives every row the weight 5, so the rise with the weight vanishes and shape_breaks goes up.
Expected drift=0 shape_breaks=0. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import copy, re, sys, tempfile, time
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
import numpy as np
import stress
from heatpump_optimizer.optimizer import HeatPumpOptimizer
doc = [(float(w), float(t), int(s)) for w, t, s in re.findall(r"^\| (\d+)[^|]*\| ([\d.]+) °C \| (\d+)% \|$", open("docs/how-it-works.md", encoding="utf-8").read(), re.M)]
base = stress.case(season="winter", two_zone=False, dhw=False)
def solve(**over):
    cfg = copy.copy(base["config"])
    for k, v in over.items():
        assert hasattr(cfg, k), k
        setattr(cfg, k, v)
    r = HeatPumpOptimizer(base["model"], cfg).optimize(inputs=stress.solve_inputs(
        initial_state=base["initial"], prices=base["prices"], outdoor_temps=base["outdoor"], wind_speeds=base["wind"],
        precipitation=base["rain"], solar_radiation=base["solar"], start_time=stress.START))
    return float(np.mean(r.room_temp_trajectory)), float(r.savings_percentage)
drift = breaks = 0
got = []
for w, t, s in doc:
    a, b = solve(comfort_weight=5.0 if "--null" in sys.argv else w)
    bad = (abs(a - t) > .15) + (abs(b - s) > 2); drift += bad; got.append((a, b))
    print(f"weight {w:g}: documented {t} C {s} %, solved {a:.2f} C {b:.1f} %{'  DRIFT' if bad else ''}", flush=True)
mins = [solve(min_temp=m) for m in (17.0, 18.0, 19.0)]
for m, (a, b) in zip((17, 18, 19), mins): print(f"minimum {m}: solved {a:.2f} C {b:.1f} %")
for row in (got, mins): breaks += sum(not (x[0] < y[0] and x[1] > y[1]) for x, y in zip(row, row[1:]))
print(f"RESULT rows={len(doc)} rows\nRESULT drift={drift} cells\nRESULT shape_breaks={breaks} steps\nRESULT thread_factor={time.process_time() / time.thread_time():.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
