"""direct_rooms.py <tree> <asis|bent>: a directly fed floor under radiators with full emitter evidence: flow target and planned rooms at -15, -5, 5 C.
'bent' (head only) patches nzone_flow_set in memory: the 'not p.slab_fed_direct' clause removed, nothing else."""
import sys,json,os,dataclasses,inspect
tree,arm=sys.argv[1:3]; os.chdir(tree); sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from datetime import datetime
from harness import FakeEntry
from profiles import solve_inputs
from heatpump_optimizer import thermal_model as tm, valve_store as vs, emitters as em, zone_physics as zp
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
if arm=='bent':
    src=inspect.getsource(vs.nzone_flow_set); assert src.count('not p.slab_fed_direct and ')==1
    exec(src.replace('not p.slab_fed_direct and ',''),vs.__dict__)
    for m in(tm,zp):
        if hasattr(m,'nzone_flow_set'): m.nzone_flow_set=vs.nzone_flow_set
for u,l in(('radiators','floor'),('floor','radiators')):
    c=dict(house_heat_loss_coefficient=.2,heat_pump_max_power=6.,mixing_valve_mode='smart_write',dhw_enabled=False,target_temperature=21.,min_temperature=20.,max_temperature=23.,buffer_tank_volume=300.,two_zone_enabled=True,two_zone_mode='on',lower_floor_temp_entity='sensor.x',upper_floor_emitter=u,lower_floor_emitter=l,topology_layout='valve_upper_direct_slab')
    d=dict(FakeEntry(data=c).data); p=dataclasses.replace(tm.ThermalParameters.from_config(d),emitter_evidence=1.0); L=[p.upper_floor_heat_loss,p.lower_floor_heat_loss]; h=em.house_emitters(p)
    def flow(t,o): return float(vs.valve_flow_set(p,t,o,L[0],h.curve_ua,L[1]) if hasattr(vs,'valve_flow_set') else vs.nzone_flow_set(p,np.array([L]),[o],[t])[0])
    for o in(-15.,-5.,5.):
        cfg=dataclasses.replace(OptimizationConfig.from_mapping(d),horizon_hours=24,time_step_minutes=30); hr=np.arange(48)/2; pr=np.where(hr<6,.6,np.where(hr<10,2.,np.where(hr<15,.8,np.where(hr<21,1.8,1.2))))
        s=tm.ThermalState(room_temperature=21.,slab_temperature=24.,upper_floor_temperature=21.,lower_floor_temperature=21.,outdoor_temperature=o,buffer_tank_temperature=38.); z=np.zeros(48)
        r=HeatPumpOptimizer(tm.ThermalModel(p),cfg).optimize(inputs=solve_inputs(initial_state=s,prices=pr,outdoor_temps=np.full(48,o),wind_speeds=z,precipitation=z,solar_radiation=z,start_time=datetime(2026,1,15)))
        U,W=np.array(r.upper_temp_trajectory),np.array(r.lower_temp_trajectory)
        print(json.dumps(dict(arm=arm,house=f'{u}/{l}',direct=p.slab_fed_direct,bend=round(float(h.bend),2),out=o,flow21=round(flow(21.,o),2),curve=[round(flow(t,o),3) for t in np.arange(18,22.01,.25)],kwh=round(sum(r.power_schedule)/2,2),cost=round(r.predicted_cost,2),up=[round(float(x),2) for x in(U.min(),U.mean(),U.max())],low=[round(float(x),2) for x in(W.min(),W.mean(),W.max())],under20=round(float((np.maximum(20-U,0)+np.maximum(20-W,0)).sum()/2),2))),flush=True)
