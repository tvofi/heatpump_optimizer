"""The synthetic hot-water home's recorded day moved onto the autumn and the spring clock change
(every row by whole days, so the home's house and weather stay the same), replayed over the change,
beside the same hours of the original day.

    python3 p19_dst.py original|autumn|spring
"""
import json, re, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
import replay
arm = sys.argv[1]
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
ts = datetime.fromisoformat
STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d")
day0 = ts(doc["window"]["start"]).astimezone(timezone.utc).date()
target = {"original": day0, "autumn": datetime(2026, 10, 24).date(), "spring": datetime(2026, 3, 28).date()}[arm]
shift = timedelta(days=(target - day0).days)
def moved(node):
    if isinstance(node, dict): return {k: moved(v) for k, v in node.items()}
    if isinstance(node, list): return [moved(v) for v in node]
    if isinstance(node, str) and STAMP.match(node):
        return (ts(node) + shift).astimezone(timezone.utc).isoformat()
    return node
doc = {**doc, "states": moved(doc["states"]), "window": moved(doc["window"])}
first = min(ts(r[0]) for rows in doc["states"].values() for r in rows)
last = max(ts(r[0]) for rows in doc["states"].values() for r in rows)
change = datetime(target.year, target.month, target.day, tzinfo=timezone.utc) + timedelta(hours=25)
if not first <= change <= last:  # the day is a local one: its own 01:00Z
    change = datetime(target.year, target.month, target.day, tzinfo=timezone.utc) + timedelta(hours=1)
start = max(change - timedelta(hours=2), first)
doc["window"] = {"start": start.isoformat(), "end": min(start + timedelta(hours=5), last).isoformat()}
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "f.json"; path.write_text(json.dumps(doc))
    out = replay.run_fixture(path, 30, None)
print(f"RESULT arm={arm} zone={doc['time_zone']} window={doc['window']} change={change.isoformat()} rows={first.isoformat()}..{last.isoformat()} cycles={out['cycles']} offenders={ {k: v for k, v in out['counts'].items() if v} }")
for k, v in out["results"].items():
    if v: print("RESULT", k, v[:5])
