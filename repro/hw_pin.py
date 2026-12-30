"""The warm-night half width on this tree: with the hold clamp, and with max(q_hold, 0.0) taken out."""
import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
import re
p='custom_components/heatpump_optimizer/sysid.py'
from heatpump_optimizer import sysid as s
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer.const import *
import guard_pins as g, inspect
src=inspect.getsource(s._declared_night_halfwidth); assert src.count('max(q_hold, 0.0)')==1
t=ThermalParameters(two_zone_enabled=True,mixing_valve_mode='smart_write',valve_write_configured=True,buffer_tank_volume=200.0,mixing_valve_target=21.0)
a=(s.SysIdConfig(gains_prior_kw=2.0,step_hours=2.0,relax_hours=2.0),(0.15,5.0),(1.0,20.0),t,(21.0,22.0,0.25),8,2.0)
real=s._declared_night_halfwidth(*a)
exec(src.replace('max(q_hold, 0.0)','q_hold'),s.__dict__); print('clamped',real,'mutant',s._declared_night_halfwidth(*a))
