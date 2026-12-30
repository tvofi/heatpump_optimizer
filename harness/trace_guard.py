"""trace_guard.py ID: every hot-water build of one house of solves.py: the step missed after the greedy stage, and what the guard took back. cwd = tree."""
import sys, os, runpy
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
from heatpump_optimizer import dhw_planner as dp
real_walk = dp.walk_to_shortfall; ev = []; n = [0]
def walk(self, ctx, temps, frm, plan, draws, req, unreachable):
    k = real_walk(self, ctx, temps, frm, plan, draws, req, unreachable)
    if k is not None: ev.append((int(k), round(float(req[k] - temps[k+1]), 2), {int(j): round(float(plan[j]), 2) for j in np.flatnonzero(plan > 0)}))
    elif ev:
        n[0] += 1
        if n[0] <= int(os.environ.get("BUILDS", 1)):
            print(f"== greedy {n[0]}: need {np.round(req, 1).tolist()}\n   unreachable {sorted(map(int, unreachable))}")
            for e in ev[:int(os.environ.get('EV', 45))]: print("  ", e)
            print("   end temps", np.round(temps, 1).tolist())
        ev.clear()
    return k
dp.walk_to_shortfall = walk
os.environ.update(MODE="hot", ONLY=sys.argv[1]); sys.argv = ["s", "0", "1"]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "solves.py"), run_name="__main__")
