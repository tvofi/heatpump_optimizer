"""Reviewer's harness: break or cut each part of a quick solve, then read `sure`. Run from the head's tree: python3 parts.py
One search (nth call of _multi_start_minimize), one descent of a search, the re-solve of a cap repair, the commit of runs, and budgets."""
import os,sys,logging
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
logging.disable(50); sys.path[:0]=["tests/hastub","custom_components","tests","dev/audit/harnesses"]
import numpy as np, r13_quick_solve as q
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from unittest import mock
from heatpump_optimizer import optimizer as om, plan_in_hand as ph

class Nth:
    """Raises in the calls `hit` says; counts all."""
    def __init__(s,real,hit): s.real,s.hit,s.n,s.broke=real,hit,0,0
    def __call__(s,*a,**k):
        s.n+=1
        if s.hit(s.n): s.broke+=1; raise RuntimeError("planted")
        return s.real(*a,**k)

def one(job):
    kind,ask,asked=job; out=[]
    o,i=q.asked(kind,"same"); hand=ph.PlanInHand.of(o.optimize(inputs=i),o.model.params)
    def go(tag,name=None,hit=None,budget=None):
        got=q.asked(kind,ask)
        if got is None: return
        o,i=got; i=replace(i,plan=hand,quick=True,asked=asked,limits=replace(i.limits,work_budget=budget) if budget else i.limits)
        if name:
            where,attr=(om._Descents,"run") if name=="run" else (om,name)
            n=Nth(getattr(where,attr),hit)
            with mock.patch.object(where,attr,(lambda self,*a,**k:n(self,*a,**k)) if name=="run" else n): r=o.optimize(inputs=i)
            calls,broke=n.n,n.broke
        else: r=o.optimize(inputs=i); calls=broke=0
        out.append((kind,ask,asked,tag,calls,broke,r.status[:22],dict(r.work_dropped),r.sure,float(np.sum(r.power_schedule))/4,r.work_spent))
        return r,calls
    base,_=go("unbroken")
    _,n=go("count searches","_multi_start_minimize",lambda n:False)
    for m in range(1,n+1): go(f"search {m} of {n} fails","_multi_start_minimize",lambda k,m=m:k==m)
    go("all searches fail","_multi_start_minimize",lambda k:True)
    _,n=go("count descents","run",lambda n:False)
    for m in range(1,min(n,4)+1): go(f"descent {m} of {n} fails","run",lambda k,m=m:k==m)
    go("all descents fail","run",lambda k:True)
    for share in (.02,.1,.3,.6,.9,1.2,2.): go(f"budget {share:g} of what it spends",budget=max(1.,base.work_spent*share/om.work.QUICK_SHARE))
    go("commit of runs fails","_best_runs",lambda k:True)
    return out

KINDS=["one zone, radiators","one zone, radiators, no hot water","one zone, floor","two zones, radiators, pump on or off only","one zone, radiators, tank 200 l","one zone, tank 120 l, valve set by the plan","two zones"]
if __name__=="__main__":
    jobs=[(k,a,f) for k in KINDS for a,f in(("same",False),("warmer",True),("much cooler",True))]
    bad=seen=0
    with ProcessPoolExecutor(int(os.environ.get("JOBS","2"))) as ex:
        for rows in ex.map(one,jobs):
            base=rows[0]
            for k,a,f,tag,c,b,st,dr,su,kwh,sp in rows:
                hurt=b>0 or bool(dr); seen+=hurt; wrong=hurt and su is not False; bad+=wrong
                print(f"{'WRONG' if wrong else '     '} {k[:42]:42s} {a:11s} asked {f!s:5s} {tag:34s} calls {c} broke {b} {st:22s} dropped {dr} sure {su} kWh {kwh:.1f} (unbroken {base[9]:.1f})",flush=True)
    print(f"RESULT hurt={seen} called_sure={bad}")
