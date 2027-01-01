"""V2/V3 for D6-s10-05. Own metric: deepest dip (K) of the planned room under that step's comfort temperature in HeatPumpOptimizer.optimize,
over weight x price x weather x start temperature, beside the thermostat's own dip: the room under a bang-bang thermostat of the same house
(full power whenever the room is under comfort) so a dip the pump cannot prevent is not blamed on the plan. Also a pre-heated start.
Run from the tree: PYTHONPATH=tests/hastub:tests:custom_components python3 <this>"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys,time,itertools
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime,timedelta
import numpy as np
from profiles import prices,weather,house,DT,solve_inputs
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
import heatpump_optimizer.optimizer as om
S=datetime(2026,1,15)
def comfort(o,i): h=(S+timedelta(hours=DT*i)).hour; c=o.config; return c.comfort_temp_day if 6<=h<22 else c.comfort_temp_night
def cell(a):
    w,pp,wp,start,tz,pull=a
    om._COMFORT_PULL=0.025*pull
    p=ThermalParameters.from_config(house(two_zone=tz)); p.dhw_enabled=False; m=ThermalModel(p)
    o=HeatPumpOptimizer(m,OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=17.0,max_temp=23.0,comfort_weight=w))
    pr=prices(pp,S); ot,wi,ra,so=weather(wp,S)
    st=ThermalState(room_temperature=start,slab_temperature=start+1,outdoor_temperature=float(ot[0]),upper_floor_temperature=start,lower_floor_temperature=start,buffer_tank_temperature=40.0)
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=ot,wind_speeds=wi,precipitation=ra,solar_radiation=so,start_time=S))
    room=np.asarray(r.room_temp_trajectory,float); pw=np.asarray(r.power_schedule,float)
    dip=max(comfort(o,i)-room[i] for i in range(1,len(room)))
    mean=float(np.mean([max(0,comfort(o,i)-room[i]) for i in range(1,len(room))]))
    s2=st; tr=[start]; e=0
    for i in range(len(pw)):
        on=p.max_electrical_power if s2.room_temperature<comfort(o,i) else 0.0
        s2=m.simulate_step(s2,on,float(ot[i]),wind_speed=float(wi[i]),precipitation=float(ra[i]),solar_radiation=float(so[i]),dt_hours=DT); tr.append(s2.room_temperature); e+=on*DT
    tdip=max(comfort(o,i)-tr[i] for i in range(1,len(tr)))
    return a,round(float(dip),2),round(mean,2),round(float(tdip),2),(round(float(pw.sum()*DT),1),round(e,1))
if __name__=='__main__':
    cells=[(w,pp,wp,21.0,False,1) for w in (1,5,10,20) for pp,wp in (('winter_extreme','winter_cold'),('winter_typical','winter_cold'),('flat','winter_cold'),('winter_typical','winter_mild'),('flat','shoulder'))]
    cells+=[(w,'winter_extreme','winter_cold',22.5,False,1) for w in (5,20)]+[(w,'winter_extreme','winter_cold',21.0,True,1) for w in (5,20)]+[(20,'winter_extreme','winter_cold',21.0,False,50)]
    t=time.time(); out=[]
    with ProcessPoolExecutor(2) as ex:
        for a,d,mn,td,e in ex.map(cell,cells):
            out.append((a,d,td)); print(f"w={a[0]} {a[1]}/{a[2]} start={a[3]} two_zone={a[4]} pull x{a[5]}: plan dip={d} mean={mn} thermostat dip={td} kWh(plan,thermostat)={e}",flush=True)
    print(f"RESULT seconds={time.time()-t:.0f}\nRESULT load1={os.getloadavg()[0]}")
