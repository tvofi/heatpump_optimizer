import subprocess, sys, pathlib, json
wt = pathlib.Path.home() / "wt"
M = [
 ("A-raise", "tools/audit/seat/merge_train.py", "            if self.raise_hold(pr, h, files)[0]:\n                return frozenset()\n", ""),
 ("A-measured", "tools/audit/seat/merge_train.py", "mf.file_class(f, graders, measured)", "mf.file_class(f, graders)"),
 ("A-selection", "tools/audit/seat/merge_train.py", " or not self.structure_reaches(m[0], files)", ""),
 ("A-conflict", "tools/audit/seat/merge_train.py", "if m is None or m[1] or not", "if m is None or not"),
 ("A-sbfile", "tools/audit/seat/merge_train.py", "        if STRUCTURE_BUDGETS not in files:\n            return frozenset()\n", ""),
 ("B-filter", "tools/audit/seat/orchestrator_tick.py", "kept = self._red.get(n, red) if runs is not None else red", "kept = red"),
 ("B-busy", "tools/audit/seat/orchestrator_tick.py", "busy = run + [r for r in red if r not in kept]", "busy = run"),
 ("D-serialfilter", "tools/audit/merge_throughput.py", "        if r[\"pr\"] not in serial:\n            continue\n", ""),
 ("D-gain", "tools/audit/merge_throughput.py", "            r[\"merged\"] = start + (r[\"merged\"] - start) * (1 - gain)", "            pass"),
 ("D-parity", "tools/audit/merge_throughput.py", "{r[\"pr\"]: \"serial\" for r in rs if r[\"pr\"] % 2 == 0}", "{r[\"pr\"]: \"serial\" for r in rs}"),
 ("D-re", "tools/audit/merge_throughput.py", "r\"^#(\\d+) serial: \", re.M", "r\"#(\\d+) serial: \", re.M"),
 ("C-false", "tools/ci/gate.py", "if event_at and (g[0].get(\"started_at\") or \"\") >= event_at:", "if False:"),
 ("C-gt", "tools/ci/gate.py", "if event_at and (g[0].get(\"started_at\") or \"\") >= event_at:", "if event_at and (g[0].get(\"started_at\") or \"\") > event_at:"),
 ("C-noevent", "tools/ci/gate.py", "event_at = next((r.get(\"created_at\") for r in runs if r[\"id\"] == ctx[\"run_id\"]), None)", "event_at = None"),
]
which = sys.argv[1:]
for name, f, old, new in M:
    if which and name not in which: continue
    p = wt / f; src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new, 1))
    try:
        r = subprocess.run([sys.executable, f, "--self-test"], cwd=wt, capture_output=True, text=True, timeout=1200)
        out = r.stdout + r.stderr
        fails = [l.strip() for l in out.splitlines() if l.strip().startswith("FAIL") or " FAIL " in l][:6]
        tail = [l for l in out.splitlines() if "checks" in l and "failed" in l][-1:]
        print(f"MUTANT {name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {tail}")
        for l in fails: print("   ", l[:300])
    finally:
        p.write_text(src)
    sys.stdout.flush()
