"""mine.py plan <tree> <out.json> <shard> <of>   plans of every case in a tree
   mine.py judge <tree> <in.json> <out.json> <shard> <of>   each plan priced by one tree's model with the billed peaks"""
import os, sys, json, time
for n in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[n]="1"
mode, tree = sys.argv[1:3]
for p in ("tests/hastub","tests","custom_components"): sys.path.insert(0, os.path.join(tree,p))
import logging; logging.disable(logging.CRITICAL)
import itertools
from datetime import datetime
import numpy as np
from dataclasses import replace
from heatpump_optimizer import optimizer as om, tariff, thermal_model as tm, runs
from profiles import prices, solve_inputs, weather, house
START = datetime(2026,1,15); SM=int(os.environ.get("STEP","30")); Q=60//SM; EXTRA=json.loads(os.environ.get("CFG","{}"))
PK = dict(peak_price_per_kw=60.0, peak_threshold_kw=2.0)
def cases():
    if os.environ.get("SCAN"):
        for k,day,win,pn in itertools.product((2,3,4,5,7,10),("winter_cold","shoulder","winter_mild"),(60,15),("winter_typical",)):
            for two,dhw in ((False,False),(False,True),(True,False)):
                if win==15 and k not in (3,5): continue
                yield f"k{k} {day} w{win}|{2 if two else 1}z|{'dhw' if dhw else '-'}",two,dhw,dict(peak_price_per_kw=60.0,peak_threshold_kw=2.0,peak_count=k,peak_distinct_days=False,peak_window_minutes=win),{"day":day}
        return
    if os.environ.get("FUSE"):
        for cap,k,day,two,dhw in itertools.product((2.0,2.5,3.0,4.0),(2,3),("winter_cold","shoulder"),(False,True),(False,True)):
            yield f"fuse {cap} k{k} {day}|{2 if two else 1}z|{'dhw' if dhw else '-'}",two,dhw,dict(peak_price_per_kw=60.0,peak_threshold_kw=2.0,peak_count=k,peak_distinct_days=False),{"day":day,"cap":cap}
        return

    K = {
     "month3h": (dict(**PK, peak_count=3, peak_distinct_days=False), {}),
     "month5h": (dict(**PK, peak_count=5, peak_distinct_days=False), {}),
     "days2":   (dict(**PK, peak_count=2, peak_distinct_days=True), {"hours":48}),
     "days3":   (dict(**PK, peak_count=3, peak_distinct_days=True), {"hours":48}),
     "day1":    (dict(**PK, peak_count=1, peak_distinct_days=True), {}),
     "nightfree": (dict(**PK, peak_count=3, peak_distinct_days=False, peak_hours=((7,21),), peak_offpeak_factor=0.0), {}),
     "nighthalf": (dict(**PK, peak_count=2, peak_distinct_days=False, peak_hours=((6,22),), peak_offpeak_factor=0.5), {}),
     "window15": (dict(**PK, peak_count=3, peak_distinct_days=False, peak_window_minutes=30), {}),
     "zeroprice": (dict(**PK, peak_count=3, peak_distinct_days=False), {"price":"zero"}),
     "negprice": (dict(**PK, peak_count=3, peak_distinct_days=False), {"price":"summer_negative"}),
     "flatprice": (dict(**PK, peak_count=3, peak_distinct_days=False), {"price":"flat"}),
     "flat_nopeak": ({}, {"price":"flat"}),
     "neg_nopeak": ({}, {"price":"summer_negative","day":"shoulder"}),
     "comfort50": (dict(**PK, peak_count=3, peak_distinct_days=False, comfort_weight=50.0), {}),
     "comfort0": (dict(**PK, peak_count=3, peak_distinct_days=False, comfort_weight=0.0), {}),
     "weak": (dict(**PK, peak_count=3, peak_distinct_days=False), {"house":{"heat_pump_max_power":1.6,"heat_pump_min_power":0.5}}),
     "solar": (dict(**PK, peak_count=3, peak_distinct_days=False, pv_export_price=0.3), {"pv":True,"day":"shoulder"}),
     "fuse": (dict(**PK, peak_count=3, peak_distinct_days=False), {"cap":2.5}),
     "nostart": (dict(**PK, peak_count=3, peak_distinct_days=False, cycling_cost=0.0), {}),
     "extreme": (dict(**PK, peak_count=3, peak_distinct_days=False), {"price":"winter_extreme","load":True}),
     "wood": (dict(**PK, peak_count=3, peak_distinct_days=False), {"wood":True}),
     "pinned": (dict(**PK, peak_count=3, peak_distinct_days=False), {"pin":True}),
     "floorup": (dict(**PK, peak_count=3, peak_distinct_days=False), {"house":{"upper_floor_emitter":"floor"}}),
     "floorup_nopeak": ({}, {"house":{"upper_floor_emitter":"floor"}}),
     "gains": ({}, {"gains":True}),
     "approach": (dict(**PK, peak_count=2, peak_distinct_days=False), {"approach":True}),
    }
    for (k,(cfg,giv)),two,dhw in itertools.product(K.items(),(False,True),(False,True)):
        if k.startswith("floorup") and not two: continue
        if k in("wood","pinned") and not dhw: continue
        yield f"{k}|{2 if two else 1}z|{'dhw' if dhw else '-'}", two, dhw, cfg, giv
