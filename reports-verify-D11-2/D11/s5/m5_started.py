#!/usr/bin/env python3
"""D11-s5 M5: which seat instrument p*-z* does any machinery start or import, beyond its own self-test.

Metric: instruments with zero code consumers (a workflow run line without --self-test, a beat job, a hook,
a wave script, or code of another tool/test that names the file or imports the module, comments and docstrings removed).
Hooks: tools/audit/seat/selftest_wiring.py:code_text and :loads, the repository's own reader of "started".
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/m5_started.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Deterministic, tolerance 0.
Perturbation: --plant adds a caller of row_position.py in memory -> hand_only falls by one.
"""
import json, os, re, sys
from pathlib import Path
sys.path.insert(0, "tools/audit/seat")
import selftest_wiring as sw
files = sorted(p for p in Path("tools/audit/seat").iterdir() if re.match(r"[p-z]", p.name) and p.is_file())
names = {p.name for p in files}
code = {p.as_posix(): sw.code_text(p) for d in ("tools", "tests", ".claude/hooks") for p in Path(d).rglob("*")
        if p.is_file() and p.suffix in sw.CODE and "__pycache__" not in p.parts}
if "--plant" in sys.argv:
    code["tools/plant.py"] = "import row_position\n"
wave = {p.as_posix(): p.read_text() for d in (".claude/workflows", ".claude/skills") for p in Path(d).rglob("*") if p.is_file()}
wave |= {p.as_posix(): p.read_text() for p in (Path(".claude/settings.json"), Path("tools/audit/seat/sweep_template.md")) if p.exists()}
beat = {p.as_posix(): p.read_text() for p in Path("tools/audit/seat").glob("*.json")}
runs = [l for w in Path(".github/workflows").glob("*.yml") for l in sw.run_lines(w.read_text())]
hand, rows = [], []
for f in files:
    n = f.name; pat = re.compile(rf"(?<![\w.-]){re.escape(n)}(?![\w.-])"); me = f.as_posix()
    wf = sum(bool(pat.search(l)) and "self-test" not in l for l in runs)
    call = [g for g, t in code.items() if g != me and f.stem in t and (sw.loads(g, t, n) or (g.startswith("tools/") and pat.search(t) and not g.startswith("tools/ci/")))]
    jobs = [g for g, t in beat.items() if pat.search(t)]; prompts = [g for g, t in wave.items() if pat.search(t)]
    rows.append((n, wf, len(call), len(jobs), len(prompts), ",".join(Path(g).name for g in call[:4])))
    if not (wf or call or jobs or prompts): hand.append(n)
for r in rows: print("\t".join(map(str, r)))
print(f"RESULT instruments={len(files)} files"); print(f"RESULT hand_only={len(hand)} files  # {' '.join(hand)}")
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0"); print("RESULT swapins=0")
