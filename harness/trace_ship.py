"""trace_ship.py ID: what each stage of the last hot-water plan of a house leaves missed (K, steps): into ship_charges, after commit_charges, after hold_to_the_hour. cwd = tree."""
import sys, os, runpy
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp
rs, rc, rh, ro = dc.ship_charges, dc.commit_charges, dc.hold_to_the_hour, []
def show(tag, planner, store, limits, plan):
    t = np.asarray(planner._ctx_temps(*store, np.asarray(plan, float)), float); need = np.minimum(np.asarray(limits[0], float), np.asarray(limits[1], float)); g = np.maximum(need - t[1:], 0)
    ro.append(f"  {tag:7s} missed {g.sum():.2f} at { {int(i): round(float(g[i]), 2) for i in np.flatnonzero(g > .05)} } plan { {int(j): round(float(plan[j]), 2) for j in np.flatnonzero(np.asarray(plan) > 0)} }")
def ship(planner, plan, store, limits, *a, **k):
    ro.append("ship_charges"); show("in", planner, store, limits, plan); ctx = (planner, store, limits)
    def commit(*b, **c): r = rc(*b, **c); show("commit", *ctx, r); return r
    dc.commit_charges = commit; r = rs(planner, plan, store, limits, *a, **k); dc.commit_charges = rc; show("held", *ctx, r); return r
dc.ship_charges = ship
for m in (dp,):
    if hasattr(m, "ship_charges"): m.ship_charges = ship
os.environ.update(MODE="hot", ONLY=sys.argv[1]); sys.argv = ["s", "0", "1"]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "solves.py"), run_name="__main__"); print("\n".join(ro))
