"""Live review: what each circuit gets with and without a capped source, one quarter-hour step at -5 C, beside the split the same heat has at one water temperature.
Command: python3 circuit_split.py <tree>"""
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
    for l in (35.,500.):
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
np.set_printoptions(precision=3,suppress=True,linewidth=200)
H=houses("manual")
def phys(m,s,tot):
    c=vs.zone_circuits(m.params); K=len(m.params.zones)
    if m.params.nzone_active: air=np.array(s.zone_temperatures); sl=np.array(s.zone_slab_temperatures)
    else: air=np.array([s.upper_floor_temperature,s.lower_floor_temperature][:K]); 
    z=vs.zone_arrays(m.params.zones); 
    if not m.params.nzone_active: a,b=vs.zone_temperatures(m.params,s); air,sl=a,b
    x=np.concatenate([air,sl[z.is_slab]]); node=x[c.places]; lo,hi=node.min(),90.
    f=lambda T:(c.ua[:,0]*np.maximum(0,T-node))
    for _ in range(60):
        mid=(lo+hi)/2
        lo,hi=(mid,hi) if f(mid).sum()<tot else (lo,mid)
    return node,f(lo),lo
for nm in ("2g 35","2g 500","2z rad/fl 35","2z rad/fl 500","2z rad/rad 500","1z fl+rad 500"):
    m=H[nm]; n=len(m.params.zones)
    s=ThermalState(room_temperature=17.,upper_floor_temperature=17.,lower_floor_temperature=20.,slab_temperature=23.,buffer_tank_temperature=20.5,
      **({"zone_temperatures":(17.,20.),"zone_slab_temperatures":(23.,23.)} if m.params.nzone_active else {}))
    for cap in (None,1.,2.,4.):
        x,q=deliver(m,s,0.,-5.,None if cap is None else vs.SourceStep(cap,None,5.)); node,ph,T=phys(m,s,q.sum())
        print(f"{nm:14s} cap {cap} circuits {q} sum {q.sum():.3f} source {m._step_source_kw:.3f} tank {x.buffer_tank_temperature:.2f} | nodes {node} same heat at one water temperature {T:.1f}: {ph}")
