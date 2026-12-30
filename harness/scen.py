"""scen.py <out> <repeats> [label-substring ...]: run from a tree root, PYTHONPATH=tests/hastub:tests:custom_components. One JSON line per solve."""
import sys, json, time
out, reps, pats = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
sys.argv = sys.argv[:1]
import numpy as np
from heatpump_optimizer import thermal_model as tm
C = {"n": 0, "rows": 0, "t": 0.0}
real = tm.ThermalModel.simulate_trajectory_batch
def timed(self, *a, **k):
    t = time.thread_time(); r = real(self, *a, **k); C["t"] += time.thread_time() - t
    C["n"] += 1; C["rows"] += len(r["buffer"]); return r
tm.ThermalModel.simulate_trajectory_batch = timed  # before stress, whose own meter wraps what it finds at import
import stress
with open(out, "w") as f:
    for rep in range(reps):
        for c in stress.sweep_combinations():
            c = dict(c); l = c.pop("label")
            if pats and not any(p in l for p in pats): continue
            unit = float(np.median([stress.reference_solve()[1] for _ in range(5)]))
            C.update(n=0, rows=0, t=0.0)
            r = stress.build_case(**c); x = r["result"]
            f.write(json.dumps(dict(label=l, two=bool(c.get("two_zone")), rep=rep, cpu=r["solve_cpu_ms"], unit=unit, evals=r["solver_evals"], steps=r["solver_simulate_steps"],
              batches=C["n"], rows=C["rows"], batch_ms=1e3*C["t"], cost=float(x.predicted_cost), obj=getattr(x, "objective_value", None),
              plan=[float(v) for v in np.ravel(x.power_schedule)] if hasattr(x, "power_schedule") else None)) + "\n"); f.flush()
