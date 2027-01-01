"""The D2-s1-72 harness's own two walks with the charge walked on the tank (arm walk). Command: PYTHONPATH=tests/hastub python3 spike/h72w.py"""
import os, runpy, sys
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import arms2
from heatpump_optimizer import optimizer
from heatpump_optimizer.thermal_model import ThermalModel
arms2._SOLVE["now"] = (58.0, np.zeros(96), .25)
ThermalModel.dhw_draw_rate = lambda self, h, *a, **k: 0.2  # the harness's own draw
with arms2.walk():
    runpy.run_path("dev/audit/rounds/round13/D2/s1-twin/h72_combi_store_below.py", run_name="__main__")
