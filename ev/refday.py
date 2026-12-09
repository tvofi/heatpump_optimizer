"""Reviewer's check (rev-4202): reference_day with a priced source equals without (design 558aa60aa6 s5 part 2 null)."""
import math
from datetime import datetime, timezone
import numpy as np
from heatpump_optimizer import optimizer as om
N = 96
pr = 1.0 + 0.8 * np.sin(2 * np.pi * (np.arange(N) - 30) / 96.0)
out = np.full(N, -5.0)
for vol, mode in ((35.0, "none"), (750.0, "manual")):
    p = om.ThermalParameters(mixing_valve_mode=mode, buffer_tank_volume=vol); p.mixing_valve_target = 21.0
    o = om.HeatPumpOptimizer(om.ThermalModel(p), om.OptimizationConfig())
    st = om.ThermalState(room_temperature=20.5, slab_temperature=21.0, outdoor_temperature=-5.0, buffer_tank_temperature=35.0)
    t = datetime(2026, 1, 10, tzinfo=timezone.utc)
    off = o.reference_day(om.SolveInputs(state=st, start_time=t, forecast=om.ForecastSeries(prices=pr, outdoor_temps=out)))
    on = o.reference_day(om.SolveInputs(state=st, start_time=t, forecast=om.ForecastSeries(prices=pr, outdoor_temps=out,
        second_source=om.SecondSource(capacity_kw=np.full(N, math.inf), design_spread_k=5.0), source_cost=np.zeros(N))))
    print(f"REFDAY vol={vol} mode={mode} equal={off == on} off_kwh={off[1]} on_kwh={on[1]}")
