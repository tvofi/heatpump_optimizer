"""A manual-valve house; its outlet probe reads standing water while the space pump is off.
Shift through the product's own observe_valve_shift, plan with it, then the plan judged in the unshifted plant.
Usage: solve_shift.py <repo> <zones 1|2> <outdoor>"""
import sys, types, copy, inspect
from dataclasses import replace
from datetime import datetime, timezone
import numpy as np
R,Z,OUT=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); sys.path[:0]=[R+"/tests/hastub",R]
from custom_components.heatpump_optimizer import optimizer as O, valve_store as V, const as K
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
cfg={"mixing_valve_mode":"manual","buffer_tank_volume":500.0,"buffer_max_temperature":60.0,"heat_pump_max_power":4.0,
     "dhw_enabled":False,"target_temperature":21.0,"min_temperature":20.0,"max_temperature":23.0,"two_zone_mode":"on" if Z==2 else "off",
     "upper_floor_emitter":"radiators","lower_floor_emitter":"floor_heating"}
p=ThermalParameters.from_config(cfg); p.dhw_enabled=False
N=96; rng=np.arange(N)/4
prices=1.0+0.6*np.sin(2*np.pi*(rng-10)/24); out=OUT+2*np.sin(2*np.pi*(rng-9)/24)
st=lambda:ThermalState(room_temperature=20.6,slab_temperature=22.5,outdoor_temperature=OUT,upper_floor_temperature=20.6,lower_floor_temperature=20.6,buffer_tank_temperature=42.0)
def solve(p):
    m=ThermalModel(copy.deepcopy(p)); o=O.HeatPumpOptimizer(m,O.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=20.0,max_temp=23.0))
    f=O.ForecastSeries(prices=prices,outdoor_temps=out,wind_speeds=np.zeros(N),precipitation=np.zeros(N),solar_radiation=np.zeros(N))
    return o.optimize(inputs=O.SolveInputs(state=st(),forecast=f,start_time=datetime(2026,1,15,tzinfo=timezone.utc)))
def judge(p,power):
    m=ThermalModel(copy.deepcopy(p)); 
    from custom_components.heatpump_optimizer.thermal_model import WeatherSeries
    t=m.simulate_trajectory(st(),np.asarray(power),WeatherSeries(outdoor_temps=out,wind_speeds=np.zeros(N),precipitation=np.zeros(N),solar_radiation=np.zeros(N)),dt_hours=0.25)
    room=np.asarray(t[0]); cold=np.min([np.asarray(x) for x in (t[2],t[3])],axis=0) if Z==2 else room
    buf=getattr(t,'buffer',None) if hasattr(t,'buffer') else None
    return cold,buf
curve=ThermalModel(copy.deepcopy(p)).flow_target_for_indoor(p.mixing_valve_target or p.comfort_ceiling,OUT)
rows=[("no shift",0.0)]
if hasattr(V,"ValveCurveShift"):
    class Rd:
        def __init__(s,o): s.o=o
        def read(s,k):
            v={K.CONF_VALVE_OUTLET_TEMP_ENTITY:s.o,K.CONF_BUFFER_TANK_TEMP_ENTITY:42.0,K.CONF_INDOOR_TEMP_ENTITY:20.6,K.CONF_LOWER_FLOOR_TEMP_ENTITY:20.6}.get(k)
            return types.SimpleNamespace(ok=v is not None,ok_value=v,problem=None if v is not None else "not_configured")
        def read_bool(s,k): return types.SimpleNamespace(ok=k==K.CONF_SPACE_PUMP_ENTITY,flag=False)
    for lab,o in (("loop runs, outlet on curve",curve),("space pump OFF, probe 22 C",22.0)):
        rows.append((lab,V.observe_valve_shift(V.ValveCurveShift(),Rd(o),ThermalModel(copy.deepcopy(p)),st(),1.0)))
print(f"zones={Z} outdoor={OUT} curve={curve:.1f} target={p.mixing_valve_target or p.comfort_ceiling}")
for lab,s in rows:
    q=replace(p,valve_curve_shift_k=s) if s else p
    r=solve(q); pw=np.asarray(r.power_schedule); cold,buf=judge(p,pw)
    print(f"  {lab:28s} shift {s:+6.1f} | first step {pw[0]:.2f} kW, 24 h {pw.sum()/4:5.1f} kWh, cost {float((pw*prices).sum()/4):6.2f} | plan shows coldest {min(r.room_temp_trajectory):5.2f} | house: coldest {cold.min():5.2f}, h under 20: {(cold<19.95).sum()/4:.2f}, max {cold.max():.2f}, tank end {buf[-1] if buf is not None else float('nan'):.1f}")
