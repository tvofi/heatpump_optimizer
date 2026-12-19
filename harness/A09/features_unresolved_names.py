#!/usr/bin/env python3
"""D5 C2 harness (A09, tests/features.py lines 52604-80390): comment units naming a production symbol or tool path that does not exist.

Run from the repo root:  python3 <this> --root .
Count key: a pinned unit (found by its anchor text, so a line move does not lose it) counts when
the name it presents as production code has no definition (def / class / module-level assignment)
anywhere under custom_components/, or the path it names is not a file in the tree. A name defined
again (or the comment re-pointed at the real symbol) stops counting.
Prints one RESULT line per pinned unit (1 = unresolved) and RESULT unresolved_units=<n>.
"""
import argparse, ast, glob, os
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
defs = set()
for f in glob.glob(os.path.join(root, "custom_components", "**", "*.py"), recursive=True):
    for n in ast.walk(ast.parse(open(f).read())):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defs.add(n.name)
        elif isinstance(n, ast.Assign):
            defs.update(t.id for t in n.targets if isinstance(t, ast.Name))
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            defs.add(n.target.id)
src = open(os.path.join(root, "tests", "features.py")).read().split("\n")
def line_of(anchor, lo=52604, hi=80390):
    for i in range(lo - 1, min(hi, len(src))):
        if anchor in src[i]:
            return i + 1
    return None
# (anchor text in the unit, name or path the unit presents as production/tooling, kind)
PINS = [
    ("`finite_float`, `_comparable_ts`, `_plain_types` and `_wind_speed_scale`", "_wind_speed_scale", "def"),
    ("# idle_reason is the production function the two classifiers call", "idle_reason", "def"),
    ('"""Does ``idle_reason`` read step i as coasting', "idle_reason", "def"),
    ('"""Does ``idle_reason`` read step i as dearer', "idle_reason", "def"),
    ('"""Does ``idle_reason`` read step i as waiting for solar', "idle_reason", "def"),
    ("coordinator._observe_compressor_start floored", "_observe_compressor_start", "def"),
    ("enumerated by tools/audit/w5-partition/partition.py", "tools/audit/w5-partition/partition.py", "path"),
]
total = 0
for anchor, name, kind in PINS:
    ln = line_of(anchor)
    if ln is None:
        print(f"# anchor gone: {anchor!r}"); continue
    bad = (name not in defs) if kind == "def" else (not os.path.isfile(os.path.join(root, name)))
    total += bad
    print(f"RESULT L{ln}_{name.split('/')[-1]}={int(bad)}")
print(f"RESULT unresolved_units={total}")
# null control: the three sibling helpers the same unit names do resolve
print(f"RESULT null_resolved_siblings={sum(n in defs for n in ('finite_float', '_comparable_ts', '_plain_types'))}")
