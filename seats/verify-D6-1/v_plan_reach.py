#!/usr/bin/env python3
"""D6-s1-05 and D6-s2-05, reach: does the fact the finder measured on a model function reach the plan a house gets?
Metric A: change of the optimizer's plan (cost, kWh, lowest room C, buffer end C) when the no-valve tank's cooling rate goes 0 -> 1, one zone and two, through coordinator -> HeatPumpOptimizer.optimize.
Metric B: band of room temperatures that optimizer.idle_codes labels idle_coasting while notifier._comfort reports them below min_temperature, at the night floor (min - 0.5 K, strings.json min_temperature).
Run from the tree root: PYTHONPATH=tests/hastub:tools/audit python3 $HOME/verify-D6-1/v_plan_reach.py"""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v,'1')
import inspect, sys, traceback
sys.path[:0]=['tests','custom_components','dev/audit/rounds/round13/D6/s2']
import numpy as np, probes_b as B
from heatpump_optimizer import mixing_valve, notifier, optimizer
from heatpump_optimizer.coordinator import ForecastArrays
z=np.zeros(96)
def plan(two,valve,rate):
    c=B._coord(two_zone_mode='on' if two else 'off',mixing_valve_mode=valve,buffer_tank_volume=500.,buffer_cooling_rate=rate,dhw_enabled=False,heat_pump_max_power=6.,heat_pump_min_power=.5,house_heat_loss_coefficient=.2)
    p=c._ctx._thermal_params; c._ctx._current_state.buffer_tank_temperature=45.
    h=(12+np.arange(96)*.25)%24
    r=B._opt(c).optimize(inputs=c._solve_record(B.NOW,ForecastArrays(np.where((h>6)&(h<22),2.,.5),np.full(96,-5.),z,z,z,np.ones(96,dtype=bool),z)).inputs)
    buf=getattr(r,'buffer_temp_trajectory',None)
    return dict(two=p.two_zone_enabled,rate=p.buffer_cooling_rate,loss_coeff=round(float(p.buffer_tank_heat_loss_coefficient),5),cost=round(float(r.predicted_cost),3),kwh=round(float(np.sum(r.power_schedule))*.25,3),room=round(float(np.min(r.room_temp_trajectory)),3),buf=None if buf is None or not len(buf) else round(float(buf[-1]),2))
def a():
    print('buffer_modelled signature', inspect.signature(mixing_valve.buffer_modelled))
    for two in (False,True):
        for valve in ('none','manual'):
            x,y=plan(two,valve,0.),plan(two,valve,1.); print('note',valve,x,y)
            print(f"RESULT plan_change_two_zone_{two}_valve_{valve}=cost {y['cost']-x['cost']:+.3f}, kWh {y['kwh']-x['kwh']:+.3f}, room {y['room']-x['room']:+.3f}")
def b():
    print('note',inspect.signature(optimizer.idle_codes)); src=inspect.getsource(optimizer.idle_codes); print(src[:3300])
for f in (a,b):
    try: f()
    except Exception as e: traceback.print_exc()
print('RESULT load1=',os.getloadavg()[0])
