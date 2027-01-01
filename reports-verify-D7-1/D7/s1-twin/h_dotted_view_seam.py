#!/usr/bin/env python3
"""Harness for D7-s1-73: seam_metrics ignores dotted _view('a.b.c') descriptors via _const_name.

Metric definition: seam_cut_total from tests/structure.py:seam_metrics comparing baseline
descriptor extraction (_const_name requiring isidentifier()) against resolving dotted
identifier strings in descriptor definitions to their root attribute or property.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/h_dotted_view_seam.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  baseline_seam_cut_total=306, dotted_all_seam_cut_total=411 (+105),
  dotted_plain_only_seam_cut_total=306 (+0), new_pipeline_buckets=4.
  Tolerance: 0 (exact counts).
Machine: linux cloud container, Python 3.14.
"""
from __future__ import annotations

import os

for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import ast
import copy
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, "tests")
import structure as st  # noqa: E402


def _make_patched_seam_metrics(allowed_roots: set[str]):
    src = Path("tests/structure.py").read_text(encoding="utf-8")
    old = (
        "attrs |= {c for c in map(_const_name, [*n.args, *(k.value for k in n.keywords)])\n"
        "                          if c}"
    )
    new = (
        "attrs |= {c.split('.')[0] for c in ("
        "a.value for a in [*n.args, *(k.value for k in n.keywords)] "
        "if isinstance(a, ast.Constant) and isinstance(a.value, str) "
        "and all(p.isidentifier() for p in a.value.split('.'))"
        f") if c and (c.isidentifier() or c.split('.')[0] in {allowed_roots!r})}}"
    )
    assert src.count(old) == 1
    start = src.index("def seam_metrics(")
    end = src.index("# the package index", start)
    chunk = src[start:end].replace(old, new)
    ns = dict(st.__dict__)
    exec(compile(chunk, "seam_metrics_dotted_patch.py", "exec"), ns)
    return ns["seam_metrics"]


def main() -> int:
    t0 = time.thread_time()
    p0 = time.process_time()

    trees = [
        (p, ast.parse(p.read_text(encoding="utf-8"), str(p)))
        for p in sorted(st.PACKAGE_DIR.rglob("*.py"))
    ]
    pkg = st.Package(trees)
    roles = st.CoordinatorRoles(pkg)
    helpers = roles.coordinator_helpers()
    coord_cls = pkg.classes[(st.COORDINATOR_MODULE, st.COORDINATOR_CLASS_NAME)]
    seams = st.load_seam_map()

    # Enumerate dotted descriptors on HeatPumpOptimizerCoordinator
    dotted_views = []
    spell = st._OneSpelling(coord_cls.name)
    for stmt in coord_cls.body:
        if not isinstance(stmt, (ast.Assign, ast.AnnAssign)) or stmt.value is None:
            continue
        val = spell.visit(copy.deepcopy(stmt.value))
        for n in ast.walk(val):
            if isinstance(n, ast.Call):
                for a in [*n.args, *(k.value for k in n.keywords)]:
                    if (
                        isinstance(a, ast.Constant)
                        and isinstance(a.value, str)
                        and "." in a.value
                        and all(p.isidentifier() for p in a.value.split("."))
                    ):
                        tname = stmt.targets[0].id if isinstance(stmt, ast.Assign) else stmt.target.id
                        dotted_views.append((tname, a.value))
    print(f"dotted descriptors ({len(dotted_views)}): {dotted_views}")

    base = st.seam_metrics(coord_cls, helpers=helpers)
    plain = _make_patched_seam_metrics({"_learned", "_fuse"})(coord_cls, helpers=helpers)
    pipe = _make_patched_seam_metrics({"_pipeline"})(coord_cls, helpers=helpers)
    all_dot = _make_patched_seam_metrics({"_learned", "_fuse", "_pipeline"})(coord_cls, helpers=helpers)

    # Buckets reaching _pipeline directly vs only through dotted _view("_pipeline.hub.*")
    pipe_views = {name for name, val in dotted_views if val.split(".")[0] == "_pipeline"}
    direct_buckets: set[str] = set()
    view_buckets: set[str] = set()
    units = [
        *((n.name, n) for n in coord_cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))),
        *((k, fn) for k, (fn, _p) in helpers.items()),
    ]
    for uname, fn in units:
        b = seams[uname]
        for nd in ast.walk(fn):
            if isinstance(nd, ast.Attribute):
                if nd.attr == "_pipeline":
                    direct_buckets.add(b)
                elif nd.attr in pipe_views:
                    view_buckets.add(b)
    new_pipe_buckets = sorted(view_buckets - direct_buckets)
    lost_transparent = sorted(base["transparent"] - all_dot["transparent"])

    print(f"baseline seam_rows={base['seam_rows']}")
    print(f"dotted_all seam_rows={all_dot['seam_rows']}")
    print(f"direct _pipeline buckets={sorted(direct_buckets)} new via _view={new_pipe_buckets}")
    print(f"methods losing transparent ({len(lost_transparent)}): {lost_transparent}")

    p1 = time.process_time()
    t1 = time.thread_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    print(f"RESULT dotted_descriptor_count={len(dotted_views)} count")
    print(f"RESULT baseline_seam_cut_total={base['seam_cut_total']} count")
    print(f"RESULT dotted_plain_only_seam_cut_total={plain['seam_cut_total']} count")
    print(f"RESULT dotted_pipeline_only_seam_cut_total={pipe['seam_cut_total']} count")
    print(f"RESULT dotted_all_seam_cut_total={all_dot['seam_cut_total']} count")
    print(f"RESULT seam_cut_delta={all_dot['seam_cut_total'] - base['seam_cut_total']} count")
    print(f"RESULT baseline_cross_edges={base['cross_edges']} count")
    print(f"RESULT dotted_all_cross_edges={all_dot['cross_edges']} count")
    print(f"RESULT new_pipeline_buckets={len(new_pipe_buckets)} count")
    print(f"RESULT lost_transparent={len(lost_transparent)} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
