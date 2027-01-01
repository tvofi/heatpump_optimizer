#!/usr/bin/env python3
"""Metric: tests/ files that carry a `--self-test` which no executed line anywhere starts.

An executed line is a workflow `run:` body, a tests/run.sh line, or a string/argv in a tests/ or tools/
script, naming the file and a self-test within the same line; comments and docstrings are not.
Command (export root): python3 dev/audit/rounds/round13/D11/s1/test_controls_wired.py
Hooks tools/audit/seat/selftest_wiring.py:self_testing (whose universe is tools/ only), applied to tests/.
Perturbation: append a run.sh line `python3 tests/<file> --self-test` -> that file leaves the list (count down).
Expected: see REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import importlib.util, json, os, re, subprocess, sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))
import controls as C
from pathlib import Path
R = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[6]
sp = importlib.util.spec_from_file_location("sw", R / "tools/audit/seat/selftest_wiring.py"); sw = importlib.util.module_from_spec(sp); sp.loader.exec_module(sw)
sw.TOOLS = "tests"
sw.SELF_TEST_RE = re.compile(r"--self-?(?:test|check)|self-test\)")   # cycle_lane.py spells its control --self-check
own = [t for t in sw.self_testing(R) if t.endswith((".py", ".sh", ".mjs")) and "/" not in t]
files = [f for f in subprocess.run(["git", "-C", str(R), "ls-files", "tests", "tools", ".github", ".claude/hooks"], capture_output=True, text=True).stdout.split()
         if f.endswith((".py", ".sh", ".mjs", ".yml")) and (R / f).is_file()]
n = 0
for t in own:
    hits, near = [], []
    for f in files:
        if f == "tests/" + t:
            continue
        for i, l in enumerate((R / f).read_text(errors="replace").splitlines(), 1):
            if t in l and not l.lstrip().startswith(("#", "//", "*")):
                (hits if re.search(r"self-?_?(?:test|check)", l.replace(t, "")) else near).append(f"{f}:{i}: {l.strip()[:140]}")
    if not hits:
        n += 1
    print(("WIRED  " if hits else "UNWIRED"), t, "|", (hits or near)[:4])
print(f"RESULT tests_self_testing={len(own)} count\nRESULT tests_unwired={n} count")
C.footer()
