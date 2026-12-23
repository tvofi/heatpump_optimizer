# reviewer-built: a one-zone plant's plan must not move with the floors' losses (#4431 class), at both ends
import sys; sys.path[:0]=['custom_components','tests/hastub','tests']
import numpy as np
from datetime import datetime
from heatpump_optimizer import const as c, thermal_model as t
from heatpump_optimizer.optimizer import HeatPumpOptimizer as O, OptimizationConfig as OC
from profiles import solve_inputs
def plan(on,house,up,lo,sw):
    cfg={c.CONF_TWO_ZONE_MODE:'off',c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT:house,c.CONF_UPPER_FLOOR_HEAT_LOSS:up,c.CONF_LOWER_FLOOR_HEAT_LOSS:lo,c.CONF_FLOW_CURVE_COP_ENABLED:on}
    p=t.ThermalParameters.from_config(cfg); p.dhw_enabled=False; m=t.ThermalModel(p); n=96; z=np.zeros(n)
    o=O(m,OC(horizon_hours=24,time_step_minutes=15,target_temp=21.,min_temp=20.,max_temp=23.,clamp_planned_levels=sw))
    st=t.ThermalState(room_temperature=21.,slab_temperature=22.,outdoor_temperature=-5.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=35.)
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=1+.5*np.sin(np.arange(n)/8),outdoor_temps=np.full(n,-5.),wind_speeds=z,precipitation=z,solar_radiation=z,start_time=datetime(2026,1,15)))
    a=np.asarray(r.power_schedule if hasattr(r,'power_schedule') else r.optimal_power_schedule); lo_=p.min_electrical_power
    return round(float(r.predicted_cost),6),int(((a>.1)&(a<lo_-1e-6)).sum()),round(float(np.mean(r.room_temp_trajectory)),4)
for on in (False,True):
    for h in (.15,.3):
        print('curve',on,'house',h,'| floors .08/.07',plan(on,h,.08,.07,False),'| floors .3/.3',plan(on,h,.3,.3,False),'| clamped',plan(on,h,.08,.07,True))
