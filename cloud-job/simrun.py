"""Closed loop: plan with what the user ENTERED, run it in the house as it IS. Sensors tell the truth.
Returns cost (stored heat settled at the mean price), degree-hours too cold (room, tap water), starts."""
from common import *; import numpy as np, logging, time
from datetime import datetime, timedelta
from profiles import prices, weather, solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
from heatpump_optimizer import dhw_schedule
import dataclasses
logging.disable(50); START=datetime(2026,1,15)
def mk(cfg): 
    p=ThermalParameters.from_config(cfg); o=OptimizationConfig.from_mapping(cfg)
    return p,dataclasses.replace(o,horizon_hours=24.,time_step_minutes=15)
def loop(entered,truth,days=2,replan_h=6,clim="winter_cold",price="winter_typical",jit=0.0,strategy=None):
    pe,oe=mk(entered); pt,ot=mk(truth); opt=HeatPumpOptimizer(ThermalModel(pe),oe); plant=ThermalModel(pt)
    n=int(days*96); H=96; rep=int(replan_h*4)
    pr=np.tile(prices(price,START),days+2); W=[np.tile(a,days+2) for a in weather(clim,START)]
    s=ThermalState(room_temperature=21+jit,slab_temperature=23+jit,outdoor_temperature=float(W[0][0]),upper_floor_temperature=21+jit,lower_floor_temperature=21+jit,
        dhw_temperature=50+jit,dhw_hours_since_legionella=20.,buffer_tank_temperature=38+jit,wood_tank_temperature=40. if pt.wood_tank_configured else None)
    cost=0.;cold=0.;tap=0.;starts=0;on=False;rooms=[];e=0.;t0=time.process_time();sol=0;s0=s
    for i in range(n):
        now=START+timedelta(hours=i*.25)
        if i%rep==0:
            sl=slice(i,i+H)
            r=opt.optimize(inputs=solve_inputs(initial_state=s,prices=pr[sl],outdoor_temps=W[0][sl],wind_speeds=W[1][sl],precipitation=W[2][sl],solar_radiation=W[3][sl],start_time=now)); sol+=1
        k=i%rep
        ps=min(float(r.power_schedule[k]),pt.max_electrical_power); pd=float(r.dhw_power_schedule[k]) if r.dhw_power_schedule is not None and len(r.dhw_power_schedule) else 0.
        pd=min(pd,max(0.,pt.max_electrical_power-ps)) if pt.dhw_enabled else 0.
        w=WeatherSeries(outdoor_temps=W[0][i:i+1],wind_speeds=W[1][i:i+1],precipitation=W[2][i:i+1],solar_radiation=W[3][i:i+1])
        if pt.dhw_enabled:
            out=plant.simulate_trajectory_with_dhw(initial_state=s,space_power_schedule=np.array([ps]),dhw_power_schedule=np.array([pd]),weather=w,step_hours=np.array([now.hour+now.minute/60]),dt_hours=.25)
            room,slab,up,lo,tank,buf=[np.asarray(x)[-1] for x in out[:6]]
        else:
            out=plant.simulate_trajectory(initial_state=s,power_schedule=np.array([ps]),weather=w,dt_hours=.25)
            room,slab,up,lo,buf=[np.asarray(x)[-1] for x in out[:5]]; tank=s.dhw_temperature
        s=dataclasses.replace(s,room_temperature=float(room),slab_temperature=float(slab),upper_floor_temperature=float(up),lower_floor_temperature=float(lo),dhw_temperature=float(tank),buffer_tank_temperature=float(buf),
            outdoor_temperature=float(W[0][i]),dhw_hours_since_legionella=(s.dhw_hours_since_legionella or 0)+.25)
        rm=min(float(up),float(lo)) if pt.two_zone_enabled else float(room); rooms.append(rm)
        h=(now.hour+now.minute/60); target=ot.comfort_temp_day if ot.day_start_hour<=h<ot.day_end_hour else ot.comfort_temp_night
        cold+=max(0,min(ot.min_temp,target)-rm)*.25
        if pt.dhw_enabled and any(dhw_schedule.hour_in_windows(h,[x]) for x in pt.dhw_demand_windows): tap+=max(0,pt.dhw_min_temp-float(tank))*.25
        tot=ps+pd; e+=tot*.25; cost+=tot*.25*pr[i]
        if tot>.05 and not on: starts+=1
        on=tot>.05
    C=getattr(pt,"slab_thermal_mass",0); cop=plant.compute_cop(float(np.mean(W[0])))
    def heat(x):
        q=C*x.slab_temperature+(pt.upper_floor_thermal_mass*x.upper_floor_temperature+pt.lower_floor_thermal_mass*x.lower_floor_temperature if pt.two_zone_enabled else pt.room_thermal_mass*x.room_temperature)
        if pt.dhw_enabled: q+=pt.dhw_store.capacity_kwh_per_c*x.dhw_temperature
        return q+(pt.buffer_tank_volume*.001163*x.buffer_tank_temperature if pt.buffer_is_store and not getattr(pt,'dhw_combi_tank_active',False) else 0)
    settle=(heat(s0)-heat(s))/cop*float(np.mean(pr[:96]))
    return dict(cost=cost/days,net=(cost+settle)/days,kwh=e/days,cold=cold/days,tap=tap/days,starts=starts/days,room=float(np.mean(rooms)),lo=min(rooms),hi=max(rooms),cpu=time.process_time()-t0,solves=sol)
if __name__=="__main__":
    from houses import H
    import inspect; print(inspect.signature(ThermalModel.simulate_trajectory_with_dhw).return_annotation, [f.name for f in dataclasses.fields(ThermalParameters) if "mass" in f.name or "buffer" in f.name])
    for hn,cfg in H.items():
        try: print(hn,{k:round(v,2) for k,v in loop(cfg,cfg,days=1).items()},flush=True)
        except Exception as ex: print(hn,repr(ex))
