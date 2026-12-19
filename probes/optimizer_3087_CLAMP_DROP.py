"""Probe: optimizer.py:3087 CLAMP_DROP (OptimizationConfig.get_temp_bounds, `min(floor, setback)` -> `(floor)`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests python3 <scratchpad>/out/probes/optimizer_3087_CLAMP_DROP.py
Instrumented: custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.get_temp_bounds (the
  solve's per-step comfort floor), read directly and through a 24 h, 15-min HeatPumpOptimizer solve, with
  away.delivered_floor_c (the rail's floor, which reads holiday_setback itself) beside it.
Fixture: min_temp 20.0, day 07-22, holiday_comfort_day 19.0, holiday_comfort_night 17.0, on a holiday date
  (2026-12-25), outdoor -5 C, flat price 1.0, start room 20.5 C. Metric keys: floor_1200/floor_0300 =
  get_temp_bounds()[0] in degC; rail_1200 = delivered_floor_c at 12:00; plan_kwh, plan_cost (SEK), room_min
  (min planned room temperature over the day).
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
if "tests" not in sys.path:
    sys.path.insert(0, "tests")
import numpy as np  # noqa: E402
from datetime import datetime  # noqa: E402
from heatpump_optimizer import away  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from profiles import solve_inputs  # noqa: E402

F = "custom_components/heatpump_optimizer/optimizer.py"
L = 3087
OLD = "        return (floor if (setback := self.holiday_setback(hour, when)) is None else min(floor, setback), self.max_temp)"
NEW = "        return (floor if (setback := self.holiday_setback(hour, when)) is None else (floor), self.max_temp)"
ARMS = {"orig": None, "mutant": NEW, "null": OLD + "  # probe-null"}
HOL = frozenset({datetime(2026, 12, 25).date()})
N = 96
res = {}
for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    cfg = mod.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=20.0,
                                 max_temp=23.0, comfort_temp_day=21.0, comfort_temp_night=20.0,
                                 day_start_hour=7, day_end_hour=22, holiday_comfort_day=19.0,
                                 holiday_comfort_night=17.0, holiday_dates=HOL)
    f12 = cfg.get_temp_bounds(12.0, when=datetime(2026, 12, 25, 12))[0]
    f03 = cfg.get_temp_bounds(3.0, when=datetime(2026, 12, 25, 3))[0]
    rail = away.delivered_floor_c(cfg, None, datetime(2026, 12, 25, 12), HOL, 0.0, lambda x: None)
    params = ThermalParameters(room_thermal_mass=2.0, slab_thermal_mass=1.0, heat_loss_coefficient=0.3)
    prices = np.ones(N)
    plan = mod.HeatPumpOptimizer(ThermalModel(params), cfg).optimize(inputs=solve_inputs(
        initial_state=ThermalState(room_temperature=20.5, slab_temperature=21.0, outdoor_temperature=-5.0),
        prices=prices, outdoor_temps=np.full(N, -5.0), start_time=datetime(2026, 12, 25, 0, 0)))
    p = np.asarray(plan.power_schedule, dtype=float)
    res[arm] = p
    print(f"RESULT {arm}.floor_1200={f12:.2f} degC")
    print(f"RESULT {arm}.floor_0300={f03:.2f} degC")
    print(f"RESULT {arm}.rail_1200={rail:.2f} degC")
    print(f"RESULT {arm}.plan_kwh={p.sum() * 0.25:.4f} kWh")
    print(f"RESULT {arm}.plan_cost={float(np.dot(p, prices) * 0.25):.4f} SEK")
    print(f"RESULT {arm}.room_min={min(plan.room_temp_trajectory[1:]):.3f} degC")
for arm in ("mutant", "null"):
    print(f"RESULT {arm}.plan_maxabs_diff={float(np.max(np.abs(res[arm] - res['orig']))):.3e} kW")
