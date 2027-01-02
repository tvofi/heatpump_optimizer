#!/usr/bin/env python3
"""p13_judged.py: in which months, at which cycle, does the drift watch judge a wrong heat loss by the lead that shows it?

No solver: the two errors are the ones p11_watch.py measured in a closed loop for a house that loses 1.5 times what the model
says, 0.72 C twelve hours ahead and 0.15 C one hour ahead, the same on every day and hour. The tree's own AccuracyTracker
settles the promises (settle_room, with the sun and the outdoor air of the hour) and its own SnapshotRing judges each closed
day, 28 days from the 1st of each month. Sun: Haurwitz clear sky at the latitude, times 1.0 on a clear day and 0.2 on an
overcast one; sky: two days of five are clear. Outdoor air: the month's mean for the latitude, 8 K between night and day when
clear, 4 K when overcast. Room 21 C, 23.5 C from June to August.
Printed: days judged by the 12 h lead / by the 1 h lead / not judged; the day the alarm first stood, its number of raisings
(each may roll the learned state back) and of clearings. Then the same with no promise one hour ahead at all, so that a day
with too few half-day promises says nothing; then, as the null, a model that is right (0.05 C off at both leads).
"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
from heatpump_optimizer import const, snapshots
from heatpump_optimizer.accuracy import AccuracyTracker

CONFIG = {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
MEAN = {59: [-2, -2, 1, 5, 11, 15, 18, 17, 12, 7, 3, 0], 50: [1, 2, 6, 10, 14, 17, 19, 19, 15, 10, 5, 2]}
SKY = "ocooc"


def sun(when, lat, clear):
    n = when.timetuple().tm_yday
    dec = np.radians(23.45) * np.sin(2 * np.pi * (284 + n) / 365)
    hour = np.radians(15 * (when.hour + when.minute / 60 - 12))
    up = float(np.sin(np.radians(lat)) * np.sin(dec) + np.cos(np.radians(lat)) * np.cos(dec) * np.cos(hour))
    return (1098 * up * np.exp(-0.057 / up) if up > 0.01 else 0.0) * (1.0 if clear else 0.2)


def month(lat, m, minutes, sky=SKY, err=(0.72, 0.15)):
    tracker, ring = AccuracyTracker(), snapshots.SnapshotRing()
    start = datetime(2027, m, 1, tzinfo=timezone.utc)
    room = 23.5 if m in (6, 7, 8) else 21.0
    by, raised, cleared, first = {12.0: 0, 1.0: 0, None: 0}, 0, 0, None
    for i in range(29 * 1440 // minutes + 1):
        now = start + timedelta(minutes=minutes * i)
        clear = sky[(now.date() - start.date()).days % len(sky)] in "c"
        air = MEAN[lat][m - 1] - (4.0 if clear else 2.0) * float(np.cos((now.hour + now.minute / 60 - 4) / 24 * 2 * np.pi))
        tracker.settle_room(now, room, minutes / 60, None, False, CONFIG, NS(solar_radiation=sun(now, lat, clear), outdoor_temperature=air))
        opened = ring.opens(now)
        bias = tracker.drift.closed_day_error(now.date())
        changed = ring.observe_bias(now, bias, True)
        if opened and i:
            by[None if bias is None else 12.0 if bias > 0.5 else 1.0] += 1
        raised, cleared = raised + (changed and ring.alarmed), cleared + (changed and not ring.alarmed)
        if changed and ring.alarmed and first is None:
            first = (now.date() - start.date()).days
        for lead, e in zip((12.0, 1.0), err):
            if e is None:
                continue
            tracker.note_lead_prediction(now + timedelta(hours=lead), lead, room + e)
    return f"{by[12.0]:2d}/{by[1.0]:2d}/{by[None]:2d} " + (f"day {first}, {raised} up {cleared} down" if first else "no alarm")


for title, err in (("loss 1.5 x the learned", (0.72, 0.15)), ("the same, no 1 h lead", (0.72, None)), ("a right model", (0.05, 0.05))):
    print(title)
    for lat in (59, 50):
        for minutes in (30, 60, 120):
            print(f"   latitude {lat}, {minutes} min: " + "; ".join(
                f"{datetime(2027, m, 1):%b} {month(lat, m, minutes, err=err)}" for m in (10, 11, 12, 1, 2, 3, 4, 7)))
