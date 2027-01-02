"""A recorded state whose text the download's rules refuse is null in the document (the
download names its entity). Each input in turn holds one such row in the middle of the
window: what the replay does with it.

    python3 p23_refused_state.py synthetic-dhw-only.json|install-away.json [hours] [entity part]
"""
import copy, json, sys, tempfile, traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
import replay
name = sys.argv[1]; hours = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
part = sys.argv[3] if len(sys.argv) > 3 else ""
doc = json.loads(Path("tests/replay", name).read_text())
ts = datetime.fromisoformat
start = ts(doc["window"]["start"]).astimezone(timezone.utc) + timedelta(hours=12 if name.startswith("synthetic") else 1)
doc["window"] = {"start": start.isoformat(), "end": (start + timedelta(hours=hours)).isoformat()}
doc["controls"] = {}
at = start + timedelta(minutes=40)
def run(entities):
    d = copy.deepcopy(doc)
    for eid in entities:
        rows = d["states"].setdefault(eid, [])
        rows.append([at.isoformat(), None, None, None]); rows.sort(key=lambda r: ts(r[0]))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "f.json"; path.write_text(json.dumps(d))
        try:
            out = replay.run_fixture(path, 30, None)
            return {k: v for k, v in out["counts"].items() if v}, [x for v in out["results"].values() for x in v][:3]
        except Exception as err:  # noqa: BLE001 - what a reader would see
            return "STOPPED", [f"{type(err).__name__}: {err}", traceback.format_exc().strip().splitlines()[-3].strip()]
inputs = [e for e in doc["inputs"] if part in e]
print("RESULT none", *run([]), flush=True)
for eid in (inputs if name.startswith("synthetic") else [inputs]):
    print("RESULT", eid if isinstance(eid, str) else f"all {len(eid)}", *run([eid] if isinstance(eid, str) else eid), flush=True)
