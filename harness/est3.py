"""The review's est2 sweep with the tank stepped at the planner's own level (run_levels) in place of 0.8 of nameplate; both estimates, now and at full power."""
import sys, itertools; sys.path[:0]=["harness"]
from rig import const
from heatpump_optimizer import away
from heatpump_optimizer.dhw_charges import run_levels
from heatpump_optimizer.thermal_model import *
from heatpump_optimizer.thermal_model import dhw_charge_kw, store_step
K={"separate":{}, **{k:dict(combi_store=k,mixing_valve_mode="manual",buffer_tank_volume=300.0,buffer_tank_temp_entity="sensor.buffer",**x) for k,x in (("layered",{"combi_charge_below":0.0}),("uniform",{"combi_charge_below":0.7}),("tank_in_tank",{"combi_charge_below":0.0}),("unasked",{}))}}
n=0; late=[]; base=0; over=0.; capped=0
for (k,d),kw,vol,out,em,outlet in itertools.product(K.items(),(1.0,1.5,2.0,3.0,5.0),(150.0,300.0,500.0),(15.0,0.0,-10.0,-20.0),("floor","radiators","fan_convectors"),(None,65.0,58.0)):
    cfg={const.CONF_DHW_ENABLED:True,"heat_pump_max_power":kw,"dhw_tank_volume":vol,"upper_floor_emitter":em,"lower_floor_emitter":em,**d}
    if outlet: cfg["heat_pump_max_outlet_temp"]=outlet
    p=ThermalParameters.from_config(cfg); m=ThermalModel(p); s=p.dhw_store; need=s.store_temp_for_tap(p.dhw_min_temp); st=ThermalState(dhw_temperature=20.,outdoor_temperature=out)
    run=run_levels(p.max_electrical_power,p.min_electrical_power,False,None,None)[0]
    est=away.tank_recovery_hours(m,st); full=min(24.,est*run/p.max_electrical_power) if est<24. else 24.
    t,h=20.,0.
    while t<need and h<40: t=store_step(s,t,dhw_charge_kw(m,t,run,out),0.,20.,.1)[0]; h+=.1
    n+=1; over=max(over,est/h)
    if est>=24. and h>25.: capped+=1; continue
    if h-est-1.>.05: late.append((round(h-est-1,2),k,kw,vol,out,em,outlet,round(est,2),round(h,2)))
    if h-full-1.>.05: base+=1
late.sort(reverse=True)
print("RESULT setups",n,"; at the 24 h limit and slower than it",capped,"; late past the margin now",len(late),", with full power in the estimate",base,"; most over %.2f"%over)
for r in late[:3]+late[-1:]: print("  ",r)
print("shortest estimate among them",min(late,key=lambda r:r[7]) if late else None)
