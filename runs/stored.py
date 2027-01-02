import sys
from types import SimpleNamespace
import numpy as np
from profiles import house
from heatpump_optimizer import optimizer as O, mixing_valve
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
for two in (False,True):
  for litres in (35.,90.,500.):
    for mode in ("none","manual"):
        p=ThermalParameters.from_config(house(two_zone=two,dhw=False,buffer_tank_volume=litres,mixing_valve_mode=mode,two_zone_mode="on" if two else "off"))
        o=O.HeatPumpOptimizer(ThermalModel(p),O.OptimizationConfig(horizon_hours=2,time_step_minutes=15))
        s=ThermalState(room_temperature=21.,slab_temperature=22.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=40.)
        h=SimpleNamespace(n_steps=1,humidity=None,comfort_targets=None,dt=1.,initial_state=s,room_heat_kw=None,outdoor_temps=np.array([-5.]),wind_speeds=[0.],precipitation=[0.],solar_radiation=[0.])
        f=lambda v:np.array([v,v])
        t=SimpleNamespace(room=f(21.),slab=f(22.),upper=f(21.),lower=f(21.),upper_slab=None)
        r=O._settlement_schedule(o,h,t,np.array([40.,45.]),None)[0]["stored_kw_th"]
        print(two,litres,mode,"is_store",p.buffer_is_store,"modelled",mixing_valve.buffer_modelled(p.several_zones,p.mixing_valve_mode),"stored_kw_th for +5 K: %.3f"%r)
