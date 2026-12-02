import sys, numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
import r11_honest_starts_runs as h
om=h.om
flags=[]
real=om.HeatPumpOptimizer._optimize_with_dhw
def owd(self,hh,pl):
    flags.append(getattr(hh,"branch_descents",None)); return real(self,hh,pl)
om.HeatPumpOptimizer._optimize_with_dhw=owd
obj=[]
ro=om.HeatPumpOptimizer.optimize
def opz(self,*a,**k):
    r=ro(self,*a,**k); obj.append(float(r.objective_value)); return r
om.HeatPumpOptimizer.optimize=opz
om.HeatPumpOptimizer._build_space_power_caps=lambda self,n,*a: (False, np.full(n,5.5), None)
for name,clamp,pmin in [i for i in h.INSTALLS if i[0] in ("duty-cycle","modulating clamped")]:
    flags.clear(); obj.clear()
    r=h._switch_solve(clamp,pmin,h.PAIR,"both",30,-2.0)
    ob=[getattr(x,"objective_value",None) for x in (r if isinstance(r,tuple) else (r,))]
    print(name, "published objective", obj, "flags", flags)
