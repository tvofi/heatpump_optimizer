"""Probe: thermal_model.py:168 GUARD_OFF (_holiday_dhw_windows, `if not spec:` -> `if False:`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests python3 <scratchpad>/out/probes/thermal_model_168_GUARD_OFF.py
Instrumented: custom_components/heatpump_optimizer/thermal_model.py:_holiday_dhw_windows, read through
  ThermalParameters.from_config (the loader every install goes through) with NO holiday hot-water spec
  configured (the default), then dhw_schedule.windows_in_force (the reader the published in-window flag,
  boost and the draw learner share, D17-s3-51) and a 24 h HeatPumpOptimizer solve with DHW enabled on a
  holiday date (2026-12-25) whose OptimizationConfig.holiday_dates holds that date.
Metric keys: holiday_windows_field = params.dhw_holiday_windows; in_force_holiday = windows_in_force at
  2026-12-25 07:00 with the holiday calendar on; dhw_kwh = the plan's DHW kWh; dhw_min_0700_0830 = the
  planned tank temperature minimum over the 06:00-08:30 default window.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
if "tests" not in sys.path:
    sys.path.insert(0, "tests")
import numpy as np  # noqa: E402
from datetime import datetime  # noqa: E402
from heatpump_optimizer import dhw_schedule, const  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState  # noqa: E402
from profiles import solve_inputs  # noqa: E402

F = "custom_components/heatpump_optimizer/thermal_model.py"
L = 168
OLD = "    if not spec:"
ARMS = {"orig": None, "mutant": "    if False:", "null": OLD + "  # probe-null"}
HOL = datetime(2026, 12, 25)
N = 96

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    params = mod.ThermalParameters.from_config({const.CONF_DHW_ENABLED: True})
    in_force = dhw_schedule.windows_in_force(params, None, HOL.replace(hour=7), {HOL.date()})
    cfg = OptimizationConfig(horizon_hours=24, time_step_minutes=15, holiday_dates=frozenset({HOL.date()}))
    plan = HeatPumpOptimizer(ThermalModel(params), cfg).optimize(inputs=solve_inputs(
        initial_state=ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-5.0,
                                   dhw_temperature=42.0),
        prices=np.ones(N), outdoor_temps=np.full(N, -5.0), start_time=HOL))
    dhw = np.asarray(plan.dhw_power_schedule, dtype=float)
    traj = np.asarray(getattr(plan, "dhw_temp_trajectory", []) or [np.nan] * (N + 1), dtype=float)
    print(f"RESULT {arm}.holiday_windows_field={params.dhw_holiday_windows!r}")
    print(f"RESULT {arm}.in_force_holiday={in_force!r}")
    print(f"RESULT {arm}.dhw_kwh={dhw.sum() * 0.25:.4f} kWh")
    print(f"RESULT {arm}.dhw_min_0600_0830={np.nanmin(traj[24:35]):.3f} degC")
