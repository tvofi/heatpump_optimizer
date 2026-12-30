"""limit.py <tree> <cap|inv>: cap = a due disinfection against the store's entered maximum; inv = how often a plan has the lower layer hotter than the top"""
import sys,os
tree,what=sys.argv[1],sys.argv[2]; os.chdir(tree); sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from dataclasses import replace
from datetime import datetime
from harness import FakeEntry
from profiles import solve_inputs
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
B=dict(house_heat_loss_coefficient=.15,heat_pump_max_power=5.,dhw_enabled=True,dhw_setpoint=50.,dhw_min_temperature=45.,mixing_valve_mode='smart_write',dhw_legionella_enabled=True,dhw_legionella_temperature=60.,dhw_daily_consumption=150.,target_temperature=21.,min_temperature=19.,max_temperature=23.)
C=dict(dhw_combi_tank_enabled=True,dhw_combi_tank_type='internal_coil',buffer_tank_volume=500.,combi_potable_volume_l=20.)
def go(name,x,out,since,price=None,top=53.,low=40.):
    cfg={**B,**x}
    if hasattr(tm,'store_as_two_tanks'): cfg=tm.store_as_two_tanks(cfg)
    d=dict(FakeEntry(data=cfg).data); p=tm.ThermalParameters.from_config(d); o=HeatPumpOptimizer(tm.ThermalModel(p),replace(OptimizationConfig.from_mapping(d),horizon_hours=24,time_step_minutes=30))
    h=np.arange(48)/2; pr=np.where(h<6,.6,np.where(h<10,2.,np.where(h<15,.8,np.where(h<21,1.8,1.2)))) if price is None else price(h)
    one=not hasattr(tm,'store_as_two_tanks') and x.get('dhw_combi_tank_enabled')
    st=tm.ThermalState(room_temperature=21.,slab_temperature=23.,upper_floor_temperature=21.,lower_floor_temperature=21.,outdoor_temperature=out,dhw_temperature=top,buffer_tank_temperature=top if one else low,dhw_hours_since_legionella=since)
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=np.full(48,out),wind_speeds=np.zeros(48),precipitation=np.zeros(48),solar_radiation=np.zeros(48),start_time=datetime(2026,1,15)))
    t=np.array(r.dhw_temp_trajectory);b=np.array(r.buffer_temp_trajectory); i=b-t
    print(f"{name:44s} store max {p.buffer_max_temp:.0f} rating used {p.dhw_hard_max_temp:.1f} | warmest top {t[1:].max():.2f} lower {b[1:].max():.2f} hw {sum(r.dhw_power_schedule)/2:.2f} space {sum(r.power_schedule)/2:.1f} kWh cost {r.predicted_cost:.1f} | lower over top max {i.max():.1f} K, steps>1K {(i>1).sum()}",flush=True)
if what=='cap':
    for m in (50.,55.,58.,70.): go(f'combi, cycle due, max {m:.0f}',{**C,'buffer_max_temperature':m},0.,336.)
    go('combi, no cycle due, max 55',{**C,'buffer_max_temperature':55.},0.,20.); go('separate 200+300, cycle due, max 55',dict(dhw_tank_volume=200.,buffer_tank_volume=300.,buffer_max_temperature=55.),0.,336.)
else:
    steep=lambda h:np.where((h<5),.2,3.)
    for e in('floor','radiator'):
        for out in(-15.,-5.):
            for loss in(.15,.25):
                x={**C,'upper_floor_emitter':e,'lower_floor_emitter':e,'house_heat_loss_coefficient':loss}
                go(f'{e} {out:.0f}C loss {loss} steep price',x,out,20.,steep)
