"""A download whose own lifecycle rows say the home restarted twice inside the window, the
second time on a new release: what debug_replay.py prints of it.

    python3 p10_lifecycle.py
"""
import json, subprocess, sys, tempfile
from pathlib import Path
import replay
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
at = lambda clock: f"2026-01-15T{clock}:00+00:00"
bundle = {"schema": "hpo-debug/3", "manifest": {}, "replay": doc, "stores": {}, "trace": [], "issued_forecasts": [],
          "cycle_rows": [{"t": at("11:00")}, {"t": at("13:00")}],
          "lifecycle": [{"t": at("08:00"), "event": "start", "version": "12.0.0"},
                        {"t": at("11:35"), "event": "close", "version": "12.0.0"},
                        {"t": at("11:37"), "event": "load", "version": "12.0.0"},
                        {"t": at("11:50"), "event": "close", "version": "12.0.0"},
                        {"t": at("11:58"), "event": "load", "version": "12.0.1"}]}
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "b.json"; path.write_text(json.dumps(bundle))
    proc = subprocess.run([sys.executable, "tools/replay/debug_replay.py", "--bundle", str(path), "--start", at("11:30"),
                           "--end", at("12:30"), "--step-minutes", "30"], capture_output=True, text=True,
                          env=replay.child_env("Europe/Stockholm"))
said = [ln for ln in proc.stdout.splitlines() if any(w in ln.lower() for w in ("restart", "lifecycle", "reload", "release"))]
print("RESULT rc", proc.returncode, "lines", len(proc.stdout.splitlines()), "that name a restart, a reload or a release:", said)
print("RESULT verdict", [ln for ln in proc.stdout.splitlines() if "verdict" in ln or "seed" in ln.lower()], proc.stderr[-300:])
