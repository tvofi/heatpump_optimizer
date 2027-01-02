#!/usr/bin/env python3
"""c3_commuter.py <work|stay> <month> <first sunday> [latitude] [sky c|o] [share of the heat capacities]: a RIGHT model in the home of a commuter whose away indicator is a person.

Away 08:00 to 17:00 Monday to Friday, no return time known. ``stay`` is the null control: the same week at home.
The sun is measured and planned with, so nothing here comes from an unknown sun. House and planner are one model at one step (60 min)
with a perfect forecast of air, sun and price. The only thing the plan does not know is that a person will leave and come home.
The comfort fields of each solve are the tree's own (away.solve_bands); tracker and snapshot ring are called as the coordinator calls them.
"""
import sys
import time
from dataclasses import fields as names, replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import profiles
from heatpump_optimizer import away, const, learning_freeze as LF, snapshots
from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

arg = sys.argv[1:]
WORK, MONTH, SUNDAY = arg[0]=="work", int(arg[1]), int(arg[2])
LAT = float(arg[3]) if len(arg) > 3 else 59.0
SKY = arg[4] if len(arg) > 4 else "c"
MEAN = {1: -2.0, 2: -2.0, 3: 1.0, 4: 5.0, 10: 7.0, 11: 3.0, 12: 0.0}[MONTH]
CONFIG = {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
START = datetime(2027, MONTH, SUNDAY, 12, tzinfo=timezone.utc)
HEAD = hasattr(AccuracyTracker, "settle_room")


def sun(when):
    n = when.timetuple().tm_yday
    dec = np.radians(23.45) * np.sin(2 * np.pi * (284 + n) / 365)
    hour = np.radians(15 * (when.hour + when.minute / 60 - 12))
    up = float(np.sin(np.radians(LAT)) * np.sin(dec) + np.cos(np.radians(LAT)) * np.cos(dec) * np.cos(hour))
    return (1098 * up * np.exp(-0.057 / up) if up > 0.01 else 0.0) * (1.0 if SKY=="c" else 0.2)


def air(when):
    return MEAN - (4.0 if SKY=="c" else 2.0) * float(np.cos((when.hour - 4) / 24 * 2 * np.pi))


def gone(when):
    return WORK and when.weekday() < 5 and 8 <= when.hour < 17


params = ThermalParameters()
SHARE = float(arg[5]) if len(arg) > 5 else 1.0
stores = [f.name for f in names(params) if ("mass" in f.name or "capacity" in f.name) and isinstance(getattr(params, f.name), float)
          and not any(w in f.name for w in ("dhw", "buffer", "tank"))]
if SHARE != 1.0:
    params = replace(params, **{n: getattr(params, n) * SHARE for n in stores})
model = ThermalModel(params)
PLAN = OptimizationConfig(horizon_hours=24, time_step_minutes=60)
fields, _ = away.solve_bands(PLAN, params, away.AwayState(active=True, source="person", target_temperature=16.0, setback_temperature=16.0))
planners = {False: HeatPumpOptimizer(model, PLAN), True: HeatPumpOptimizer(ThermalModel(params), replace(PLAN, **fields))}
day_price = profiles.prices("winter_typical", datetime(2026, 1, 5))[::4][:24]
state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=air(START))
tracker, ring = AccuracyTracker(), snapshots.SnapshotRing()
for weeks in (5, 4, 3, 2, 1):
    if HEAD:
        ring._judged_c = 0.1
    ring.take(START - timedelta(weeks=weeks), {"thermal_learning": {"week": -weeks}}, {"temperature_bias": 0.05}, True)
try:
    why = LF.reason(LF.Facts(away=True), (const.CONF_INDOOR_TEMP_ENTITY,), LF.Sample.ROOM_AIR, LF.ACCOUNTED_ROOM_EVIDENCE)
except Exception as err:  # the base tree may name these otherwise
    why = None
    print("freeze not asked:", type(err).__name__)
print(f"{arg}, tree {'head' if HEAD else 'base'}: freeze reason of a room sample while away: {why}; heat stores {({n: round(getattr(params, n), 2) for n in stores})}", flush=True)
due, still, began, rooms = None, np.zeros(24), time.time(), []
for i in range(7 * 24 + 1):
    now = START + timedelta(hours=i)
    room, day = state.room_temperature, now.date()
    if due is not None:
        tracker.record(AccuracySample(when=now, predicted_power_kw=None, actual_power_kw=None, predicted_temp=due, actual_temp=room,
                                      predicted_cost=None, actual_cost=None))
    if HEAD:
        tracker.settle_room(now, room, 1.0, why if gone(now) else None, False, CONFIG, NS(solar_radiation=sun(now), outdoor_temperature=air(now)))
        bias = tracker.drift.closed_day_error(day)
    else:
        tracker.score_lead_predictions(now, room, window_hours=1.0)
        bias = tracker.temperature_bias()
    opened = ring.opens(now) if hasattr(ring, "opens") else ring._last_day != day.isoformat()
    changed = ring.observe_bias(now, bias, True)
    if opened and i:
        past = day - timedelta(days=1)
        by = tracker.drift.days.get(past.isoformat(), {}) if HEAD else {}
        print(f"  {past:%a %d}: { {f'{k:g}h': (round(s / n, 2), n) for k, (s, n) in sorted(by.items(), reverse=True)} } -> "
              f"{'nothing' if bias is None else format(bias, '+.2f')}; streak {ring._bias_days}{', alarm up' if ring.alarmed else ''}; "
              f"room {min(rooms):.1f} to {max(rooms):.1f} ({time.time() - began:.0f} s)", flush=True)
        rooms = []
    if changed and ring.alarmed and ring.auto_rollback_justified:
        snap = ring.rollback_target() if HEAD else ring.best_restore()
        print(f"  {day:%a %d}: ALARM; automatic rollback takes the snapshot of {snap and snap.get('taken_at')}", flush=True)
    rooms.append(room)
    ahead = [now + timedelta(hours=j) for j in range(24)]
    plan = planners[gone(now)].optimize(inputs=profiles.solve_inputs(
        initial_state=state, prices=np.roll(day_price, -now.hour), outdoor_temps=np.array([air(w) for w in ahead]), wind_speeds=still,
        precipitation=still, solar_radiation=np.array([sun(w) for w in ahead]), start_time=now.replace(tzinfo=None)))
    path = plan.room_temp_trajectory
    due = float(path[1])
    for lead in const.LEAD_BUCKETS:
        if lead >= 1 and int(round(lead)) < len(path):
            tracker.note_lead_prediction(now + timedelta(hours=lead), lead, float(path[int(round(lead))]))
    state = model.simulate_step(state, float(plan.power_schedule[0]), air(now), 0.0, 0.0, sun(now), dt_hours=1.0, hour_of_day=float(now.hour))