def build(two,dhw,cfg,giv):
    h=giv.get("hours",24); n=Q*h
    o=dict(buffer_tank_volume=0.0,mixing_valve_mode="none",dhw_enabled=dhw,two_zone_mode="on" if two else "off"); o.update(giv.get("house",{}))
    if giv.get("wood"): o.update(buffer_tank_volume=300.0,mixing_valve_mode="manual",wood_tank_top_entity="sensor.wood_top",wood_tank_volume=500.0,dhw_wood_coil_enabled=True,dhw_tank_volume=200.0,combi_store="tank_in_tank")
    params=tm.ThermalParameters.from_config(house(two_zone=two,dhw=dhw,**o))
    if giv.get("gains"): params=replace(params,internal_gains_profile=[0.2]*6+[0.9]*3+[0.3]*7+[1.2]*6+[0.4]*2)
    load=np.full(n,0.5)
    if giv.get("load"): load=np.where(np.isin(np.arange(n)//Q%24,(7,18)),4.0,0.4)
    c={**cfg,**EXTRA}
    opt=om.HeatPumpOptimizer(tm.ThermalModel(params),om.OptimizationConfig(horizon_hours=float(h),time_step_minutes=SM,target_temp=21.0,min_temp=19.0,max_temp=23.0,baseline_load_kw=load,**c))
    out,w,r,s=(np.resize(np.asarray(x,float)[::SM//15],n) for x in weather(giv.get("day","winter_cold"),START))
    pn=giv.get("price","winter_typical")
    pr=np.zeros(n) if pn=="zero" else np.resize(np.asarray(prices(pn,START),float)[::SM//15],n)
    more={}
    if giv.get("pv"): more["pv_surplus"]=np.where((np.arange(n)//Q%24>=10)&(np.arange(n)//Q%24<15),2.5,0.0)
    if giv.get("cap"): more["power_caps_extra"]=np.full(n,giv["cap"])
    if giv.get("pin"): more["dhw_pins"]=np.array([1.0 if 26*SM//30<=i<=28 else np.nan for i in range(n)])
    st=tm.ThermalState(room_temperature=21.0,slab_temperature=22.0,outdoor_temperature=float(out[0]),upper_floor_temperature=21.0,lower_floor_temperature=21.0,dhw_temperature=50.0,buffer_tank_temperature=40.0,**({"wood_tank_temperature":60.0} if giv.get("wood") else {}))
    i=solve_inputs(initial_state=st,prices=pr,outdoor_temps=out,wind_speeds=w,precipitation=r,solar_radiation=s,start_time=START,**more)
    if giv.get("approach"): i=replace(i,approach=runs.Approach(np.array([3.0,2.5]),np.array([1.0]),0.0,0.5))
    return opt,i,n,load
def plan(two,dhw,cfg,giv):
    opt,i,n,load=build(two,dhw,cfg,giv); calls=[0]
    real=om.HeatPumpOptimizer._cost_terms_batch
    def cnt(self,traj,*a,**k):
        r=real(self,traj,*a,**k); calls[0]+=len(r); return r
    om.HeatPumpOptimizer._cost_terms_batch=cnt
    t=time.process_time(); res=opt.optimize(inputs=i); t=time.process_time()-t
    om.HeatPumpOptimizer._cost_terms_batch=real
    return dict(p=list(res.power_schedule),d=list(res.dhw_power_schedule or []),status=res.status,own=res.objective_value,cost=res.predicted_cost,save=res.predicted_savings,
        rows=calls[0],cpu=t,room=list(res.room_temp_trajectory),tank=list(res.dhw_temp_trajectory or []))
def judge(two,dhw,cfg,giv,pl):
    opt,i,n,load=build(two,dhw,cfg,giv); got={}
    real=om.HeatPumpOptimizer._solve_objectives
    class Stop(BaseException): pass
    def cap(self,h):
        got["h"]=h; got["f"]=real(self,h); raise Stop
    om.HeatPumpOptimizer._solve_objectives=cap
    try: opt.optimize(inputs=i)
    except Stop: pass
    om.HeatPumpOptimizer._solve_objectives=real
    h=got["h"]; walk,obj,_,paid=got["f"]; out={}
    for side,q in pl.items():
        p=np.asarray(q["p"],float); d=np.asarray(q["d"],float) if q["d"] else None
        _,_,heat,comb,_=om._shipped_and_received(opt,p,d,None)
        tr=walk(heat,d); air=np.asarray(tr["zone_air"])[0]
        bill=opt._peak_billing(n,SM/60,START)
        exact=float(tariff.peak_cost(comb,load,bill)); soft=float(tariff.peak_cost_batch(comb[None],load,bill)[0])
        o=float(obj(p,d)) if d is not None else float(obj(p))
        lo=np.asarray(h.temp_min_bounds); tg=np.asarray(h.comfort_targets)
        on=comb>opt.model.params.min_electrical_power*0.5
        tk=np.asarray(q["tank"],float)[1:] if q["tank"] else None
        out[side]=dict(score=o+(exact-soft)*opt.config.price_weight,bill=float(paid(heat if d is None else heat+d))+exact,peak=exact,
            under=float(np.maximum(0,lo-air[:,1:]).sum(1).max()*SM/60),below=float(np.maximum(0,tg-air[:,1:]).sum(1).max()*SM/60),minroom=float(air[:,1:].min()),
            starts=int(np.sum(np.diff(np.r_[0,on.astype(int)])==1)),tank=float(np.maximum(0,opt.model.params.dhw_min_temp-tk).sum()*SM/60) if tk is not None else 0.,status=q["status"],rows=q["rows"],cpu=q["cpu"],save=q["save"],
            same=q["p"]==pl["base"]["p"] and q["d"]==pl["base"]["d"])
    return out
if __name__=="__main__":
    a=sys.argv[3:]
    pick=os.environ.get("ONLY","").split(","); todo=[c for c in cases() if any(c[0].startswith(x) for x in pick)]; k,of=int(a[-2]),int(a[-1]); res={}
    for c in todo[k::of]:
        try:
            if mode=="plan": res[c[0]]=plan(*c[1:])
            else:
                src=json.load(open(a[0])) if "src" not in globals() else src
                res[c[0]]=judge(*c[1:],src[c[0]])
        except Exception as e:
            import traceback; res[c[0]]={"raised":f"{type(e).__name__}: {e}","tb":traceback.format_exc()[-600:]}
    json.dump(res,open(a[-3],"w"))
