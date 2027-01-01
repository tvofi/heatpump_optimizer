import os,sys
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
C=E.EMITTER_FAN_CONVECTORS; z=(("upper",(E.Emitter(C),)),("lower",(E.Emitter("floor"),)))
b=ThermalParameters(two_zone_enabled=True,upper_floor_emitter="radiators",lower_floor_emitter="floor",zone_emitters=z)
for n,k in (("plain",{}),("fans still",dict(still_fans=("upper",))),("part open",dict(emitter_open_part=.5)),("upper closed",dict(zone_water_moves=(("upper",False),)))):
 for m in (b.mixing_valve_mode,"manual"):
  p=replace(b,mixing_valve_mode=m,**k); h=E.house_emitters(p); print(n,m,round(h.ua,4),[round(c.ua,4) for c in h.circuits],[round(c.share,3) for c in h.circuits])
