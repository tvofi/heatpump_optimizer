"""Reviewer's harness: whole plans of the reviewer's own houses in the tree given as cwd; every float as hex.
usage: eq.py k n [nudge]"""
import os, sys, json, hashlib, time
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
from pathlib import Path
T=Path.cwd(); sys.path[:0]=[str(T/p) for p in ("tests/hastub","tests","custom_components")]
import numpy as np
from dataclasses import replace, fields, is_dataclass
from datetime import datetime, timezone
from heatpump_optimizer import optimizer as om, valve_store as vs, zone_groups as zg
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import solve_inputs
SL={"emitter_kind":"slab","slab_mass_kwh_per_k":5.0,"slab_transfer_kw_per_k":0.45}
def G(*kinds,**kw):
    n=len(kinds); out=[]
    for i,k in enumerate(kinds):
        d=dict(thermal_mass_kwh_per_k=2.0+0.7*i,ua_share=1.0+0.3*i,area_share=30.0+7*i,solar_share=1.0+(i%2),exposure_factor=1.0-0.2*(i%3))
        if k=="none": d["emitter_share"]=0.0
        if k in("slab","around"): d.update(SL)
        if k=="around": d["bypasses_valve"]=True
        if i+1<n: d["adjacency"]=((f"z{i+1}",0.08+0.05*i),)
        for key,val in kw.items(): d[key]=val[i] if isinstance(val,(list,tuple)) else val
        out.append(zg.ZoneGroupSpec(f"z{i}",f"Z{i}",**d))
    return tuple(out)
VAL=dict(mixing_valve_mode="smart_read",buffer_tank_volume=300.0)
MAN=dict(mixing_valve_mode="manual",buffer_tank_volume=150.0,mixing_valve_target=21.5)
def em(u,l): return dict(two_zone_mode="on",upper_floor_emitter=u,lower_floor_emitter=l)
R,F="radiators","floor"
H={}
def h(name,cfg=None,p=None,g=None,w=None,s=None,o=None): H[name]=dict(cfg=cfg or {},p=p or {},g=g,w=w,s=s or {},o=o or {})
for v,vc in (("novalve",{}),("read",VAL),("manual",MAN)):
    for u,l in ((R,F),(F,F),(F,R),(R,R)): h(f"2fl {u[:3]}/{l[:3]} {v}",{**vc,**em(u,l)})
    for l in (R,F): h(f"1z {l[:3]} {v}",{**vc,"lower_floor_emitter":l})
for u,l in ((R,F),(F,F)): h(f"2fl {u[:3]}/{l[:3]} direct slab",{**VAL,**em(u,l),"topology_layout":"valve_upper_direct_slab"})
for lw in ("upper","lower"): h(f"2fl mixed {lw}",{**VAL,**em(R,F),"zone_emitters":{lw:[{"kind":R},{"kind":F}]}})
h("2fl fan convectors",{**VAL,**em(R,F),"zone_emitters":{"upper":[{"kind":"fan_convectors"}]}},p=dict(emitter_evidence=0.6))
h("1z mixed learned",{**VAL,"zone_emitters":{"house":[{"kind":R},{"kind":F}]}},p=dict(emitter_evidence=1.0))
h("2fl learned output",{**VAL,**em(R,F)},p=dict(emitter_output=(("upper",1.2),("lower",0.8))))
h("2fl written flow evid",{**MAN,**em(R,R)},p=dict(valve_flow_written=True,emitter_evidence=0.7))
h("2fl written flow floor",{**MAN,**em(F,F)},p=dict(valve_flow_written=True,emitter_evidence=0.7))
h("2fl ratio level learned",em(R,F),p=dict(lower_floor_loss_ratio=1.6,house_heat_loss_scale=0.8))
h("2fl one floor lossless",em(R,F),p=dict(lower_floor_heat_loss=0.0))
W=dict(topology_layout="two_tank_4way",wood_tank_top_entity="sensor.w",wood_tank_volume=500.0)
h("wood 2fl",{**VAL,**em(R,F),**W}); h("wood 2fl joined",{**VAL,**em(F,F),**W,"tank_coupling":"joined","pump_inlet":"joining_pipe"}); h("wood 1z",{**VAL,**W})
for v,vc in (("novalve",{}),("read",VAL)):
    h(f"dhw 1z {v}",{**vc,"dhw_enabled":True}); h(f"dhw 2fl {v}",{**vc,**em(R,F),"dhw_enabled":True}); h(f"combi 1z {v}",{**vc,"dhw_enabled":True,"buffer_tank_volume":400.0},p=dict(one_store=True,dhw_effectiveness=0.85)); h(f"combi 2fl {v}",{**vc,**em(F,R),"dhw_enabled":True,"buffer_tank_volume":400.0},p=dict(one_store=True,dhw_effectiveness=0.85))
