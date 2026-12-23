"""Reviewer's attack on #4450: solar overshoot no plan can avoid. A firmer ceiling adds a large constant; does the plan get worse?
Prints cost, min room, max room per cell; run at both trees."""
import sys; sys.path[:0]=["custom_components","tests"]
import numpy as np, harness  # noqa
from datetime import datetime
import inspect
from heatpump_optimizer import optimizer as o
from profiles import solve_inputs
t=np.arange(96); sun=np.clip(np.sin((t-28)/40*np.pi),0,None)*(t>=28)*(t<68)
for two in (False,True):
  for out in (12.0,4.0):
    for gain in (0.0,500.0,900.0):
      for name,pr in (("flat",np.full(96,1.0)),("peaky",1.0+0.8*np.sin(2*np.pi*(t-30)/48))):
        p=o.ThermalParameters(two_zone_enabled=two); h=o.HeatPumpOptimizer(o.ThermalModel(p),o.OptimizationConfig(target_temp=21.0,min_temp=19.5,max_temp=22.0))
        kw=dict(initial_state=o.ThermalState(room_temperature=21.0,slab_temperature=22.0,outdoor_temperature=out,upper_floor_temperature=21.0,lower_floor_temperature=21.0),
                prices=pr,outdoor_temps=np.full(96,out)+3*sun,start_time=datetime(2026,4,15))
        k='solar'; r=h.optimize(inputs=solve_inputs(**kw,solar_radiation=gain*sun))
        room=np.asarray(r.room_temp_trajectory); print(f"two={int(two)} out={out:4} {k}={gain:5} {name:5} cost={r.predicted_cost:8.3f} kwh={np.sum(r.power_schedule)/4:7.3f} room {room.min():.2f}..{room.max():.2f} over={np.clip(room-22,0,None).sum()/4:7.3f} Kh under={np.clip(19.5-room,0,None).sum()/4:.3f}")
