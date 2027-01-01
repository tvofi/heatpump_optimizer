#!/usr/bin/env python3
"""Diagnostic harness for C1 open reading: relabelling single dhw units vs merging all dhw -> views.

Metric definition: seam_cut_total (plus cut_dhw and cut_views) under single-unit relabelling
of each current dhw unit in tests/seam_map.json to views, versus merging all 14 dhw units.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/h_dhw_relabel.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  dhw_confidence_band_in_seam_map=0, dhw_unit_count=14, baseline_seam_cut_total=306,
  single_unit_unchanged=10, single_unit_moved=4, merge_all_seam_cut_total=283.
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
import resource
import sys
import time

sys.path.insert(0, "tests")
import structure as st  # noqa: E402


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

    has_old_unit = int("_dhw_confidence_band" in seams)
    dhw_units = sorted(k for k, v in seams.items() if v == "dhw")

    base = st.seam_metrics(coord_cls, seams=seams, helpers=helpers)
    base_total = base["seam_cut_total"]
    unchanged = 0
    moved = 0
    deltas: list[int] = []
    print(f"baseline: total={base_total} dhw={base['cut_costs']['cut_dhw']} views={base['cut_costs']['cut_views']}")
    for u in dhw_units:
        s2 = dict(seams)
        s2[u] = "views"
        r = st.seam_metrics(coord_cls, seams=s2, helpers=helpers)
        d = r["seam_cut_total"] - base_total
        deltas.append(d)
        if d == 0:
            unchanged += 1
        else:
            moved += 1
        print(
            f"  relabel {u:30s}: total={r['seam_cut_total']} (delta={d:+d}) "
            f"dhw={r['cut_costs']['cut_dhw']} views={r['cut_costs']['cut_views']}"
        )

    s_all = {k: ("views" if v == "dhw" else v) for k, v in seams.items()}
    r_all = st.seam_metrics(coord_cls, seams=s_all, helpers=helpers)
    print(
        f"  merge_all ({len(dhw_units)} units)           : total={r_all['seam_cut_total']} "
        f"(delta={r_all['seam_cut_total'] - base_total:+d}) "
        f"dhw={r_all['cut_costs']['cut_dhw']} views={r_all['cut_costs']['cut_views']}"
    )

    p1 = time.process_time()
    t1 = time.thread_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    print(f"RESULT dhw_confidence_band_in_seam_map={has_old_unit} count")
    print(f"RESULT dhw_unit_count={len(dhw_units)} count")
    print(f"RESULT baseline_seam_cut_total={base_total} count")
    print(f"RESULT single_unit_unchanged={unchanged} count")
    print(f"RESULT single_unit_moved={moved} count")
    print(f"RESULT single_unit_delta_min={min(deltas)} count")
    print(f"RESULT single_unit_delta_max={max(deltas)} count")
    print(f"RESULT merge_all_seam_cut_total={r_all['seam_cut_total']} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
