import numpy as np
from custom_components.heatpump_optimizer import valve_store as v
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
print("share", v.wood_share(np.array([39.0]),np.array([39.0]),40.0,np.array([21.0])))
p=ThermalParameters(two_zone_enabled=True, mixing_valve_mode="manual", mixing_valve_target=21.0, buffer_tank_volume=200.0, wood_tank_volume=500.0, upper_floor_heat_loss=0.15, lower_floor_heat_loss=0.15)
p.wood_tank_configured=True; p.topology_layout_override="two_tank_4way"
m=ThermalModel(p); print("two tank", p.two_tank_modelled, "curve", m.flow_target_for_indoor(21.0,-10.0))
c=m.flow_target_for_indoor(21.0,-10.0)
s=ThermalState(room_temperature=20.5,upper_floor_temperature=20.5,lower_floor_temperature=20.5,slab_temperature=23.0,buffer_tank_temperature=c-1,wood_tank_temperature=c-1,outdoor_temperature=-10.0)
t=m.simulate_trajectory(s,np.full(8,0.5),WeatherSeries(outdoor_temps=np.full(8,-10.0)))
print("buffer",np.round(t.buffer if hasattr(t,'buffer') else t[4],3)); print("wood",np.round(t.wood if hasattr(t,'wood') else t[6],3))
