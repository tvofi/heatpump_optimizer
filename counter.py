"""counter.py <tree> <out.json> [calls]: deterministic work counts of tests/stress.py's sweep.
Per scenario: solves (L-BFGS-B runs), scipy nfev, scalar objective evaluations, batch objective
calls and rows, simulate step-equivalents (stress.SolverWork's own channel), the final objective, a
digest of the shipped plan. With `calls`: production bytecode calls instead (stress.production_calls)."""
import hashlib, json, os, sys
root, out = map(os.path.abspath, sys.argv[1:3])
SHARD, NSHARD = map(int, os.environ.get("SHARD", "0/1").split("/"))
CALLS = sys.argv[3:] == ["calls"]
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
os.chdir(root)
for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.join(root, part))
import numpy as np
import stress
from heatpump_optimizer import optimizer as om
assert os.path.realpath(om.__file__).startswith(os.path.realpath(root)), om.__file__
C = {}
def add(k, n=1): C[k] = C.get(k, 0) + n
def scalar(f):
    if f is None or getattr(f, "_cnt", 0): return f
    def g(*a, **k):
        add("obj_evals"); return f(*a, **k)
    g._cnt = 1; return g
def batch(f):
    if f is None or getattr(f, "_cnt", 0): return f
    def g(x, *a, **k):
        add("batch_calls"); add("batch_rows", int(np.shape(x)[0])); return f(x, *a, **k)
    g._cnt = 1; return g
_ms, _run, _min = om._multi_start_minimize, om._lbfgsb_run, om._scoped_minimize
def ms(objective, *a, **k):
    if len(a) > 4:
        a = list(a); a[4] = batch(a[4])
    elif "batch_objective" in k: k["batch_objective"] = batch(k["batch_objective"])
    add("multi_starts")
    return _ms(scalar(objective), *a, **k)
IN = []
def run(objective, batch_objective, *a, **k):
    # inside a multi-start the scalar is `memoized` over an already counted objective
    return _run(objective if getattr(batch_objective, "_cnt", 0) else scalar(objective), batch(batch_objective), *a, **k)
def mn(*a, **k):
    r = _min(*a, **k)
    add("solves"); add("nfev", int(r.nfev)); add("nit", int(r.nit)); return r
if not CALLS:
    om._multi_start_minimize, om._lbfgsb_run = ms, run
    stress.SolverWork._wrapped = staticmethod(mn)
rows, specs = {}, {}
for combo in stress.sweep_combinations()[SHARD::NSHARD]:
    combo = dict(combo); label = combo.pop("label"); specs[label] = repr(sorted(combo.items()))
    if "building" in combo: specs[label] += repr(stress.BUILDINGS[combo["building"]])
    C.clear()
    if CALLS:
        box = {}
        _, got = stress.production_calls(lambda: box.update(r=stress.build_case(**combo)), os.path.dirname(om.__file__))
        rows[label] = got
        continue
    r = stress.build_case(**combo); res = r["result"]
    rows[label] = dict(C, sim_steps=int(r["solver_simulate_steps"]), objective=repr(float(res.objective_value)),
        plan=hashlib.sha256(np.asarray(res.power_schedule, float).tobytes()).hexdigest()[:12] if hasattr(res, "power_schedule") else "")
json.dump({"specs": specs, "rows": rows}, open(out, "w"), indent=1, sort_keys=True)
