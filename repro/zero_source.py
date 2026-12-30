"""A second source that is unavailable (capacity 0) for the whole horizon against no source: the plan's tracks must be the same."""
import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
import guard_pins as g, numpy as np
from guard_pins import *
from heatpump_optimizer.thermal_model import WeatherSeries as W, SecondSource as S
def run(p,cap,tank,kw,hold=None):
    s=ThermalState(room_temperature=20.0,upper_floor_temperature=20.0,lower_floor_temperature=20.0,slab_temperature=20.0,buffer_tank_temperature=tank,outdoor_temperature=-10.0)
    src=None if cap is None else S(capacity_kw=np.array(cap),hold_temp_c=hold,design_spread_k=7.0)
    n=8
    return ThermalModel(p).simulate_trajectory_batch(s,np.full((1,n),kw),W(outdoor_temps=np.full(n,-10.0),second_source=src),dt_hours=0.25)
for z in (False,True):
    p=ThermalParameters(two_zone_enabled=z,mixing_valve_mode='manual',mixing_valve_target=21.0,buffer_tank_volume=200.0)
    for tank in (22.0,45.0):
        a=run(p,None,tank,2.0)
        for hold in (None,40.0):
            b=run(p,[0.0]*8,tank,2.0,hold)
            print('2z' if z else '1z','tank',tank,'hold',hold,{k:round(float(np.max(np.abs(a[k]-b[k]))),4) for k in ('room','slab','buffer') if a[k] is not None})
