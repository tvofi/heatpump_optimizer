#!/usr/bin/env bash
# Three comment references that resolve to nothing at the tree:
#  a) features_plan.py's "(_hot_water_score)" -- a symbol no code line defines or uses;
#  b) features_plan.py's "(no :492 build)" -- a bare line number naming no file;
#  c) features_surface.py's "W1067-G7b-1's table above" -- nothing above it in that file names W1067-G7b-1.
ROOT="${1:-.}"
python3 -I - "$ROOT" <<'PY'
import re, sys, pathlib, subprocess
root = pathlib.Path(sys.argv[1])
def code_has(word):
    n = 0
    for p in list((root / "custom_components").rglob("*.py")) + list((root / "tests").glob("*.py")):
        for l in p.read_text(errors="ignore").splitlines():
            s = l.split("#", 1)[0]
            if re.search(r"\b%s\b" % re.escape(word), s):
                n += 1
    return n
bad = 0
plan = (root / "tests/features_plan.py").read_text().splitlines()
for i, l in enumerate(plan, 1):
    s = l.strip()
    if not s.startswith("#"):
        continue
    for sym in re.findall(r"\((_[a-z_]+)\)", s):
        if code_has(sym) == 0:
            bad += 1; print(f"features_plan.py:{i}: ({sym}) defined/used by no code line")
    for m in re.finditer(r"(?<![\w./]):(\d{2,5})\b", s):
        bad += 1; print(f"features_plan.py:{i}: bare line reference :{m.group(1)} names no file")
surf = (root / "tests/features_surface.py").read_text().splitlines()
for i, l in enumerate(surf, 1):
    m = re.search(r"([\w-]+)'s table above", l)
    if m and not any(m.group(1) in x for x in surf[: i - 1]):
        bad += 1; print(f"features_surface.py:{i}: '{m.group(1)}'s table above' -- no earlier line names {m.group(1)}")
print(f"RESULT unresolved_refs={bad}")
PY
