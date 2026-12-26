"""checks.py TREE COMBI.json OUT: the set-point written per install, the migration's reach, and a hand-made house answered "layered"."""
import collections,json,os,sys
tree,rows,out=(os.path.abspath(p) for p in sys.argv[1:4])
os.chdir(tree); sys.path[:0]=["tests","tests/hastub","custom_components"]
from datetime import datetime
import numpy as np
from profiles import prices as pd, solve_inputs, weather
from heatpump_optimizer import optimizer as O, thermal_model as TM
R=[r for r in json.load(open(rows)) if r[0]=="install"]; n=collections.Counter(); f=open(out,"w")
for _,name,w in R:
    c=w["config"]; m=TM.store_as_two_tanks(c); p=TM.ThermalParameters.from_config(m); a=bool(m.get("combi_store"))
    u=TM.ThermalParameters.from_config({k:v for k,v in c.items() if k!="dhw_combi_tank_enabled"})
    if not a: assert p==u, name
    s=TM.dhw_step_target_c(p,False); n[(a,c.get("dhw_combi_tank_type"),round(s,1),p.buffer_is_store)]+=1
    if a: print(f"{name} | asked {p.dhw_setpoint} | written {s:.1f} | tanks {p.dhw_tank_volume:.0f}+{p.buffer_tank_volume:.0f} l | store {p.buffer_is_store}",file=f)
for k,v in sorted(n.items(),key=str): print(v,"active" if k[0] else "left as it is",k[1:]); print(v,k,file=f)
H={"dhw_enabled":True,"mixing_valve_mode":"manual","topology_layout":"single_tank_valve","dhw_tank_volume":380.,"buffer_tank_volume":125.,"dhw_setpoint":50.,"dhw_min_temperature":45.,"target_temperature":21.,"min_temperature":20.,"max_temperature":23.}
S=datetime(2026,1,15)
for cl in ("winter_mild","winter_cold"):
    got=[]
    for c in (H,{**H,"combi_store":"layered"},{**H,"combi_store":"layered","combi_dhw_effectiveness":1.0}):
        p=TM.ThermalParameters.from_config(c); cfg=O.OptimizationConfig.from_mapping(c); cfg.horizon_hours=24; cfg.time_step_minutes=15
        ot,wi,ra,so=(np.asarray(x,float)[:96] for x in weather(cl,S)); 
        r=O.HeatPumpOptimizer(TM.ThermalModel(p),cfg).optimize(inputs=solve_inputs(initial_state=TM.ThermalState(room_temperature=21.,slab_temperature=22.,outdoor_temperature=float(ot[0]),dhw_temperature=48.,buffer_tank_temperature=30.,upper_floor_temperature=21.,lower_floor_temperature=21.,dhw_hours_since_legionella=20.),prices=np.asarray(pd("winter_typical",S),float)[:96],outdoor_temps=ot,wind_speeds=wi,precipitation=ra,solar_radiation=so,start_time=S))
        got.append((list(r.power_schedule),list(r.dhw_power_schedule),list(r.buffer_temp_trajectory),list(r.dhw_temp_trajectory)))
    print(cl,"hand-made, then 'layered': plan equal bit for bit:",got[0]==got[1],got[0]==got[2])
