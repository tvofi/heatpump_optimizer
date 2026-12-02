import subprocess, sys, pathlib, time
WT = pathlib.Path.home() / "wt"
M = [
 ("A-raise", "tools/audit/seat/merge_train.py", "            if self.raise_hold(pr, h, files)[0]:\n                return frozenset()\n", "", "tools/audit/seat/merge_train.py"),
 ("A-measured", "tools/audit/seat/merge_train.py", "mf.file_class(f, graders, measured)", "mf.file_class(f, graders)", "tools/audit/seat/merge_train.py"),
 ("A-reach", "tools/audit/seat/merge_train.py", " or not self.structure_reaches(m[0], files)", "", "tools/audit/seat/merge_train.py"),
 ("A-conflict", "tools/audit/seat/merge_train.py", "if m is None or m[1] or not", "if m is None or not", "tools/audit/seat/merge_train.py"),
 ("A-mergeNone", "tools/audit/seat/merge_train.py", "            m = self.merge_tree(base, h)\n            if m is None or m[1] or not self.structure_reaches(m[0], files):\n                return frozenset()\n", "", "tools/audit/seat/merge_train.py"),
 ("B-filter", "tools/audit/seat/orchestrator_tick.py", "kept = self._red.get(n, red) if runs is not None else red", "kept = red", "tools/audit/seat/orchestrator_tick.py"),
 ("B-busy", "tools/audit/seat/orchestrator_tick.py", "busy = run + [r for r in red if r not in kept]", "busy = run", "tools/audit/seat/orchestrator_tick.py"),
 ("C-time", "tools/ci/gate.py", 'if event_at and (g[0].get("started_at") or "") >= event_at:', "if False:", "tools/ci/gate.py"),
 ("C-ge", "tools/ci/gate.py", '(g[0].get("started_at") or "") >= event_at', '(g[0].get("started_at") or "") > event_at', "tools/ci/gate.py"),
 ("C-always", "tools/ci/gate.py", 'if event_at and (g[0].get("started_at") or "") >= event_at:', "if True:", "tools/ci/gate.py"),
 ("D-serial", "tools/audit/merge_throughput.py", '        if r["pr"] not in serial:\n            continue\n', "", "tools/audit/merge_throughput.py"),
 ("D-gain", "tools/audit/merge_throughput.py", '            r["merged"] = start + (r["merged"] - start) * (1 - gain)\n', "            pass\n", "tools/audit/merge_throughput.py"),
 ("D-parity", "tools/audit/merge_throughput.py", '{r["pr"]: "serial" for r in rs if r["pr"] % 2 == 0}', '{r["pr"]: "serial" for r in rs}', "tools/audit/merge_throughput.py"),
 ("D-re", "tools/audit/merge_throughput.py", 're.compile(r"^#(\\d+) serial: ", re.M)', 're.compile(r"#(\\d+)[^\\n]*serial: ", re.M)', "tools/audit/merge_throughput.py"),
]
only = set(sys.argv[1:])
for name, path, old, new, test in M:
    if only and name not in only: continue
    p = WT / path; src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        t = time.time()
        r = subprocess.run(["python3", test, "--self-test"], cwd=WT, capture_output=True, text=True, timeout=3000)
        out = r.stdout + r.stderr
        fails = [l for l in out.splitlines() if "FAIL" in l][:6]
        tail = out.strip().splitlines()[-1:] if out.strip() else []
        print(f"== {name}: rc={r.returncode} {'KILLED' if r.returncode or fails else 'SURVIVED'} ({time.time()-t:.0f}s)", flush=True)
        for l in fails + tail: print("   ", l[:300], flush=True)
    finally:
        p.write_text(src)
