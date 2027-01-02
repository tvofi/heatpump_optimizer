#!/usr/bin/env python3
"""p16_back.py <file> write | read: does the released version read what the new one stores (a home that goes back a release)?

"write" on the head: an accuracy record with the drift watch's days and a proven top, and a hot-water and a thermal record
as the learners write them. "read" on the merge base: each record through the store boundary (store_schema.admitted and, where
the tree has it, its leaf census) and through the learner's own loader; printed is what came back.
"""
import json
import sys
from datetime import datetime, timedelta, timezone

from heatpump_optimizer import accuracy, draw_range as dr, store_schema

path, what = sys.argv[1], sys.argv[2]
NOW = datetime(2027, 1, 20, 12, tzinfo=timezone.utc)
if what in "write":
    t = accuracy.AccuracyTracker()
    for i in range(60):
        t.draw.observe(2.0, 5.0, 1.0, 5.0, (50.0, 50.0))
    for i in range(12):
        t.draw.observe_ceiling(2.0, (NOW - timedelta(days=3, minutes=30 * i)).timestamp())
    t.draw.observe(2.0, 5.0, 1.0, 5.0, (50.0, 50.0))
    t.drift.note(NOW.date(), 12.0, 0.7)
    t.drift.note(NOW.date(), 1.0, 0.1)
    for lead in (1.0, 12.0):
        t.note_lead_prediction(NOW + timedelta(hours=lead), lead, 21.0)
    json.dump({"accuracy": t.as_dict()}, open(path, "w"))
    d = t.as_dict()
    print("written:", sorted(d), "drift_days", d.get("drift_days"), "top_borne", d["draw"].get("top_borne"))
else:
    d = json.load(open(path))["accuracy"]
    for name in ("admitted", "unknown_leaves", "undeclared", "census"):
        f = getattr(store_schema, name, None)
        if callable(f):
            try:
                print(f"store_schema.{name}:", str(f("accuracy", d))[:300])
            except TypeError as e:
                print(f"store_schema.{name}: {e}")
    t = accuracy.AccuracyTracker.from_dict(d)
    band_top = t.draw.learned_max_kw(NOW.timestamp()) if "now" in str(dr.DrawRange.learned_max_kw.__code__.co_varnames) else None
    print("read back: pending", len(t.lead_pending), "runs", len(t.draw.samples), "probe samples", len(t.draw.ceiling), "top", band_top)
