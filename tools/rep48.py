import sys,os; os.chdir(sys.argv[1]); sys.path[:0]=['.','tests','custom_components','tests/hastub']
import numpy as np, golden as g
from profiles import solve_inputs
from heatpump_optimizer.thermal_model import ThermalParameters as P
if len(sys.argv)>2: P.dhw_tank_setpoint=property(lambda s,o=P.dhw_tank_setpoint.fget: o(s) if s.one_store or s.pump_max_outlet_c is None else min(o(s),s.pump_max_outlet_c))
for outlet in (48.0,None):
  for out in (None,):
    m=g.make(hours=48,config_overrides={"dhw_setpoint":55.0,"dhw_min_temperature":42.0},state_overrides={"dhw_temperature":38.0},param_overrides={"pump_max_outlet_c":outlet},opt_overrides={})
    r=g.solve(m) if hasattr(g,'solve') else None
    if r is None:
        r=m['optimizer'].optimize(inputs=solve_inputs(initial_state=m['state'],prices=m['prices'],outdoor_temps=m['outdoor'],start_time=g.START))
    d,s,p=np.array(r.dhw_power_schedule),np.array(r.power_schedule),np.array(m['prices'])[:len(r.power_schedule)]
    t=np.array(r.dhw_temp_trajectory)
    print(outlet,'hot %.2f all %.2f SEK, %.1f kWh, max %.2f, miss<42 %.2f'%((p*d).sum()*.25,(p*(d+s)).sum()*.25,d.sum()*.25,t.max(),np.maximum(42-t,0).sum()*.25))
