"""Probe: dhw_planner.py:1774 CMP_BOUND (DhwPlanner._repair_dhw_floor, '<' -> '<=' on the min-run test).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/dhw_planner_1774_CMP_BOUND.py
Instrumented: custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor
  (added_power_for_heat_per_cop_kw is wrapped for OBSERVATION only, to read the room_kw the
  first round computes; it returns the real value unchanged).
Method (search over tank start t0 = 45 + k*1e-6 C, k<400): a 6-step, 1 h horizon, empty plan, 45 C tank, 60 C requirement at step 4, min-run 0.6 kW;
  step 1 is cheapest and its ceiling is walked ulp by ulp until the first-round top-up
  new_level = 0 + room_kw lands EXACTLY on min_run_power - 1e-9 (the only input where '<'
  and '<=' differ). Metric keys: plan1 = the repaired plan's step-1 power (kW, repr);
  plan_sha = sha1 of the whole repaired plan.
Arms: orig, mutant, null (comment-only edit), all at the found ceiling.
"""
import os, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

F = "custom_components/heatpump_optimizer/dhw_planner.py"
L = 1774
OLD = "                if new_level < min_run_power - 1e-9:"
ARMS = {"orig": None, "mutant": "                if new_level <= min_run_power - 1e-9:",
        "null": OLD + "  # probe-null"}
N, DT, MRP = 6, 1.0, 0.6
TARGET = MRP - 1e-9

MODS = {arm: _mut.load(F, L, OLD, new) for arm, new in ARMS.items()}
P = ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3)


def repair(mod, ceil1, observe=False, t0=45.0):
    pl = mod.DhwPlanner(ThermalModel(P), OptimizationConfig(horizon_hours=6, time_step_minutes=60), None, None)
    prices = np.array([2.0, 0.1, 1.0, 1.5, 1.8, 2.0])
    ctx = mod._DhwPlanContext(
        prices=prices, import_prices=prices, outdoor_temps=np.full(N, 5.0), humidity=None,
        n_steps=N, dt=DT, store=P.dhw_store, p_dhw_max=3.0, min_run_power=MRP, max_lead_steps=N)
    seen = []
    real = mod.added_power_for_heat_per_cop_kw

    def obs(params, power, hpc):
        v = real(params, power, hpc)
        seen.append(float(v))
        return v
    if observe:
        mod.added_power_for_heat_per_cop_kw = obs
    try:
        req = np.zeros(N)
        req[4] = 60.0
        mx = np.full(N, 65.0)
        mx[1] = ceil1
        out = pl._repair_dhw_floor(ctx, plan=np.zeros(N), initial_temp=t0, draw_rates=np.zeros(N),
                                   requirement=req, max_temp=mx)
    finally:
        mod.added_power_for_heat_per_cop_kw = real
    # seen[0] = needed, seen[1] = room_kw of the first candidate tried
    return out, (seen[1] if len(seen) > 1 else None)


orig = MODS["orig"]


def search(t0):
    """Bisect step 1's ceiling for room_kw ~ TARGET at tank t0, then test +-6 ulps for an exact hit."""
    lo, hi = 46.0, 64.0
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        _, r = repair(orig, mid, observe=True, t0=t0)
        if r is None or r > TARGET:
            hi = mid
        else:
            lo = mid
    c = lo
    for _ in range(6):
        c = float(np.nextafter(c, -np.inf))
    for _ in range(13):
        _, r = repair(orig, c, observe=True, t0=t0)
        if r == TARGET:
            return c
        c = float(np.nextafter(c, np.inf))
    return None


found = None
T0 = 45.0
for k in range(400):
    T0 = 45.0 + k * 1e-6
    found = search(T0)
    if found is not None:
        break
print(f"RESULT search_t0={T0!r} tries={k + 1}")
print(f"RESULT search_ceiling={found!r}")
if found is None:
    print("RESULT exact_hit=False (no ulp of the ceiling lands new_level exactly on min_run-1e-9)")
else:
    for arm, mod in MODS.items():
        out, _r = repair(mod, found, t0=T0)
        print(f"RESULT {arm}.plan1={float(out[1])!r} kW")
        print(f"RESULT {arm}.plan_sha={hashlib.sha1(np.asarray(out, dtype=np.float64).tobytes()).hexdigest()[:12]}")
