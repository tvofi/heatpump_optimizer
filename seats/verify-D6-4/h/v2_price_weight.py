"""Sample row s8[15]: does a higher price weight move heat to cheaper hours and widen the room's swing? Cells price x weather x weight. Run from the tree like v2_sample.py."""
import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
from datetime import datetime
import numpy as np
from profiles import prices,weather,house,DT,solve_inputs
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
S=datetime(2026,1,15)
for pp,wp in (("winter_moderate","winter_mild"),("winter_narrow","winter_mild"),("winter_typical","winter_cold"),("shoulder","shoulder")):
    out=[]
    for w in (0.2,1.0,3.0):
        p=ThermalParameters.from_config(house()); p.dhw_enabled=False; o=HeatPumpOptimizer(ThermalModel(p),OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=17.0,max_temp=23.0,price_weight=w,comfort_weight=10))
        pr=prices(pp,S); ot,a,b,c=weather(wp,S); st=ThermalState(room_temperature=21.0,slab_temperature=22.0,outdoor_temperature=float(ot[0]))
        r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=ot,wind_speeds=a,precipitation=b,solar_radiation=c,start_time=S)); q=np.asarray(r.power_schedule); x=np.asarray(r.room_temp_trajectory)
        out.append((w,round(float(np.dot(q,pr[:len(q)])/max(q.sum(),1e-9)),3),round(float(x.max()-x.min()),2)))
    print("RESULT",pp,wp,"(weight, paid per kWh, swing K)",out)
