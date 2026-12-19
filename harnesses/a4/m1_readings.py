#!/usr/bin/env python3
"""D7 M1 per-module readings of tests/structure.py, derived by calling its own functions.

Metric: per module of custom_components/heatpump_optimizer, the per-module structure.py readings
(module span/excess, class spans/excess incl. coordinator helper lines, functions over cc 15/25,
functions over 150/200 lines, max cc, max function span, const fan-out, in-function copies,
clone-class memberships), and a closure check that the per-module values sum (or max) to measure().
Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_readings.py [OUT.tsv]
Expected at 20d2f3a9e5: every CLOSE line 'ok'; RESULT closes=11/11. Count-only, box-load immune.
"""
import os
for _p in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "VECLIB_NUM_THREADS"):
    os.environ.setdefault(_p, "1")
import importlib.util, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path.cwd()
spec = importlib.util.spec_from_file_location("structure_m1", ROOT / "tests" / "structure.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)

trees = S.module_trees()
pkg = S.Package(trees)
roles = S.CoordinatorRoles(pkg)
helpers = roles.coordinator_helpers()
res = S.measure()
M = res["metrics"]

in_fn = defaultdict(int)
for rel, _fn, _ln, places in S.in_function_copies(trees):
    in_fn[rel] += len(places) - 1
clone_members = defaultdict(int); clone_copies_attrib = defaultdict(int)
for g in S.duplicate_clones(trees):
    for i, (rel, _f, _l) in enumerate(g):
        clone_members[rel] += 1
        if i:  # members past the first (sorted order) -- the copies measure() counts
            clone_copies_attrib[rel] += 1

cols = ["module", "module_loc", "module_excess_loc", "classes", "classes_over_300",
        "class_spans(name:loc)", "class_excess_loc", "max_class_loc", "functions",
        "functions_over_150", "functions_over_200", "max_method_loc_raw", "functions_cc_over_15",
        "functions_cc_over_25", "max_cc_raw", "const_names_read", "const_over_50",
        "in_function_copies", "clone_members", "clone_copies_attributed"]
rows = []
for path, tree in trees:
    rel = str(path.relative_to(S.REPO_ROOT))
    mod = path.relative_to(S.PACKAGE_DIR).as_posix()[:-3].replace("/", ".")
    classes = [n for n in S.ast.walk(tree) if isinstance(n, S.ast.ClassDef)]
    spans = []
    for c in classes:
        loc = S.span_loc(c)
        if mod == S.COORDINATOR_MODULE and c.name == S.COORDINATOR_CLASS_NAME:
            loc += sum(S.span_loc(fn) for fn, _p in helpers.values())
        spans.append((c.name, loc))
    cex, _h = S.class_excess([(path, tree)], helpers)
    fns = S.all_functions(tree)
    locs = [S.span_loc(f) for f in fns]
    ccs = [S.cyclomatic_complexity(f) for f in fns]
    cn = len(S.const_names_read(tree))
    rows.append({
        "module": rel, "module_loc": tree.body[-1].end_lineno if tree.body else 0,
        "module_excess_loc": S.module_excess([(path, tree)]),
        "classes": len(classes), "classes_over_300": sum(1 for _n, l in spans if l > S.GOD_CLASS_LOC_LIMIT),
        "class_spans(name:loc)": ",".join(f"{n}:{l}" for n, l in sorted(spans, key=lambda x: -x[1]) if l > S.GOD_CLASS_LOC_LIMIT) or "-",
        "class_excess_loc": cex,
        "max_class_loc": max((S.span_loc(c) for c in classes if S.span_loc(c) > S.GOD_CLASS_LOC_LIMIT), default=0),
        "functions": len(fns),
        "functions_over_150": sum(1 for l in locs if l > S.MONSTER_LIMITS[1]),
        "functions_over_200": sum(1 for l in locs if l > S.MONSTER_LIMITS[0]),
        "max_method_loc_raw": max(locs, default=0),
        "functions_cc_over_15": sum(1 for c in ccs if c > S.CC_LIMITS[1]),
        "functions_cc_over_25": sum(1 for c in ccs if c > S.CC_LIMITS[0]),
        "max_cc_raw": max(ccs, default=0),
        "const_names_read": cn, "const_over_50": int(cn > S.CONST_FANOUT_LIMIT),
        "in_function_copies": in_fn[rel], "clone_members": clone_members[rel],
        "clone_copies_attributed": clone_copies_attrib[rel],
    })

out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
lines = ["\t".join(cols)] + ["\t".join(str(r[c]) for c in cols) for r in rows]
if out:
    out.write_text("\n".join(lines) + "\n")
else:
    print("\n".join(lines))

def tot(k): return sum(r[k] for r in rows)
def mx(k, floor):  # measure() reads max off tables that start at the threshold
    v = max(r[k] for r in rows); return v if v > floor else 0
checks = [
    ("module_excess_loc", tot("module_excess_loc")),
    ("class_excess_loc", tot("class_excess_loc")),
    ("max_class_loc", max(r["max_class_loc"] for r in rows)),
    ("methods_over_150", tot("functions_over_150")),
    ("methods_over_200", tot("functions_over_200")),
    ("max_method_loc", mx("max_method_loc_raw", S.MONSTER_LIMITS[1])),
    ("functions_cc_over_15", tot("functions_cc_over_15")),
    ("functions_cc_over_25", tot("functions_cc_over_25")),
    ("max_cc", mx("max_cc_raw", S.CC_LIMITS[1])),
    ("const_modules_over_50", tot("const_over_50")),
    ("in_function_copies", tot("in_function_copies")),
]
ok = 0
for k, v in checks:
    good = v == M[k]; ok += good
    print(f"CLOSE {k}: per-module {v} vs measure() {M[k]} {'ok' if good else 'MISMATCH'}")
print(f"RESULT modules={len(rows)} closes={ok}/{len(checks)} duplication_copies={M['duplication_copies']} attributed={tot('clone_copies_attributed')}")
