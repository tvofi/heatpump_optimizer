"""Reviewer's mutants on the merged resolutions of #4857 and #4842 (private copies; null first)."""
import subprocess, shutil, os, re
C="custom_components/heatpump_optimizer/"
M=[("h4842","null",None,None,None,"tests/wood_advisor.py"),
("h4842","wood night UTC compare back to local wall time",C+"wood_fuel.py","if utc_instant(when) < utc_instant(now) or utc_instant(when) >= utc_instant(horizon_end):","if when.replace(tzinfo=None) < now.replace(tzinfo=None) or when.replace(tzinfo=None) >= horizon_end.replace(tzinfo=None):","tests/wood_advisor.py"),
("h4842","wood night None price read as free",C+"wood_fuel.py","        pump = pump_costs[i]\n        if pump is None:\n            continue\n","        pump = pump_costs[i] or 0.0\n","tests/wood_advisor.py"),
("h4857","null",None,None,None,"tests/manual_plan.py"),
("h4857","comparable_ts/instant import lost",C+"manual_plan.py","from .drift import comparable_ts, stored_instant, ","from .drift import stored_instant, ","tests/manual_plan.py"),
("h4857","fixed_duty: comfort reads as boost",C+"pump_arbiter.py","return manual_plan.fixed_duty(inp.mode, inp.action)","return 'both'","tests/manual_plan.py")]
for t,n,f,a,b,cmd in M:
    d="<tree>/mutd"; shutil.rmtree(d,ignore_errors=True); shutil.copytree(f"<tree>/{t}",d,symlinks=True,ignore=shutil.ignore_patterns("node_modules","__pycache__"))
    if a:
        s=open(f"{d}/{f}").read(); assert s.count(a)==1,(n,s.count(a)); open(f"{d}/{f}","w").write(s.replace(a,b))
    r=subprocess.run(["python3",cmd],cwd=d,env=dict(os.environ,PYTHONPATH="tests/hastub:tests"),capture_output=True,text=True)
    o=(r.stdout+r.stderr).splitlines(); fl=[l.strip()[:160] for l in o if l.strip().startswith("FAIL")]
    print(f"{t} {n}: {'KILLED' if r.returncode else 'PASSES'} rc={r.returncode} {cmd} | "+(" || ".join(fl[:3]) or (o[-1][:160] if o else "")),flush=True); shutil.rmtree(d)
