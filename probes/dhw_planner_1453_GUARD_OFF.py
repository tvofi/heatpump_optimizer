"""Probe: dhw_planner.py:1453 GUARD_OFF (DhwPlanner._plan_dhw_min_cost drops the contention block when no premium).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/dhw_planner_1453_GUARD_OFF.py
Instrumented: custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost
  (the module-level ``linprog`` it calls is wrapped to record the A_ub shape).
Metric keys: lp_cells = rows*cols of the first A_ub the DHW cost LP is handed,
  on a 96-step, 15-minute horizon at a FLAT price (so every displacement premium
  is 0 and the guard fires on the original) with space demand 1 kW under a 5 kW
  compressor ceiling; plan_maxabs_diff = max |plan_orig - plan_arm| in kW.
Arms: orig, mutant (line -> 'if False:'), null (comment-only edit).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402
from dataclasses import replace  # noqa: E402,F401
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

F = "custom_components/heatpump_optimizer/dhw_planner.py"
L = 1453
OLD = "            if not np.any(premium > 1e-9):"
ARMS = {"orig": None, "mutant": "            if False:", "null": OLD + "  # probe-null"}
N, DT = 96, 0.25


def run(new):
    mod = _mut.load(F, L, OLD, new)
    p = ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3)
    pl = mod.DhwPlanner(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15), None, None)
    prices = np.full(N, 0.30)
    ctx = mod._DhwPlanContext(
        prices=prices, import_prices=prices, outdoor_temps=np.full(N, -5.0), humidity=None,
        n_steps=N, dt=DT, store=p.dhw_store, p_dhw_max=3.0, min_run_power=0.6, max_lead_steps=N)
    shapes = []
    real = mod.linprog

    def rec(c, A_ub=None, **k):
        shapes.append(A_ub.shape)
        return real(c, A_ub=A_ub, **k)
    mod.linprog = rec
    req = np.full(N, 40.0)
    req[72:80] = 52.0
    plan = pl._plan_dhw_min_cost(ctx, 45.0, req, np.zeros(N), np.full(N, 60.0),
                                 np.full(N, 1.0), 5.0)
    return shapes, plan


out = {}
for arm, new in ARMS.items():
    shapes, plan = run(new)
    out[arm] = plan
    r, c = shapes[0]
    print(f"RESULT {arm}.lp_shape={r}x{c}")
    print(f"RESULT {arm}.lp_cells={r * c} count")
    print(f"RESULT {arm}.lp_solves={len(shapes)} count")
for arm in ("mutant", "null"):
    print(f"RESULT {arm}.plan_maxabs_diff={float(np.max(np.abs(out[arm] - out['orig']))):.3e} kW")
print(f"RESULT orig.plan_kwh={float(out['orig'].sum() * DT):.6f} kWh")
print(f"RESULT mutant.plan_kwh={float(out['mutant'].sum() * DT):.6f} kWh")
