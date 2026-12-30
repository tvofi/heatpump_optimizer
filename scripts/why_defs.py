from dataclasses import replace as _why_replace  # noqa: E402
from datetime import datetime, timedelta, timezone as _why_tz  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from unittest import mock as _why_mock  # noqa: E402
from zoneinfo import ZoneInfo as _WhyZone  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer import payload as _why_pay, slot_drivers as _why, valve_store as _why_vs, zone_groups as _why_zg  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _WhyOpt, OptimizationConfig as _WhyCfg  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _WhyTM, ThermalParameters as _WhyTP, ThermalState as _WhyState  # noqa: E402
from profiles import solve_inputs as _why_inputs  # noqa: E402

_WHY_T0 = datetime(2026, 1, 15, 14, 0, tzinfo=_why_tz.utc)
_WHY_HOUR = (14 + np.arange(96) / 4) % 24
_WHY_DEAR = np.where((_WHY_HOUR >= 14) & (_WHY_HOUR < 22), 3.0, np.where((_WHY_HOUR >= 10) & (_WHY_HOUR < 14), 2.1, 2.33))
_WHY_AWAY = dict(target_temp=18.0, min_temp=18.0, max_temp=23.0)
_WHY_HOME = dict(target_temp=21.0, min_temp=19.0, max_temp=23.0)


def _why_solve(prices, outdoor, room, cfg=_WHY_AWAY, tank=55.0, limits=None, source=None, **params):
    n = len(prices)
    opt = _WhyOpt(_WhyTM(_WhyTP(**params)), _WhyCfg(horizon_hours=n // 4, time_step_minutes=15, **cfg))
    asked = _why_inputs(
        initial_state=_WhyState(room_temperature=room, upper_floor_temperature=room, lower_floor_temperature=room + 0.2,
                               slab_temperature=22.0, outdoor_temperature=outdoor, dhw_temperature=tank),
        prices=prices, outdoor_temps=np.full(n, outdoor), start_time=_WHY_T0, **(limits or {}))
    if source is not None:
        asked = _why_replace(asked, forecast=_why_replace(asked.forecast, second_source=_why_vs.SecondSource(
            capacity_kw=np.full(n, 2.0), design_spread_k=5.0), source_cost=np.full(n, source)))
    return opt, opt.optimize(inputs=asked)


def _why_same_plan(a, b):
    return (a.power_schedule, a.dhw_power_schedule, a.predicted_cost, a.objective_value, a.room_temp_trajectory) == (
        b.power_schedule, b.dhw_power_schedule, b.predicted_cost, b.objective_value, b.room_temp_trajectory)