SRC=dict(src=True)
h("source 1z",VAL,w=SRC); h("source 2fl",{**VAL,**em(R,F)},w=SRC); h("source groups",VAL,g=G("direct","slab"),w=SRC)
# zone groups
for v,vc in (("novalve",{}),("read",VAL),("manual",MAN)):
    h(f"g1 direct {v}",vc,g=G("direct")); h(f"g1 slab {v}",vc,g=G("slab"))
    h(f"g2 direct/slab {v}",vc,g=G("direct","slab")); h(f"g3 {v}",vc,g=G("slab","direct","none")); h(f"g4 slabs {v}",vc,g=G("slab","slab","slab","slab"))
h("g2 around",{**VAL,"topology_layout":"valve_upper_direct_slab"},g=G("direct","around"))
h("g2 beside 2fl",{**VAL,**em(R,F)},g=G("direct","slab"),p=dict(zone_loss_ratios=(1.0,1.4),lower_floor_loss_ratio=0.7))
h("g5 rooms",VAL,g=G("direct","slab","direct","slab","none"))
h("g2 dhw",{**VAL,"dhw_enabled":True},g=G("direct","slab")); h("g2 dhw novalve",{"dhw_enabled":True},g=G("slab","direct"))
h("g3 wood",{**VAL,**W},g=G("direct","slab","direct"))
h("g2 own comfort day",VAL,g=G("direct","slab",comfort_day_c=(21.5,19.0),comfort_night_c=(20.0,18.5)))
h("g2 from_house",{},g=G("direct","slab",from_house=True,comfort_day_c=(22.0,18.0)))
h("g2 zero loss",VAL,g=G("direct","slab",ua_share=(1.0,0.0)))
h("g2 combi",{**VAL,"dhw_enabled":True,"buffer_tank_volume":400.0},g=G("direct","slab"),p=dict(one_store=True,dhw_effectiveness=0.85))
h("g2 learned out",VAL,g=G("direct","slab"),p=dict(emitter_output=(("z0",1.1),("z1",0.9))))
# cut short, odd prices, limits
for base,cfg,g in (("1z",VAL,None),("2fl",{**VAL,**em(R,F)},None),("2fl nv",em(R,F),None),("g2",VAL,G("direct","slab"))):
    h(f"cut {base}",cfg,g=g,w=dict(budget=True))
    h(f"negative price {base}",cfg,g=g,w=dict(price="neg")); h(f"flat price {base}",cfg,g=g,w=dict(price="flat"))
h("spike price 2fl",em(F,F),w=dict(price="spike")); h("huge price g3",{},g=G("slab","direct","none"),w=dict(price="huge"))
h("unknown prices",{**VAL,**em(R,F)},w=dict(known=True)); h("off window 2fl",{**VAL,**em(R,F)},w=dict(off=True)); h("off window g2",VAL,g=G("direct","slab"),w=dict(off=True))
h("warm summer 2fl",{**VAL,**em(R,F),"dhw_enabled":True},w=dict(warm=18.0)); h("warm g2",VAL,g=G("direct","slab"),w=dict(warm=18.0)); h("arctic 2fl",em(R,F),w=dict(warm=-25.0))
h("peaks 2fl",{**VAL,**em(R,F)},o=dict(peak_price_per_kw=50.0)); h("peaks g2",VAL,g=G("direct","slab"),o=dict(peak_price_per_kw=50.0))
h("stove 2fl",{**VAL,**em(R,F)},w=dict(stove=2)); h("stove g2",VAL,g=G("direct","slab"),w=dict(stove=2)); h("low outlet 2fl",{**VAL,**em(R,F)},p=dict(pump_max_outlet_c=35.0)); h("low outlet g2",VAL,g=G("direct","slab"),p=dict(pump_max_outlet_c=35.0))
h("carnot 2fl nv",em(R,F),p=dict(cop_flow_carnot=True)); h("carnot g2 nv",{},g=G("direct","slab"),p=dict(cop_flow_carnot=True))
N,DT=int(os.environ.get("NN","32")),0.5
def params(d,nudge=0.0):
    c={"dhw_enabled":False,**d["cfg"]}
    p=ThermalParameters.from_config(c); kw=dict(d["p"])
    kw["dhw_enabled"]=c["dhw_enabled"]
    if d["g"]:
        kw["zone_groups"]=d["g"]; kw.setdefault("zone_loss_ratios",(1.0,)*len(d["g"]))
        if d["g"][0].from_house: kw["zone_groups"]=zg.in_house(d["g"],replace(p,zone_groups=d["g"]))
    p=replace(p,**kw); m=1+nudge
    return replace(p,heat_loss_coefficient=p.heat_loss_coefficient*m,upper_floor_heat_loss=p.upper_floor_heat_loss*m,lower_floor_heat_loss=p.lower_floor_heat_loss*m)
