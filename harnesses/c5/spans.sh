#!/usr/bin/env bash
# tests/features_plan.py's module docstring lists "The spans here:"; count the
# R.section spans of the file whose tag (R11-..., D14-..., #NNNN) the list never names.
ROOT="${1:-.}"
python3 -I - "$ROOT" <<'PY'
import re, sys, pathlib, ast
t = (pathlib.Path(sys.argv[1]) / "tests/features_plan.py").read_text()
doc = ast.get_docstring(ast.parse(t)) or ""
listed = doc.split("The spans here:", 1)[1] if "The spans here:" in doc else ""
secs = re.findall(r"^R\.section\(\"([^\"]+)\"", t, re.M)
unlisted = []
for s in secs:
    tags = re.findall(r"R11-[A-Z0-9-]+[A-Z0-9]|D\d+-s\d-\d+|#\d{3,5}", s)
    if not tags and "R11 seam actuation writes" in s:
        tags = ["R11 seam actuation writes"]
    if not any(tag in listed for tag in tags):
        unlisted.append(s[:60])
print(f"sections={len(secs)} unlisted={len(unlisted)}")
for u in unlisted: print("  unlisted:", u)
print(f"RESULT unlisted_spans={len(unlisted)}")
PY
