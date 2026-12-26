"""curve.py K/N OUT: every active direct-slab house, exact step; the plan made and played (30 s) with today's curve against the zone law's."""
import sys, json
ARGV=sys.argv[1:]; sys.argv=["x"]
from duelib import *
import engines as E
from heatpump_optimizer import zone_physics as ZP, valve_store as VS
ORIG=ZP.nzone_flow_set
def old(p, loss, outdoor, targets, room=None):
    return [VS.valve_flow_set(p, None if t is None else float(t), o, l[0], VS.valve_ua(p), l[1], None if room is None else room[i])
            for i,(t,o,l) in enumerate(zip([None]*len(outdoor) if targets is None else targets, outdoor, loss.tolist()))]
class M(TM.ThermalModel): pass
import duelib as D
k,n=map(int,ARGV[0].split("/")); R=json.load(open("BOX/dw/b.json"))
def play(r, base, which):
    """judge(), but the plant is the exact step at 30 s under the given curve."""
    h,params,cfg,state,px,ws=base
    q=E.arm(params,"exact"); ZP.nzone_flow_set=which
    model=Fine(q); opt=O.HeatPumpOptimizer(model,cfg); opt._dhw_requirement=None
    space=np.asarray(r.power_schedule,float); hot=np.asarray(r.dhw_power_schedule,float) if len(r.dhw_power_schedule or ()) else np.zeros(len(space))
    valve=np.asarray(r.valve_target_schedule,float) if len(r.valve_target_schedule or ()) else None
    w=TM.WeatherSeries(outdoor_temps=ws[0],wind_speeds=ws[1],precipitation=ws[2],solar_radiation=ws[3],dhw_power_kw=hot if hot.any() else None)
    t=model.simulate_trajectory(state,space,w,dt_hours=.25,valve_targets=valve)
    lo=np.minimum(t[2],t[3])[1:]; hi=np.maximum(t[2],t[3])[1:]
    return dict(obj=score(opt,h,model,space,hot,valve),bill=.25*float(((space+hot)*px).sum()),cold=.25*float(np.maximum(cfg.min_temp-lo,0).sum()),hot=.25*float(np.maximum(hi-cfg.max_temp,0).sum()),tank_end=float(t[4][-1]))
with open(ARGV[1],"w") as f:
    for j,(kind,name,w) in enumerate(R):
        if j%n!=k: continue
        d={"row":name}
        try:
            for a,curve in (("old",old),("new",ORIG)):
                for v in (0,1,2):
                    ZP.nzone_flow_set=curve
                    r,cpu,h,*rest=solve(kind,w,"exact",v)
                    d[a+str(v)]={"cpu":round(cpu,1),"set":None if not len(r.valve_target_schedule or ()) else 1,**play(r,(h,*rest),curve)}
        except Exception as e: d["error"]=f"{type(e).__name__}: {e}"[:300]
        print(json.dumps(d),file=f,flush=True)
