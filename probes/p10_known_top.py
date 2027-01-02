#!/usr/bin/env python3
"""p10_known_top.py <store.json> write 0 0 [true_kw] [least_kw] | <store.json> run <mean outdoor C> [days] [true_kw] [least_kw]:
a pump whose low top is true and long known.

The home: a pump entered as 1-5 kW that draws what it is asked, but never more than <true_kw> (2.0) nor less than <least_kw>
(the same: a fixed-speed pump). Twelve ceiling-probe intervals, the last a week ago, taught the optimizer that <true_kw> is
all it draws, and the plan has booked that since. "write" makes the stored record with the tree it is run on (v12.0.0's laws:
the merge base); "run" loads it as an update does and plans on.

A closed loop on the real solver, re-planned each half hour on the band the tree's own solve_band books. The house IS the
model; the pump gives its share of the ask in every half hour the plan heats in. The set-point is the arbiter's: the ceiling for an ask at
the band's top, sliding down to the floor for one at its bottom. Printed per day: the band, the asks that can prove the top,
room, degree hours under the night and day minimum, energy and cost.
"""
import json
import sys
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import profiles
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

path, what = sys.argv[1], sys.argv[2]
TRUE = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
LEAST = float(sys.argv[6]) if len(sys.argv) > 6 else TRUE
LOW, HIGH, GATE_C, CEILING_C = 1.0, 5.0, 25.0, 50.0
CAP = NS(plan_writes_power=lambda: False)
START = datetime(2027, 1, 5, tzinfo=timezone.utc)
params = ThermalParameters(min_electrical_power=LOW, max_electrical_power=HIGH)


def command(ask, band):
    share = 1.0 if band.max_kw - band.min_kw < 1e-6 else min(1.0, (ask - band.min_kw) / (band.max_kw - band.min_kw))
    return (35.0 + share * (CEILING_C - 35.0), CEILING_C)


if what == "write":
    d = dr.DrawRange()
    begin = START - timedelta(days=28)
    for i in range(48):                                          # before the top was known: asks up to 5 kW, draws 2
        d.observe(TRUE, HIGH, LOW, HIGH, (CEILING_C, CEILING_C))
    for i in range(12):                                          # four probes of three half hours, a week apart
        d.observe_ceiling(TRUE, (begin + timedelta(days=7 * (i // 3), minutes=30 * (i % 3))).timestamp())
    for i in range(700):                                         # since then: the plan asks what the band holds
        when = (START - timedelta(days=30) + timedelta(hours=i)).timestamp()
        band = dr.solve_band(d, params, CAP, when, applies_floor=True)
        ask = band.max_kw if i % 2 else band.min_kw
        d.observe(min(max(ask, LEAST), TRUE), ask, LOW, HIGH, command(ask, band))
    band = dr.solve_band(d, params, CAP, START.timestamp(), applies_floor=True)
    json.dump(d.as_dict(), open(path, "w"))
    print(f"stored: books {band.min_kw:g}-{band.max_kw:g} kW ({band.reason}), learned floor {d.floor_kw}, {len(d.samples)} runs, {len(d.ceiling)} probe samples")
    sys.exit()

MEAN, DAYS = float(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 7
d = dr.DrawRange.from_dict(json.load(open(path)), LOW)
price = profiles.prices("winter_typical", datetime(2026, 1, 5))[::2][:48]
still, house = np.zeros(48), ThermalModel(params)
state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=MEAN)
config = OptimizationConfig(horizon_hours=24, time_step_minutes=30)
began, rows, proof = time.time(), [], 0


def air(when):
    return MEAN - 3.0 * float(np.cos((when.hour + when.minute / 60 - 4) / 24 * 2 * np.pi))


for day in range(DAYS):
    kwh = cost = cold = 0.0
    room, bands, asks = [], set(), []
    for i in range(48):
        now = START + timedelta(days=day, minutes=30 * i)
        band = dr.solve_band(d, params, CAP, now.timestamp(), applies_floor=True)
        bands.add((round(band.min_kw, 2), round(band.max_kw, 2), band.reason))
        planner = HeatPumpOptimizer(ThermalModel(replace(params, min_electrical_power=band.min_kw, max_electrical_power=band.max_kw)), config)
        ahead = [now + timedelta(minutes=30 * j) for j in range(48)]
        plan = planner.optimize(inputs=profiles.solve_inputs(
            initial_state=state, prices=np.roll(price, -i), outdoor_temps=np.array([air(w) for w in ahead]), wind_speeds=still,
            precipitation=still, solar_radiation=still, start_time=now.replace(tzinfo=None)))
        ask = float(plan.power_schedule[0])
        draws = min(max(ask, LEAST), TRUE) if ask > 0.1 else 0.0
        if draws:
            told = command(ask, band)
            proof += told[0] >= CEILING_C - dr.CEILING_TOLERANCE_K and ask > 1.15 * TRUE
            d.observe(draws, ask, LOW, HIGH, told)
            asks.append(ask)
        kwh, cost = kwh + draws * 0.5, cost + draws * 0.5 * float(price[i])
        state = house.simulate_step(state, draws, air(now), 0.0, 0.0, 0.0, dt_hours=0.5, hour_of_day=i / 2)
        room.append(state.room_temperature)
        cold += max(0.0, config.min_temp - state.room_temperature) * 0.5
    rows.append((cold, kwh, cost))
    print(f"   day {day + 1}: books {sorted(bands)}; {len(asks)} half hours run, asked {np.mean(asks) if asks else 0:.1f} kW on average, proof so far {proof}; "
          f"room {min(room):.1f}-{max(room):.1f}, mean {np.mean(room):.1f}, {cold:.1f} degree hours under {config.min_temp:g} C; {kwh:.0f} kWh, cost {cost:.1f}", flush=True)
print(f"true {LEAST:g}-{TRUE:g} kW, {MEAN:g} C: {sum(r[0] for r in rows):.1f} degree hours under the minimum, {sum(r[1] for r in rows):.0f} kWh, cost {sum(r[2] for r in rows):.1f} "
      f"({time.time() - began:.0f} s)")
