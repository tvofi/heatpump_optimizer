"""The reviewer's own houses for the delta review of R13-SOLVE-RECORD: drawn at random from a fixed seed, none of them the builder's.
mine.py plan <tree> <out.json> <set> <shard> <of> | mine.py judge <tree> <out.json> <set> <shard> <of> <name=plans.json>...
sets: p15 p60 bills on several hours without a start price, 15 and 60 minute steps; n15 n60 houses without one, or with a start price"""
import os, sys, json, time
for n in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[n]="1"
mode, tree, outfile, SET, k, of = sys.argv[1:7]; k, of = int(k), int(of)
for p in ("tests/hastub","tests","custom_components"): sys.path.insert(0, os.path.join(tree,p))
import logging; logging.disable(logging.CRITICAL)
from dataclasses import replace
from datetime import datetime
import numpy as np
from heatpump_optimizer import optimizer as om, tariff, thermal_model as tm, runs
from profiles import prices, solve_inputs, weather, house
SM=int(SET[1:3]); Q=60//SM
def cases():
    r=np.random.default_rng({"p15":101,"p60":202,"n15":303,"n60":404}[SET]); pick=lambda *a: a[r.integers(len(a))]; n=int(os.environ.get("N","88"))
    for i in range(n):
        c=dict(two=bool(r.random()<.45),dhw=bool(r.random()<.5),hours=pick(24,24,24,36),day=pick("winter_cold","winter_cold","winter_mild","shoulder"),price=pick("winter_typical","winter_extreme","shoulder","winter_narrow","summer_typical"),
               shift=int(r.integers(24)),hour=int(r.integers(24)),warm=float(r.uniform(-4,4)),room=float(r.uniform(19.2,22.5)),run=bool(r.random()<.5),load=pick("flat","evening","morning","rough"),base=float(r.uniform(.2,1.2)),lseed=int(r.integers(1e6)),
               pmax=float(pick(4.,6.,8.,9.)),pmin=float(pick(.5,1.,1.5)),tank=pick(0.,0.,0.,300.),width=float(r.uniform(.5,1.5)),
               k=int(r.integers(2,11)),pp=float(pick(25.,45.,60.,90.,140.)),thr=float(pick(0.,1.,2.,3.5)),win=int(pick(60,60,30,15)) if SM==15 else 60,off=pick(None,None,.0,.5),days=bool(r.random()<.12),export=pick(0.,0.,.3),start=0.)
        if SET[0]=="n":
            kind=pick("no peak","one peak","one a day","start price"); c["kind"]=kind
            if kind=="no peak": c["pp"]=0.
            elif kind=="one peak": c["k"]=1; c["days"]=False
            elif kind=="one a day": c["k"]=5; c["days"]=True
            else: c["start"]=float(pick(.2,.5,2.))
        yield f"{SET}-{i:03d}", c
