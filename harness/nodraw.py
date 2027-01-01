"""house2.py with one lever: while anyone is away the plan (and so the plant, which follows it) carries no hot-water draws, reheat included. NODRAW=0 is the control."""
import os, runpy, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
from heatpump_optimizer import away
real = away.solve_bands; N = [0, 0]
def bands(o, t, state=None, w=()):
    cfg, dhw = real(o, t, state, w); N[0] += 1
    if os.environ.get("NODRAW", "1") == "1" and state is not None and state.active and "dhw_daily_consumption" not in dhw:
        dhw["dhw_daily_consumption"] = 0.0; N[1] += 1
    return cfg, dhw
away.solve_bands = bands
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "house2.py"), run_name="__main__")
print("LEVER calls", N[0], "changed", N[1])
