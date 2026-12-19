"""Equivalence check: dhw_planner.py:1435 CLAMP_DROP (DhwPlanner._plan_dhw_min_cost headroom unclipped).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/dhw_planner_1435_CLAMP_DROP_equiv_check.py
The arms differ only where space demand exceeds p_total_max (headroom < 0). There the row
E/(cop dt) - disp <= headroom forces disp >= E/(cop dt) + excess: the excess adds a constant
premium*dt*excess to the objective and leaves the marginal price of E unchanged, so the
optimal E (the returned plan) should not move. Drives 24-step, 1 h horizons with varied
prices and a space demand that overshoots the 5 kW ceiling on several steps.
Metric: plan_maxabs_diff = max |plan_arm - plan_orig| kW; lp_fun = HiGHS objective (internal).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

F = "custom_components/heatpump_optimizer/dhw_planner.py"
L = 1435
OLD = "            headroom = np.clip(p_total_max - demand, 0.0, None)"
ARMS = {"orig": None, "mutant": "            headroom = (p_total_max - demand)", "null": OLD + "  # probe-null"}
N, DT = 24, 1.0
MODS = {a: _mut.load(F, L, OLD, n) for a, n in ARMS.items()}


def run(mod, seed):
    rng = np.random.default_rng(seed)
    p = ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3)
    pl = mod.DhwPlanner(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=60), None, None)
    prices = rng.uniform(0.05, 0.6, N)
    ctx = mod._DhwPlanContext(
        prices=prices, import_prices=prices, outdoor_temps=np.full(N, -5.0), humidity=None,
        n_steps=N, dt=DT, store=p.dhw_store, p_dhw_max=3.0, min_run_power=0.6, max_lead_steps=N)
    funs = []
    real = mod.linprog

    def rec(*a, **k):
        r = real(*a, **k)
        funs.append(float(r.fun))
        return r
    mod.linprog = rec
    try:
        req = np.full(N, 40.0)
        req[18:21] = 52.0
        demand = rng.uniform(2.0, 7.0, N)  # overshoots the 5 kW ceiling on ~40% of steps
        plan = pl._plan_dhw_min_cost(ctx, 42.0, req, np.full(N, 0.3), np.full(N, 60.0), demand, 5.0)
    finally:
        mod.linprog = real
    return plan, funs[0]


worst = {"mutant": 0.0, "null": 0.0}
fun_shift = []
for seed in range(20):
    o, fo = run(MODS["orig"], seed)
    for arm in ("mutant", "null"):
        x, fx = run(MODS[arm], seed)
        worst[arm] = max(worst[arm], float(np.max(np.abs(x - o))))
        if arm == "mutant":
            fun_shift.append(fx - fo)
print(f"RESULT cases=20 orig.plan_maxabs_diff=0.000e+00 kW")
print(f"RESULT mutant.plan_maxabs_diff={worst['mutant']:.3e} kW")
print(f"RESULT null.plan_maxabs_diff={worst['null']:.3e} kW")
print(f"RESULT mutant.lp_fun_shift_min={min(fun_shift):.4f} max={max(fun_shift):.4f} (internal objective only)")
