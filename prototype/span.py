import sys,os,time; tree=os.environ["HOME"]+"/wt-spike"; sys.argv=["x",tree,"-"]; sys.path.insert(0,__file__.rsplit("/",1)[0]); import solve,numpy as np
from heatpump_optimizer import zone_physics as zp
from heatpump_optimizer.thermal_model import WeatherSeries
from collections import Counter
c=Counter(); W=zp._ValvedWalk; fr,ask=W.free,W.asked
def tally(on):
    def f(self,*a): c["free"]+=1; return fr(self,*a)
    def g(self,*a): c["asked"]+=1; r=ask(self,*a); c["met"]+=r; c["cap"]+=any(np.any(v>0) for v in self.refused.values()); c["woodcap"]+=any(np.any(v>0) for v in self.wood_refused.values()); return r
    W.free,W.asked=(f,g) if on else (fr,ask)
for case in("valve_storage_small_tank","valve_storage","wood_two_tank@100","wood_two_tank@35"):
    b=solve.build(case); m=b["optimizer"].model; n=len(b["outdoor"]); mx=m.params.max_electrical_power; w=WeatherSeries(outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"])
    r=np.random.default_rng(3); q=np.repeat(r.random(n//8+1)<.4,8)[:n]*mx*.8; q2=np.full(n,.3*mx)
    out=[]
    for s in(8,16,32,96):
        zp._SPAN_STEPS=s; ts=[]
        for _ in range(7):
            t=time.process_time(); [m.simulate_trajectory_batch(b["state"],np.vstack([x,x+np.eye(n)*1e-4]),w,full_tracks=False) for x in(q,q2)]; ts.append((time.process_time()-t)*500)
        out.append((s,round(min(ts),2)))
    zp._SPAN_STEPS=8; c.clear(); tally(True); [m.simulate_trajectory_batch(b["state"],np.vstack([x,x+np.eye(n)*1e-4]),w,full_tracks=False) for x in(q,q2)]; tally(False)
    print(case,out,dict(c),flush=True)
