import sys, runpy, os
sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
import d3memo as D
import heatpump_optimizer.optimizer as O, heatpump_optimizer.valve_store as V
def named():
    d=dict(vars(V))
    for c in list(d.values()):
        if isinstance(c,type) and c.__module__==V.__name__:
            for a,b in vars(c).items(): d[c.__name__+"."+a]=b
    return d
A=named(); real=O.HeatPumpOptimizer.optimize; n=[0]
def opt(self,**kw):
    n[0]+=1
    for t in ("before","after"):
        b=named(); print("DIFF",t,n[0],[(k,repr(A.get(k))[:50],repr(b[k])[:50]) for k in b if A.get(k) is not b[k]], D.STATS)
        if t=="before": r=real(self,**kw)
    if n[0]>1: sys.exit()
    return r
O.HeatPumpOptimizer.optimize=opt
runpy.run_path("tests/"+sys.argv[1],run_name="__main__")
