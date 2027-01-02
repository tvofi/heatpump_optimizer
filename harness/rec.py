"""rec.py KIND ASKS: the builder's asks on a kind (his or houses.py's), with every signal behind `sure` and a probe beside the end of each search."""
import json, os, sys
for n in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[n]="1"
T=os.environ["TREE"]; os.chdir(T); sys.path[:0]=[f"{T}/tests/hastub",f"{T}/custom_components",f"{T}/tests",f"{T}/dev/audit/harnesses",os.path.dirname(__file__)]
import numpy as np, r13_quick_solve as q
from dataclasses import replace
from heatpump_optimizer import optimizer as om, plan_in_hand as ph
from houses import H
for k,v in H.items(): q.PLAIN[k]=v
kind,asks=sys.argv[1],sys.argv[2].split(",")
S={}; real=om._multi_start_minimize; rs=om.sure
def msm(objective,starts,bounds,*a,**m):
    r=real(objective,starts,bounds,*a,**m); bo=m.get("batch_objective")
    lo,hi=np.asarray(bounds,float).T; x=np.asarray(r.x,float)
    rows=[np.clip(x*f,lo,hi) for f in (.5,.7,.85,.93,1.07,1.15)]+[np.clip(x-d,lo,hi) for d in (.1,.3)]+[np.clip(np.roll(x,s),lo,hi) for s in (1,-1)]
    try:
        v=objective; sc=[float(objective(y)) if not isinstance(objective(y),tuple) else float(objective(y)[0]) for y in rows]
        base=objective(x); base=float(base[0] if isinstance(base,tuple) else base)
        S.setdefault("probe",[]).append([base,min(sc),int(np.argmin(sc))])
    except Exception as e: S.setdefault("perr",[]).append(repr(e)[:120])
    return r
def sure(plan,heating,coldest,short_k,searches):
    s=list(map(list,searches)); n=len(plan.coldest)
    S.update(was=float(np.sum(plan.heating[:n])),now=float(np.sum(heating[:n])),droom=float(np.min(coldest[:n])-np.min(plan.coldest)),short=short_k,searches=s)
    return rs(plan,heating,coldest,short_k,searches)
om._multi_start_minimize=msm; om.sure=sure
opt,inp=q.asked(kind,"same"); today,row=q.solved(opt,inp); plan=ph.PlanInHand.of(today,opt.model.params)
print(json.dumps({"kind":kind,"ask":"same","how":"whole",**row}),flush=True)
for a in asks:
    rows={}
    for how in ("whole","quick"):
        job=q.asked(kind,a)
        if job is None: break
        S.clear(); p,r=q.solved(job[0],replace(job[1],plan=plan,quick=how=="quick"))
        rows[how]=r; print(json.dumps({"kind":kind,"ask":a,"how":how,**r,"status":p.status,"pmin":job[0].config.min_temp,"target":job[0].config.target_temp,**S}),flush=True)
