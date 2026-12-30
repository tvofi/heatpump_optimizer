import re,sys; sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from datetime import datetime
from profiles import solve_inputs
from heatpump_optimizer import dhw_planner as _sc_dp
from heatpump_optimizer.thermal_model import *
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
s=open('<repo>/tests/features_dhw.py').read(); a=s.index('_gwy_far_p = '); b=s.index('R.check("a missed hour is served')
exec(s[a:b].replace('_sc_dp.owed_gaps','(getattr(_sc_dp,"owed_gaps",None) or _sc_dp.hot_water_gaps)')); print(_gwy_far_missed, _gwy_far_res.predicted_cost)
