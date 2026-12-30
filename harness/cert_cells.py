"""The hot-water cells of tests/optimality.py's certificate, solved by the tree in cwd: status, objective, breach, evaluations."""
import ast, sys, json
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
src = open("tests/optimality.py").read(); tree = ast.parse(src)
stop = next(i for i, n in enumerate(tree.body) if isinstance(n, ast.FunctionDef) and n.name == "_cert_inputs")
keep = [n for n in tree.body[:stop + 1] if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef)) or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("_kb_start",))
        or (isinstance(n, ast.Expr) and "sys.path" in (ast.get_source_segment(src, n) or ""))]
ns = {"__file__": "tests/optimality.py", "__name__": "cells"}; exec(compile(ast.Module(keep, []), "optimality", "exec"), ns)
import numpy as np
for tz in (False, True):
    for pp, wp in (("winter_narrow", "shoulder"), ("winter_moderate", "winter_cold"), ("winter_extreme", "winter_cold"), ("winter_typical", "winter_cold"), ("summer_negative", "shoulder"), ("shoulder", "winter_cold")):
        o, m, pr, ot, wi, ra, so, st = ns["_cert_inputs"](tz, pp, wp, dhw=True)
        from profiles import solve_inputs
        r = o.optimize(inputs=solve_inputs(initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=ns["_kb_start"]))
        d = np.asarray(r.dhw_power_schedule)
        print(json.dumps(dict(cell=f"{'two' if tz else 'one'}|{pp}|{wp}", objective=round(float(r.objective_value), 4), breach=round(float(r.dhw_breach_cost), 2), cost=round(float(r.predicted_cost), 3), dhw={int(i): round(float(d[i]), 2) for i in np.flatnonzero(d > 1e-6)})), flush=True)
