"""walks.py LO HI: random houses (rh.py), each walked by ONE model through a life of changes; prints a digest per house.
Run in two trees and diff the output: equal lines = equal bits. Also, inside the tree, each walk against a fresh model
(stale memory) and row 0 alone against row 0 of a batch, and lone steps against the batch. cwd = tree."""
from rh import *
from dataclasses import replace
import copy, hashlib, collections
from heatpump_optimizer.defrost import DefrostDerate
lo,hi=int(sys.argv[1]),int(sys.argv[2]); stale=collections.Counter(); first={}; err=collections.Counter(); steps=[0,0.]; rows=[0,0.]
def dig(r): 
    h=hashlib.sha256()
    for k in sorted(r):
        if r[k] is not None: a=np.ascontiguousarray(r[k]); h.update(k.encode()+str(a.shape).encode()+a.tobytes())
    return h.hexdigest()[:12]
for t in range(lo,hi):
    rng=np.random.default_rng([12,t]); U=lambda a,b: float(rng.uniform(a,b)); B=lambda q: rng.random()<q
    try:
        label,p=house(rng); more={}
        if B(.4): more["cop_partload_derate"]=U(.05,.3)
        if B(.4): more["pump_max_outlet_c"]=U(38,60)
        if B(.3): more["flow_curve_cop"]=True
        if B(.3): more["cop_flow_carnot"]=True
        if B(.4): more["defrost_derate"]=DefrostDerate()
        if B(.4): more["internal_gains_profile"]=[U(0,1) for _ in range(24)]
        p=replace(p,**more); m=tm.ThermalModel(p); valved=p.mixing_valve_mode!="none"; s=state(rng,p); n=int(rng.integers(20,60)); dt=float(rng.choice([1/12,.25,.5,1.]))
        if B(.15): s=replace(s,slab_temperature=U(40,70),lower_floor_temperature=U(30,60))  # over a ceiling with the pump idle too
        def weather(n): return dict(outdoor_temps=rng.uniform(-15,10,n),wind_speeds=rng.uniform(0,8,n),precipitation=rng.choice([0.,1.],n),solar_radiation=rng.choice([0.,200.],n),humidity=rng.uniform(60,100,n) if B(.5) else None,
            external_heat_kw=rng.choice([0.,2.,-1.],n) if B(.4) else None,room_heat_kw=rng.uniform(0,.6,(n,2)) if B(.3) else None,step_hours=np.arange(n)*dt%24.,
            dhw_power_kw=rng.uniform(0,1,n) if B(.3) else None,store_below_kw=rng.uniform(0,1,n) if B(.25) else None,
            second_source=vs.SecondSource(capacity_kw=np.where(rng.random(n)<.5,U(.5,3),0.),design_spread_k=10.) if valved and B(.3) else None)
        w=weather(n)
        def plans(n):
            q=rng.uniform(0,p.max_electrical_power,n)*(rng.random(n)<.6); g=np.repeat(q[None],n+1,0); g[np.arange(1,n+1),np.arange(n)]+=1e-6; return g[np.sort(rng.integers(0,n+1,int(rng.integers(1,n+1))))]
        q=plans(n); out=[]
        def go(tag):
            a=[m.simulate_trajectory_batch(s,q,tm.WeatherSeries(**w),dt_hours=dt,held=held,full_tracks=full) for held in(True,False) for full in(True,False)]
            f=tm.ThermalModel(copy.deepcopy(m.params)); b=[f.simulate_trajectory_batch(s,q,tm.WeatherSeries(**w),dt_hours=dt,held=held,full_tracks=full) for held in(True,False) for full in(True,False)]
            da,db=[dig(x) for x in a],[dig(x) for x in b]
            if da!=db: stale[tag]+=1; first.setdefault(tag,(t,label,max(float(np.abs(a[0][k]-b[0][k]).max()) for k in a[0] if a[0][k] is not None)))
            i=len(q)-1; one=m.simulate_trajectory_batch(s,q[i:],tm.WeatherSeries(**w),dt_hours=dt); rows[0]+=1; rows[1]=max(rows[1],max(float(np.abs(one[k][0]-a[0][k][i]).max()) for k in one if one[k] is not None))
            out.append(hashlib.sha256("".join(da).encode()).hexdigest()[:8])
        go("first"); go("again")
        q=plans(n); go("new plan")
        m.params.buffer_tank_volume*=1.7; go("tank volume")
        m.params.tank_room_temp=U(5,25); go("tank room")
        s=replace(s,buffer_tank_temperature=U(20,60)); go("tank temperature")
        m.params.heat_loss_coefficient*=1.2; m.params.lower_floor_heat_loss*=1.3; go("house loss")
        m.params.cop_scale=U(.7,1.2); go("learned COP scale"); m.params.ambient_humidity=U(50,95); go("ambient humidity")
        m.params.max_electrical_power*=1.1; go("pump power")
        m.params.emitter_evidence=.7; go("emitter evidence")
        w["outdoor_temps"][:]+=3.; go("weather edited in place"); w["step_hours"][:]=(w["step_hours"]+5)%24; go("clock")
        if w["external_heat_kw"] is not None: w["external_heat_kw"][:]+=.5; go("free heat")
        n2=int(rng.integers(8,80)); w=weather(n2); q=plans(n2); n=n2; go("horizon")
        dt=.5 if dt!=.5 else .25; go("step length")
        if m.params.internal_gains_profile is not None: m.params.internal_gains_profile[:]=[g+.3 for g in m.params.internal_gains_profile]; go("gains profile edited in place")
        d=m.params.defrost_derate
        if d is not None:
            for row in d.factors: row[:]=[.8]*len(row)
            for row in d.counts: row[:]=[99]*len(row)
            d._factor_memo.clear(); go("defrost learner edited in place")
        if w["store_below_kw"] is None and w["second_source"] is None:  # lone steps against the batch
            W=tm.WeatherSeries(**w); one=m.simulate_trajectory_batch(s,q[:1],replace(W,dhw_power_kw=None),dt_hours=dt); x=s; steps[0]+=1
            for i in range(min(n,24)):
                x=m.simulate_step(x,q[0,i],float(W.outdoor_temps[i]),float(W.wind_speeds[i]),float(W.precipitation[i]),float(W.solar_radiation[i]),dt,0. if W.external_heat_kw is None else float(W.external_heat_kw[i]),None,None if W.humidity is None else float(W.humidity[i]),
                    room_heat_kw=None if W.room_heat_kw is None else tuple(W.room_heat_kw[i]),hour_of_day=float(W.step_hours[i]))
                steps[1]=max(steps[1],abs(x.room_temperature-one["room"][0,i+1]),abs(x.buffer_tank_temperature-one["buffer"][0,i+1]),abs(x.slab_temperature-one["slab"][0,i+1]),0. if one["wood"] is None else abs(x.wood_tank_temperature-one["wood"][0,i+1]))
        print(t,label,"|"," ".join(out))
    except Exception as e: err[f"{type(e).__name__} {str(e)[:100]}"]+=1; print(t,"ERR",type(e).__name__,str(e)[:100])
print("#stale vs fresh model",dict(stale),first); print("#lone steps vs batch",steps,"row alone vs batch",rows,"errors",dict(err))
