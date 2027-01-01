#!/usr/bin/env python3
"""Harness for D7-s1-75: coordinator_writers omits in-place mutations that _reach_sites treats as writes.

Metric definition: coordinator_multiassigned_attrs (distinct coordinator attributes written by
more than one unit), comparing baseline tests/structure.py:coordinator_writers (ast.Store only)
against also counting in-place attribute/subscript/mutator-method mutations using the same
rule as tests/structure.py:_reach_sites.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/h_multiassigned_mutators.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  baseline_coordinator_attrs=101, baseline_multiassigned=70,
  with_attr_sub_mutations_multiassigned=74 (+4: _energy_totals, _external_heat, _sysid, _thermal_model),
  with_all_reach_mutations_multiassigned=75 (+5: adds _peak_guard.update).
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
from collections import defaultdict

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
    w_strict = st.coordinator_writers(roles)
    w_attr_sub = defaultdict(set, {k: set(v) for k, v in w_strict.items()})
    w_all_mut = defaultdict(set, {k: set(v) for k, v in w_strict.items()})

    for fid, (mod, cls, fn) in pkg.units.items():
        if not roles.touches(fid):
            continue
        spelt = roles.spelt(fid)
        roots = roles.roots(fid)
        where = f"{mod}:{cls + '.' if cls else ''}{fn.name}"
        attr_sub_mut: set[int] = set()
        method_mut: set[int] = set()
        for n in ast.walk(spelt):
            targets = (
                n.targets if isinstance(n, (ast.Assign, ast.Delete))
                else [n.target] if isinstance(n, (ast.AugAssign, ast.AnnAssign))
                else []
            )
            for t in targets:
                for x in (t.elts if isinstance(t, (ast.Tuple, ast.List)) else [t]):
                    if isinstance(x, (ast.Attribute, ast.Subscript)):
                        attr_sub_mut.add(id(x.value))
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr in st.MUTATOR_METHODS
            ):
                method_mut.add(id(n.func.value))
        for n in ast.walk(spelt):
            if (
                isinstance(n, ast.Attribute)
                and n.attr != st.STATE_CONTEXT_ATTR
                and roles.is_coord(n.value, roots, fid)
            ):
                if id(n) in attr_sub_mut:
                    w_attr_sub[n.attr].add(where)
                    w_all_mut[n.attr].add(where)
                elif id(n) in method_mut:
                    w_all_mut[n.attr].add(where)

    base_multi = {k for k, ws in w_strict.items() if len(ws) > 1}
    as_multi = {k for k, ws in w_attr_sub.items() if len(ws) > 1}
    all_multi = {k for k, ws in w_all_mut.items() if len(ws) > 1}

    print(f"added by attr/subscript mutations: {sorted(as_multi - base_multi)}")
    print(f"added by MUTATOR_METHODS only: {sorted(all_multi - as_multi)}")

    p1 = time.process_time()
    t1 = time.thread_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    print(f"RESULT baseline_coordinator_attrs={len(w_strict)} count")
    print(f"RESULT baseline_multiassigned={len(base_multi)} count")
    print(f"RESULT with_attr_sub_mutations_multiassigned={len(as_multi)} count")
    print(f"RESULT with_all_reach_mutations_multiassigned={len(all_multi)} count")
    print(f"RESULT attr_sub_delta={len(as_multi) - len(base_multi)} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
