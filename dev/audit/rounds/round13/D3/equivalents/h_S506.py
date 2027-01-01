import numpy as np
from custom_components.heatpump_optimizer import zone_groups as zg, valve_store as vs
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
# No valve; a stored zone-group list with a light room that gets half the heat.
def g(i,c): return dict(group_id=i,label=i,thermal_mass_kwh_per_k=c,ua_share=1.0,emitter_share=1.0)
for c in (0.05,0.1,0.2,0.5,1.0):
  for e in (2.0,4.0,6.0):
    for dt in (0.25,1.0):
      p=ThermalParameters(max_electrical_power=e,zone_groups=zg.validate_zone_groups_payload([g("bath",c),g("rest",6.0)]))
      m=ThermalModel(p); l=vs.direct_limits(p,dt)
      s=ThermalState(room_temperature=21.0,outdoor_temperature=0.0,zone_temperatures=(21.0,21.0),zone_slab_temperatures=(21.0,21.0))
      o=m.simulate_trajectory_batch(s,np.full((1,4),e),WeatherSeries(outdoor_temps=np.zeros(4)),dt_hours=dt)
      print(c,e,dt,"ua",round(l.ua,3),"ceil",l.ceiling_c,"refused",np.round(o["refused"][0],3).tolist(),"bath",np.round(o["zone_air"][0,0],2).tolist())
