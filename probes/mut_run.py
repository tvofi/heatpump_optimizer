"""My own mutants of the repaired code, each against the suite's own script for it."""
import subprocess, sys, time, os
from pathlib import Path
C = "custom_components/heatpump_optimizer/"
M = [
    ("clean", None, "", "", "tests/debug_collect.py"),
    ("due_ignores_a_solve", C + "debugger.py", "self._owed = not (self._solved or heard not in (None, self._heard))", "self._owed = not (heard not in (None, self._heard))", "tests/debug_collect.py"),
    ("due_at_the_first_payload", C + "debugger.py", "heard not in (None, self._heard))", "heard != self._heard)", "tests/debug_collect.py"),
    ("due_while_a_solve_runs", C + "debugger.py", "if not self._owed or running:", "if not self._owed:", "tests/debug_collect.py"),
    ("restart_keeps_the_debt", C + "debugger.py", "        self._owed = False\n", "        pass\n", "tests/debug_collect.py"),
    ("reported_row_before_not_at", C + "debugger.py", "bisect_right(reported, state.last_updated, key=itemgetter(0))", "bisect_right(reported, state.last_updated, key=itemgetter(0)) - 1", "tests/debug_collect.py"),
    ("live_state_of_another_value", C + "debugger.py", "live.state == state.state and live.last_updated <= state.last_updated", "live.last_updated <= state.last_updated", "tests/debug_collect.py"),
    ("live_state_written_later", C + "debugger.py", "live.state == state.state and live.last_updated <= state.last_updated", "live.state == state.state", "tests/debug_collect.py"),
    ("no_look_back", C + "setup_history.py", "hass, start - REPORTED_BACK, end, entity_id", "hass, start, end, entity_id", "tests/debug_collect.py"),
    ("product_any_word", C + "replay_doc.py", "_dated(r\"([a-z]+(?:_[a-z]+)*_effekt)_(20\\d\\d)\")", "_dated(r\"([a-z]+(?:_[a-z]+)*)_(20\\d\\d)\")", "tests/debug_collect.py"),
]
tree = Path(sys.argv[1]); only = set(sys.argv[2:]); env = dict(os.environ)
for name, file, old, new, script in M:
    if only and name not in only: continue
    if file:
        p = tree / file; text = p.read_text()
        if text.count(old) != 1: print("RESULT", name, "site found", text.count(old), "times", flush=True); continue
        p.write_text(text.replace(old, new))
    t = time.time()
    try:
        r = subprocess.run([sys.executable, script], cwd=tree, env=env, capture_output=True, text=True, timeout=900)
        out = (r.stdout + r.stderr).splitlines()
        bad = [l for l in out if "FAIL" in l or "Error" in l][:4]
        print("RESULT", name, "rc", r.returncode, f"{time.time() - t:.0f}s", [b[:190] for b in bad], "| last:", out[-1][:160] if out else "", flush=True)
    except subprocess.TimeoutExpired:
        print("RESULT", name, "timed out", flush=True)
    finally:
        if file: p.write_text(text)
