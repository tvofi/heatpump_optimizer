"""Reviewer's probe (#4857): the return instant's local-time conversion in away.comfort_lookup.
Metric: comfort for a return given in UTC with the home in Europe/Stockholm. Null: home in UTC."""
import sys; sys.path[:0]=["tests","custom_components"]
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from unittest import mock
from heatpump_optimizer import away
from heatpump_optimizer.optimizer import OptimizationConfig
o=OptimizationConfig(); ret=datetime(2026,1,14,6,30,tzinfo=timezone.utc)
for z in ("Europe/Stockholm","UTC"):
    with mock.patch.object(away.dt_util,"as_local",lambda d: d.astimezone(ZoneInfo(z))), mock.patch.object(away,"holiday_dates",return_value=frozenset()):
        good=away.comfort_lookup(o,None,None,ret)(ret)
    with mock.patch.object(away.dt_util,"as_local",lambda d: d), mock.patch.object(away,"holiday_dates",return_value=frozenset()):
        bad=away.comfort_lookup(o,None,None,ret)(ret)
    print(f"RESULT home={z} return=06:30Z local_comfort={good} without_conversion={bad} day_window={o.day_start_hour}-{o.day_end_hour}")
