"""Count every L-BFGS-B run of a solve, by phase. Usage, from a tree's root:
  PYTHONPATH=tests/hastub:custom_components:tests python3 trace_runs.py out.json label [label ...]
Phases: move (the continuation), descent (a start), restart (its polish), commit (after the multi-start).
'fresh' are points whose batch was evaluated, 'nfev' what scipy asked for (memo hits included).
Env NUDGE=1e-6 scales every price by 1+NUDGE."""
import json, os, sys, time
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "1")
sys.path[:0] = [os.path.abspath("tests"), os.path.abspath("tests/hastub"), os.path.abspath("custom_components")]
import numpy as np
argv, sys.argv = sys.argv, sys.argv[:1]
import stress as S
o = S.optimizer_module
from heatpump_optimizer.thermal_model import ThermalModel as TM
nudge = float(os.environ.get("NUDGE") or 0)
if nudge:
    p0 = S.prices
    def prices(*a, **k): return np.asarray(p0(*a, **k), float) * (1 + nudge)
    S.prices = prices
rows = [0]; sb = TM.simulate_trajectory_batch
def batch(self, *a, **k):
    m = next((x for x in list(a) + list(k.values()) if isinstance(x, np.ndarray) and x.ndim == 2), None)
    rows[0] += 0 if m is None else m.shape[0]
    return sb(self, *a, **k)
TM.simulate_trajectory_batch = batch
runs, phase, call = [], ["commit"], [0]
def within(name, tag):
    f = getattr(o, name)
    def g(*a, **k):
        phase.append(tag)
        try: return f(*a, **k)
        finally: phase.pop()
    setattr(o, name, g)
ms = o._multi_start_minimize
def multi(*a, **k):
    call[0] += 1; phase.append("descent")
    try: r = ms(*a, **k)
    finally: phase.pop()
    runs.append(dict(phase="CALL", call=call[0], x=np.asarray(r.x).tobytes().hex()[:0], fun=float(r.fun), bounds=len(a[2]) if len(a) > 2 else 0, best=np.asarray(r.x).round(9).tolist()))
    return r
o._multi_start_minimize = multi
for n in ("_with_continuation", "_with_group_continuation"):
    if hasattr(o, n): within(n, "move")
within("_lbfgsb_restart", "restart")
lr = o._lbfgsb_run
import threading
def run(objective, bo, x0, *a, **k):
    tag = phase[-1]; r = lr(objective, bo, x0, *a, **k)
    runs.append(dict(phase=tag, call=call[0], x0=np.asarray(x0, float).round(9).tolist(), x=np.asarray(r.x).round(9).tolist(), fun=float(r.fun), nfev=int(getattr(r, "nfev", 0)), nit=int(getattr(r, "nit", 0)), rows=rows[0]))
    return r
o._lbfgsb_run = run
out = {}
combos = {c.pop("label"): c for c in map(dict, S.sweep_combinations())}
for label in argv[2:]:
    runs.clear(); rows[0] = 0; call[0] = 0
    t = time.process_time(); case = S.build_case(**combos[label]); t = time.process_time() - t
    res = case.get("result"); 
    out[label] = dict(cpu=t, evals=int(case["solver_evals"]), steps=int(case["solver_simulate_steps"]), runs=list(runs), objective=float(res.objective_value), breach=float(res.dhw_breach_cost), saving=float(getattr(res, "savings", 0) or 0), plan=np.asarray(res.power_schedule).tolist())
    s = {}
    for r in runs:
        if r["phase"] != "CALL": a = s.setdefault(r["phase"], [0, 0]); a[0] += 1; a[1] += r["nfev"]
    print(label, "obj %.6f breach %.4f cpu %.2f evals %d steps %d" % (out[label]["objective"], out[label]["breach"], t, case["solver_evals"], case["solver_simulate_steps"]), {k: tuple(v) for k, v in s.items()}, "calls", call[0], flush=True)
json.dump(out, open(argv[1], "w"))
