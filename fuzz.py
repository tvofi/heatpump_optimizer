"""Live-review fuzz. Run from a tree: python3 fuzz.py <tree>. Single steps with/without a capped source; batch parity; tank balance; direct certificate."""
import sys,os,math
from dataclasses import replace
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
t=sys.argv[1]; sys.path[:0]=[t+"/tests/hastub",t+"/tests",t+"/custom_components"]
import numpy as np
from heatpump_optimizer import valve_store as vs, zone_groups as zg, zone_physics as zp
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState,WeatherSeries
def E(*k): return [{"kind":x} for x in k]
def mk(cfg,**s): return ThermalModel(replace(ThermalParameters.from_config({"dhw_enabled":False,**cfg}),**s))
def grp(n,loss=None):
    return tuple(zg.ZoneGroupSpec(f"g{k}",f"g{k}",thermal_mass_kwh_per_k=3.0+k,adjacency=((f"g{(k+1)%n}",0.2),) if k==0 else (),
      **({"emitter_kind":"slab","slab_mass_kwh_per_k":4.0,"slab_transfer_kw_per_k":0.4} if k%2 else {})) for k in range(n))
def houses(valve):
    o={}
    for l in (20.,35.,100.,500.):
        for nm,a in {"fl":("floor",),"rad":("radiators",),"fl+rad":("floor","radiators")}.items():
            o[f"1z {nm} {l:.0f}"]=mk({"mixing_valve_mode":valve,"zone_emitters":{"house":E(*a)},"lower_floor_emitter":"floor" if "floor" in a else "radiators"},two_zone_enabled=False,buffer_tank_volume=l)
        for nm,(u,w) in {"rad/fl":(("radiators",),("floor",)),"fl/fl":(("floor",),("floor",)),"rad/fl+rad":(("radiators",),("floor","radiators")),"rad/rad":(("radiators",),("radiators",)),"fl/rad":(("floor",),("radiators",))}.items():
            o[f"2z {nm} {l:.0f}"]=mk({"mixing_valve_mode":valve,"two_zone_mode":"on","zone_emitters":{"upper":E(*u),"lower":E(*w)},"upper_floor_emitter":"floor" if "floor" in u else "radiators","lower_floor_emitter":"floor" if "floor" in w else "radiators"},two_zone_enabled=True,buffer_tank_volume=l)
        for n in (2,3): 
            m=mk({"mixing_valve_mode":valve},buffer_tank_volume=l); o[f"{n}g {l:.0f}"]=ThermalModel(replace(m.params,zone_groups=grp(n)))
    return o
def st(r,m):
    a,b=r.uniform(16,24,2); s,s2=r.uniform(17,32,2); K=len(m.params.zones)
    kw=dict(room_temperature=a,upper_floor_temperature=a,lower_floor_temperature=b,slab_temperature=s,buffer_tank_temperature=float(r.uniform(17,55)))
    if m.params.nzone_active: kw.update(zone_temperatures=tuple(r.uniform(16,24,K).tolist()),zone_slab_temperatures=tuple(r.uniform(17,32,K).tolist()))
    return ThermalState(**kw)
def zones_of(m,x): return np.array(x.zone_temperatures if m.params.nzone_active else ([x.upper_floor_temperature,x.lower_floor_temperature] if len(m.params.zones)==2 else [x.room_temperature]))
CAP=[]
orig=zp.nzone_valve_delivery
def spy(*a,**k):
    g=orig(*a,**k); CAP.append(g); return g
zp.nzone_valve_delivery=spy
def deliver(m,s,pw,out,src,**k):
    CAP.clear(); x=m.simulate_step(s,pw,out,dt_hours=0.25,source=src,**k)
    q=sum((g.stores+(0 if g.source is None else g.source))[:,0] for g in CAP)/len(CAP)
    return x,q
r=np.random.default_rng(7)
H=houses("manual"); par=0; worstpar=("",0)
for nm,m in H.items():
    W=0;lessC=0;zoneK=0;lo=0;n=60;w=None;mono=0;bal=0
    for _ in range(n):
        s=st(r,m); pw=float(r.uniform(0,3))*(r.random()<.5); out=float(r.uniform(-15,8)); hold=None if r.random()<.5 else float(r.uniform(40,60))
        x0,q0=deliver(m,s,pw,out,None); prev=None
        for cap in (0.05,0.5,1.,2.,5.,12.):
            src=vs.SourceStep(cap,hold,5.0)
            x1,q1=deliver(m,s,pw,out,src)
            d=q0.sum()-q1.sum(); W=max(W,d)
            per=float((q0-q1).max())
            if per>lessC: lessC=per; w=(cap,hold,round(s.buffer_tank_temperature,1),np.round(q0,3).tolist(),np.round(q1,3).tolist())
            zoneK=max(zoneK,float((zones_of(m,x0)-zones_of(m,x1)).max()))
            if prev is not None: mono=max(mono,prev-q1.sum())
            prev=q1.sum()
            b=m.simulate_trajectory_batch(s,np.array([[pw],[pw*.5+1]]),WeatherSeries(outdoor_temps=np.array([out]),second_source=vs.SecondSource(capacity_kw=np.array([cap]),hold_temp_c=hold,design_spread_k=5.0) ),dt_hours=0.25) if True else None
            if b["buffer"][0,1]!=x1.buffer_tank_temperature: par+=1; worstpar=(nm,max(worstpar[1],abs(b["buffer"][0,1]-x1.buffer_tank_temperature)))
    print(f"{nm:18s} sum_less={W:.4f} kW circuit_less={lessC:.4f} kW zone_colder={zoneK:.4f} K mono_drop={mono:.4f} {w}",flush=True)
print("PARITY buffer differing",par,worstpar)
bad=0;tot=0;ref=0
for nm,m in houses("none").items():
    for dt in (0.25,1.0,2.0):
        L=vs.direct_limits(m.params,dt)
        for _ in range(60):
            s=st(r,m); 
            if r.random()<.5: s=replace(s,room_temperature=49.,upper_floor_temperature=48.,lower_floor_temperature=50.,slab_temperature=51.,**({"zone_temperatures":(49.,)*len(m.params.zones),"zone_slab_temperatures":(51.,)*len(m.params.zones)} if m.params.nzone_active else {}))
            pw=float(r.uniform(0,12)); v=[]
            for lim in (None,L._replace(sure=0.0)):
                x=m.simulate_step(s,pw,0.0,dt_hours=dt,limits=lim); v.append((m._step_buffer_refused,x.room_temperature,x.slab_temperature))
            tot+=1; ref+=v[1][0]>0
            if v[0]!=v[1]: bad+=1; last=(nm,dt,v)
print("DIRECT certificate wrong",bad,"of",tot,"refusing",ref, last if bad else "")
