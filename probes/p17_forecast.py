#!/usr/bin/env python3
"""p17_forecast.py <loss kW/K> <room kWh/K> <slab kWh/K> <site bias C> <error sd C> [month] [interval_min] [days] [seed]: a RIGHT model
and a weather forecast that is off: does the drift alarm ring?

A closed loop on the real solver. The house is the planner's own model, every parameter right. Only the outdoor temperature the
plan is given differs from the one the house gets: the house is <site bias> colder than the forecast all the time (a cold hollow,
a sheltered forecast station) and, beside it, a first-order random error of standard deviation <error sd> and 12 h memory.
Sky and price are known perfectly. The sun is that of 59 N under clouds (0.2 of a clear sky). Each cycle the tree's own
AccuracyTracker notes and settles the promises and its SnapshotRing judges the closed day, as the coordinator does.
"""
import sys
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import profiles
from heatpump_optimizer import const, snapshots
from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

arg = [float(a) for a in sys.argv[1:]]
LOSS, ROOM, SLAB, BIAS, SD = arg[:5]
MONTH, MINUTES, DAYS, SEED = (int(arg[i]) if len(arg) > i else d for i, d in ((5, 1), (6, 30), (7, 9), (8, 1)))
MEAN = {1: -2.0, 2: -2.0, 3: 1.0, 4: 5.0, 10: 7.0, 11: 3.0, 12: 0.0}[MONTH]
CONFIG = {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
START = datetime(2027, MONTH, 5, tzinfo=timezone.utc)
HEAD = hasattr(AccuracyTracker, "settle_room")
rng, keep = np.random.default_rng(SEED), float(np.exp(-0.5 / 12))
errors = [0.0]
for _ in range((DAYS + 3) * 48):
    errors.append(keep * errors[-1] + SD * float(np.sqrt(1 - keep**2)) * float(rng.standard_normal()))


def sun(when):
    dec = np.radians(23.45) * np.sin(2 * np.pi * (284 + when.timetuple().tm_yday) / 365)
    up = float(np.sin(np.radians(59)) * np.sin(dec) + np.cos(np.radians(59)) * np.cos(dec)
               * np.cos(np.radians(15 * (when.hour + when.minute / 60 - 12))))
    return 0.2 * 1098 * up * np.exp(-0.057 / up) if up > 0.01 else 0.0


def told(when):
    return MEAN - 2.0 * float(np.cos((when.hour + when.minute / 60 - 4) / 24 * 2 * np.pi))


def air(when):
    return told(when) - BIAS + errors[int((when - START).total_seconds() // 1800)]


made = dict(heat_loss_coefficient=LOSS, room_thermal_mass=ROOM, slab_thermal_mass=SLAB)
house = ThermalModel(ThermalParameters(**made))
planner = HeatPumpOptimizer(ThermalModel(ThermalParameters(**made)), OptimizationConfig(horizon_hours=24, time_step_minutes=30))
day_price = profiles.prices("winter_typical", datetime(2026, 1, 5))[::2][:48]
state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=air(START))
tracker, ring, rooms, due, began, still = AccuracyTracker(), snapshots.SnapshotRing(), [], None, time.time(), np.zeros(48)
lines, alarm = [], None
for i in range(DAYS * 1440 // MINUTES + 1):
    now = START + timedelta(minutes=MINUTES * i)
    room, day = state.room_temperature, now.date()
    rooms.append(room)
    if due is not None:
        tracker.record(AccuracySample(when=now, predicted_power_kw=None, actual_power_kw=None, predicted_temp=due, actual_temp=room,
                                      predicted_cost=None, actual_cost=None))
    if HEAD:
        tracker.settle_room(now, room, MINUTES / 60, None, False, CONFIG, NS(solar_radiation=sun(now), outdoor_temperature=air(now)))
        bias = tracker.drift.closed_day_error(day)
    else:
        tracker.score_lead_predictions(now, room, window_hours=MINUTES / 60)
        bias = tracker.temperature_bias()
    opened = ring.opens(now) if hasattr(ring, "opens") else ring._last_day != day.isoformat()
    if ring.observe_bias(now, bias, True) and ring.alarmed and alarm is None:
        alarm = i * MINUTES / 1440
    if opened and i:
        by = tracker.drift.days.get((day - timedelta(days=1)).isoformat(), {}) if HEAD else {}
        lines.append(("nothing" if bias is None else f"{bias:+.2f}") + (f" ({by[12.0][1]})" if 12.0 in by else "") + ("!" if ring.alarmed else ""))
    ahead = [now + timedelta(minutes=30 * j) for j in range(48)]
    plan = planner.optimize(inputs=profiles.solve_inputs(
        initial_state=state, prices=np.roll(day_price, -(now.hour * 2 + now.minute // 30)), outdoor_temps=np.array([told(w) for w in ahead]),
        wind_speeds=still, precipitation=still, solar_radiation=np.array([sun(w) for w in ahead]), start_time=now.replace(tzinfo=None)))
    path = plan.room_temp_trajectory
    due = float(path[MINUTES // 30])
    for lead in const.LEAD_BUCKETS:
        j = int(round(lead * 2))
        if 0 < j < len(path):
            tracker.note_lead_prediction(now + timedelta(hours=lead), lead, float(path[j]))
    for j in range(MINUTES // 30):
        state = house.simulate_step(state, float(plan.power_schedule[j]), air(ahead[j]), 0.0, 0.0, sun(ahead[j]),
                                    dt_hours=0.5, hour_of_day=ahead[j].hour + ahead[j].minute / 60)
print(f"{'head' if HEAD else 'base'}: RIGHT model, loss {LOSS:g} kW/K, mass {ROOM:g}+{SLAB:g} kWh/K, house {BIAS:g} C colder than the forecast, "
      f"random error sd {SD:g} C, month {MONTH}, {MINUTES} min: alarm {'never' if alarm is None else f'after {alarm:g} days'} in {DAYS} days, "
      f"rollback {'justified' if ring.auto_rollback_justified else 'not asked'}; room {min(rooms):.1f}-{max(rooms):.1f} ({time.time() - began:.0f} s)")
print("   each closed day's judged error, C (half-day promises):", ", ".join(lines))
