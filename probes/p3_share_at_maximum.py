"""P3: how large a share of the running steps the real plan puts at the configured maximum, by weather and price.
The optimizer itself on profile houses; no learner."""
import sys
from datetime import datetime
import numpy as np
import homeassistant.util.dt  # noqa: F401
import profiles
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

H = 24
hours = np.arange(H)
spot = np.array([0.5, 0.45, 0.4, 0.4, 0.45, 0.6, 1.1, 1.6, 1.8, 1.5, 1.2, 1.1, 1.0, 1.0, 1.1, 1.3, 1.7, 2.0, 1.9, 1.5, 1.1, 0.8, 0.7, 0.6])
flat = np.ones(H)
for max_kw in (3.0, 2.0):
    for outdoor in (5.0, 0.0, -5.0, -10.0, -15.0, -20.0):
        for name, prices in (("spot", spot), ("flat", flat)):
            cfg = dict(profiles.house(dhw=False, heat_pump_max_power=max_kw, heat_pump_min_power=0.6), dhw_enabled=False)
            params = ThermalParameters.from_config(cfg)
            plan = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(horizon_hours=H, time_step_minutes=30)).optimize(
                inputs=profiles.solve_inputs(
                    initial_state=ThermalState(room_temperature=21.0, slab_temperature=25.0, outdoor_temperature=outdoor),
                    prices=np.repeat(prices, 2), outdoor_temps=np.full(2 * H, outdoor) + 2.0 * np.sin((np.arange(2 * H) / 2 - 9) / 24 * 2 * np.pi),
                    wind_speeds=np.zeros(2 * H), precipitation=np.zeros(2 * H), solar_radiation=np.zeros(2 * H), start_time=datetime(2027, 1, 5)))
            kw = np.asarray(plan.power_schedule, dtype=float)
            on = kw[kw > 0.3]
            print(f"max {max_kw} out {outdoor:>5} {name}: running {len(on)}/{len(kw)} steps, at the maximum {np.mean(on >= 0.98 * max_kw) if len(on) else 0:.2f}, "
                  f"at the minimum {np.mean(on <= 1.02 * 0.6) if len(on) else 0:.2f}, room end {plan.room_temp_trajectory[-1]:.1f}", flush=True)
