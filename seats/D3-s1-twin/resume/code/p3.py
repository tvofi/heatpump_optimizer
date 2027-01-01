import sys, runpy
sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
import heatpump_optimizer.optimizer as O, heatpump_optimizer.valve_store as V
def snap():
    d={k:v for k,v in vars(V).items()}
    for c in list(d.values()):
        if isinstance(c,type) and c.__module__==V.__name__:
            for a,b in vars(c).items(): d[c.__name__+"."+a]=b
    return d
A=None; real=O.HeatPumpOptimizer.optimize; n=[0]
def opt(self,**kw):
    global A; a=A=A or snap(); r=real(self,**kw); b=snap(); n[0]+=1
    print("DIFF",[(k,repr(a.get(k))[:50],repr(b[k])[:50]) for k in b if a.get(k) is not b[k]])
    if n[0]>1: sys.exit()
    return r
O.HeatPumpOptimizer.optimize=opt
runpy.run_path("tests/"+sys.argv[1],run_name="__main__")
