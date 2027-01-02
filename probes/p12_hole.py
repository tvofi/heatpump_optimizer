"""A day on which Home Assistant was off for two hours (or the minutes given) while the pump ran: the recorder
holds no row in the hole, and each entity starts again after it. What the replay's own
`booked` check says of that home.

    python3 p12_hole.py whole|off|off_unavailable [minutes off, 120]
"""
import json, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
import replay
arm, minutes = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 120.0
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
meter = "sensor.heat_pump_power"
ts = datetime.fromisoformat
drawn = [(ts(r[0]), float(r[1])) for r in doc["states"][meter]]
runs, on = [], None
for at, kw in drawn:
    if kw > 0.3 and on is None: on = at
    if kw <= 0.3 and on is not None: runs.append((on, at)); on = None
print("runs", [(a.isoformat(), (b - a).total_seconds() / 60) for a, b in runs])
long = max((r for r in runs if r[0].hour >= 3), key=lambda r: r[1] - r[0])
stop = long[0] + (long[1] - long[0]) / 2; back = stop + timedelta(minutes=minutes)
start = (stop - timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
doc["window"] = {"start": start.isoformat(), "end": (start + timedelta(hours=5)).isoformat()}
if arm != "whole":
    for entity, rows in doc["states"].items():
        attrs, filled = None, []
        for r in rows:
            attrs = r[2] if r[2] is not None else attrs; filled.append([r[0], r[1], attrs, r[3]])
        kept = [r for r in filled if ts(r[0]) < stop]
        inside = [r for r in filled if stop <= ts(r[0]) < back]
        after = [r for r in filled if ts(r[0]) >= back]
        again = [[(back + timedelta(seconds=40)).isoformat(), inside[-1][1], inside[-1][2], None]] if inside else []
        if arm == "off_unavailable" and inside:
            again.insert(0, [back.isoformat(), "unavailable", {}, None])
        doc["states"][entity] = sorted(kept + again + after, key=lambda r: ts(r[0]))
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "f.json"; path.write_text(json.dumps(doc))
    out = replay.run_fixture(path, 30, None)
print(f"RESULT arm={arm} window={doc['window']} off={stop.isoformat()}..{back.isoformat()} cycles={out['cycles']} booked={out['results']['booked']} offenders={ {k: v for k, v in out['counts'].items() if v} }")
