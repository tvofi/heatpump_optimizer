#!/usr/bin/env python3
"""p5_cycling.py <minimum_kw> <draw_kw> [interval_min] [outdoor_c] [days]: the heat booked for a pump that cycles on its own.

The pump is let run and keeps its own flow temperature: on under the curve less 0.3 C, off over it plus 0.3 C, at draw_kw while on
and 0.03 kW while off; with "steady" as 6th argument it instead modulates and draws draw_kw all the time. The house IS the
model, walked minute by minute. The meter's changes go through the tree's own CycleDraw (note, close) and the closed mean
through the tree's own draw_range.space_draw_kw, as ThermalLearning._space_interval does; no slab probe, so the slab is
carried on what was booked (_propagated_slab). Printed: heat booked, the carried slab against the true one, and what the
real solver then asks for over the next day from each of the two.
"""
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import numpy as np
import profiles
from heatpump_optimizer import cycle_draw, draw_range as dr
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

arg = sys.argv[1:]
LOW, DRAW = float(arg[0]), float(arg[1])
MINUTES, OUTDOOR, DAYS = (float(arg[i]) if len(arg) > i else d for i, d in ((2, 30), (3, 5.0), (4, 4)))
STEADY = len(arg) > 5
STANDBY = 0.03
START = datetime(2026, 11, 2, tzinfo=timezone.utc)


def params():
    return ThermalParameters(min_electrical_power=LOW, max_electrical_power=max(LOW * 1.1, 5.0 if LOW < 2 else LOW * 1.1))


p, model = params(), ThermalModel(params())
args = (p,) if dr.running_kw.__code__.co_argcount > 2 else ()
cop = float(model.cop_at(OUTDOOR)) if hasattr(model, "cop_at") else None
# the curve: the slab that holds 21 C at this outdoor temperature, by the house's own balance
need_kw = p.heat_loss_coefficient * (21.0 - OUTDOOR) - p.internal_gains
curve = 21.0 + need_kw / p.slab_heat_transfer
state = ThermalState(room_temperature=21.0, slab_temperature=curve, outdoor_temperature=OUTDOOR)
carried, meter, on = curve, cycle_draw.CycleDraw(), False
draw = dr.DrawRange()
meter.note(START, STANDBY)
gaps, rooms, drawn, booked_kwh, runs, lost = [], [], 0.0, 0.0, [], 0
opening, began = state, None
for m in range(int(DAYS * 1440)):
    now = START + timedelta(minutes=m)
    want = True if STEADY else (state.slab_temperature < curve + 0.3 if on else state.slab_temperature < curve - 0.3)
    if want != on:
        on = want
        meter.note(now, DRAW if on else STANDBY)
        if on:
            began = m
        elif began is not None:
            runs.append(m - began)
    state = model.simulate_step(state, DRAW if on else 0.0, OUTDOOR, dt_hours=1 / 60, hour_of_day=(m % 1440) / 60)
    drawn += (DRAW if on else 0.0) / 60
    if (m + 1) % MINUTES == 0:
        meter.close(now + timedelta(minutes=1), DRAW if on else STANDBY)
        kw = dr.space_draw_kw(draw, meter.closed, (1.0, 0.0), *args, shared=False, space_served=True)
        booked_kwh += kw * MINUTES / 60
        lost += meter.closed > 0.1 and kw <= 0.0
        end = model.simulate_step(replace(opening, slab_temperature=carried), kw, OUTDOOR, dt_hours=MINUTES / 60, hour_of_day=(m % 1440) / 60)
        carried, opening = end.slab_temperature, state
        if m >= 1440:
            gaps.append(carried - state.slab_temperature)
            rooms.append(state.room_temperature)

planner = HeatPumpOptimizer(ThermalModel(params()), OptimizationConfig(horizon_hours=24, time_step_minutes=30))
price = np.tile(profiles.prices("shoulder", datetime(2026, 11, 2))[::2], 2)[:48]
still = np.zeros(48)


def asks(slab):
    plan = planner.optimize(inputs=profiles.solve_inputs(
        initial_state=replace(state, slab_temperature=slab), prices=price, outdoor_temps=np.full(48, OUTDOOR),
        wind_speeds=still, precipitation=still, solar_radiation=still, start_time=datetime(2026, 11, 6)))
    return float(np.sum(plan.power_schedule)) * 0.5


right, wrong = asks(state.slab_temperature), asks(carried)
print(f"minimum {LOW:g} kW, draws {DRAW:g} kW {'all the time' if STEADY else 'in runs of %.0f min, %.1f a day' % (np.mean(runs), len(runs) / DAYS)}, "
      f"{MINUTES:g} min interval, {OUTDOOR:g} C: heat booked {100 * booked_kwh / drawn:.0f} % of {drawn:.1f} kWh ({lost} intervals with a run booked as none)")
print(f"   carried slab minus true, after a day: mean {np.mean(gaps):+.2f} C, extreme {min(gaps):+.2f} / {max(gaps):+.2f}; room {np.mean(rooms):.1f}; "
      f"the plan's next 24 h: {right:.1f} kWh from the true slab, {wrong:.1f} from the carried one")
