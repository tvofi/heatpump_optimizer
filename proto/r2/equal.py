import sys,os,json,dataclasses; sys.path[:0]=["tests","tests/hastub","custom_components"]
import warnings; warnings.simplefilter("ignore")
from heatpump_optimizer import thermal_model as T, optimizer as O
from profiles import prices, solve_inputs, weather
from datetime import datetime
import numpy as np
eps=dict(internal_coil=(.85,30.),tank_in_tank=(.95,150.),external_station=(.75,0.))
B=dict(target_temperature=21.,min_temperature=20.,max_temperature=23.,heat_pump_max_power=3.5,heat_pump_min_power=1.,dhw_setpoint=50.,dhw_min_temperature=45.,dhw_daily_consumption=160.,topology_layout="single_tank_valve",mixing_valve_mode="smart_write",dhw_enabled=True,dhw_legionella_enabled=False)
def solve(c,p,cl,feed):
    t0=datetime(2026,1,15); w=[np.asarray(x,float)[:96] for x in weather(cl,t0)][:4]; px=np.asarray(prices("winter_moderate",t0),float)[:96]
    if feed: p=dataclasses.replace(p,dhw_inlet_current=p.dhw_feed_temp(10.,27.))
    st=T.ThermalState(room_temperature=21.,slab_temperature=23.,outdoor_temperature=2.,dhw_temperature=47.,dhw_hours_since_legionella=20.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=27.)
    r=O.HeatPumpOptimizer(T.ThermalModel(p),dataclasses.replace(O.OptimizationConfig.from_mapping(c),horizon_hours=24,time_step_minutes=15)).optimize(inputs=solve_inputs(initial_state=st,prices=px,outdoor_temps=w[0],wind_speeds=w[1],precipitation=w[2],solar_radiation=w[3],start_time=t0))
    return [list(map(float,x)) for x in (r.power_schedule,r.dhw_power_schedule,r.dhw_temp_trajectory,r.buffer_temp_trajectory)]
out={}
for cl in ("winter_mild","winter_cold"):
    h={**B,"dhw_tank_volume":380.,"buffer_tank_volume":125.}
    if sys.argv[1]=="spike3":
        for k in (None,"layered","tank_in_tank","uniform"):
            c={**h,**({"combi_store":k} if k else {})}; out[f"hand/{cl}/{k}"]=solve(c,T.ThermalParameters.from_config(c),cl,bool(k))
    for ty,(e,pot) in eps.items():
        c={**B,"dhw_combi_tank_enabled":True,"dhw_combi_tank_type":ty,"combi_dhw_effectiveness":e,"combi_potable_volume_l":pot,"buffer_tank_volume":572.}
        if sys.argv[1]=="spike3": c=T.store_as_two_tanks(c)
        p=T.ThermalParameters.from_config(c); out[f"old/{cl}/{ty}"]=solve(c,p,cl,True)
json.dump(out,open(os.path.expanduser(f"~/cmp-{sys.argv[1]}.json"),"w"))
