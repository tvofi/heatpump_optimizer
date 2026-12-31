"""Reviewer's own: the estimate against the tank stepped at 0.8 of nameplate (the plan's own run level, dhw_charges.run_levels),
over every store kind, outlet limit, emitter, start temperature and outdoor temperature. Short = stepped minus estimate, past the 1 h margin."""
import sys, itertools; sys.path[:0]=["harness"]
from rig import const
from heatpump_optimizer import away
from heatpump_optimizer.thermal_model import *
from heatpump_optimizer.thermal_model import dhw_charge_kw, store_step
K={"separate":{}, **{k+t:dict(combi_store=k,mixing_valve_mode="manual",buffer_tank_volume=300.0,buffer_tank_temp_entity="sensor.buffer",**x) for k,b in (("layered",0.0),("uniform",0.7),("tank_in_tank",0.0),("unasked",None)) for t,x in (("",{} if b is None else {"combi_charge_below":b}),)}}
n=bad=0; worst={}; early=0
for (k,d),kw,vol,out,t0,em,outlet in itertools.product(K.items(),(1.0,1.5,2.0,3.0,5.0),(150.0,300.0,500.0),(15.0,0.0,-10.0,-20.0),(20.0,),("floor","radiators","fan_convectors"),(None,65.0,58.0)):
    cfg={const.CONF_DHW_ENABLED:True,"heat_pump_max_power":kw,"dhw_tank_volume":vol,"upper_floor_emitter":em,"lower_floor_emitter":em,**d}
    if outlet: cfg["heat_pump_max_outlet_temp"]=outlet
    p=ThermalParameters.from_config(cfg); m=ThermalModel(p); s=p.dhw_store; need=s.store_temp_for_tap(p.dhw_min_temp)
    est=away.tank_recovery_hours(m,ThermalState(dhw_temperature=t0,outdoor_temperature=out))
    r=[]
    for f in (1.0,.8):
        t,h=t0,0.
        while t<need and h<40: t=store_step(s,t,dhw_charge_kw(m,t,f*kw,out),0.,20.,.1)[0]; h+=.1
        r.append(h)
    n+=1; early=max(early,est-r[1])
    sh=r[1]-est-1.0
    if est<r[0]-.1: worst.setdefault("full",[]).append((k,kw,vol,out,em,outlet,round(est,2),round(r[0],2)))
    if sh>0.05 and est<away.MAX_RECOVERY_HOURS: bad+=1; worst.setdefault(k,[]).append((round(sh,2),kw,vol,out,em,outlet,round(p.dhw_charge_below,2),round(est,2),round(r[1],2)))
print("RESULT cases",n,"late past the margin at 0.8",bad,"; estimate below the stepped tank at FULL power",len(worst.get("full",[])),worst.get("full",[])[:3])
for k,v in worst.items():
    if k!="full": v.sort(reverse=True); print("RESULT",k,len(v),"shortest late row, worst row:",min(v,key=lambda r:r[7]),v[0])
q=[r for r in worst["full"] if r[6]<24]; big=[r for r in q if r[7]-r[6]>1]
print("RESULT full power, under the 24 h limit:",len(q),"short; past the margin",len(big),"; largest",max(q,key=lambda r:r[7]-r[6]),"; shortest estimate past it",min(big,key=lambda r:r[6]) if big else None)
