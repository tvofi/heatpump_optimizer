"""D6-s6-13, six comfort_band_contradiction rows: 'the plan keeps running, only in permanent slight violation of a band it can never
meet'. Metric: planned room temperatures outside get_temp_bounds' min..max over a real optimize() with each contradiction.
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 h_comfort.py"""
import numpy as np, profiles as PR, logging
logging.disable(logging.CRITICAL)
from datetime import datetime
from heatpump_optimizer import optimizer as O, thermal_model as TM, comfort_band
n=96; st=datetime(2026,1,14); prices=np.asarray(PR.prices("winter_typical",st))[:n]
cases={"min_above_target":{"min_temperature":22.0,"target_temperature":21.0},"max_below_target":{"max_temperature":20.0,"target_temperature":21.0,"min_temperature":17.0,"comfort_temp_day":19.5,"comfort_temp_night":19.0},
 "night_above_day":{"comfort_temp_day":19.0,"comfort_temp_night":21.0},"day_window_empty":{"day_start_hour":22,"day_end_hour":22},
 "day_outside_band":{"comfort_temp_day":24.5},"night_outside_band":{"comfort_temp_night":23.5,"comfort_temp_day":23.0,"max_temperature":23.0}}
from dataclasses import fields, replace
for name,over in cases.items():
    cfg=PR.house(dhw=False,**over)
    vs=[v.variant for v in comfort_band.violations({},cfg)]
    oc=O.OptimizationConfig(); names={f.name for f in fields(oc)}
    m={"min_temperature":"min_temp","max_temperature":"max_temp","target_temperature":"target_temp"}
    oc=replace(oc,**{m.get(k,k):v for k,v in {**{"min_temperature":17.0,"max_temperature":23.0,"target_temperature":21.0},**over}.items() if m.get(k,k) in names})
    opt=O.HeatPumpOptimizer(TM.ThermalModel(TM.ThermalParameters.from_config(cfg)),oc)
    r=opt.optimize(inputs=PR.solve_inputs(initial_state=TM.ThermalState(room_temperature=min(max(21.0,oc.min_temp),oc.max_temp),slab_temperature=23.0,outdoor_temperature=-3.0),
        prices=prices,outdoor_temps=np.full(n,-3.0),start_time=st))
    t=np.array(r.room_temp_trajectory)
    lo,hi=oc.min_temp,oc.max_temp
    print(f"RESULT {name}: variants={vs} band={lo}..{hi} room={t.min():.2f}..{t.max():.2f} below={int((t<lo-0.05).sum())} above={int((t>hi+0.05).sum())} of {len(t)}")
