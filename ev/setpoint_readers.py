"""setpoint_readers.py, run from the design's tree: what the raw set-point's readers get beside dhw_tank_setpoint on migrated stores."""
import sys; sys.path[:0]=["tests","tests/hastub","custom_components"]
import numpy as np
from heatpump_optimizer import const, thermal_model as TM
T=const.COMBI_TANK_PRESETS
print("presets",{k:(v.effectiveness,v.potable_volume_l) for k,v in T.items()},"potable limit",const.COMBI_LEGIONELLA_POTABLE_LIMIT_L)
print("kind | asked/min/disinfect | written | floor the tap needs | ready cap (np.clip as dhw_planner._dhw_... :957-962) | cycle temp | hard max | everyday max")
for k,v in T.items():
  for sp,mn,leg in ((45,40,60),(50,45,60),(55,45,60),(50,45,55),(45,45,60),(55,50,60)):
    c={"dhw_enabled":True,"mixing_valve_mode":"smart_write","topology_layout":"single_tank_valve","buffer_tank_volume":500.,"dhw_combi_tank_enabled":True,"dhw_combi_tank_type":k,"combi_dhw_effectiveness":v.effectiveness,"combi_potable_volume_l":v.potable_volume_l,"dhw_setpoint":float(sp),"dhw_min_temperature":float(mn),"dhw_legionella_enabled":True,"dhw_legionella_temp":float(leg)}
    m=TM.store_as_two_tanks(c); p=TM.ThermalParameters.from_config(m)
    lo=p.dhw_store.store_temp_for_tap(p.dhw_min_temp); ready=float(np.clip(lo+3,lo,p.dhw_setpoint))
    f=[]
    if ready<lo-1e-6: f.append("READY<FLOOR")
    if p.dhw_cycle_temp is not None and p.dhw_cycle_temp<p.dhw_tank_setpoint-1e-6: f.append("CYCLE<EVERYDAY")
    if p.dhw_hard_max_temp<p.dhw_max_temp-1e-6: f.append("HARDMAX<MAX")
    print(k,(sp,mn,leg),round(TM.dhw_step_target_c(p,False),1),round(lo,1),round(ready,1),p.dhw_cycle_temp,round(p.dhw_hard_max_temp,1),round(p.dhw_max_temp,1),*f)
