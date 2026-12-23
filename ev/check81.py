"""Reviewer's harness: cold-restart window cases, and one-edit mutants judged by the new checks.
usage: check81.py <tree> windows | mutant <name>"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
T = Path(sys.argv[1]).resolve()
R, D = "tests/replay.py", "tools/replay/debug_replay.py"
env = {**os.environ, "PYTHONPATH": "tests/hastub:tests"}
D0, D1 = "2026-01-14T", "2026-01-15T"
CASES = {"in_window": [D1+"01:30"], "before_only": [D0+"23:30"], "three_one_inside": [D0+"23:30", D1+"00:15", D1+"01:30"],
         "after_last_end_after": [D1+"01:45", D1+"02:00", D1+"03:00"], "at_start": [D1+"01:00"], "off_grid": [D1+"01:07"]}
def run(name, controls, key="cold_restarts"):
    doc = json.loads((T / "tests/replay/synthetic-dhw-only.json").read_text())
    doc["controls"] = {key: [c + ":00+00:00" for c in controls]}
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "f.json"; f.write_text(json.dumps(doc))
        p = subprocess.run([sys.executable, D, "--fixture", str(f), "--start", D1+"01:00:00+00:00", "--end", D1+"02:00:00+00:00", "--step-minutes", "30"],
                           cwd=T, env=env, capture_output=True, text=True)
    L = [l for l in p.stdout.splitlines() if "cold_restart" in l]
    rows = [json.loads(l.split("=", 1)[1]) for l in L if l.startswith("RESULT cold_restart=")]
    print(f"{name}: rc={p.returncode} replayed={[(r['t'][11:16], r['optimization_status']) for r in rows]} not_replayed={[l.split('=')[1] for l in L if 'not_replayed' in l]}",
          "" if p.returncode == 0 else p.stderr[-200:], flush=True)
MUT = {
 "unmutated": (R, "", ""),
 "main print deleted": (D, "    for line in cold_restart_lines(verdict):\n        print(line)\n", ""),
 "no lower bound": (R, "if start <= at < end)", "if at < end)"),
 "no upper bound": (R, "if start <= at < end)", "if start <= at)"),
 "handover kept": (R, "set_up(skip_first_solve=True, reload_handover=None)\n            first", "set_up(skip_first_solve=True, reload_handover=coord.data)\n            first"),
 "not-replayed list empty": (R, '"cold_restarts_not_replayed": [at.isoformat() for at in cold_restarts]', '"cold_restarts_not_replayed": []'),
}
if sys.argv[2] == "windows":
    for n, c in CASES.items(): run(n, c)
    run("null_reload_same_place", [D1+"01:30"], "reloads")
else:
    n = sys.argv[3]; f, a, b = MUT[n]; s = (T / f).read_text()
    assert a in s, n
    (T / f).write_text(s.replace(a, b, 1))
    code = ("import sys,json;sys.path[:0]=['tests/hastub','tests','tools/replay'];import replay,debug_replay as d;"
            "doc=json.load(open('tests/replay/synthetic-dhw-only.json'));"
            "r=replay.cold_restart_checks()+[d._main_cold_restart_check(doc)];"
            "print(len(r),'checks, failed:',[x[0][:70] for x in r if not x[1]])")
    try:
        p = subprocess.run([sys.executable, "-c", code], cwd=T, env=env, capture_output=True, text=True)
    finally:
        (T / f).write_text(s)
    print(f"{n}: {p.stdout.strip().splitlines()[-1] if p.stdout.strip() else 'CRASH ' + p.stderr[-300:]}", flush=True)
