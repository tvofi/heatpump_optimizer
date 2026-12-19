#!/usr/bin/env python3
"""D7 M1 enumerator: every package class whose in-package base classes carry lines its own ClassDef does not.

Metric: per class, own span (what structure.py's class rows read) and the span of its in-package bases,
transitively (what the runtime class carries and no class row reads); printed only where own+bases > 300
(GOD_CLASS_LOC_LIMIT). Shared bases are listed too: they are the seam set, not a defect count.
Run (WT root): python3 harnesses/m1_inpackage_bases.py
Expected at 20d2f3a9e5: 7 rows; HeatPumpOptimizerOptionsFlow 639 own + 233 base lines, ConfigFlow 681 + 138.
"""
import ast, glob
cls = {}
for f in sorted(glob.glob("custom_components/heatpump_optimizer/*.py")):
    for n in ast.parse(open(f).read()).body:
        if isinstance(n, ast.ClassDef):
            cls.setdefault(n.name, []).append((f.rsplit("/", 1)[-1], n))


def bases(n):
    out = []
    for b in n.bases:
        nm = b.attr if isinstance(b, ast.Attribute) else b.id if isinstance(b, ast.Name) else None
        if nm in cls and len(cls[nm]) == 1:
            out.append(nm)
    return out


rows = []
for name, lst in cls.items():
    if len(lst) != 1:
        continue
    f, n = lst[0]
    seen, todo, extra, chain = set(), bases(n), 0, []
    while todo:
        b = todo.pop()
        if b in seen:
            continue
        seen.add(b)
        bf, bn = cls[b][0]
        extra += bn.end_lineno - bn.lineno + 1
        chain.append(f"{bf}:{b}")
        todo += bases(bn)
    own = n.end_lineno - n.lineno + 1
    if extra and own + extra > 300:
        rows.append((own + extra, own, extra, f, name, chain))
for r in sorted(rows, reverse=True):
    print(f"{r[3]}:{r[4]} own={r[1]} in_package_bases={r[2]} runtime={r[0]} via {r[5]}")
print(f"RESULT classes_over_300_with_unread_base_lines={len(rows)}")
