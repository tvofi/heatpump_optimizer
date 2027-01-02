"""roll.py TREE ARM KIND WEATHER PRICES OUT: three days closed loop, a new plan each hour, the model itself the plant."""
import copy, json, os, sys
for n in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[n]="1"
tree, arm, kind, wx, px, out = sys.argv[1:7]
sys.path[:0]=[f"{tree}/tests/hastub", f"{tree}/custom_components", f"{tree}/tests"]; os.chdir(tree)
import numpy as np, golden, profiles
from dataclasses import replace
from datetime import timedelta
from houses import H
mk=copy.deepcopy(H[kind]); 
if wx!="-": mk["weather_profile"]=wx
if px!="-": mk["price_profile"]=px
DAYS=3; rng=np.random.default_rng(5)
P=[1.0,1.3,.8,1.1,.9]; T=[0.,2.,-2.,1.,0.]
b=golden.make(**mk); n=96
def tile(a,f=None,add=None):
    a=np.asarray(a,float)[:96]; return np.concatenate([a*(f[d] if f else 1)+(add[d] if add else 0) for d in range(5)])
pr,te,wi,ra,so=tile(b["prices"],P),tile(b["outdoor"],None,T),tile(b["wind"]),tile(b["rain"]),tile(b["solar"])
st=b["state"]; prev=None; prevres=None; ex=[]
def solve(k,plan=True):
    global prev,prevres
    o=golden.make(**copy.deepcopy(mk))["optimizer"]; s=slice(k,k+n)
    inp=profiles.solve_inputs(initial_state=st,prices=pr[s],outdoor_temps=te[s],wind_speeds=wi[s],precipitation=ra[s],solar_radiation=so[s],start_time=golden.START+timedelta(minutes=15*k))
    if plan and prevres is not None:
        if arm=="cut":
            from heatpump_optimizer.plan_in_hand import PlanInHand
            inp=replace(inp,plan=PlanInHand.of(prevres,o.model.params))
        else: o._prev_shipped_plan=np.asarray(prevres.power_schedule,float).copy()
    return o,o.optimize(inputs=inp)
def adv(r,i):
    d=dict(room_temperature=r.room_temp_trajectory[i],slab_temperature=r.slab_temp_trajectory[i],outdoor_temperature=float(te[k+i]))
    if r.upper_temp_trajectory: d["upper_floor_temperature"]=r.upper_temp_trajectory[i]
    if r.lower_temp_trajectory: d["lower_floor_temperature"]=r.lower_temp_trajectory[i]
    if r.buffer_temp_trajectory: d["buffer_tank_temperature"]=r.buffer_temp_trajectory[i]
    if r.dhw_temp_trajectory: d["dhw_temperature"]=r.dhw_temp_trajectory[i]
    return replace(st,dhw_hours_since_legionella=(st.dhw_hours_since_legionella or 0)+1,**{a:float(v) for a,v in d.items()})
fails=0
for k in range(0,96*DAYS,4):
    o,r=solve(k)
    if str(r.status).startswith("failed"): fails+=1
    tr=[t for t in (r.room_temp_trajectory,r.upper_temp_trajectory,r.lower_temp_trajectory) if t]
    for i in range(4):
        sp=float(r.power_schedule[i]); dw=float(r.dhw_power_schedule[i]) if r.dhw_power_schedule else 0.
        ex.append([sp,dw,float(pr[k+i]),min(t[i+1] for t in tr),r.dhw_temp_trajectory[i+1] if r.dhw_temp_trajectory else None])
    st=adv(r,4); prevres=r
from dataclasses import asdict
c=o.config
json.dump(dict(kind=kind,wx=wx,px=px,arm=arm,tree=os.path.basename(tree),ex=ex,end={f:getattr(st,f) for f in ("room_temperature","slab_temperature","upper_floor_temperature","lower_floor_temperature","buffer_tank_temperature","dhw_temperature","dhw_hours_since_legionella","outdoor_temperature")},min_temp=c.min_temp,day=c.comfort_temp_day,night=c.comfort_temp_night,fails=fails,mk=mk),open(out,"w"),default=str)
