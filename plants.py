"""Reviewer's harness: an error planted where a part is lost, and what `sure` and `Work.lost` say. Run from the head's tree."""
import os,sys,logging
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
logging.disable(50); sys.path[:0]=["tests/hastub","custom_components","tests","dev/audit/harnesses"]
import numpy as np, r13_quick_solve as q
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from unittest import mock
from heatpump_optimizer import optimizer as om, plan_in_hand as ph, work
def caller(names,depth=2,deep=6):
    f=sys._getframe(depth)
    for _ in range(deep):
        if f is None: return None
        if f.f_code.co_name in names: return f.f_code.co_name
        f=f.f_back
class Plant:
    """Wraps om.<name>; raises (or breaks the scoring) at the calls `hit` says among those made below `by`."""
    def __init__(s,name,by,hit): s.name,s.by,s.hit,s.real,s.n,s.broke=name,by,hit,getattr(om,name),0,0
    def __call__(s,*a,**k):
        if s.by and not caller((s.by,)): return s.real(*a,**k)
        s.n+=1
        if not s.hit(s.n): return s.real(*a,**k)
        s.broke+=1
        if s.name=="ranked_starts":
            def bad(*_): raise ValueError("planted")
            return s.real(bad,a[1],bad if a[2] is not None else None)
        raise RuntimeError("planted")
PLANTS=[("polish","_lbfgsb_run","_lbfgsb_restart"),("no usable start","ranked_starts",None),("moved start","_moved_start",None),
        ("duty pass build","_dhw_build","_avoid_priced_switches"),("re-plan build","_dhw_build","_co_optimize")]
def one(job):
    kind,ask,asked=job; out=[]
    o,i=q.asked(kind,"same"); hand=ph.PlanInHand.of(o.optimize(inputs=i),o.model.params)
    def go(tag,p=None):
        got=q.asked(kind,ask)
        if got is None: return None
        o,i=got; i=replace(i,plan=hand,quick=True,asked=asked); m=[]; rb=work.begin
        def begin(*a,**k): m.append(rb(*a,**k)); return m[-1]
        with mock.patch.object(work,"begin",begin):
            if p:
                with mock.patch.object(om,p.name,(lambda *a,**k:p(*a,**k))): r=o.optimize(inputs=i)
            else: r=o.optimize(inputs=i)
        cold=float(min(min(t) for t in ph.room_tracks(r,o.model.params)))
        out.append((kind,ask,asked,tag,p.n if p else 0,p.broke if p else 0,r.status[:20],getattr(m[-1],"lost",None),r.sure,float(np.sum(r.power_schedule))*i_dt(i),float(r.objective_value),cold,float(np.sum(r.dhw_power_schedule or [0]))*i_dt(i)))
        return p.n if p else 0
    def i_dt(i): return 0.25
    if go("unbroken") is None: return out
    for tag,name,by in PLANTS:
        n=go("count "+tag,Plant(name,by,lambda n:False))
        if not n: continue
        for m in range(1,min(n,4)+1): go(f"{tag} {m} of {n}",Plant(name,by,lambda k,m=m:k==m))
        if n>1: go(f"{tag} all",Plant(name,by,lambda k:True))
    return out
KINDS=["one zone, radiators","two zones","two zones, radiators, pump on or off only","one zone, radiators, tank 200 l","one zone, tank 250 l, stops","two zones, a start costs","two zones, no hot water, heavy floor","one zone, tank 120 l, valve set by the plan"]
if __name__=="__main__":
    jobs=[(k,a,f) for k in KINDS for a,f in(("same",False),("warmer",True),("cooler",True),("much cooler",True))]
    hurt=wrong=0
    with ProcessPoolExecutor(int(os.environ.get("JOBS","3"))) as ex:
        for rows in ex.map(one,jobs):
            b=rows[0]
            for k,a,f,tag,n,br,st,lost,su,kwh,obj,cold,dhw in rows:
                w=br>0 and su is not False; hurt+=br>0; wrong+=w; moved=abs(kwh-b[9])>.005 or abs(dhw-b[12])>.005
                print(f"{'WRONG' if w else '     '}{'*' if w and moved else ' '} {k[:42]:42s} {a:11s} {tag:24s} n {n} broke {br} {st:20s} lost {lost} sure {su} kWh {kwh:.1f}/{b[9]:.1f} hw {dhw:.1f}/{b[12]:.1f} score {obj:.2f}/{b[10]:.2f} cold {cold:.2f}/{b[11]:.2f}",flush=True)
    print(f"RESULT hurt={hurt} called_sure={wrong}")
