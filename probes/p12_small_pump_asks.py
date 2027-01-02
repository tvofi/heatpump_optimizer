"""P12: what the real plan asks for hot water from a SMALL pump (an exhaust-air pump's size), summer and winter: the spread of the running
steps' asks and the share within 15 % of the configured maximum. A new plan every half hour in the loop; the real model moves the tank. args: days"""
import sys
from dataclasses import replace
from datetime import datetime, timedelta
import numpy as np
import homeassistant.util.dt  # noqa: F401
import profiles
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

spot = np.array([0.5, 0.45, 0.4, 0.4, 0.45, 0.6, 1.1, 1.6, 1.8, 1.5, 1.2, 1.1, 1.0, 1.0, 1.1, 1.3, 1.7, 2.0, 1.9, 1.5, 1.1, 0.8, 0.7, 0.6])
H, DAYS = 24, int(sys.argv[1]) if len(sys.argv) > 1 else 2
for volume, max_kw, min_kw in ((180.0, 0.6, 0.3), (180.0, 1.0, 0.5), (300.0, 1.5, 0.5)):
    for season, mean in (("summer", 17.0), ("autumn", 7.0)):
        params = ThermalParameters.from_config(profiles.house(dhw=True, heat_pump_max_power=max_kw, heat_pump_min_power=min_kw, dhw_tank_volume=volume))
        model, t0, hots, spaces = ThermalModel(params), datetime(2026, 7, 5), [], []
        state = ThermalState(room_temperature=21.5, slab_temperature=22.0, outdoor_temperature=mean, dhw_temperature=50.0)
        for i in range(DAYS * 48):
            prices = np.repeat(np.roll(spot, -((i // 2) % 24)), 2)
            outs = mean + 4.0 * np.sin(((i + np.arange(2 * H)) % 48 / 2 - 9) / 24 * 2 * np.pi)
            state = replace(state, outdoor_temperature=float(outs[0]))
            plan = HeatPumpOptimizer(model, OptimizationConfig(horizon_hours=H, time_step_minutes=30)).optimize(
                inputs=profiles.solve_inputs(initial_state=state, prices=prices, outdoor_temps=outs, wind_speeds=np.zeros(2 * H),
                                             precipitation=np.zeros(2 * H), solar_radiation=np.zeros(2 * H), start_time=t0 + timedelta(minutes=30 * i)))
            hot = float(plan.dhw_power_schedule[0])
            space = float(plan.power_schedule[0])
            if hot > 0.05:
                hots.append(round(hot, 2))
            elif space > 0.05:
                spaces.append(round(space, 2))
            state = replace(state, dhw_temperature=float(plan.dhw_temp_trajectory[1]), room_temperature=float(plan.room_temp_trajectory[1]),
                            slab_temperature=float(plan.slab_temp_trajectory[1]) if hasattr(plan, "slab_temp_trajectory") else state.slab_temperature)
        for name, asks in (("hot water", hots), ("heating alone", spaces)):
            a = np.array(asks or [0.0])
            run = a[a >= min_kw] if np.any(a >= min_kw) else a
            print(f"tank {volume:.0f} l, max {max_kw} kW, {season}, {name}: {len(asks)} steps in {DAYS} days, {len(run)} at or over the minimum, their p90/p10 "
                  f"{np.percentile(run, 90) / max(np.percentile(run, 10), 1e-6):.2f}, within 15 % of the maximum {np.mean(run * 1.15 >= max_kw):.2f}; {asks[:16]}", flush=True)
