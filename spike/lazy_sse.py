"""The D9-s1-76 harness with the lazy least-run stage. Command: PYTHONPATH=tests/hastub python3 spike/lazy_sse.py"""
import os, runpy, sys
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import arms2
from heatpump_optimizer import dhw_planner as dp
dp.DhwPlanner._apply_dhw_min_run = arms2._lazy_min_run
sys.argv[1:] = ["--only", "winter_single_dhw,horizon_48h"]
runpy.run_path("dev/audit/rounds/round13/D9/s1-twin/sse_per_gradient.py", run_name="__main__")
