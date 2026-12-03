import subprocess, os
W="/root/wt"; P=W+"/custom_components/heatpump_optimizer/"
M=[
 ("heat_energy.py:302 GUARD_OFF","heat_energy.py","    if space_net_kw is None or tap_kw_th is None:\n        return None","    if False:\n        return None","tests/features_inputs.py"),
 ("heat_energy.py:306 CMP_BOUND","heat_energy.py","if outflow_kwh_th > 0.0 else None","if outflow_kwh_th >= 0.0 else None","tests/features_inputs.py"),
 ("heat_energy.py:306 RETURN_DEL","heat_energy.py","    return tap_kwh_th / outflow_kwh_th if outflow_kwh_th > 0.0 else None\n","    pass\n","tests/features_inputs.py"),
 ("optimizer.py:6771 GUARD_OFF","optimizer.py","        if result.combi_dhw_fraction is not None:\n","        if False:\n","tests/features_inputs.py"),
 ("optimizer.py:6776 GUARD_OFF","optimizer.py",'        if (dhw_target := result.predictive_info.get("dhw_target_temperature")) is not None:\n','        if False:\n',"tests/guard_pins.py"),
]
for name,f,a,b,drv in M:
    path=P+f; s=open(path).read(); n=s.count(a)
    if n!=1: print(f"{name}: NOT APPLIED (count {n})",flush=True); continue
    open(path,"w").write(s.replace(a,b))
    try:
        r=subprocess.run(["python3",drv],cwd=W,env=dict(os.environ,PYTHONPATH="tests/hastub"),capture_output=True,text=True,timeout=900)
        t=r.stdout+r.stderr
        fl=[l.strip() for l in t.splitlines() if l.strip().startswith("FAIL") or "Error" in l or "FAILED" in l][:2]
        print(f"{name} via {drv}: {'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode} :: {' | '.join(fl)[:300]}",flush=True)
    finally:
        open(path,"w").write(s)
r=subprocess.run(["git","status","--short"],cwd=W,capture_output=True,text=True); print("tree clean" if not r.stdout.strip() else "DIRTY "+r.stdout)
