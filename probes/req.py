"""Whether the optimizer still answers for the hot-water requirement after a solve: usage req.py <tree>"""
import sys
sys.path[:0] = [sys.argv[1] + "/tests/hastub", sys.argv[1] + "/tests", sys.argv[1] + "/custom_components"]
import logging; logging.disable(logging.CRITICAL)
from heatpump_optimizer import optimizer as om, thermal_model as tm
from profiles import solve_inputs
import numpy as np
from datetime import datetime
p = tm.ThermalParameters(); p.dhw_enabled = True
o = om.HeatPumpOptimizer(tm.ThermalModel(p), om.OptimizationConfig(horizon_hours=6, time_step_minutes=30))
r = o.optimize(inputs=solve_inputs(initial_state=tm.ThermalState(dhw_temperature=45.0), prices=np.linspace(1, 2, 12), outdoor_temps=np.full(12, 2.0), start_time=datetime(2026, 1, 10)))
print("optimizer has _dhw_requirement:", hasattr(o, "_dhw_requirement"), "| result has it:", hasattr(r, "_dhw_requirement"), "|", r.status)
