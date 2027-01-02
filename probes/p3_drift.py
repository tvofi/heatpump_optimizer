#!/usr/bin/env python3
"""p3_drift.py <house> [days]: a closed loop on the real solver, judged by the tree's own drift watch.

The house IS the planner's model (same loss, mass, gains, sun factor, perfect forecast and prices), but for one thing
a family does or a default gets wrong; re-planned hourly. Each hour the tree's own AccuracyTracker settles the promises
and each midnight the tree's own SnapshotRing judges the day, exactly as the coordinator calls them.

houses: summer (none), airing (windows open 22-07 while the room is above 22 C), blinds (half the sun gets in),
        april, april_shade (half the sun), april_glass (1.5 x the sun), winter, winter_guests (0.5 kW more for the stay),
        airing_cool (a rainy July: windows open 22-07 above 22 C), fire (winter; a stove no sensor sees, [3] kW for [4] hours
        from 18 in the evenings named in [5], 1111111 = every one), vent (winter; windows open 07-08 at [3] kW/K)
"""
import sys
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import profiles
from heatpump_optimizer import const, fabric_learning as FL, snapshots
from heatpump_optimizer.drift import Cusum
from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

WHAT = sys.argv[1]
DAYS = int(sys.argv[2]) if len(sys.argv) > 2 else 9
WARM = 3
CONFIG = {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
start = datetime(2026, 7 if WHAT in ("summer", "airing", "blinds", "airing_cool") else 4 if WHAT.startswith("april") else 1, 5, tzinfo=timezone.utc)
weather, price = {7: ("summer_cool" if WHAT == "airing_cool" else "summer_warm", "summer_typical"), 4: ("shoulder", "shoulder"),
                  1: ("winter_mild", "winter_typical")}[start.month]
t, wind, rain, sun = (np.tile(v[::2], 3) for v in profiles.weather(weather, start.replace(tzinfo=None)))   # half-hour steps
cost = np.tile(profiles.prices(price, start.replace(tzinfo=None))[::2], 3)
sun_true = {"blinds": 0.5, "april_shade": 0.5, "april_glass": 1.5}.get(WHAT, 1.0)
extra_kw = 0.5 if WHAT == "winter_guests" else 0.0
OPEN_KW_K = float(sys.argv[3]) if len(sys.argv) > 3 else 0.10
FIRE_H = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
EVENINGS = sys.argv[5] if len(sys.argv) > 5 else "1111111"

planner = HeatPumpOptimizer(ThermalModel(ThermalParameters()), OptimizationConfig(horizon_hours=24, time_step_minutes=30))
closed, opened = ThermalModel(ThermalParameters()), ThermalModel(ThermalParameters(
    heat_loss_coefficient=ThermalParameters().heat_loss_coefficient + OPEN_KW_K))
state = ThermalState(room_temperature=21.5, slab_temperature=22.0, outdoor_temperature=float(t[0]))
tracker, ring, head = AccuracyTracker(), snapshots.SnapshotRing(), hasattr(AccuracyTracker, "settle_room")
began, due, alarm = time.time(), None, None
rooms, one, twelve = {}, {}, {}
vent = Cusum(threshold=const.VENT_CUSUM_THRESHOLD_C, drift=const.VENT_CUSUM_DRIFT_C, side=-1,
             clip=const.VENT_CUSUM_CLIP_C, reference_hours=const.VENT_CUSUM_REFERENCE_HOURS)   # as ThermalLearning builds it
open_h, last = {}, None
waiting = []
for h in range(24 * (DAYS + WARM)):
    now = start + timedelta(hours=h)
    day = (h // 24) - WARM
    room = state.room_temperature
    rooms.setdefault(day, []).append(room)
    if day >= 0:
        if due is not None:
            tracker.record(AccuracySample(when=now, predicted_power_kw=None, actual_power_kw=None, predicted_temp=due, actual_temp=room,
                                          predicted_cost=None, actual_cost=None))
            one.setdefault(day, []).append(due - room)
        for when, promised in [w for w in waiting if w[0] == h]:
            twelve.setdefault(day, []).append(promised - room)
        if last is not None and last[0] - last[1] >= FL.HOUSE_LOSS_MIN_DELTA:
            vent.update(now, room - last[2], last[3])
        vent.release_if_starved(now, const.VENT_CUSUM_STARVE_HOURS)
        open_h[day] = open_h.get(day, 0) + int(vent.tripped)
        if head:
            tracker.settle_room(now, room, 1.0, "ventilation" if vent.tripped else None, False, CONFIG,
                                *([NS(solar_radiation=float(sun[2 * (h % 24)]), outdoor_temperature=float(t[2 * (h % 24)]))]
                                  if "state" in AccuracyTracker.settle_room.__code__.co_varnames else []))
            bias = tracker.drift.closed_day_error(now.date())
        else:
            tracker.score_lead_predictions(now, room, window_hours=1.0)
            bias = tracker.temperature_bias()
        if ring.observe_bias(now, bias, True):
            alarm = (day, ring.alarmed)
            print(f"   day {day}: alarm {'RAISED' if ring.alarmed else 'cleared'}; automatic rollback justified: {ring.auto_rollback_justified}", flush=True)
    k = 2 * (h % 24)
    plan = planner.optimize(inputs=profiles.solve_inputs(
        initial_state=state, prices=cost[k:k + 48], outdoor_temps=t[k:k + 48], wind_speeds=wind[k:k + 48], precipitation=rain[k:k + 48],
        solar_radiation=sun[k:k + 48], start_time=now.replace(tzinfo=None)))
    path = plan.room_temp_trajectory
    due = float(path[2])
    if day >= 0:
        for lead in const.LEAD_BUCKETS:
            i = int(round(lead * 2))
            if 0 < i < len(path):
                tracker.note_lead_prediction(now + timedelta(hours=lead), lead, float(path[i]))
        waiting.append((h + 12, float(path[24])))
    told = state   # the learner's own replay: the closed house under the sun it was told of
    for j in range(2):
        told = closed.simulate_step(told, float(plan.power_schedule[j]), float(t[k + j]), float(wind[k + j]), float(rain[k + j]),
                                    float(sun[k + j]), dt_hours=0.5, hour_of_day=(h % 24) + j / 2)
    last = (state.room_temperature, float(t[k]), told.room_temperature,
            (float(np.sum(plan.power_schedule[:2])) * 0.5, float(np.sum(sun[k:k + 2])) * 0.5 / 1000.0))
    for j in range(2):
        hour = (h % 24) + j / 2
        window = (WHAT.startswith("airing") and (hour >= 22 or hour < 7) and state.room_temperature > 22.0) or (WHAT in "vent" and 7 <= hour < 8)
        burning = WHAT in "fire" and day >= 0 and 18.0 <= hour < 18.0 + FIRE_H and EVENINGS[day % 7] in "1"
        state = (opened if window else closed).simulate_step(
            state, float(plan.power_schedule[j]), float(t[k + j]), float(wind[k + j]), float(rain[k + j]), float(sun[k + j]) * sun_true,
            dt_hours=0.5, hour_of_day=hour, room_heat_kw=(OPEN_KW_K, 0.0) if burning else (extra_kw, 0.0) if extra_kw else None)
print(f"{WHAT}: tree {'head' if head else 'base'}, {DAYS} days, {time.time() - began:.0f} s")
days = range(DAYS)
print("   room low/high by day  ", [f"{min(rooms[d]):.1f}/{max(rooms[d]):.1f}" for d in days])
print("   one interval ahead    ", [round(float(np.mean(one[d])), 2) for d in days if d in one])
print("   twelve hours ahead    ", [round(float(np.mean(twelve[d])), 2) for d in days if d in twelve])
print("   window detector, hours a day", [open_h[d] for d in days])
print(f"   out-of-band days counted {ring._bias_days}, alarmed {ring.alarmed}")
