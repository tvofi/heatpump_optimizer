#!/usr/bin/env python3
"""p15_rollback.py: which snapshot does the drift alarm's automatic rollback take?

No solver: January, 30 min cycle, no sun, the two errors p11_watch.py measured in a closed loop for a house that loses 1.5
times what the model says: 0.72 C twelve hours ahead, 0.15 C one hour (and 0.08 C one interval) ahead, every day from the
first. The tree's own AccuracyTracker settles them, its summary goes into the weekly snapshot, its SnapshotRing judges each
closed day and picks the snapshot, as coordinator._async_watch_learning_drift does. <weeks> of snapshots stand before the
first day judged, as in a home that updates.
With the word "changed" the watch ran from the first day and the model was right (0.10 C twelve hours ahead) until day 14.
"""
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

from heatpump_optimizer import const, snapshots
from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker

CHANGED = "changed" in sys.argv[1:]
CONFIG = {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
tracker, ring = AccuracyTracker(), snapshots.SnapshotRing()
start, room = datetime(2027, 1, 1, tzinfo=timezone.utc), 21.0
night = NS(solar_radiation=0.0, outdoor_temperature=-2.0)
for i in range(30 * 48):
    now = start + timedelta(minutes=30 * i)
    if i:
        tracker.record(AccuracySample(when=now, predicted_power_kw=None, actual_power_kw=None, predicted_temp=room + 0.08, actual_temp=room,
                                      predicted_cost=None, actual_cost=None))
    wrong = now >= start + timedelta(days=14)
    if wrong or CHANGED:      # the update, on day 14: from here the new watch runs
        tracker.settle_room(now, room, 0.5, None, False, CONFIG, night)
        for lead, e in ((12.0, 0.72 if wrong else 0.10), (1.0, 0.15 if wrong else 0.02)):
            tracker.note_lead_prediction(now + timedelta(hours=lead), lead, room + e)
    healthy = ring.observe_health(None)
    if ring.due(now):
        ring.take(now, {"thermal_learning": {"scale": round(1.0 + i / 48 / 100, 2)}}, tracker.summary(), healthy)
        print(f"day {i / 48:4.1f}: weekly snapshot, temperature_bias in it {tracker.summary().get('temperature_bias')}")
    opened = ring.opens(now)
    error = tracker.drift.closed_day_error(now.date())
    changed = ring.observe_bias(now, error, healthy)
    if opened:
        ring.start_day(None)
    if changed and ring.alarmed:
        snap = getattr(ring, "rollback_target", ring.best_restore)()  # what coordinator._async_watch_learning_drift takes
        print(f"day {i / 48:4.1f}: ALARM, the closed day was {error:+.2f} C off; rollback justified {ring.auto_rollback_justified}; it takes "
              + ("none" if snap is None else f"the snapshot of {snap['taken_at'][:10]} (learned on day {(datetime.fromisoformat(snap['taken_at']) - start).days}), "
                 f"one-interval bias {snap['accuracy'].get('temperature_bias')}, judged {snap.get('judged_c')}; twelve hours ahead that week was off by {0.10 if CHANGED else 0.72} C"))
        break
