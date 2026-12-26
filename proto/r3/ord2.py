"""ord.py TREE: table houses 21 and 27 as an ORDINARY pair of tanks (no combi, minimum 51.2 stated at the tank), solved by TREE."""
import json,sys,os,dataclasses
J=os.getcwd(); W=[r for r in json.load(open("act.json")) if r[0]=="table" and r[1] in("house 21","house 27")]
os.chdir(sys.argv[1]); sys.path[:0]=["tests","tests/hastub","custom_components"]
import numpy as np
from datetime import datetime
from profiles import solve_inputs
from plant_cells import cell_plant, cell_state
from heatpump_optimizer import optimizer as O, thermal_model as TM
t=np.arange(96)/4
for _,n,(vol,loss,out,kind,hours,ceil,outlet) in W:
    px={"steps":np.where(t%24<4,.5,1.5),"wave":1+.6*np.sin(2*np.pi*(t-3)/12)}[kind]
    p=cell_plant("pump outlet 55 C, combi",buffer_tank_volume=vol,buffer_max_temp=70.,pump_max_outlet_c=outlet,heat_loss_coefficient=loss)
    for cap in (outlet,):
        V=vol+30; r=TM.default_buffer_cooling_rate(V)
        q=dataclasses.replace(p,**({"dhw_combi_tank_enabled":False} if not hasattr(TM,"store_as_two_tanks") else {}),dhw_tank_volume=V/2,buffer_tank_volume=V/2,dhw_cooling_rate=r,buffer_cooling_rate=r,dhw_min_temp=51.2,pump_max_outlet_c=cap)
        V2=[("ordinary",q)]
        if hasattr(TM,"store_as_two_tanks"):
            V2+=[("behind the coil, minimum 45 at the tap",dataclasses.replace(q,dhw_min_temp=45.,dhw_effectiveness=.85)),("the same, one store",dataclasses.replace(q,dhw_min_temp=45.,dhw_effectiveness=.85,one_store=True))]
        for label,q in V2:
         o=O.HeatPumpOptimizer(TM.ThermalModel(q),O.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.,min_temp=20.7,max_temp=ceil))
         x=o.optimize(inputs=solve_inputs(initial_state=cell_state(50.,None),prices=px,outdoor_temps=np.full(96,out),wind_speeds=np.zeros(96),precipitation=np.zeros(96),solar_radiation=np.zeros(96),start_time=datetime(2026,1,15)))
         T=np.array(x.dhw_temp_trajectory); need=np.array(o._dhw_requirement)
         print(sys.argv[1],n,"pump limit",cap,label,"written",round(TM.dhw_step_target_c(q,False),1),"under the requirement",round(.25*float(np.maximum(need-T[1:],0).sum()),1),"K*h; lowest in the evening",round(float(T[68:88].min()),1))
