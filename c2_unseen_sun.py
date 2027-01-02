#!/usr/bin/env python3
"""c1_unseen_sun.py <seen|unseen> <month> <interval_min> [days] [latitude] [clouds]: a RIGHT model in a home without an irradiance source.

The closed loop of p11_watch.py (real solver, the tree's own AccuracyTracker and SnapshotRing, called as the coordinator calls them).
The house IS the planner's model: same loss, mass, gains and windows, perfect forecast of air and price. The sun shines on the house.
``unseen``: the default install: no solar sensor, source "weather entity" without an irradiance field, so ``state.solar_radiation``
stays 0.0 and the horizon's sun is 0 (const.py: "the default path leaves the model with no solar gain to plan against").
``seen``: the sun is read and planned with. A snapshot the watch had judged in band in the dark season is in the ring.
"""
import sys
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import profiles
from dataclasses import replace
from heatpump_optimizer import const, fabric_learning as FL, snapshots
from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

arg = sys.argv[1:]
SEEN, MONTH, MINUTES = arg[0]=="seen", int(arg[1]), int(arg[2])
DAYS = int(arg[3]) if len(arg) > 3 else 9
LAT = float(arg[4]) if len(arg) > 4 else 59.0
SKY = arg[5] if len(arg) > 5 else "c"
LEARN = len(arg) > 6 and arg[6]=="learn"  # the tree's own loss learner runs beside it, on the same unseen sun
MEAN = {1: -2.0, 2: -2.0, 3: 1.0, 4: 5.0, 10: 7.0, 11: 3.0, 12: 0.0}[MONTH]
CONFIG = {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
START = datetime(2027, MONTH, 10, tzinfo=timezone.utc)
HEAD = hasattr(AccuracyTracker, "settle_room")


def sky(when):
    return SKY[(when.date() - START.date()).days % len(SKY)]


def sun(when):
    n = when.timetuple().tm_yday
    dec = np.radians(23.45) * np.sin(2 * np.pi * (284 + n) / 365)
    hour = np.radians(15 * (when.hour + when.minute / 60 - 12))
    up = float(np.sin(np.radians(LAT)) * np.sin(dec) + np.cos(np.radians(LAT)) * np.cos(dec) * np.cos(hour))
    clear = 1098 * up * np.exp(-0.057 / up) if up > 0.01 else 0.0
    return clear * (1.0 if sky(when)=="c" else 0.2)


def air(when):
    swing = 4.0 if sky(when)=="c" else 2.0
    return MEAN - swing * float(np.cos((when.hour + when.minute / 60 - 4) / 24 * 2 * np.pi))


model = ThermalModel(ThermalParameters())
PLAN = OptimizationConfig(horizon_hours=24, time_step_minutes=30)
believed = ThermalParameters()
planner = HeatPumpOptimizer(ThermalModel(believed), PLAN)
scale = 1.0
day_price = profiles.prices("winter_typical", datetime(2026, 1, 5))[::2][:48]
state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=air(START))
tracker, ring = AccuracyTracker(), snapshots.SnapshotRing()
for weeks in (5, 4, 3, 2, 1):  # the dark season's snapshots, as the coordinator took them: in band by both readings
    if HEAD:
        ring._judged_c = 0.1
    ring.take(START - timedelta(weeks=weeks), {"thermal_learning": {"week": -weeks}}, {"temperature_bias": 0.05}, True)
