"""Circulation pump exactly one lead (30 min) before a window; then the whole approach."""
from datetime import datetime, timedelta, timezone
from custom_components.heatpump_optimizer.pump_schedule import vvc_should_run_at
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
from custom_components.heatpump_optimizer import const as c
p = ThermalParameters.from_config({c.CONF_DHW_ENABLED: True, c.CONF_DHW_WINDOWS: "17:00-22:00"})
for m in (15, 30, 45):
    print(m, vvc_should_run_at(datetime(2026, 1, 12, 16, m, tzinfo=timezone.utc), p, 30.0))
