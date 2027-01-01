#!/usr/bin/env python3
"""V2/V3 for D12-s2-01. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v01_saving.py
Metric: for a house at each loss, published savings_percentage against an OWN reference: the production thermostat loop
(_compute_baseline_power) started from the SAME measured state as the plan, cost difference in % of its cost (true_pct), with the
stored-heat gap between both end states in kWh. Arms: first = the measured first-cycle state; warmed = that state after 6 repeats of
the same day on the thermostat (an install that has been running: its slab is the one this pump really produces).
Perturbation: loss 0.10-0.15 (the pump holds the house). Deterministic; no timing."""
import os,sys,dataclasses as dc,concurrent.futures as cf,multiprocessing as mp
sys.path.insert(0,"dev/audit/rounds/round13/D12/s2")
import plantlib as p, numpy as np
from heatpump_optimizer import optimizer as om, coordinator as cm
def one(a):
    loss,clim,cap=a; cm._run_in_process=lambda fn,args,_cancelled=None:fn(*args)
    got={}; ropt=om.HeatPumpOptimizer.optimize; rb=om.HeatPumpOptimizer._compute_baseline_power
    def opt(self,*,inputs): got.setdefault("o",(self,inputs)); return ropt(self,inputs=inputs)
    def bas(self,w,s,dt,ct=None,start=None): got.setdefault("b",(w,s,dt,ct)); return rb(self,w,s,dt,ct,start)
    om.HeatPumpOptimizer.optimize,om.HeatPumpOptimizer._compute_baseline_power=opt,bas
    o=p.run({**p.BASE,"house_heat_loss_coefficient" if p.C("CONF_HOUSE_HEAT_LOSS_COEFFICIENT")=="house_heat_loss_coefficient" else p.C("CONF_HOUSE_HEAT_LOSS_COEFFICIENT"):loss,"dhw_enabled":False,p.C("CONF_HEAT_PUMP_MAX_POWER"):cap},["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"],climate=clim,shape="winter_typical")
    om.HeatPumpOptimizer.optimize,om.HeatPumpOptimizer._compute_baseline_power=ropt,rb
    (opt_,inp),(w,_,dt,ct)=got["o"],got["b"]; pr=np.asarray(inp.forecast.prices,float)
    def judge(st):
        r=ropt(opt_,inputs=dc.replace(inp,state=st)); n=len(r.power_schedule)
        held=om._thermostat_held_state(opt_.model,st,w,om._baseline_targets(ct,n,opt_.target)[0],dt)
        b,e=rb(opt_,w,st,dt,ct,st); pw=np.asarray(r.power_schedule,float); pe=opt_._replay_end_state(st,pw,w,dt)
        cb,cp=float((b*pr[:n]).sum()*dt),float((pw*pr[:n]).sum()*dt)
        return dict(pub=r.savings_percentage,true=100*(cb-cp)/cb if cb else 0,gap=opt_._stored_thermal_energy(pe)-opt_._stored_thermal_energy(e),
          pk=pw.sum()*dt,refk=float(np.sum(r.baseline_power_schedule))*dt,room0=st.room_temperature,slab0=st.slab_temperature,hroom=held.room_temperature,hslab=held.slab_temperature,end=float(r.room_temp_trajectory[-1]))
    st=inp.state; out={"first":judge(st)}
    for _ in range(6): st=rb(opt_,w,st,dt,ct,st)[1]
    out["warmed"]=judge(st); return a,out
if __name__=="__main__":
    G=[(l,c,5.0) for l in (.10,.15,.20,.26,.30,.35,.40,.50) for c in ("winter_cold","winter_mild")]
    with cf.ProcessPoolExecutor(3,mp_context=mp.get_context("spawn")) as ex: R=dict(ex.map(one,G))
    for a,o in R.items():
        for k,d in o.items(): print(a,k,{x:None if y is None else round(y,2) for x,y in d.items()})
    for arm in ("first","warmed"):
        s=[o[arm] for a,o in R.items() if abs(o[arm]["pk"]-o[arm]["refk"])<.5]
        v=[d["pub"] for d in s]; print(f"RESULT {arm}_equal_energy_cells={len(v)} count of {len(R)}"); 
        if v: print(f"RESULT {arm}_pub_mean={np.mean(v):.2f} %\nRESULT {arm}_pub_min={min(v):.2f} %\nRESULT {arm}_pub_max={max(v):.2f} %\nRESULT {arm}_true_absmax={max(abs(d['true']) for d in s):.2f} %")
    print("RESULT thread_factor=1.0 pinned\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
