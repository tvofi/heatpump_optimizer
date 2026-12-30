"""tests/features_plan.py's equal-groups case on the cold day: one zone against 2 and 8 equal groups, with and without hot water (its limit: 1.8 % dearer)."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
import ast
import numpy as np
src = open("tests/features_plan.py").read(); body = ast.parse(src).body
want = {"_nz_opt", "_nz_solve", "_nz_cut"}; g = {"__name__": "x", "__file__": os.path.abspath("tests/features_plan.py")}
names = {}
for n in body:
    if isinstance(n, (ast.Import, ast.ImportFrom)):
        try: exec(compile(ast.Module([n], []), "f", "exec"), g)
        except Exception: pass
from heatpump_optimizer import optimizer as o
def need(name, seen=set()):
    if name in seen: return
    seen.add(name)
    for n in body:
        own = isinstance(n, ast.FunctionDef) and n.name == name or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)
        if own and (name not in g):
            for x in ast.walk(n):
                if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load) and x.id != name and x.id not in g and x.id not in dir(__builtins__): need(x.id)
            exec(compile(ast.Module([n], []), "f", "exec"), g); return
for w in want: need(w)
n0 = [0]; real = o._scoped_minimize
def scoped(*a, **k):
    r = real(*a, **k); n0[0] += int(getattr(r, "nfev", 0) or 0) + int(getattr(r, "njev", 0) or 0); return r
o._scoped_minimize = scoped
c = {}; e = {}
for k, dhw in ((1, False), (2, False), (8, False), (1, True), (8, True)):
    n0[0] = 0; c[k, dhw] = g["_nz_solve"](g["_nz_opt"](g["_nz_cut"](k), dhw=dhw), n=96, out=-18.0).objective_value; e[k, dhw] = n0[0]
print(" ".join("K=%d%s %.3f (%+.2f%%, %d ev)" % (k, " hot water" if d else "", v, 100 * (v / c[1, d] - 1), e[k, d]) for (k, d), v in c.items()))
