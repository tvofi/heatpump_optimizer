"""Reviewer: curve and coolest useful tank by weather, learned loss, tank limit, in the tree it runs in."""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub"),os.path.join(os.getcwd(),"tests")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
M=sorted(mixing_valve.THROTTLING_MODES)[0]
b=replace(ThermalParameters(),mixing_valve_mode=M)
R,F=E.EMITTER_RADIATORS,E.EMITTER_FLOOR
H={"1z rad":replace(b,two_zone_enabled=False,lower_floor_emitter=R),"1z floor":replace(b,two_zone_enabled=False,lower_floor_emitter=F),
"2z rad/floor":replace(b,two_zone_enabled=True,upper_floor_emitter=R,lower_floor_emitter=F),"2z floor/floor":replace(b,two_zone_enabled=True,upper_floor_emitter=F,lower_floor_emitter=F),
"2z unanswered":replace(b,two_zone_enabled=True)}
print("defaults: loss",b.heat_loss_coefficient,"two-zone",b.upper_floor_heat_loss+b.lower_floor_heat_loss,"buffer max",b.buffer_max_temp,"kW el",b.max_electrical_power)
print("learned fields:",[f for f in b.__dataclass_fields__ if "scale" in f])
for n,p in H.items():
  for s in (0.6,1.0,1.5,2.0):
    q=replace(p,house_heat_loss_scale=s) if hasattr(p,"house_heat_loss_scale") else p
    print(f"{n:15} scale {s}",[round(float(ThermalModel(q).flow_target_for_indoor(21.0,o)),1) for o in (-30.,-20.,-15.,-5.,5.)],"at -30 -20 -15 -5 5")
