"""The reported house, solved: configured minimum 19.5, target 21, mold guard on, off. What does the plan say of its minimum (#5066)? Run from the tree."""
import sys
from pathlib import Path
from datetime import datetime, timezone
t=Path.cwd(); sys.path[:0]=[str(t/p) for p in ("tests/hastub","tests","custom_components")]
import numpy as np
from heatpump_optimizer import whatif as wi
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import solve_inputs
T0=datetime(2026,1,15,14,0,tzinfo=timezone.utc); h=(14+np.arange(96)/4)%24
pr=np.where((h>=14)&(h<22),3.0,np.where((h>=10)&(h<14),2.1,2.33))
mold=wi.capped_floors(wi.mold_floors_for(np.full(96,-6.0),65.0,20.6,0.75),21.0)
for name,lim in (("mold guard on",dict(min_temp_floors=mold)),("null: guard off",{})):
    o=HeatPumpOptimizer(ThermalModel(ThermalParameters(max_electrical_power=1.9)),OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=19.5,max_temp=23.0))
    r=o.optimize(inputs=solve_inputs(initial_state=ThermalState(room_temperature=20.6,upper_floor_temperature=20.6,lower_floor_temperature=20.8,slab_temperature=22.0,outdoor_temperature=-6.0,dhw_temperature=55.0),prices=pr,outdoor_temps=np.full(96,-6.0),start_time=T0,**lim))
    f=o.get_current_action(r,T0)["why_now"]["channels"][0].get("floor") or {}
    print(f"{name:16} limit {f.get('limit_c')} configured {f.get('configured_c','NOT PUBLISHED')} raised by {f.get('raised_by','NOT PUBLISHED')}")
