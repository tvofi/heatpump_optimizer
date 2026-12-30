"""survivors.py <head> <scratch>: what two surviving mutants do. The shortcut that ignores the step's end; a stop shorter than a cycle seen only through loop_still."""
import sys; T=sys.argv[1]; sys.path[:0]=[T+"/custom_components",T+"/tests/hastub"]
from heatpump_optimizer import valve_store as vs
for tank in (38.5,40.):
    s,r=vs._step_series_lift([(8.,22.)],38.,tank,22.,0.,.05,.58,.25,vs.SourceStep(12.,None,5.),15.)
    print(f"tank {tank} over a lift of 38, 500 L, 15 min, 8 kW drawn: store {float(s[0]):.2f}, source {float(r[0]):.2f} kW")
c=vs.ValveCurveShift()
c.observe(49.,50.,(20.,),21.,40.,mode="manual",max_flow_c=65.,now_h=0.)
for h in (.5,1.,1.5,2.,2.5): c.observe(49.,50.,(20.,),21.,45.,mode="manual",max_flow_c=65.,now_h=h)
print("open valve, curve now 45 (bound +4), first seen +9 at 0 h; shift at 2.5 h:",c.current(2.5))
