"""The booked reference's opening state on stock houses: head against base, maximum outlet set or not."""
import os,sys,itertools
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ[v]="1"
sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState,WeatherSeries
n=96
for two,mode,cap,out in itertools.product((False,True),("none","manual","smart_write"),(None,65.0,50.0,40.0),(-18.0,-5.0,5.0)):
    p=ThermalParameters(two_zone_enabled=two,mixing_valve_mode=mode,buffer_tank_volume=500.0 if mode!="none" else 100.0,pump_max_outlet_c=cap)
    o=O.HeatPumpOptimizer(ThermalModel(p),O.OptimizationConfig())
    w=WeatherSeries(outdoor_temps=np.full(n,out),wind_speeds=np.full(n,3.0),precipitation=np.zeros(n),solar_radiation=np.zeros(n))
    h=O._thermostat_held_state(o.model,ThermalState(outdoor_temperature=out),w,21.0)
    b,e=o._compute_baseline_power(w,ThermalState(outdoor_temperature=out),0.25,None)
    print(two,mode,cap,out,*(repr(float(x)) for x in (h.upper_floor_temperature,h.lower_floor_temperature,h.slab_temperature,h.buffer_tank_temperature,b.sum()/4,e.lower_floor_temperature)),flush=True)
