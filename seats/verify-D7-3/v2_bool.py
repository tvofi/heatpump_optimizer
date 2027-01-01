"""V2 (own) for D7-s3-78 and 79. (a) AST census of isinstance(x,(int,float)) whose enclosing function never mentions bool for that
name; (b) a JSON store round trip carrying `true`, through the public from_dict of the tariff tracker and DrawStats;
(c) VirtualBattery with each numeric field NaN. Run from the tree root: PYTHONPATH=tests/hastub python3 v2_bool.py"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys, ast, json, pathlib, importlib, inspect, dataclasses, traceback
sys.path[:0] = [".", "tests", "custom_components"]
n = []
for p in sorted(pathlib.Path("custom_components/heatpump_optimizer").rglob("*.py")):
    t = ast.parse(p.read_text()); par = {c: q for q in ast.walk(t) for c in ast.iter_child_nodes(q)}
    for c in ast.walk(t):
        if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "isinstance" and isinstance(c.args[1], ast.Tuple) and {getattr(e, "id", "") for e in c.args[1].elts} == {"int", "float"}:
            q = c
            while q in par and not isinstance(q, (ast.stmt,)): q = par[q]
            s = ast.unparse(q) if not isinstance(q, (ast.If, ast.For, ast.FunctionDef, ast.While)) else ast.unparse(getattr(q, "test", c))
            if "bool" not in s: n.append((p.name, c.lineno, ast.unparse(c.args[0])))
print("RESULT isinstance_without_bool_in_statement=%d" % len(n)); [print("  ", *x) for x in n]
M = lambda m: importlib.import_module("heatpump_optimizer." + m)
T, D, B = M("tariff"), M("dhw_draws"), M("battery")
def go(name, f):
    try: print("  ", name, f())
    except Exception as e: print("  ", name, "raised", type(e).__name__, e)
for w in ([3.5, 2.0], [True, 2.0]):
    go("peaks %s ->" % w, lambda: T._stored_peaks(json.loads(json.dumps(w)), ["2026-01-01", "2026-01-02"]))
for w in ([1.2], [True]):
    go("draws %s ->" % w, lambda: D.DrawStats.from_dict(json.loads(json.dumps({"reservoirs": {"w1": w}}))).reservoirs)
S = B.StorageComponent; fs = dataclasses.fields(S); print("   component fields", [(f.name, str(f.type)) for f in fs])
base = {f.name: {"name": "tank", "key": "tank"}.get(f.name, 1.0) for f in fs}
for f in fs:
    if "str" in str(f.type): base[f.name] = "tank"
base.update({k: v for k, v in dict(capacity_kwh_per_c=0.2, min_temp=20.0, max_temp=50.0, temperature=40.0, current_temp=40.0, loss_kw_per_c=0.005).items() if k in base})
mk = lambda **o: B.VirtualBattery(components=[S(**dict(base, **o))], charge_power_kw=3.0, cop=3.0, charge_heat_per_cop_kw=3.0)
for k in [None] + [k for k, v in base.items() if isinstance(v, float)]:
    go("battery NaN in %s ->" % k, lambda: (lambda b: (b.stored_kwh, b.discharge_rate_kw, b.round_trip_efficiency()))(mk(**({k: float("nan")} if k else {}))))
