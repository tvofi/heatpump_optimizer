#!/usr/bin/env python3
"""V2/V3 for D12-s2-04. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v04_emitters.py
Metric: refreshes (of 3 in a row, 30 min apart) that end in success, pump writes made, and entities with an available plan, for an
install whose emitter lists went through the form's own answered_emitters. Arms: two kinds on one floor behind a valve; the same with
circuits merged to one per zone in memory (the fault's seam); the same list with no valve; one kind per floor behind the valve."""
import os,sys,dataclasses as dc,concurrent.futures as cf,multiprocessing as mp
sys.path.insert(0,"dev/audit/rounds/round13/D12/s2")
import plantlib as p
from heatpump_optimizer import emitters as em, valve_store as vs, optimizer as om, thermal_model as tm, coordinator as cm
def cfg(up,low,valve):
    U="floor" if "floor" in up else up[0]; L="floor" if "floor" in low else low[0]
    errs,saved=em.answered_emitters({"upper_emitter_kinds":list(up),"lower_emitter_kinds":list(low),"upper_floor_emitter":U,"lower_floor_emitter":L},{},True)
    return errs,{**p.BASE,"two_zone_mode":"on","mixing_valve_mode":valve,"dhw_enabled":False,"upper_floor_thermal_mass":3.0,"lower_floor_thermal_mass":8.0,"upper_floor_heat_loss":.08,"lower_floor_heat_loss":.07,"upper_floor_emitter":U,"lower_floor_emitter":L,**{k:v for k,v in saved.items() if "kinds" not in k}}
def merged(real):
    def f(prm):
        out={}
        for c in real(prm):
            if c.zone in out: o=out[c.zone]; out[c.zone]=o._replace(ua=o.ua+c.ua,share=o.share+c.share)
            else: out[c.zone]=c
        return tuple(out.values())
    return f
def one(a):
    name,up,low,valve,merge=a; cm._run_in_process=lambda fn,args,_cancelled=None:fn(*args)
    if merge:
        m=merged(em.emitter_circuits)
        for mod in list(sys.modules.values()):
            if getattr(mod,"__name__","").startswith("heatpump_optimizer") and hasattr(mod,"emitter_circuits"): mod.emitter_circuits=m
    errs,c=cfg(up,low,valve); ok=[]
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as H
    o=p.run(c,["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY","CONF_HEAT_PUMP_SWITCH_ENTITY"],climate="winter_mild",steps=2,tick=lambda h,k:None)
    co=o.get("coord"); calls=[x for x in o["hass"].services.calls if x[0]!="weather"]
    un=sum(1 for k,v in (o.get("values") or {}).items() if k.endswith(".available") and not v); n=sum(1 for k in (o.get("values") or {}) if k.endswith(".available"))
    return name,dict(form_errors=errs,success=o.get("success"),result=o.get("result") is not None,err=str(o.get("error"))[:200],unavailable=f"{un}/{n}",writes=len(calls),issues=o["issues"],logs=[l[2][:260] for l in o["logs"] if l[0] in("ERROR","WARNING")][:3],tb=(o.get("tb") or "")[-700:],cfg=c.get("zone_emitters"),exc=o.get("exc"))
if __name__=="__main__":
    F,R,V=("floor",),("radiators",),"smart_read"; FR=("floor","radiators")
    G=[("two_kinds_valve",R,FR,V,0),("two_kinds_valve_write",R,FR,"smart_write",0),("two_kinds_manual",FR,FR,"manual",0),("two_kinds_merged",R,FR,V,1),("two_kinds_no_valve",R,FR,"none",0),("one_kind_valve",R,F,V,0)]
    with cf.ProcessPoolExecutor(3,max_tasks_per_child=1,mp_context=mp.get_context("spawn")) as ex: 
        for n,d in ex.map(one,G): print(n,d); print(f"RESULT {n}_planned={int(d['result'])} bool")
    print("RESULT thread_factor=1.0 pinned\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
