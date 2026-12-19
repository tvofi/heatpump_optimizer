#!/usr/bin/env python3
"""A07 (D5, C1): tests/features.py's module docstring scopes the file to one
release's feature modules ("Unit tests for the vX.Y.Z feature modules"); count
the comment units in lines 1-26775 that pin a feature introduced in a LATER release,
read off their own release tags (vA.B.C), and the tree's current VERSION.

Run from the repo root: python3 <this> --root .
Key: the docstring's version vs each comment unit's highest vA.B.C tag.
RESULT later_release_units=<comment units naming a release after the docstring's>
"""
import argparse, ast, re, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
a = ap.parse_args()
root = Path(a.root)
sys.path.insert(0, str(root / "tools/audit"))
import text_ledger as tl  # noqa: E402

text = (root / "tests/features.py").read_text()
doc = ast.get_docstring(ast.parse(text)) or ""
m = re.search(r"v(\d+)\.(\d+)\.(\d+) feature modules", doc)
scoped = tuple(map(int, m.groups())) if m else None
later = []
for uid, line, kind, body in tl.units_of("tests/features.py", text, "D5"):
    if kind != "comment" or not 0 < line <= 26775:
        continue
    tags = [tuple(map(int, t)) for t in re.findall(r"\bv(\d+)\.(\d+)\.(\d+)\b", body)]
    if scoped and tags and max(tags) > scoped:
        later.append((line, ".".join(map(str, max(tags)))))
print(f"  docstring scope: v{'.'.join(map(str, scoped)) if scoped else None}; VERSION={(root / 'VERSION').read_text().strip()}")
print(f"  e.g. {later[:6]}")
print(f"RESULT later_release_units={len(later)}")
