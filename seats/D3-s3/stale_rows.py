#!/usr/bin/env python3
"""Ledger rows whose named killer does not kill the row's own mutant at the baseline.
Metric: stale_rows = killed_by rows of SITES whose named script (read from tests/mutation_ledger) stays un-red
(tests/mutation_table.py:killed) with the row's exact mutant on disk. Key: the named script's verdict.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/stale_rows.py [--all] [--control]
Default: rows whose killer runs under ten minutes alone. --all adds features.py, features_plan.py, entities.py (hours).
Rows of one killer share a tree (never two on a line): a green script kills none of them; a red one is driven row by row.
--control (the perturbation): one row per killer that this seat saw killed; stale_rows falls to 0.
Hooks tests/mutation_table.py:load_budgets/run_script. Null control: each killer's unmutated run must be green or is the base.
Expected: stale_rows=18 of 23 default; --control 0 of 3. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, Python 3.14."""
import os, sys, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "tests")
import mutation_table as mt
PK = "custom_components/heatpump_optimizer/"; SLOW = {"tests/features.py", "tests/features_plan.py", "tests/entities.py"}
SITES = """debugger.py:144:GUARD_OFF debugger.py:1041:RETURN_DEL boost.py:324:BOOLOP boost.py:815:CMP_BOUND external_heat.py:375:CMP_BOUND
external_heat.py:562:CMP_BOUND zone_groups.py:277:GUARD_OFF hybrid_source.py:514:GUARD_OFF config_flow.py:3987:GUARD_OFF dhw_charges.py:45:CONST
dhw_charges.py:650:CMP_BOUND zone_learning.py:451:BOOLOP fabric_learning.py:261:GUARD_OFF dhw_charges.py:532:GUARD_OFF dhw_charges.py:621:CLAMP_DROP
dhw_learning.py:372:CMP_BOUND cop_law.py:161:CMP_BOUND
heat_curve.py:406:GUARD_OFF dhw_learning.py:140:CLAMP_DROP dhw_learning.py:85:CONST boost.py:994:GUARD_OFF dhw_charges.py:87:CMP_BOUND
dhw_schedule.py:841:GUARD_OFF freq_control.py:344:CMP_BOUND dhw_learning.py:796:CMP_BOUND""".split()
CONTROL = """boost.py:60:CONST issued_forecasts.py:21:CONST emitters.py:39:CONST""".split()
if "--control" in sys.argv: SITES = CONTROL
kb = mt.load_budgets()["killed_by"]; rows = []
inv = mt.inventory([Path(PK + f).resolve() for f in sorted({s.split(":")[0] for s in SITES})])
for s in SITES:
    f, ln, k = s.split(":")
    for m in inv:
        e = kb.get(m["anchor"])
        if m["file"].endswith("/" + f) and m["line"] == int(ln) and m["kind"] == k and mt.disposition_matches(e, m): rows.append((e["killed_by"], m))
if "--all" not in sys.argv: rows = [r for r in rows if r[0] not in SLOW]
groups = []
for k, m in rows:
    g = next((g for g in groups if g[0] == k and all((m["file"], m["line"]) != (x["file"], x["line"]) for x in g[1])), None)
    g[1].append(m) if g else groups.append((k, [m]))
tmp = tempfile.mkdtemp(prefix="stale-"); git = lambda *a: subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout  # noqa: E731
n = iter(range(10**6))
def drive(k, ms):
    d = Path(tmp) / f"t{next(n)}"; git("worktree", "add", "--detach", "--quiet", str(d), "HEAD")
    for f in git("ls-files", "-z", "--deleted").split("\0"):
        if f: (d / f).unlink(missing_ok=True)
    for m in ms:
        L = (d / m["file"]).read_text().splitlines(); assert L[m["line"] - 1] == m["old"]; L[m["line"] - 1] = m["new"]
        (d / m["file"]).write_text("\n".join(L) + "\n")
    r = mt.run_script(k, d, 7000); git("worktree", "remove", "--force", str(d)); return r
ks = sorted({k for k, _ in groups})
with ThreadPoolExecutor(3) as ex:
    base = dict(zip(ks, ex.map(lambda k: drive(k, []), ks))); res = list(ex.map(lambda g: drive(*g), groups))
stale = 0
for (k, ms), r in zip(groups, res):
    left = ms if not mt.killed(k, r, base[k]) else [] if len(ms) == 1 else [m for m in ms if not mt.killed(k, drive(k, [m]), base[k])]
    stale += len(left); print(k, "rows", len(ms), "stale", len(left), [f"{m['file'].split('/')[-1]}:{m['line']}" for m in left], f"base rc={base[k].rc}", flush=True)
print(f"RESULT rows={len(rows)} rows\nRESULT stale_rows={stale} rows\nRESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
