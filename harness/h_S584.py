"""(a) the batch call with a zero-step schedule; (b) the real solve with an empty horizon."""
import traceback, numpy as np
from datetime import datetime
from custom_components.heatpump_optimizer import thermal_model as tm, optimizer as op
m=tm.ThermalModel(tm.ThermalParameters(two_zone_enabled=True))
st=tm.ThermalState(room_temperature=21.0,upper_floor_temperature=20.0,lower_floor_temperature=19.0)
e=np.zeros(0)
t=m.simulate_trajectory_batch(st,np.zeros((1,0)),tm.WeatherSeries(outdoor_temps=e))
print("direct n=0 room",t["room"].tolist())
import inspect
print([n for n in dir(op) if "Input" in n or "Series" in n])
