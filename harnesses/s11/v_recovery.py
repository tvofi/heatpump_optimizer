"""D6-s11-14, away recovery: the lead's check through away.solve_bands.
Metric: kWh planned in the first 2 h, priced 10x, while the 4 h before the return (1x) still have unused pump capacity.
The band is what solve_bands returns for an active recovery (return in 6 h) and for a floor that applies only once home (the away band).
Null: flat price. Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 v_recovery.py
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
from datetime import datetime, timedelta
import numpy as np
from profiles import solve_inputs
from heatpump_optimizer import away
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from dataclasses import replace
T=datetime(2026,1,15,8)
p=ThermalParameters.from_config({"heat_pump_max_power":5.0,"dhw_enabled":False,"mixing_valve_mode":"none"})
base=OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=19.0,max_temp=23.0)
for room in (18.6,18.0,17.0):
    for rec in (True,False):
        st=away.AwayState(active=True,source="service",target_temperature=16.0,recovery_active=rec,return_time=T+timedelta(hours=6),hours_until_return=6.0)
        cfg,_=away.solve_bands(base,p,st)
        for name,first in (("10x",10.0),("flat",1.0)):
            pr=np.ones(96); pr[:8]=first
            s=ThermalState(room_temperature=room,slab_temperature=room+1,outdoor_temperature=0.0,upper_floor_temperature=room,lower_floor_temperature=room)
            r=HeatPumpOptimizer(ThermalModel(p),replace(base,**cfg)).optimize(inputs=solve_inputs(initial_state=s,prices=pr,outdoor_temps=np.zeros(96),start_time=T))
            k=np.clip(r.power_schedule,0,None)*.25
            print(f"RESULT room={room} recovery={rec} first2h={name}: floor {cfg['min_temp']:.1f}, kWh first 2 h {k[:8].sum():.2f}, next 4 h {k[8:24].sum():.2f} of 20.0 possible, room at return {r.room_temp_trajectory[24]:.2f}")
