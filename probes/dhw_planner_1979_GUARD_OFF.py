"""Probe: dhw_planner.py:1979 GUARD_OFF (DhwPlanner._apply_dhw_min_run joint fast path).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/dhw_planner_1979_GUARD_OFF.py
Instrumented: custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run
  (the model's extend_dhw_temps is wrapped to count calls).
Metric keys: extend_calls = ThermalModel.extend_dhw_temps calls made by one
  _apply_dhw_min_run on a 96-step plan with 12 weak (0.3 kW) slots, a cold
  40 C tank and a 55 C ceiling, so raising all weak slots jointly fits;
  plan_sha = sha1 of the returned plan's float64 bytes (output identity).
Arms: orig (pristine source), mutant (line -> 'if False:'), null (comment-only edit).
"""
import os, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402  (sets thread pin + paths)
import numpy as np  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

F = "custom_components/heatpump_optimizer/dhw_planner.py"
L = 1979
OLD = "        if bool(np.all(joint_temps <= joint_limit + 1e-9)):"
ARMS = {"orig": None, "mutant": "        if False:", "null": OLD + "  # probe-null"}


def run(new):
    mod = _mut.load(F, L, OLD, new)
    p = ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3)
    model = ThermalModel(p)
    pl = mod.DhwPlanner(model, OptimizationConfig(horizon_hours=24, time_step_minutes=15), None, None)
    calls = [0]
    real = model.extend_dhw_temps

    def counted(*a, **k):
        calls[0] += 1
        return real(*a, **k)
    model.extend_dhw_temps = counted
    n = 96
    plan = np.zeros(n)
    plan[::8] = 0.3
    out = pl._apply_dhw_min_run(
        plan=plan, initial_temp=40.0, outdoor_temps=np.full(n, -5.0), draw_rates=np.zeros(n),
        dt=0.25, p_dhw_max=3.0, min_run_power=0.6, max_temp=np.full(n, 55.0))
    return calls[0], hashlib.sha1(np.asarray(out, dtype=np.float64).tobytes()).hexdigest()[:12], out


res = {}
for arm, new in ARMS.items():
    c, h, out = run(new)
    res[arm] = out
    print(f"RESULT {arm}.extend_calls={c} count")
    print(f"RESULT {arm}.plan_sha={h}")
print(f"RESULT plans_identical_orig_vs_mutant={bool(np.array_equal(res['orig'], res['mutant']))}")
