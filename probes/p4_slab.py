#!/usr/bin/env python3
"""p4_slab.py [minimum_kw] [maximum_kw] [days] [outdoor_c]: a pump that does exactly what the plan asks, its heat booked by the tree.

A level under the minimum is an average over the step (the pump cycles), so the metered MEAN of the interval is the
plan's level: the coordinator hands that mean (cycle_draw.mean_kw) to draw_range.space_draw_kw. No slab probe, so the
integration carries the slab itself on the booked draw (ThermalLearning._propagated_slab), here through the tree's own
space_draw_kw and the tree's own model step. Re-planned hourly. The house IS the model; the learned idle draw is unset.
"""
import sys
from dataclasses import replace
from datetime import datetime, timedelta

import numpy as np
import profiles
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

LOW, HIGH, DAYS, OUTDOOR = (float(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((1, 1.0), (2, 5.0), (3, 3), (4, 9.0)))
start = datetime(2026, 10, 5)
params = ThermalParameters(min_electrical_power=LOW, max_electrical_power=HIGH)
model = ThermalModel(params)
planner = HeatPumpOptimizer(ThermalModel(ThermalParameters(min_electrical_power=LOW, max_electrical_power=HIGH)),
                            OptimizationConfig(horizon_hours=24, time_step_minutes=30))
price = np.tile(profiles.prices("shoulder", start)[::2], 3)
still, outdoor = np.zeros(48), np.full(48, OUTDOOR)
state = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=OUTDOOR)
carried, draw = state.slab_temperature, dr.DrawRange()
args = (params,) if dr.running_kw.__code__.co_argcount > 2 else ()
used, rooms, gap, lost, cost, levels = 0.0, [], [], 0.0, 0.0, []
for h in range(int(24 * DAYS)):
    now, k = start + timedelta(hours=h), 2 * (h % 24)
    plan = planner.optimize(inputs=profiles.solve_inputs(
        initial_state=replace(state, slab_temperature=carried), prices=price[k:k + 48], outdoor_temps=outdoor,
        wind_speeds=still, precipitation=still, solar_radiation=still, start_time=now))
    for j in range(2):
        kw, before, hour = float(plan.power_schedule[j]), state, (h % 24) + j / 2
        state = model.simulate_step(before, kw, OUTDOOR, dt_hours=0.5, hour_of_day=hour)
        booked = dr.space_draw_kw(draw, kw, (kw, 0.0), *args, shared=False, space_served=True)
        carried = model.simulate_step(replace(before, slab_temperature=carried), booked, OUTDOOR, dt_hours=0.5, hour_of_day=hour).slab_temperature
        used, cost, lost = used + kw * 0.5, cost + kw * 0.5 * price[k + j], lost + (kw - booked) * 0.5
        if kw > 0.03:
            levels.append(kw)
        if h >= 24:
            rooms.append(state.room_temperature)
            gap.append(carried - state.slab_temperature)
print(f"pump {LOW:g}-{HIGH:g} kW, {OUTDOOR:g} C outdoors, {DAYS:g} days: used {used:.1f} kWh for {cost:.1f}; "
      f"{lost:.1f} kWh of it booked as no heat; half-hours running {len(levels)}, of them under half the minimum {sum(1 for v in levels if v < 0.5 * LOW)}")
print(f"   after the first day: carried slab minus true {np.mean(gap):+.2f} C (extreme {min(gap):+.2f}); room mean {np.mean(rooms):.2f}, "
      f"low {min(rooms):.2f}, high {max(rooms):.2f}")
