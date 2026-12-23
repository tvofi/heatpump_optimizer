"""Reviewer's mutants for #4871: exact-text edits in a private copy of the head. argv: index | list"""
import sys, subprocess, shutil, os, re
SRC="<tree>/n4871"; F="custom_components/heatpump_optimizer/optimizer.py"; T="custom_components/heatpump_optimizer/thermal_model.py"
BLK=["<seat>/ev/bin/plan_r12.py"]
P=["<seat>/ev/bin/plan_r12.py"]
M=[("null",F,None,None,P),
("one-zone ceiling L1 dropped",F,"            + row_sums(overshoot) * _COMFORT_FLOOR_L1\n","",BLK),
("one-zone ceiling quadratic back to 5",F,"+ row_sums(overshoot ** 2) * 10.0","+ row_sums(overshoot ** 2) * 5.0",BLK),
("two-zone ceiling L1 dropped",F,"                + row_sums(overshoot_u) + row_sums(overshoot_l)\n","",BLK),
("two-zone lower ceiling quadratic back to 5",F,"+ row_sums(overshoot_l ** 2) * 10.0","+ row_sums(overshoot_l ** 2) * 5.0",P),
("valve gate dropped",F,"            and self.model.params.valve_write_configured\n","",P),
("valve flag always true",T,"bool(config.get(const.CONF_MIXING_VALVE_WRITE_ENTITY))","True",P),
("memo never hits",F,"if memo is not None and key in memo:","if False:",P),
("memo key without the descent",F,"key = (descent, tuple(bounds)","key = (tuple(bounds)",P),
("memo key without the starts",F,"dhw_plan.tobytes(), tuple(x.tobytes() for x in starts))","dhw_plan.tobytes())",P),
("memo shared across combi flux",F,"memos.setdefault(None if exo is None else exo.tobytes(), {})","memos.setdefault(None, {})",P),
("received draw loses the hot water",F,"combined if received is space else _plus_term(received, dhw)","combined if received is space else received",P),
("one-zone 0.35x reference start dropped",F,"        ranked(ref_kwh * _LOW_ENERGY_START_FRACTION),\n","",["tests/optimality.py"]),
("spare null",F,None,None,P),
("null-block",F,None,None,BLK)]
i=int(sys.argv[1]); n,f,a,b,cmd=M[i]; d=f"<tree>/mut{i}"
shutil.rmtree(d,ignore_errors=True); [shutil.copytree(f"{SRC}/{x}",f"{d}/{x}",ignore=shutil.ignore_patterns("node_modules","__pycache__","mutation_ledger"),symlinks=True) for x in ("custom_components","tests")]
if a:
    s=open(f"{d}/{f}").read(); assert s.count(a)==1,(n,s.count(a)); open(f"{d}/{f}","w").write(s.replace(a,b))
e=dict(os.environ,PYTHONPATH="tests/hastub:tests",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
r=subprocess.run(["python3",*cmd],cwd=d,env=e,capture_output=True,text=True); out=r.stdout+r.stderr
fails=[l.strip()[:170] for l in out.splitlines() if re.match(r"\s*(FAIL|✗|not ok)",l)]
print(f"[{i}] {n}: {'KILLED' if r.returncode else 'PASSES'} rc={r.returncode} by {cmd[0]} | "+" || ".join(fails[:4])+("" if r.returncode==0 or fails else " | "+out[-300:].replace("\n"," ")),flush=True)
shutil.rmtree(d)
