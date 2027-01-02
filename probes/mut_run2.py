"""My own mutants of the replay and the download reader, each against the replay's controls and the tools' gate checks."""
import subprocess, sys, time
from pathlib import Path
CHECK = """
import replay, home_download, debug_replay, debug_ingest
rows = list(replay.controls())
for m in (home_download, debug_replay, debug_ingest):
    if hasattr(m, "gate_checks"): rows += list(m.gate_checks())
bad = [r[0][:110] if isinstance(r[0], str) else str(r)[:110] for r in rows if not (r[1] if isinstance(r[1], bool) else r[0])]
print("CHECKS", len(rows), "failed", len(bad), bad[:3])
"""
M = [
    ("clean", None, "", ""),
    ("change_time_not_used", "tests/replay.py", "        state.last_changed = rec.changed[entity_id, at]\n", "        pass\n"),
    ("ahead_reads_as_frozen", "tests/replay.py", " and abs(p1 - i1) > MIRROR_TOL:", ":"),
    ("issued_before_written", "tests/replay.py", "for price in (written, issued.get(t), standing)", "for price in (issued.get(t), written, standing)"),
    ("standing_before_issued", "tests/replay.py", "for price in (written, issued.get(t), standing)", "for price in (written, standing, issued.get(t))"),
    ("timers_never_ring", "tests/replay.py", "if self.timers.due[id(timer)] <= until]:", "if False]:"),
    ("meter_reads_through_a_hole", "tools/replay/home_download.py", "        if limit is not None:\n", "        if False:\n"),
    ("restart_hidden", "tools/replay/debug_replay.py", "             and first < datetime.fromisoformat(row[\"t\"]) < last]", "             and False]"),
]
tree = Path(sys.argv[1])
for name, file, old, new in M:
    if file:
        p = tree / file; text = p.read_text()
        if text.count(old) != 1: print("RESULT", name, "site found", text.count(old), "times", flush=True); continue
        p.write_text(text.replace(old, new))
    t = time.time()
    try:
        r = subprocess.run([sys.executable, "-c", CHECK], cwd=tree, capture_output=True, text=True, timeout=300)
        line = next((l for l in r.stdout.splitlines() if l.startswith("CHECKS")), "no line: " + (r.stderr.splitlines() or ["?"])[-1][:200])
        print("RESULT", name, f"{time.time() - t:.0f}s", line, flush=True)
    except subprocess.TimeoutExpired: print("RESULT", name, "timed out", flush=True)
    finally:
        if file: p.write_text(text)
