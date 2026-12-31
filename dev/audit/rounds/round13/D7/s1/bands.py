#!/usr/bin/env python3
"""Metric: ratchet rows that rise when each function already over a CC threshold gets +N branches at constant LOC.

Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/bands.py
Instrumented: tests/structure.py:cyclomatic_complexity and :table_maxima's inputs, with the ratchet's own CC_LIMITS.
Perturbation: --threshold-all prices the excess sum(cc-15) instead: it rises by the full amount added.
Baseline 9b111749; Linux x86_64. Expected: exact.
"""
import ast
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
S = lib.S


def rows(cc):
    return {"over_25": sum(c > S.CC_LIMITS[0] for c in cc.values()), "over_15": sum(c > S.CC_LIMITS[1] for c in cc.values()),
            "max": max(cc.values())}


tr = lib.trees()
fns = [(f"{p.stem}.{f.name}:{f.lineno}", f) for p, t in tr for f in S.all_functions(t)]
cc = {k: S.cyclomatic_complexity(f) for k, f in fns}
loc = {k: S.span_loc(f) for k, f in fns}
over = {k: v for k, v in sorted(cc.items(), key=lambda kv: -kv[1]) if v > S.CC_LIMITS[1]}
base, top = rows(cc), max(cc.values())
free = {k: (S.CC_LIMITS[0] if v <= S.CC_LIMITS[0] else top) - v for k, v in over.items()}
node = dict(fns)
# a def inside another priced function raises its outer one too: only outermost functions are grown
inner = {id(x) for k in over for x in ast.walk(node[k]) if x is not node[k]}
free = {k: v for k, v in free.items() if id(node[k]) not in inner}
for k, room in free.items():
    if not room:
        continue
    # one expression statement on the def's own last line: the span, so every LOC row, stays as it is
    extra = ast.parse(" and ".join(["_p"] * (room + 1))).body[0]
    for n in ast.walk(extra):
        if hasattr(n, "lineno"):
            n.lineno = n.end_lineno = node[k].end_lineno
    node[k].body.append(extra)
after = {k: S.cyclomatic_complexity(f) for k, f in fns}
assert {k: S.span_loc(f) for k, f in fns} == loc
grown = sum(after.values()) - sum(cc.values())
for k, v in over.items():
    print(f"  {k} cc {v} -> {after[k]} loc {loc[k]}")
lib.result("cc_functions_over_15", len(over))
lib.result("cc_added_free", grown, "decision points")
moved = sum(rows(after)[k] != base[k] for k in base)
lib.result("cc_rows_moved", moved)
lib.result("cc_excess_over_15_before", sum(v - 15 for v in over.values()))
lib.result("cc_excess_over_15_after", sum(max(0, v - 15) for v in after.values()))
lib.tail()
