"""The frozen-value check on a sound home whose price sensor writes its row some seconds after the hour.
usage: p29_late_price.py   (the committed synthetic-dhw-only.json, 03:00-09:00Z, every 30 minutes)"""
import json, tempfile
from datetime import datetime, timedelta
from pathlib import Path
import replay
if hasattr(replay, "SETTLE_S"): replay.SETTLE_S = 600.0
src = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
src["window"] = {"start": "2026-01-15T03:00:00+00:00", "end": "2026-01-15T09:00:00+00:00"}
def run(late):
    doc = json.loads(json.dumps(src))
    for row in doc["states"]["sensor.price"]: row[0] = (datetime.fromisoformat(row[0]) + timedelta(seconds=late)).isoformat()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "f.json"; path.write_text(json.dumps(doc))
        out = replay.run_fixture(path, 30, None)
    return out
for late in (0, 17):
    out = run(late); named = (out.get("offenders") or out.get("results") or {}).get("not_frozen") or []
    print("RESULT price rows", late, "s after the hour: not_frozen", out["counts"].get("not_frozen"), named[:3], flush=True)
