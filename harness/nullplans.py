"""nullplans.py <checkout> <shard> <of>: digest of the plan and trajectory of houses the repair must not touch, no hybrid, no shift."""
import sys,hashlib,copy; R,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.path[:0]=[R+"/tests/hastub",R]
import numpy as np
from datetime import datetime,timezone
from custom_components.heatpump_optimizer import optimizer as O
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
i=-1; N=96; h=np.arange(N)/4; z=np.zeros
for mode in ("none","manual","smart_read","smart_write"):
 for Z in ("off","on"):
  for out in (-8.,3.,12.):
   for sh in ((0.,-6.) if mode in("manual","smart_read") else (0.,)):
    i+=1
    if i%n!=k: continue
    p=ThermalParameters.from_config({"mixing_valve_mode":mode,"buffer_tank_volume":500.,"buffer_max_temperature":60.,"heat_pump_max_power":4.,"dhw_enabled":False,"target_temperature":21.,"min_temperature":20.,"max_temperature":23.,"two_zone_mode":Z,"upper_floor_emitter":"radiators","lower_floor_emitter":"floor_heating"})
    p.valve_curve_shift_k=sh
    s=ThermalState(room_temperature=20.6,slab_temperature=22.5,outdoor_temperature=out,upper_floor_temperature=20.6,lower_floor_temperature=20.6,buffer_tank_temperature=42.)
    f=O.ForecastSeries(prices=1+.6*np.sin(2*np.pi*(h-10)/24),outdoor_temps=out+2*np.sin(2*np.pi*(h-9)/24),wind_speeds=z(N),precipitation=z(N),solar_radiation=z(N))
    r=O.HeatPumpOptimizer(ThermalModel(p),O.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.,min_temp=20.,max_temp=23.)).optimize(inputs=O.SolveInputs(state=copy.deepcopy(s),forecast=f,start_time=datetime(2026,1,15,tzinfo=timezone.utc)))
    b=np.asarray(r.power_schedule,float).tobytes()+repr(float(r.predicted_cost)).encode()+np.asarray(getattr(r,"room_temps",[]) if getattr(r,"room_temps",None) is not None else [],float).tobytes()
    print(f"{mode} two_zone={Z} out={out} shift={sh} {hashlib.sha256(b).hexdigest()[:16]} kWh={sum(r.power_schedule)/4:.3f}",flush=True)