def flat(v):
    if is_dataclass(v) and not isinstance(v,type): return {f.name:flat(getattr(v,f.name)) for f in fields(v)}
    if isinstance(v,dict): return {str(k):flat(x) for k,x in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)): return [flat(x) for x in v]
    if isinstance(v,(float,np.floating)): return float(v).hex()
    return repr(v) if isinstance(v,(int,bool,str,type(None),datetime,np.generic)) else type(v).__name__
def inputs(d,p,seed=7,**st):
    w=d["w"] or {}; r=np.random.default_rng(seed); hr=np.arange(N)*DT%24
    out=(w["warm"] if "warm" in w else -3.0)+4*np.cos((hr-15)*np.pi/12)+r.normal(0,.5,N)
    pr=1+1.4*np.exp(-((hr-8)/1.5)**2)+1.8*np.exp(-((hr-18.5)/2)**2)-.45*(hr<5)
    k=w.get("price")
    if k=="neg": pr=pr-1.3
    if k=="flat": pr=np.full(N,1.0)
    if k=="spike": pr=pr+40*(hr==17)
    if k=="huge": pr=pr*1e4
    more={}
    if w.get("known"): more["price_known"]=np.arange(N)<N//2
    if w.get("off"): more["off_steps"]=(hr>=9)&(hr<12)
    if "stove" in w: more["room_heat_kw"]=np.stack([np.zeros(N),1.5*((hr>=17)&(hr<21))],1)
    if w.get("src"): more.update(second_source=vs.SecondSource(capacity_kw=np.full(N,5.0),design_spread_k=5.0),source_cost=np.full(N,.6))
    K=len(p.zone_groups)
    s=dict(room_temperature=20.6,slab_temperature=23.2,upper_floor_temperature=20.8,lower_floor_temperature=20.1,buffer_tank_temperature=34.0,outdoor_temperature=float(out[0]),dhw_temperature=49.0,
      wood_tank_temperature=55.0 if p.two_tank_modelled else None)
    if K: s.update(zone_temperatures=tuple(20.8-.3*i for i in range(K)),zone_slab_temperatures=tuple(23.0+.2*i for i in range(K)))
    s.update(st)
    i=solve_inputs(initial_state=ThermalState(**s),prices=pr,outdoor_temps=out,wind_speeds=r.uniform(0,7,N),precipitation=(r.random(N)<.2)*1.0,solar_radiation=np.maximum(0,200*np.cos((hr-12.5)*np.pi/8))*(abs(hr-12.5)<4),start_time=datetime(2026,1,16,22,tzinfo=timezone.utc),**more)
    if w.get("budget"): i=replace(i,limits=replace(i.limits,work_budget=float(os.environ.get("BUD","2.0"))))
    return i
def solve(d,nudge=0.0,**st):
    from heatpump_optimizer.zone_solver import zone_comforts
    p=params(d,nudge); cfg=om.OptimizationConfig(time_step_minutes=30.0,horizon_hours=N*DT,**d["o"])
    if p.zone_groups: cfg=replace(cfg,zones=zone_comforts(p.zone_groups))
    o=om.HeatPumpOptimizer(ThermalModel(p),cfg); return o,o.optimize(inputs=inputs(d,p,**st))
SKIP={"solve_time_ms","solve_time","solve_seconds","cpu_seconds","elapsed","computation_time"}
if __name__=="__main__":
    k,n=int(sys.argv[1]),int(sys.argv[2]); nudge=float(sys.argv[3]) if len(sys.argv)>3 else 0.0
    for name in list(H)[k::n]:
        t=time.process_time()
        try: o,res=solve(H[name],nudge); got=flat(res); [got.pop(x,None) for x in SKIP]
        except Exception as e: got={"error":f"{type(e).__name__}: {e}"}; res=None
        print(json.dumps([name,got,round(time.process_time()-t,2),None if res is None else [float(np.sum(res.power_schedule)),float(res.predicted_cost),getattr(res,"work_dropped",None) and str(res.work_dropped)]]),flush=True)
