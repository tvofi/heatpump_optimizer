"""prof.py <tree> <case>: where the prototype's walk spends a two-tank solve: steps free with a fixed share, free with a share per sub-step, asked; and how often a bound bound."""
import os,sys,time
src=open(os.path.expanduser("harness/mysolve.py")).read().replace("t,w=time.process_time(),time.time(); r=b[","_tap(); t,w=time.process_time(),time.time(); r=b[")
from collections import Counter
C=Counter(); T=Counter()
def _tap():
    from heatpump_optimizer import zone_physics as z
    W=z._ValvedWalk; f,a,bd=W.free,W.asked,W.bound_at; clk=time.perf_counter
    def free(s,at,i,h):
        t=clk(); f(s,at,i,h); k="free-split" if s.plan.two_tank and s.shares[at] is None else "free-fixed"; C[k]+=1; T[k]+=clk()-t
    def asked(s,*x):
        t=clk(); r=a(s,*x); k="asked-bound" if r else "asked-clear"; C[k]+=1; T[k]+=clk()-t
        C["wood_ref"]+=any(np.any(v>0) for v in s.wood_refused.values()); C["ref"]+=any(np.any(v>0) for v in s.refused.values()); return r
    def bound(s,*x):
        t=clk(); r=bd(s,*x); C["check-hit" if r is not None else "check-clear"]+=1; T["check"]+=clk()-t; return r
    W.free,W.asked,W.bound_at=free,asked,bound
import json
sys.argv.append("/dev/null"); exec(compile(src,"mysolve","exec"))
print(json.dumps({"n":dict(C),"s":{k:round(v,2) for k,v in T.items()}}))
