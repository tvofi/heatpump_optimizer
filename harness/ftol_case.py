"""tests/optimality.py's stop-rule check (line 397) alone: production ftol against 1e-3, and per start what it reaches.
From a tree's root: python3 ftol_case.py [price ...]. Takes the file's own imports and functions, none of its checks."""
import ast, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "1")
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
src = open("tests/optimality.py").read(); keep = []
for node in ast.parse(src).body:
    if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef)) or (isinstance(node, ast.Expr) and "sys.path" in ast.unparse(node)) or (isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) in ("N",)):
        keep.append(node)
g = {"__file__": os.path.abspath("tests/optimality.py"), "__name__": "x"}
exec(compile(ast.Module(keep, []), "tests/optimality.py", "exec"), g)
import numpy as np
from heatpump_optimizer import optimizer as o
real, ms = o._scoped_minimize, o._multi_start_minimize
count = [0]; loose = [False]; verbose = os.environ.get("V")
def scoped(*a, **k):
    if loose[0]:
        k["options"] = {**(k.get("options") or {}), "ftol": 1e-3}
    r = real(*a, **k); count[0] += int(getattr(r, "nfev", 0) or 0) + int(getattr(r, "njev", 0) or 0); return r
o._scoped_minimize = scoped
lr = o._Descents.run
def run(self, x0):
    r = lr(self, x0)
    if verbose: print("   start", "%.4f" % self.objective(x0, *self.scope[1]), "mean", round(float(np.mean(x0)), 3), "-> end %.6f" % self.objective(r.x, *self.scope[1]))
    return r
o._Descents.run = run
for price in sys.argv[1:] or ["winter_moderate"]:
    got = []
    for arm in (False, True):
        loose[0] = arm; count[0] = 0
        op, m, pr, ot, wi, ra, so, st, start = g["_dhw_setup"](True, price=price)
        if verbose: print("  arm", "1e-3" if arm else "1e-6")
        r = op.optimize(inputs=g["solve_inputs"](initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start))
        got.append((float(r.objective_value), float(r.dhw_breach_cost), count[0]))
    a, b = got
    print(f"{price}: ftol 1e-6 {a[0]:.6f} breach {a[1]:.3f} evals {a[2]} | 1e-3 {b[0]:.6f} breach {b[1]:.3f} evals {b[2]} | gap {100*(b[0]-a[0])/b[0]:.3f} % need 1.03 {'PASS' if a[0] <= b[0]*(1-0.0103) and a[1] <= b[1]+1e-6 else 'FAIL'}", flush=True)
