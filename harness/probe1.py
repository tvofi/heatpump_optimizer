import numpy as np, sys, inspect
from dataclasses import replace, fields
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
from heatpump_optimizer import valve_store as vs
print("frozen params:", ThermalParameters.__dataclass_params__.frozen, "setattr:", "__setattr__" in ThermalParameters.__dict__)
W=WeatherSeries(outdoor_temps=np.full(192,-5.0))
for name,f in {"1z none":{}, "2z none":dict(two_zone_enabled=True), "2z none 750l":dict(two_zone_enabled=True,buffer_tank_volume=750.0), "1z valve":dict(mixing_valve_mode="manual"),"2z valve":dict(two_zone_enabled=True,mixing_valve_mode="manual")}.items():
    m=ThermalModel(ThermalParameters(**f)); p=m.params
    s0=ThermalState(room_temperature=21.,slab_temperature=24.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=45.,outdoor_temperature=-5.)
    b=m.simulate_trajectory_batch(s0,np.full((1,192),1.0),W); s=s0
    for _ in range(192): s=m.simulate_step(s,1.0,-5.0)
    B=b["buffer"][0]; print(f"{name:14s} tank 45 -> batch {B[-1]:.4f} scalar {s.buffer_tank_temperature:.4f} room {b['room'][0,-1]:.4f}/{s.room_temperature:.4f}")
# in-place edit of the parameters of a model that has already stepped
for name,f,k,v in (("1z none",{}, "heat_loss_coefficient",0.4),("1z none",{}, "slab_heat_transfer",0.1),("2z none",dict(two_zone_enabled=True),"upper_floor_heat_loss",0.3),("1z valve",dict(mixing_valve_mode="manual"),"slab_heat_transfer",0.1)):
    s0=ThermalState(outdoor_temperature=-5.)
    a=ThermalModel(ThermalParameters(**f)); a.simulate_step(s0,1.,-5.); setattr(a.params,k,v); x=a.simulate_step(s0,1.,-5.,dt_hours=1.0)
    c=ThermalModel(ThermalParameters(**{**f,k:v})); y=c.simulate_step(s0,1.,-5.,dt_hours=1.0)
    print("in place",name,k,"edited",round(x.room_temperature,5),"fresh",round(y.room_temperature,5))
