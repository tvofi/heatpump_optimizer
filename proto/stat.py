import sys; tree=sys.argv[1]; cases=sys.argv[2:]; sys.argv=["x",tree,"-"]; sys.path.insert(0,__file__.rsplit("/",1)[0]); import solve,golden
from collections import Counter
from heatpump_optimizer import zone_physics as zp
for case in cases:
    c=Counter(); W=zp._ValvedWalk; st,bd=W.step,W.bound_at
    def step(self,at,i,h,src,asked): st(self,at,i,h,src,asked); c["asked" if asked else "share %s"%self.shares[at]]+=1
    def bound(self,a,b,s): r=bd(self,a,b,s); c["checks"]+=1; c["met"]+=r is not None; return r
    W.step,W.bound_at=step,bound
    b=solve.build(case); b["optimizer"].config
    inp=solve.solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START)
    b["optimizer"].optimize(inputs=inp); print(case,dict(c),flush=True); W.step,W.bound_at=st,bd
