# direct_flow_carnot's plant with two-zone on: does main give the same negative saving once the mode is explicit?
import sys; sys.path[:0]=['custom_components','tests/hastub','tests']
import numpy as np
from datetime import datetime
from heatpump_optimizer import const as c, thermal_model as t
from heatpump_optimizer.optimizer import HeatPumpOptimizer as O, OptimizationConfig as OC
from profiles import solve_inputs
for name,cfg in (('auto',{}),('explicit on',{c.CONF_TWO_ZONE_MODE:'on'})):
  for u in (.2,.08):
    p=t.ThermalParameters.from_config({'heat_pump_max_power':3.0,'upper_floor_heat_loss':u,'lower_floor_heat_loss':u,**cfg}); p.dhw_enabled=False; n=96; z=np.zeros(n)
    st=t.ThermalState(room_temperature=21.,slab_temperature=22.,outdoor_temperature=-10.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=35.)
    r=O(t.ThermalModel(p),OC(horizon_hours=24,time_step_minutes=15,target_temp=21.,min_temp=20.,max_temp=23.)).optimize(inputs=solve_inputs(initial_state=st,prices=1+.5*np.sin(np.arange(n)/8),outdoor_temps=np.full(n,-10.),wind_speeds=z,precipitation=z,solar_radiation=z,start_time=datetime(2026,1,15)))
    print(name,'loss',u,'two_zone',p.two_zone_enabled,'cost %.3f baseline %.3f savings %.3f meanroom %.2f'%(r.predicted_cost,r.baseline_cost,r.predicted_savings,np.mean(r.room_temp_trajectory)))
