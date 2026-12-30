"""tests/optimality.py's certificate for chosen cells: gap of the shipped plan, and the evaluations of the production solve. python3 cert_cells.py [dhw|space]"""
import ast, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "1")
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
keep = []
for node in ast.parse(open("tests/optimality.py").read()).body:
    if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef)): keep.append(node)
    elif isinstance(node, (ast.Assign, ast.AnnAssign)):
        names = [ast.unparse(t) for t in (node.targets if isinstance(node, ast.Assign) else [node.target])]
        if all(n in ("N", "DT") or n.startswith("_CERT") or n == "_kb_start" for n in names): keep.append(node)
g = {"__file__": os.path.abspath("tests/optimality.py"), "__name__": "x"}
exec(compile(ast.Module(keep, []), "tests/optimality.py", "exec"), g)
import numpy as np
from unittest import mock
from heatpump_optimizer import optimizer as o
g.setdefault("_kb_mod", o); g.setdefault("_kb_mock", mock)
real = o._scoped_minimize; n = [0]
def scoped(*a, **k):
    r = real(*a, **k); n[0] += int(getattr(r, "nfev", 0) or 0) + int(getattr(r, "njev", 0) or 0); return r
o._scoped_minimize = scoped
dhw = (sys.argv[1:] or ["dhw"])[0] == "dhw"
for tz, pp, wp in g["_CERT_DHW_CELLS" if dhw else "_CERT_CELLS"]:
    if not tz: continue
    O, m, pr, ot, wi, ra, so, st = g["_cert_inputs"](tz, pp, wp, dhw=dhw); n[0] = 0
    r, cap = g["_cert_capture"](O, pr, ot, wi, ra, so, st); evals = n[0]
    ub = np.array(cap["bounds"], float)[:, 1]
    f0, gp, gl = g["_cert_gaps"](r, cap, pr, ub, f"two|{pp}|{wp}", dhw=dhw)
    print(f"{'dhw|' if dhw else ''}two|{pp}|{wp} shipped {f0:.4f} ladder {100*gl:+.4f}% polish {100*gp:+.4f}% evals {evals} solves {len(cap['candidates'])}")
