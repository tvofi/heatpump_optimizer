s=open("tests/stress.py").read(); k="    run = build_case(**combo)\n"
print("sites",s.count(k)); assert s.count(k)==1
s=s.replace(k,k+'''    _r = run["result"]
    print("ROW " + json.dumps(dict(name=str(combo.get("label") or combo), evals=run["solver_evals"], calls=run["solver_calls"], simulate=run["solver_simulate_steps"], cpu_ms=run["solve_cpu_ms"],
          objective=float(_r.objective_value), breach=float(_r.dhw_breach_cost), status=_r.status, space=np.asarray(_r.power_schedule).round(9).tolist(),
          dhw=np.asarray(_r.dhw_power_schedule if _r.dhw_power_schedule is not None else []).round(9).tolist())), flush=True)
''')
open("tests/stress_rows.py","w").write(s)
