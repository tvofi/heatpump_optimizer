"""P10: what the real plan asks for hot water in the hot-water season: the running steps' power, a new plan every half hour in the loop
(the real model moves the tank). No learner. args: days"""
import sys
from dataclasses import replace
from datetime import datetime, timedelta
import numpy as np
import homeassistant.util.dt  # noqa: F401
import profiles
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

spot = np.array([0.5, 0.45, 0.4, 0.4, 0.45, 0.6, 1.1, 1.6, 1.8, 1.5, 1.2, 1.1, 1.0, 1.0, 1.1, 1.3, 1.7, 2.0, 1.9, 1.5, 1.1, 0.8, 0.7, 0.6])
H, DAYS = 24, int(sys.argv[1]) if len(sys.argv) > 1 else 3
for volume, max_kw in ((180.0, 2.0), (180.0, 3.0), (300.0, 3.0)):
    for name in ("spot", "flat"):
        params = ThermalParameters.from_config(profiles.house(dhw=True, heat_pump_max_power=max_kw, heat_pump_min_power=0.6, dhw_tank_volume=volume))
        model, t0, asks = ThermalModel(params), datetime(2026, 7, 5), []
        state = ThermalState(room_temperature=23.0, slab_temperature=23.0, outdoor_temperature=16.0, dhw_temperature=50.0)
        for i in range(DAYS * 48):
            prices = np.repeat(np.roll(spot, -((i // 2) % 24)) if name == "spot" else np.ones(H), 2)
            outs = 17.0 + 5.0 * np.sin(((i + np.arange(2 * H)) % 48 / 2 - 9) / 24 * 2 * np.pi)
            state = replace(state, outdoor_temperature=float(outs[0]))
            plan = HeatPumpOptimizer(model, OptimizationConfig(horizon_hours=H, time_step_minutes=30)).optimize(
                inputs=profiles.solve_inputs(initial_state=state, prices=prices, outdoor_temps=outs, wind_speeds=np.zeros(2 * H),
                                             precipitation=np.zeros(2 * H), solar_radiation=np.zeros(2 * H), start_time=t0 + timedelta(minutes=30 * i)))
            hot = float(plan.dhw_power_schedule[0])
            if hot > 0.05:
                asks.append(round(hot, 2))
            state = replace(state, dhw_temperature=float(plan.dhw_temp_trajectory[1]))
        a = np.array(asks or [0.0])
        print(f"tank {volume:.0f} l, max {max_kw} kW, {name}: {len(asks)} hot-water steps in {DAYS} days, asks p10 {np.percentile(a, 10):.2f} median {np.median(a):.2f} "
              f"p90 {np.percentile(a, 90):.2f}, at the maximum {np.mean(a >= 0.98 * max_kw):.2f}; {asks[:24]}", flush=True)
