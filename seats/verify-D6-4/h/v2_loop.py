"""V3 for D6-s10-05: does the dip reach the house? Receding horizon: 24 hourly re-solves over a 48 h profile, each plan's first hour applied to the same
model; deepest dip of the achieved room under the step's comfort temperature. Arms: weight 1/5/20 x price profile. Run as v2_comfort.py."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime,timedelta
import numpy as np
from profiles import prices,weather,house,DT,solve_inputs
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
S=datetime(2026,1,15)
def run(a):
    w,pp=a; p=ThermalParameters.from_config(house()); p.dhw_enabled=False; m=ThermalModel(p)
    o=HeatPumpOptimizer(m,OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=17.0,max_temp=23.0,comfort_weight=w))
    dbl=lambda x: np.concatenate([np.asarray(x,float)]*2)
    pr=dbl(prices(pp,S)); ot,wi,ra,so=map(dbl,weather("winter_cold",S))
    st=ThermalState(room_temperature=21.0,slab_temperature=22.0,outdoor_temperature=float(ot[0]),upper_floor_temperature=21.0,lower_floor_temperature=21.0,buffer_tank_temperature=40.0)
    dip=0;e=0;room=[]
    for h in range(24):
        i=4*h; c=lambda x:x[i:i+96]
        r=o.optimize(inputs=solve_inputs(initial_state=st,prices=c(pr),outdoor_temps=c(ot),wind_speeds=c(wi),precipitation=c(ra),solar_radiation=c(so),start_time=S+timedelta(hours=h)))
        for k in range(4):
            st=m.simulate_step(st,float(r.power_schedule[k]),float(ot[i+k]),wind_speed=float(wi[i+k]),precipitation=float(ra[i+k]),solar_radiation=float(so[i+k]),dt_hours=DT); e+=float(r.power_schedule[k])*DT
            hr=(S+timedelta(hours=DT*(i+k+1))).hour; cf=o.config.comfort_temp_day if 6<=hr<22 else o.config.comfort_temp_night
            dip=max(dip,cf-st.room_temperature); room.append(st.room_temperature)
    return a,dip,min(room),e
if __name__=='__main__':
    t=time.time()
    with ProcessPoolExecutor(3) as ex:
        for a,d,mn,e in ex.map(run,[(w,p) for p in("winter_extreme","winter_typical","flat") for w in(1,5,20)]): print(f"RESULT closed_loop weight={a[0]} {a[1]} dip={d:.2f} K coldest={mn:.2f} kWh={e:.1f}",flush=True)
    print(f"RESULT seconds={time.time()-t:.0f} load1={os.getloadavg()[0]:.2f}")