def build(c):
    h=c["hours"]; n=Q*h; START=datetime(2026,2,3,c["hour"])
    o=dict(buffer_tank_volume=c["tank"],mixing_valve_mode="manual" if c["tank"] else "none",dhw_enabled=c["dhw"],two_zone_mode="on" if c["two"] else "off",heat_pump_max_power=c["pmax"],heat_pump_min_power=c["pmin"],window_area=18.*c["width"])
    m=tm.ThermalModel(tm.ThermalParameters.from_config(house(two_zone=c["two"],dhw=c["dhw"],**o)))
    hr=(np.arange(n)/Q+c["hour"])%24; L=c["base"]; load=np.full(n,L)
    if c["load"]=="evening": load=np.where((hr>=17)&(hr<20),L+3.,L)
    elif c["load"]=="morning": load=np.where((hr>=6)&(hr<8),L+2.5,L)
    elif c["load"]=="rough": load=np.repeat(np.random.default_rng(c["lseed"]).gamma(1.,L,h),Q)
    cfg=dict(peak_price_per_kw=c["pp"],peak_threshold_kw=c["thr"],peak_count=c["k"],peak_distinct_days=c["days"],peak_window_minutes=c["win"],pv_export_price=c["export"],cycling_cost=c["start"])
    if c["off"] is not None: cfg.update(peak_hours=((7,20),),peak_offpeak_factor=c["off"])
    opt=om.HeatPumpOptimizer(m,om.OptimizationConfig(horizon_hours=float(h),time_step_minutes=SM,target_temp=21.0,min_temp=19.0,max_temp=23.0,baseline_load_kw=load,**cfg))
    at=lambda x:np.resize(np.asarray(x,float)[::SM//15],n); w=[at(x) for x in weather(c["day"],START)]; w[0]=w[0]+c["warm"]
    pr=at(np.roll(np.asarray(prices(c["price"],START),float),4*c["shift"])); T=c["room"]
    st=tm.ThermalState(room_temperature=T,slab_temperature=T+1,outdoor_temperature=float(w[0][0]),upper_floor_temperature=T-.3,lower_floor_temperature=T,dhw_temperature=49.0,buffer_tank_temperature=38.0)
    return opt,replace(solve_inputs(initial_state=st,prices=pr,outdoor_temps=w[0],wind_speeds=w[1],precipitation=w[2],solar_radiation=w[3],start_time=START),compressor_running=c["run"]),n,load,START
def plan(c):
    opt,i,n,load,_=build(c); calls=[0]; real=om.HeatPumpOptimizer._cost_terms_batch
    def cnt(self,traj,*a,**kw):
        r=real(self,traj,*a,**kw); calls[0]+=len(r); return r
    om.HeatPumpOptimizer._cost_terms_batch=cnt; t=time.process_time(); res=opt.optimize(inputs=i); t=time.process_time()-t; om.HeatPumpOptimizer._cost_terms_batch=real
    return dict(p=list(map(float,res.power_schedule)),d=list(map(float,res.dhw_power_schedule or [])),status=res.status,own=res.objective_value,cost=res.predicted_cost,save=res.predicted_savings,rows=calls[0],cpu=t,room=list(map(float,res.room_temp_trajectory)))
def judge(c,pl):
    opt,i,n,load,START=build(c); got={}; real=om.HeatPumpOptimizer._solve_objectives
    class Stop(BaseException): pass
    def cap(self,h): got["h"]=h; got["f"]=real(self,h); raise Stop
    om.HeatPumpOptimizer._solve_objectives=cap
    try: opt.optimize(inputs=i)
    except Stop: pass
    om.HeatPumpOptimizer._solve_objectives=real
    h=got["h"]; walk,obj,_,paid=got["f"]; out={}; bill=opt._peak_billing(n,SM/60,START)
    for side,q in pl.items():
        p=np.asarray(q["p"]); d=np.asarray(q["d"]) if q["d"] else None; _,_,heat,comb,_=om._shipped_and_received(opt,p,d,None)
        air=np.asarray(walk(heat,d)["zone_air"])[0]; exact=soft=0.
        if opt.config.peak_price_per_kw>0: exact=float(tariff.peak_cost(comb,load,bill)); soft=float(tariff.peak_cost_batch(comb[None],load,bill)[0])
        lo=np.asarray(h.temp_min_bounds); gap=np.maximum(0,lo-air[:,1:])
        out[side]=dict(score=(float(obj(p,d)) if d is not None else float(obj(p)))+(exact-soft)*opt.config.price_weight,bill=float(paid(heat if d is None else heat+d))+exact,under=float(gap.sum(1).max()*SM/60),minroom=float(air[:,1:].min()),hours_under=float((gap>.05).sum(1).max()*SM/60),
            starts=runs.edge_count(comb,c["run"]),status=q["status"],rows=q["rows"],cpu=q["cpu"])
    return out
if __name__=="__main__":
    src={a.split("=")[0]:json.load(open(a.split("=")[1])) for a in sys.argv[7:]}; res={}
    for name,c in list(cases())[k::of]:
        try: res[name]=plan(c) if mode=="plan" else judge(c,{s:src[s][name] for s in src})
        except Exception as e:
            import traceback; res[name]={"raised":f"{type(e).__name__}: {e}","tb":traceback.format_exc()[-500:]}
    json.dump(res,open(outfile,"w"))
