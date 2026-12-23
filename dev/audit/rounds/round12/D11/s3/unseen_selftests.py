#!/usr/bin/env python3
"""Controls under tools/ (self-tests, mutation proofs, drives) that selftest_wiring.py neither lists nor finds wired, and that no other file loads.

metric: files under tools/ named *selftest*, *self_test*, *_mutants.* or *_drive.* that selftest_wiring.self_testing does not list, that no workflow line names and
        that no other code file under tools/ or tests/ loads
count key: the file path
run:    python3 dev/audit/rounds/round12/D11/s3/unseen_selftests.py [root] [--wired <file>]   (--wired: as if a workflow ran <file>)
expect: 5, exact; --wired tools/audit/seat/remerge_main_selftest.py: 4
baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64
"""
import sys as _sys; from pathlib import Path as _P; _sys.path.insert(0, str(_P(__file__).resolve().parent)); from footer import footer
import importlib.util, os, re, sys
from pathlib import Path
a = [x for x in sys.argv[1:]]; w = a.pop(a.index("--wired") + 1) if "--wired" in a else None
a = [x for x in a if x != "--wired"]; R = Path(a[0] if a else ".").resolve()
sp = importlib.util.spec_from_file_location("sw", R / "tools/audit/seat/selftest_wiring.py"); sw = importlib.util.module_from_spec(sp); sys.modules["sw"] = sw; sp.loader.exec_module(sw)
seen = {f"tools/{t}" for t in sw.self_testing(R)}; ran = {f"tools/{t}" for t in sw.wired(R)}
wf = "\n".join(l for p in (R / ".github/workflows").glob("*.yml") for l in sw.run_lines(p.read_text())) + ("\n" + w if w else "")
code = {p: p.read_text(errors="replace") for d in ("tools", "tests") for p in (R / d).rglob("*") if p.is_file() and p.suffix in (".py", ".sh", ".mjs") and "round" not in str(p.relative_to(R)).split("/")[-2]}
cand = sorted(p.relative_to(R).as_posix() for p in (R / "tools").rglob("*") if re.search(r"self_?test|_mutants\.|_drive\.", p.name) and p.suffix in (".py", ".sh", ".mjs") and "/round" not in p.as_posix().replace("round_", ""))
out = []
for c in cand:
    stem = Path(c).stem
    loads = [p for p, t in code.items() if p != R / c and stem in t and re.search(rf"\bimport {stem}\b|\bfrom {stem}\b|import_module\(['\"]{stem}|(?:python3|bash|sh)\b[^\n#]*{re.escape(Path(c).name)}|spec_from_file_location\([^\n]*{stem}|(?:run_path|_load|load)\([^\n]*{stem}", t)]
    if c in seen or c in ran or c in wf or loads: continue
    out.append(c)
for c in cand: print(f"  {'UNSEEN' if c in out else 'ok    '} {c}")
print(f"RESULT control_files={len(cand)} count\nRESULT unseen_controls={len(out)} count"); footer()
