#!/usr/bin/env python3
"""p11_watch.py <true loss / learned loss> <month> <interval_min> [days] [latitude] [clouds]: does the drift alarm see a wrong heat loss?

A closed loop on the real solver. The house loses <k> times what the model says, and nothing else differs: same mass, gains,
sun factor, perfect forecast of weather, sun and price. Sun: Haurwitz clear sky at <latitude>, times 1.0 on a clear day (c)
and 0.2 on an overcast one (o); <clouds> is the repeating pattern of days. Each cycle the tree's own AccuracyTracker notes
and settles the promises as the coordinator does, and the tree's own SnapshotRing judges the closed day.
Printed per day: the day's sky, the error 12 h and 1 h ahead of every promise, which lead the watch judged (with its count)
and the alarm.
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

arg = sys.argv[1:]
K, MONTH, MINUTES = float(arg[0]), int(arg[1]), int(arg[2])
DAYS = int(arg[3]) if len(arg) > 3 else 14
LAT = float(arg[4]) if len(arg) > 4 else 59.0
SKY = arg[5] if len(arg) > 5 else "ocooc"
MEAN = {1: -2.0, 2: -2.0, 3: 1.0, 4: 5.0, 10: 7.0, 11: 3.0, 12: 0.0}[MONTH]
CONFIG = {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
START = datetime(2027, MONTH, 5, tzinfo=timezone.utc)
HEAD = hasattr(AccuracyTracker, "settle_room")


def sun(when):
    n = when.timetuple().tm_yday
    dec = np.radians(23.45) * np.sin(2 * np.pi * (284 + n) / 365)
    hour = np.radians(15 * (when.hour + when.minute / 60 - 12))
    up = float(np.sin(np.radians(LAT)) * np.sin(dec) + np.cos(np.radians(LAT)) * np.cos(dec) * np.cos(hour))
    clear = 1098 * up * np.exp(-0.057 / up) if up > 0.01 else 0.0
    return clear * (1.0 if sky(when) == "c" else 0.2)


def sky(when):
    return SKY[(when.date() - START.date()).days % len(SKY)]


def air(when):
    swing = 4.0 if sky(when) == "c" else 2.0
    return MEAN - swing * float(np.cos((when.hour + when.minute / 60 - 4) / 24 * 2 * np.pi))


loss = ThermalParameters().heat_loss_coefficient
house = ThermalModel(ThermalParameters(heat_loss_coefficient=loss * K))
planner = HeatPumpOptimizer(ThermalModel(ThermalParameters()), OptimizationConfig(horizon_hours=24, time_step_minutes=30))
day_price = profiles.prices("winter_typical", datetime(2026, 1, 5))[::2][:48]
state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=air(START))
tracker, ring = AccuracyTracker(), snapshots.SnapshotRing()
raw, rooms, lines, raised, cleared, due, waiting = {}, {}, [], 0, 0, None, []
began, steps = time.time(), MINUTES // 30
still = np.zeros(48)
for i in range(DAYS * 1440 // MINUTES + 1):
    now = START + timedelta(minutes=MINUTES * i)
    room, day = state.room_temperature, now.date()
    rooms.setdefault(day, []).append(room)
    if due is not None:
        tracker.record(AccuracySample(when=now, predicted_power_kw=None, actual_power_kw=None, predicted_temp=due, actual_temp=room,
                                      predicted_cost=None, actual_cost=None))
    for when, lead, told in [w for w in waiting if w[0] == now]:
        raw.setdefault((day, lead), []).append(told - room)
    waiting = [w for w in waiting if w[0] > now]
    if HEAD:
        tracker.settle_room(now, room, MINUTES / 60, None, False, CONFIG,
                            NS(solar_radiation=sun(now), outdoor_temperature=air(now)))
        bias = tracker.drift.closed_day_error(day)
    else:
        tracker.score_lead_predictions(now, room, window_hours=MINUTES / 60)
        bias = tracker.temperature_bias()
    yesterday = day - timedelta(days=1)
    opened = ring.opens(now) if hasattr(ring, "opens") else ring._last_day != day.isoformat()
    changed = ring.observe_bias(now, bias, True)
    raised, cleared = raised + (changed and ring.alarmed), cleared + (changed and not ring.alarmed)
    if opened and i:
        by = tracker.drift.days.get(yesterday.isoformat(), {}) if HEAD else {}
        judged = {f"{lead:g}h": (round(s / n, 2), n) for lead, (s, n) in sorted(by.items(), reverse=True)} if HEAD else {}
        mean = {lead: round(float(np.mean(raw.get((yesterday, lead), [np.nan]))), 2) for lead in (12.0, 1.0)}
        lines.append(f"   {yesterday} {sky(now - timedelta(days=1))}: all promises 12 h {mean[12.0]:+.2f}, 1 h {mean[1.0]:+.2f}; watch {judged} -> "
                     f"{'nothing' if bias is None else format(bias, '+.2f')}; streak {ring._bias_days}"
                     f"{', ALARM RAISED' if changed and ring.alarmed else ', alarm cleared' if changed else ', alarm up' if ring.alarmed else ''}")
    ahead = [now + timedelta(minutes=30 * j) for j in range(48)]
    k = now.hour * 2 + now.minute // 30
    plan = planner.optimize(inputs=profiles.solve_inputs(
        initial_state=state, prices=np.roll(day_price, -k), outdoor_temps=np.array([air(w) for w in ahead]), wind_speeds=still,
        precipitation=still, solar_radiation=np.array([sun(w) for w in ahead]), start_time=now.replace(tzinfo=None)))
    path = plan.room_temp_trajectory
    due = float(path[steps])
    for lead in const.LEAD_BUCKETS:
        j = int(round(lead * 2))
        if 0 < j < len(path):
            tracker.note_lead_prediction(now + timedelta(hours=lead), lead, float(path[j]))
            if lead in (1.0, 12.0):
                waiting.append((now + timedelta(hours=lead), lead, float(path[j])))
    for j in range(steps):
        state = house.simulate_step(state, float(plan.power_schedule[j]), air(ahead[j]), 0.0, 0.0, sun(ahead[j]),
                                    dt_hours=0.5, hour_of_day=ahead[j].hour + ahead[j].minute / 60)
print(f"true loss {K:g} x the learned, month {MONTH}, {MINUTES} min interval, latitude {LAT:g}, sky {SKY}, tree {'head' if HEAD else 'base'}: "
      f"alarm raised {raised}, cleared {cleared} times in {DAYS} days; room {min(min(v) for v in rooms.values()):.1f}-{max(max(v) for v in rooms.values()):.1f} "
      f"({time.time() - began:.0f} s)")
print("\n".join(lines))
