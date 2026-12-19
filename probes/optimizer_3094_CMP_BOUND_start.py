"""Probe: optimizer.py:3094 CMP_BOUND (OptimizationConfig.holiday_setback, `start <= hour` -> `start < hour`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests python3 <scratchpad>/out/probes/optimizer_3094_CMP_BOUND_start.py
Instrumented: custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.holiday_setback,
  read through OptimizationConfig.get_temp_bounds (the solve's per-step comfort floor) and
  away.delivered_floor_c (the floor the space pump's and power guard's rails hold).
Fixture: min_temp 20.0, day 07-22, holiday_comfort_day 19.0, holiday_comfort_night 17.0, on a
  holiday date (2026-12-25). Metric keys: floor_0700 = get_temp_bounds(7.0, 07:00)[0] in degC;
  rail_0700 = delivered_floor_c at 07:00 in degC; plan: a 24 h, 15-min HeatPumpOptimizer solve
  from 00:00 on the holiday with prices 3.0 over 06:00-08:00 and 1.0 elsewhere, reporting the
  space plan's kWh, cost and the room temperature at the 07:00 step.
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
L = 3094
OLD = "        return self.holiday_comfort_day if start <= hour < end else self.holiday_comfort_night"
MUT = os.environ.get("PROBE_MUT", "start")
NEW = {"start": OLD.replace("start <= hour", "start < hour"),
       "end": OLD.replace("hour < end", "hour <= end")}[MUT]
HOUR = 7.0 if MUT == "start" else 22.0
ARMS = {"orig": None, "mutant": NEW, "null": OLD + "  # probe-null"}
HOL = frozenset({datetime(2026, 12, 25).date()})
N = 96


def run(new):
    mod = _mut.load(F, L, OLD, new)
    cfg = mod.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=20.0,
                                 max_temp=23.0, comfort_temp_day=21.0, comfort_temp_night=20.0,
                                 day_start_hour=7, day_end_hour=22, holiday_comfort_day=19.0,
                                 holiday_comfort_night=17.0, holiday_dates=HOL)
    when = datetime(2026, 12, 25, int(HOUR), 0)
    floor = cfg.get_temp_bounds(HOUR, when=when)[0]
    rail = away.delivered_floor_c(cfg, None, when, HOL, 0.0, lambda x: None)
    params = ThermalParameters(room_thermal_mass=2.0, slab_thermal_mass=1.0, heat_loss_coefficient=0.3)
    prices = np.ones(N)
    k = int(HOUR * 4)
    prices[k - 4:k + 4] = 3.0
    plan = mod.HeatPumpOptimizer(ThermalModel(params), cfg).optimize(inputs=solve_inputs(
        initial_state=ThermalState(room_temperature=20.5, slab_temperature=21.0, outdoor_temperature=-5.0),
        prices=prices, outdoor_temps=np.full(N, -5.0), start_time=datetime(2026, 12, 25, 0, 0)))
    p = np.asarray(plan.power_schedule, dtype=float)
    return floor, rail, p, float(np.dot(p, prices) * 0.25), plan.room_temp_trajectory[k]


res = {}
for arm, new in ARMS.items():
    floor, rail, p, cost, t = run(new)
    res[arm] = p
    tag = f"{int(HOUR):02d}00"
    print(f"RESULT {arm}.floor_{tag}={floor:.2f} degC")
    print(f"RESULT {arm}.rail_{tag}={rail:.2f} degC")
    print(f"RESULT {arm}.plan_kwh={p.sum() * 0.25:.4f} kWh")
    print(f"RESULT {arm}.plan_cost={cost:.4f} SEK")
    print(f"RESULT {arm}.room_{tag}={t:.3f} degC")
for arm in ("mutant", "null"):
    print(f"RESULT {arm}.plan_maxabs_diff={float(np.max(np.abs(res[arm] - res['orig']))):.3e} kW")
