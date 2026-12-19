"""Probe: dhw_planner.py:1732 CMP_BOUND (DhwPlanner._repair_dhw_floor, room_c '> 0.01' -> '>= 0.01').

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/dhw_planner_1732_CMP_BOUND.py
Method (search over tank start t0 = 45 + k*1e-6 C, k<300): 6-step, 1 h horizon; the plan already runs step 1 at 1.0 kW (above the 0.6 kW min run),
tank t0, a 60 C requirement at step 4, step 1 cheapest. Step 1's ceiling is bisected for the
edge where the original starts topping step 1 above its 1.0 kW (room_c crosses 0.01 K), then walked ulp by ulp
comparing the arms: the only inputs where they differ are room_c == 0.01 exactly. No
instrumentation of production code. Metric keys: plan1 = repaired plan's step-1 power (kW, repr);
plan_sha = sha1 of the whole repaired plan.
Arms: orig, mutant, null (comment-only edit), at the first ceiling where orig != mutant.
"""
import os, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

F = "custom_components/heatpump_optimizer/dhw_planner.py"
L = 1732
OLD = "            usable &= room_c > 0.01"
ARMS = {"orig": None, "mutant": "            usable &= room_c >= 0.01", "null": OLD + "  # probe-null"}
N, DT, MRP = 6, 1.0, 0.6
MODS = {arm: _mut.load(F, L, OLD, new) for arm, new in ARMS.items()}
P = ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3)


def repair(mod, ceil1, t0=45.0):
    pl = mod.DhwPlanner(ThermalModel(P), OptimizationConfig(horizon_hours=6, time_step_minutes=60), None, None)
    prices = np.array([2.0, 0.1, 1.0, 1.5, 1.8, 2.0])
    ctx = mod._DhwPlanContext(
        prices=prices, import_prices=prices, outdoor_temps=np.full(N, 5.0), humidity=None,
        n_steps=N, dt=DT, store=P.dhw_store, p_dhw_max=3.0, min_run_power=MRP, max_lead_steps=N)
    req = np.zeros(N)
    req[4] = 60.0
    mx = np.full(N, 65.0)
    mx[1] = ceil1
    plan = np.zeros(N)
    plan[1] = 1.0
    return pl._repair_dhw_floor(ctx, plan=plan, initial_temp=t0, draw_rates=np.zeros(N),
                                requirement=req, max_temp=mx)


o = MODS["orig"]
m = MODS["mutant"]


def search(t0):
    topped = lambda c: float(repair(o, c, t0)[1]) > 1.0  # noqa: E731
    lo, hi = 50.0, 65.0
    if topped(lo) or not topped(hi):
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if topped(mid):
            hi = mid
        else:
            lo = mid
    c = lo
    for _ in range(8):
        c = float(np.nextafter(c, -np.inf))
    for _ in range(17):
        if not np.array_equal(repair(o, c, t0), repair(m, c, t0)):
            return c
        c = float(np.nextafter(c, np.inf))
    return None


found = None
for k in range(300):
    T0 = 45.0 + k * 1e-6
    found = search(T0)
    if found is not None:
        break
print(f"RESULT search_t0={T0!r} tries={k + 1}")
print(f"RESULT witness_ceiling={found!r}")
if found is not None:
    for arm, mod in MODS.items():
        out = repair(mod, found, T0)
        print(f"RESULT {arm}.plan1={float(out[1])!r} kW")
        print(f"RESULT {arm}.plan_sha={hashlib.sha1(np.asarray(out, dtype=np.float64).tobytes()).hexdigest()[:12]}")
        print(f"RESULT {arm}.plan={np.round(out, 6).tolist()}")
