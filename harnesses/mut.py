"""mut.py: each case = a fresh export of the head, one exact line replaced, one test script run. 4 workers."""
import subprocess, sys, os, re, shutil, time
from concurrent.futures import ThreadPoolExecutor
H="d8512edaa3f76a0deb2d0f4517448ffc1d2e64c0"; B="19c40b7126bc0add9fa9bcfa375561e59991ea34"
REPO=os.environ["REPO"]; W=os.path.expanduser("~/rev/w"); L=os.path.expanduser("~/rev/log")
C="custom_components/heatpump_optimizer/"
FI="tests/features_inputs.py"; GP="tests/guard_pins.py"; FA="tests/features_actuation.py"
FL="        if not 0.0 <= reading.value <= INPUT_FLOW_MAX_KG_S:"
PK="    return kw <= INPUT_POWER_MAX_KW.get(key, math.inf)"
PW="        if reading.value is not None and not plausible_kw(key, reading.value):"
i=C+"inputs.py"
cases=[ # name, rev, file, old, new, script
("base-FI",H,None,"","",FI),("base-GP",H,None,"","",GP),("base-FA",H,None,"","",FA),("base-FI-oldtests",B,None,"","",FI),
("flow-lower-bound",H,i,FL,FL.replace("0.0 <=","0.0 <"),FI),
("flow-upper-bound",H,i,FL,FL.replace("<= INPUT","< INPUT"),FI),
("plausible-bound",H,i,PK,PK.replace("<=","<"),FI),
("flow-lower-bound@old",B,i,FL,FL.replace("0.0 <=","0.0 <"),FI),
("flow-upper-bound@old",B,i,FL,FL.replace("<= INPUT","< INPUT"),FI),
("plausible-bound@old",B,i,PK,PK.replace("<=","<"),FI),
("flow-guard-off",H,i,FL,"        if False:",FI),
("power-boolop",H,i,PW,PW.replace("None and","None or"),FI),
("power-guard-off",H,i,PW,"        if False:",FI),
("power-return-del",H,i,PW+"\n            reading.value = None\n            _set_problem(reading, \"implausible\")\n        return reading",PW+"\n            reading.value = None\n            _set_problem(reading, \"implausible\")\n        pass",FI),
("plausible-return-del",H,i,PK,"    pass",GP),
("state-power-return-del",H,i,"        return kw if kw is None or plausible_kw(key, kw) else None","        pass",GP),
("weekly-return-del",H,C+"dhw_schedule.py","    return [_normalize(day + every_day) for day in weekly]","    pass",GP),
("target-guard-off",H,C+"coordinator.py","        if finite_float(temperature) is None:  # \"nan\" passes HA's min/max test","        if False:  # \"nan\" passes HA's min/max test",FA),
("UNRELATED flow-min-bound",H,i,"        elif min_kg_s is not None and reading.value < min_kg_s:","        elif min_kg_s is not None and reading.value <= min_kg_s:",FI),
]
def run(c):
    n,rev,f,old,new,s=c; slug=re.sub(r"\W+","-",n); d=f"{W}/{slug}"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    subprocess.run(f"git -C {REPO} archive {rev} | tar x -C {d}",shell=True,check=True)
    if f:
        t=open(f"{d}/{f}").read(); k=t.count(old)
        if k!=1: return f"{n:28} SETUP-ERROR old line found {k} times"
        open(f"{d}/{f}","w").write(t.replace(old,new))
    t0=time.time(); p=subprocess.run([sys.executable,s],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub","OPENBLAS_NUM_THREADS":"1"},capture_output=True,text=True,timeout=1500)
    out=p.stdout+p.stderr; open(f"{L}/{slug}.log","w").write(out); shutil.rmtree(d)
    fails=[l.strip()[:150] for l in out.splitlines() if re.match(r"\s*(FAIL|not ok|✗|\[FAIL)",l)]
    return f"{n:28} {s} rc={p.returncode} {time.time()-t0:.0f}s fails={len(fails)}\n"+"".join(f"      {x}\n" for x in fails[:12])
os.makedirs(L,exist_ok=True)
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(run,cases): print(r,flush=True)
