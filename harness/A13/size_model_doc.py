#!/usr/bin/env python3
"""A13 harness: size_durations.py's module docstring describes the model it writes.
Does `model()` / `carry_model()` / `group_rows()` do what that docstring says?

Run from the repo root:  PYTHONPATH=tests/hastub python3 <this> --root .
Imports tools/plan/size_durations.py from --root and calls the production functions on
fixed rows (no network). Each arm checks one docstring sentence against the returned value:
 A  "`sizes_by_class_hours[size][class]`" is a key the model writes
 B  "`round_hours[size]` holds the median hours one extra round adds" (a per-size mapping)
 C  "`carries_per_part` (the median cited per part that cites any)"
 D  "`sizes_hours[size]` is the PERCENTILE (default p75) of the size's measured hours"
 E  "hours = finish - start, wall clock" for a group row (self-test fixture, gap between parts)
Key: the values model(), carry_model() and group_rows() return.
RESULT contradicted = number of arms the executed code contradicts (0 = docstring true).
"""
import argparse, os, sys, tempfile
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
sys.path.insert(0, os.path.join(root, "tools/plan"))
os.chdir(root)
import size_durations as sd
doc = sd.__doc__
rows = []
for i, (h, r) in enumerate([(10, 1), (12, 1), (14, 2), (30, 3), (16, 1), (40, 4)]):
    rows.append({"size": "M", "class": "production", "hours": float(h), "rounds": r, "carries": 0})
m = sd.model(rows)
bad = 0
A = "sizes_by_class_hours" in m
print(f"A key sizes_by_class_hours written: {A} (docstring names it: {'sizes_by_class_hours' in doc}); keys={sorted(m)}")
bad += int(not A)
B = isinstance(m.get("round_hours"), dict)
print(f"B round_hours is per size: {B} (got {m.get('round_hours')!r})")
bad += int(not B)
parts = [{"hours": 2.0, "carries": c} for c in (1, 1, 2, 2, 3, 10)]
cm = sd.carry_model(parts, [])
med = sd.pctl([p["carries"] for p in parts if p["carries"]], 50)
C = abs(cm["carries_per_part"] - round(med, 1)) < 1e-9
print(f"C carries_per_part == median cited ({med}): {C} (got {cm['carries_per_part']})")
bad += int(not C)
p75 = round(sd.pctl([r["hours"] for r in rows], 75), 1)
D = abs(m["sizes_hours"]["M"] - p75) < 1e-9
print(f"D sizes_hours[M] == p75 of measured hours ({p75}): {D} (got {m['sizes_hours']['M']})")
bad += int(not D)
roster, prs = sd._fixture()
with tempfile.TemporaryDirectory() as td:
    rws, _, _, _ = sd.measure(td, roster, prs)
row = next(r for r in rws if r["group"] == "R9-C") if any(r["group"] == "R9-C" for r in rws) else rws[0]
E = abs(row["hours"] - row["span_hours"]) < 1e-6
print(f"E group {row['group']} hours == finish-start ({row['span_hours']}): {E} (got {row['hours']})")
bad += int(not E)
print(f"RESULT contradicted={bad}")
