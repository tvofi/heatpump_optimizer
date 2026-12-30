"""Writes tests/stress_rows.py in the tree in cwd: tests/stress.py unchanged but for one ROW line per scenario of the sweep."""
import re, ast
s = open("tests/stress.py").read(); m = list(re.finditer(r"^( +)run = build_case\(\*\*combo\)\n", s, re.M)); assert len(m) == 1
i = m[0].group(1)
row = '''_r = run["result"]
print("ROW " + json.dumps(dict(name=str(label), evals=run["solver_evals"], calls=run["solver_calls"], simulate=run["solver_simulate_steps"], cpu_ms=run["solve_cpu_ms"], objective=float(_r.objective_value), breach=float(_r.dhw_breach_cost), status=_r.status, space=np.asarray(_r.power_schedule).round(9).tolist(), dhw=np.asarray(_r.dhw_power_schedule if _r.dhw_power_schedule is not None else []).round(9).tolist())), flush=True)
'''
s = s[:m[0].end()] + "".join(i + l + "\n" for l in row.splitlines()) + s[m[0].end():]
ast.parse(s); open("tests/stress_rows.py", "w").write(s)
