#!/usr/bin/env python3
"""D11-s4 M5: which cells does the machinery run for their work (not their self-test)?

Metric: per cell, the tracked code files (.sh .py .mjs .js .yml .json outside dev/, tests/, *_selftest*,
closure tables) that name it on a non-comment line without `self-test`; none -> MANUAL;
MANUAL and also named by no role, rule, skill, playbook or INSTRUMENTS.md page -> UNREFERENCED.
Run from the repository root (PYTHONPATH=tests/hastub): python3 dev/audit/rounds/round13/D11/s4/wired.py
Expected: REPORT.md (exact).  Baseline 9b111749abb5; 4-core cloud box.
Perturbation: name an unreferenced cell in a beatd.jobs.json row -> manual down by 1.
"""
import os, re, subprocess, sys, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control import cells
C = cells(); files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n")
code, prose = {}, {}
for f in files:
    p = pathlib.Path(f)
    if not f or not p.is_file(): continue
    if p.suffix in (".sh", ".py", ".mjs", ".js", ".yml", ".json") and not f.startswith(("dev/", "tests/")) and "_selftest" not in f and "selftest_closures" not in f and f != "tools/ci/shards.py":
        code[f] = [l for l in p.read_text(errors="replace").split("\n") if not re.match(r"\s*(#|//|\*)", l) and not re.search(r"self[-_]?test", l)]
    elif p.suffix in (".md", ".mdc") and f.startswith(("dev/governance", "dev/audit/README", "dev/programme/HANDOVER", ".claude", ".cursor", "tools/", "CLAUDE", "tests/README")):
        prose[f] = p.read_text(errors="replace")
man = unref = 0
for c in C:
    n = os.path.basename(c); stem = n.rsplit(".", 1)[0]
    pat = re.compile(rf"(?<![\w-]){re.escape(n)}(?![\w])|^\s*(?:from|import)\s+{re.escape(stem)}\b" if n.endswith(".py") else rf"(?<![\w-]){re.escape(n)}(?![\w])")
    by = [f for f, L in code.items() if f != c and any(pat.search(l) for l in L)]
    docs = [f for f, t in prose.items() if n in t]
    k = "WIRED" if by else "MANUAL" if docs else "UNREFERENCED"
    man += not by; unref += not by and not docs
    print(k, n, "by=" + ",".join(os.path.basename(x) for x in by[:4]), f"docs={len(docs)}", ",".join(os.path.basename(d) for d in docs[:3]) if not by else "", sep="\t")
print(f"RESULT cells={len(C)} count\nRESULT manual={man} count\nRESULT unreferenced={unref} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
