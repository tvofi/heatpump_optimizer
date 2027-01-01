"""Reviewer's own: kelvin-hours and depth under the floor in force, one euro home before and after the update."""
import sys; sys.argv=["x","0/99"]; import os
src=open(os.path.join(os.path.dirname(__file__),"own.py")).read().split("i,n=map")[0]; exec(src)
from heatpump_optimizer import optimizer as O
import golden as G
keep=[]; orig=O.HeatPumpOptimizer.optimize
def opt(self,*,inputs):
    r=orig(self,inputs=inputs); n=len(r.power_schedule); ck=O._step_clock(S,n,self.config.dt_hours)
    lo=np.asarray(self._build_comfort_bounds(ck[1],n,None,None,ck[0])[1],float); lo=lo if lo.ndim==1 else lo[0]
    tr=[r.upper_temp_trajectory,r.lower_temp_trajectory] if self.model.params.several_zones else [r.room_temp_trajectory]
    a=np.array(tr,float)[:,1:n+1]; keep.append((np.maximum(0,lo-a).sum(1).max()*self.config.dt_hours,(lo-a).max(),lo.min(),lo.max())); return r
O.HeatPumpOptimizer.optimize=opt; HeatPumpOptimizer.optimize=opt
for name in ("stock","leaky","two zone","dear x4","flat"):
    for a,k,lv in (("EUR before",EUR,1),("EUR after",EUR,EUR),("SEK",1,1)):
        run(H[name],k,lv,5); b=keep[-1]; print(f"{name:9s} {a:11s} under the floor {b[0]:5.2f} K h, deepest {b[1]:+.2f} K, floor {b[2]:.1f}..{b[3]:.1f}",flush=True)