lines, due, acts = [], None, []
began, steps, still = time.time(), MINUTES // 30, np.zeros(48)
for i in range(DAYS * 1440 // MINUTES + 1):
    now = START + timedelta(minutes=MINUTES * i)
    room, day = state.room_temperature, now.date()
    if due is not None:
        tracker.record(AccuracySample(when=now, predicted_power_kw=None, actual_power_kw=None, predicted_temp=due, actual_temp=room,
                                      predicted_cost=None, actual_cost=None))
    if HEAD:
        tracker.settle_room(now, room, MINUTES / 60, None, False, CONFIG,
                            NS(solar_radiation=sun(now) if SEEN else 0.0, outdoor_temperature=air(now)))
        bias = tracker.drift.closed_day_error(day)
    else:
        tracker.score_lead_predictions(now, room, window_hours=MINUTES / 60)
        bias = tracker.temperature_bias()
    opened = ring.opens(now) if hasattr(ring, "opens") else ring._last_day != day.isoformat()
    changed = ring.observe_bias(now, bias, True)
    if changed and ring.alarmed and ring.auto_rollback_justified:
        snap = ring.rollback_target() if HEAD else ring.best_restore()
        acts.append(f"{day}: ALARM; automatic rollback takes the snapshot of {snap and snap.get('taken_at')}")
    if opened and i:
        by = tracker.drift.days.get((day - timedelta(days=1)).isoformat(), {}) if HEAD else {}
        lines.append(f"   {day - timedelta(days=1)} {sky(now - timedelta(days=1))}: watch "
                     f"{ {f'{k:g}h': (round(s / n, 2), n) for k, (s, n) in sorted(by.items(), reverse=True)} } -> "
                     f"{'nothing' if bias is None else format(bias, '+.2f')}; streak {ring._bias_days}{', alarm up' if ring.alarmed else ''}")
    ahead = [now + timedelta(minutes=30 * j) for j in range(48)]
    k = now.hour * 2 + now.minute // 30
    plan = planner.optimize(inputs=profiles.solve_inputs(
        initial_state=state, prices=np.roll(day_price, -k), outdoor_temps=np.array([air(w) for w in ahead]), wind_speeds=still,
        precipitation=still, solar_radiation=np.array([sun(w) for w in ahead]) if SEEN else still, start_time=now.replace(tzinfo=None)))
    path = plan.room_temp_trajectory
    due = float(path[steps])
    for lead in const.LEAD_BUCKETS:
        j = int(round(lead * 2))
        if 0 < j < len(path):
            tracker.note_lead_prediction(now + timedelta(hours=lead), lead, float(path[j]))
    told, opening, began_sun = state, state.room_temperature - air(now), sun(now) if SEEN else 0.0
    for j in range(steps):
        told = ThermalModel(believed).simulate_step(told, float(plan.power_schedule[j]), air(now), 0.0, 0.0, began_sun,
                                                    dt_hours=0.5, hour_of_day=ahead[j].hour + ahead[j].minute / 60)
    for j in range(steps):
        state = model.simulate_step(state, float(plan.power_schedule[j]), air(ahead[j]), 0.0, 0.0, sun(ahead[j]),
                                    dt_hours=0.5, hour_of_day=ahead[j].hour + ahead[j].minute / 60)
    residual = state.room_temperature - told.room_temperature
    if LEARN and abs(residual) <= FL.HOUSE_LOSS_MAX_RESIDUAL and opening >= FL.HOUSE_LOSS_MIN_DELTA and began_sun <= 50.0:
        step = FL.fold_house_heat_loss(scale, believed, residual, opening, steps * 0.5)
        if step is not None:
            scale = float(np.clip(step[1], const.HOUSE_HEAT_LOSS_SCALE_MIN, const.HOUSE_HEAT_LOSS_SCALE_MAX))
            believed = replace(believed, house_heat_loss_scale=scale)
            planner = HeatPumpOptimizer(ThermalModel(believed), PLAN)
    if LEARN and i and i % (1440 // MINUTES) in (0,):
        lines.append(f"      learned loss scale {scale:.3f}")
noon = START + timedelta(hours=12)
print(f"sun {arg[0]}, right model, month {MONTH}, {MINUTES} min, latitude {LAT:g}, sky {SKY}, tree {'head' if HEAD else 'base'}: noon sun {sun(noon):.0f} W/m2 = "
      f"{model.compute_solar_gain(sun(noon)):.2f} kW ({time.time() - began:.0f} s)")
print("\n".join(lines + acts))
