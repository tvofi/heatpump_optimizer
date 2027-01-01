"""Published litres of 40 C water, separate tank (effectiveness 1.0)."""
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
import hashlib
h=hashlib.sha256(); N=0; show=[]
for vol in (150,180,200,250,300):
  for inlet in (5,6,7.5,8,8.4,9.1,10,10.3,11,12,12.5,13.7,15):
    p=ThermalParameters(dhw_enabled=True,dhw_tank_volume=float(vol)); p.dhw_inlet_current=float(inlet)
    for k in range(200,701):
      t=k/10
      me=NS(_ctx=NS(_thermal_params=p,_current_state=NS(dhw_shown=lambda held,t=t:t),_config=NS(shower_flow_lpm=9.0)))
      o=C._dhw_mixed_water(me); N+=1
      h.update(repr((vol,inlet,t,o)).encode()); show.append((vol,inlet,t,o["litres_40c"],o.get("shower_minutes")))
import sys,os
print(N,h.hexdigest()[:12])
import json; print(json.dumps(show))
