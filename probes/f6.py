"""Whether disinfection_solve.solve answers at a tree (F6): usage f6.py <tree>"""
import os, sys
t = sys.argv[1]
sys.path[:0] = [t + "/tests/hastub", t + "/tests", t + "/custom_components", t + "/dev/audit/harnesses"]
os.chdir(t)
import logging
logging.disable(logging.CRITICAL)
from datetime import datetime
import numpy as np
import disinfection_solve as d
from heatpump_optimizer import optimizer as om, thermal_model as tm
p = tm.ThermalParameters()
p.dhw_enabled = True
o = np.zeros(12)
try:
    r = d.solve(p, om.OptimizationConfig(horizon_hours=6, time_step_minutes=30), tm.ThermalState(dhw_temperature=45.0), np.linspace(1, 2, 12), o + 2.0, o, o, o, datetime(2026, 1, 10))
    print("solve answers, need", len(r["need"]), "steps,", r["status"])
except Exception as err:
    print("solve raises", type(err).__name__, str(err)[:120])
