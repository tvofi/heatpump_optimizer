#!/usr/bin/env python3
"""p6_top.py: a mild spell, a 1.5-5 kW pump entered as 1-5 kW, its store taken at the running floor (D2-s4-04's home).

Twelve ceiling-probe intervals read 1.5 kW (the house's load held the pump at its floor). Then ordinary half-hours: the plan
asks its least, which is the band's own minimum as solve_band books it, and the pump draws its floor, under a set-point below
the ceiling (35 of 50 C: DrawRange._evidence calls such a draw no evidence of the maximum). Printed: when the booked top
moves, and what the real solver then pays for the next cold day with that top, the pump's true range against the booked one.
"""
from datetime import datetime
from types import SimpleNamespace as NS

import numpy as np
import profiles
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

CAP = NS(plan_writes_power=lambda: False)
params = ThermalParameters(min_electrical_power=1.0, max_electrical_power=5.0)
for command, told in (((35.0, 50.0), "set-point 35 of 50 C"), ((50.0, 50.0), "ceiling written"), (None, "no set-point written")):
    d, t0, last = dr.DrawRange(), 1.8e9, None
    for i in range(12):
        d.observe_ceiling(1.5, t0 + 1800.0 * i)
    t0 += 12 * 1800.0
    print(told)
    for n in range(0, 24 * 2 * 7 + 1):
        band = dr.solve_band(d, params, CAP, t0 + 1800.0 * n, applies_floor=True)
        seen = (round(band.min_kw, 2), round(band.max_kw, 2), band.reason)
        if seen != last:
            print(f"   after {n:3d} ordinary half-hours ({n / 2:.0f} h of running): booked {seen}")
            last = seen
        d.observe(1.5, band.min_kw, 1.0, 5.0, command)


def day(top, outdoor):
    p = ThermalParameters(min_electrical_power=1.5, max_electrical_power=top)
    start, still = datetime(2026, 11, 2), np.zeros(48)
    planner = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=30))
    price = np.tile(profiles.prices("shoulder", start)[::2], 2)[:48]
    plan = planner.optimize(inputs=profiles.solve_inputs(
        initial_state=ThermalState(room_temperature=20.5, slab_temperature=23.0, outdoor_temperature=outdoor), prices=price,
        outdoor_temps=np.full(48, outdoor), wind_speeds=still, precipitation=still, solar_radiation=still, start_time=start))
    power = np.asarray(plan.power_schedule, dtype=float)
    return f"{float(np.sum(power * price)) * 0.5:.1f} for {np.sum(power) * 0.5:.1f} kWh, room {min(plan.room_temp_trajectory):.1f}-{max(plan.room_temp_trajectory):.1f}"


for outdoor in (8.0, -5.0):
    print(f"a day at {outdoor:g} C: top 5 kW {day(5.0, outdoor)}; top 1.6 kW {day(1.6, outdoor)}")
