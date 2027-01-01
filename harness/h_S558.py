from datetime import datetime,timezone,timedelta
from types import SimpleNamespace as NS
import numpy as np
from custom_components.heatpump_optimizer import zone_learning as z, zone_groups as zg, thermal_model as tm
g=[zg.ZoneGroupSpec(k,k,thermal_mass_kwh_per_k=4.0,emitter_share=.5,sensor_entity="sensor."+k,rooms=("climate."+k,)) for k in "ab"]
p=tm.ThermalParameters(zone_groups=tuple(g))
class O: pass
o=O(); w=z.watch_of(o,p); t=datetime(2026,1,7,1,tzinfo=timezone.utc)
w.calls,w.read=(1.0,0.0),(True,True); w.close(t)
m=z.replay_model(o,tm.ThermalModel(p),NS(start=t,dt_h=0.5))
print([x.emitter_share for x in m.params.zone_groups])
s=tm.ThermalState(zone_temperatures=(21.0,21.0),outdoor_temperature=-5.0)
e=m.simulate_step(s,3.0,-5.0,dt_hours=0.5); print("replayed end air",e.zone_temperatures)
