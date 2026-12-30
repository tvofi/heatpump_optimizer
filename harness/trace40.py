"""trace40.py SEED: every hot-water build of the solve of one house: K missed before and after hold_to_the_hour, and what the solve ships. cwd = tree."""
import sys,os,runpy
sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp
rb=dp.DhwPlanner._build_dhw_requirements; hold=dc.hold_to_the_hour
def h(plan,walk,need,ceiling,*a):
    out=hold(plan,walk,need,ceiling,*a); g=lambda p: np.maximum(need-np.asarray(walk(p))[1:],0.)
    print(f"  hold: short {g(plan).sum():.3f} -> {g(out).sum():.3f} kWh-steps {plan.sum():.2f} -> {out.sum():.2f} changed steps {np.flatnonzero(np.abs(plan-out)>1e-9).tolist()}"); return out
dc.hold_to_the_hour=h
def b(self,hh,**k):
    r=rb(self,hh,**k); print("build:",{x:(np.round(v,3).tolist() if isinstance(v,np.ndarray) and v.size<4 else type(v).__name__) for x,v in k.items() if v is not None},"plan sum",round(float(np.sum(r[0].schedule)),3)); return r
dp.DhwPlanner._build_dhw_requirements=b
os.environ.update(MODE="hot",ONLY=sys.argv[1]); sys.argv=["s","0","1"]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"solves.py"),run_name="__main__")
