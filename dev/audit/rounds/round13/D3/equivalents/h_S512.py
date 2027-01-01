import numpy as np
from custom_components.heatpump_optimizer import valve_store as vs, mixing_valve as mv
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
p=ThermalParameters(); p.mixing_valve_mode=mv.MODE_MANUAL; p.mixing_valve_target=21.0; p.buffer_tank_volume=300.0; p.emitter_design_delta_t=15.0
m=ThermalModel(p)
for tank in (30.0,18.0):
  s=ThermalState(room_temperature=20.0,slab_temperature=22.0,buffer_tank_temperature=tank,outdoor_temperature=-5.0)
  w=WeatherSeries(outdoor_temps=np.full(8,-5.0),second_source=vs.SecondSource(capacity_kw=np.full(8,10.0),design_spread_k=5.0))
  t=m.simulate_trajectory(s,np.full(8,0.5),w)
  print("tank",np.round(t[4],3).tolist()); print("source",np.round(t[7],3).tolist()); print("room",np.round(t[0],4).tolist())
