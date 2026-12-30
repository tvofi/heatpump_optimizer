"""Second bound, "able": the same tank charged in every step with the most that ends it under the plan's own ceiling, never under the pump's block, never
forced off nor started on a tank too warm (the limits ship_charges gets). It is a plan the pump can run, so where it misses less, a servable need was missed.
served.py LO HI: is a need missed that the store could serve? Houses of solves.py MODE=hot (cwd = tree): K missed by the shipped plan against the
K missed by the same tank charged at full power in every free step (the most any plan can do), step by step."""
import sys, os, io, json, runpy, contextlib
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
from heatpump_optimizer import optimizer as om, dhw_planner as dp
from heatpump_optimizer import dhw_charges as dc
last = {}; rs = dc.ship_charges
def ship(planner, plan, store, limits, forced_off, start_below, *a, **k): last["c"] = (planner, store, limits, forced_off, start_below); return rs(planner, plan, store, limits, forced_off, start_below, *a, **k)
dc.ship_charges = ship
for mod in (dp, om):
    if hasattr(mod, "ship_charges"): mod.ship_charges = ship
def able(need, n):
    planner, store, limits, off, below = last["c"]; ctx = store[0]; walk = lambda q: np.asarray(planner._ctx_temps(*store, q) if False else planner._ctx_temps(*store, q), float)
    ceil = np.asarray(limits[1], float) * np.ones(n); block = max(ctx.min_run_power, 0.); q = np.zeros(n)
    for i in range(n):
        t = walk(q)
        if (off is not None and off[i]) or (below is not None and (i == 0 or q[i - 1] <= 0) and t[i] > np.max(below)): continue
        lo, hi = 0., float(ctx.p_dhw_max)
        for _ in range(9):
            m = hi if _ == 0 else (lo + hi) / 2; q[i] = m
            if walk(q)[i + 1] <= ceil[i] + 1e-6:
                lo = m
                if _ == 0: break
            elif _: hi = m
        q[i] = lo if lo >= block else 0.
    return np.maximum(need - walk(q)[1:], 0), float(ceil.max()), None if below is None else float(np.max(below)), block
real = om.HeatPumpOptimizer.optimize; box = []
def optimize(self, *a, **k):
    r = real(self, *a, **k); w = k["inputs"]; req = self._dhw_requirement
    try:
        t = np.asarray(r.dhw_temp_trajectory, float); n = len(req); p = self.model.params; dt = self.config.time_step_minutes / 60
        clock = (w.start_time.hour + np.arange(n) * dt) % 24 if hasattr(w, "start_time") else np.arange(n) * dt
        walk = lambda q: np.asarray(self.model.simulate_dhw_only(initial_temp=float(t[0]), dhw_power_schedule=q, outdoor_temps=np.asarray(w.forecast.outdoor_temps)[:n], draw_rates=self.model.dhw_draw_rates(clock), dt_hours=dt))
        need = np.asarray(req, float); ship_, full, same = np.maximum(need - t[1:], 0), np.maximum(need - walk(np.full(n, p.max_electrical_power))[1:], 0), np.abs(walk(np.asarray(r.dhw_power_schedule, float)) - t).max()
        ship = ship_; ab, top, sb, block = able(need, n); extra = np.maximum(ship - ab, 0); gain = ship.sum() - ab.sum(); box.append(dict(ship=round(float(ship.sum()), 2), full=round(float(full.sum()), 2), able=round(float(ab.sum()), 2), able_less=bool(gain > .05), ceiling=round(top, 1), start_below=sb, block=round(float(block), 2), needmax=round(float(need.max()), 1), extra=round(float(extra.sum()), 2), worst=round(float(extra.max()), 2), at=np.flatnonzero(extra > .06).tolist()[:12], walk_err=round(float(same), 3), over=round(float(np.max(walk(np.full(n, p.max_electrical_power)))), 1)))
    except Exception as e: box.append(dict(err=repr(e)[:200]))
    return r
om.HeatPumpOptimizer.optimize = optimize; os.environ["MODE"] = "hot"
out = io.StringIO()
with contextlib.redirect_stdout(out): runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "solves.py"), run_name="__main__")
for a, b in zip([json.loads(x) for x in out.getvalue().splitlines() if x[:1] == "{"], box): print(json.dumps({**b, "i": a.get("i"), "miss": a.get("miss"), "house": a.get("house")}), flush=True)
