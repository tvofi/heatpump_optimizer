#!/usr/bin/env python3
"""Harness for D7-s1-71: _OneSpelling misses dict-bound and helper-wrapped attrgetter reads.

Metric definition: weighted private coordinator reach in coordinator.py classes beside
HeatPumpOptimizerCoordinator (reads + 3 x writes), comparing baseline module_reach_sites
against an in-memory perturbation rewriting CoordinatorDiagnostics' stored/wrapped
attrgetter calls inline. Also checks that literal-tuple setattr loops are already handled
by _OneSpelling (non-finding control: loop_setattr_writers=2).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/h_onespelling_indirection.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  baseline_module_reach=9, perturbed_module_reach=16 (module_reach_delta=7),
  loop_setattr_writers=2. Tolerance: 0 (exact counts).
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
from pathlib import Path

sys.path.insert(0, "tests")
import structure as st  # noqa: E402


def _measure_module_reach(coord_src: str, trees_base: list[tuple[Path, ast.Module]]) -> tuple[int, list]:
    coord_path = st.PACKAGE_DIR / "coordinator.py"
    trees = [(p, ast.parse(coord_src, str(p)) if p == coord_path else t) for p, t in trees_base]
    pkg = st.Package(trees)
    roles = st.CoordinatorRoles(pkg)
    sites = st.module_reach_sites(roles)
    return st.reach_weight(sites), sites


def _check_literal_loop_setattr() -> int:
    """Control check: literal-tuple setattr loops are already handled by _OneSpelling."""
    loop_src = (
        "class HeatPumpOptimizerCoordinator:\n"
        "    def cleanup(self):\n"
        "        for name in ('_planted_a', '_planted_b'):\n"
        "            setattr(self, name, None)\n"
    )
    trees = [(st.PACKAGE_DIR / "coordinator.py", ast.parse(loop_src))]
    pkg = st.Package(trees)
    roles = st.CoordinatorRoles(pkg)
    w = st.coordinator_writers(roles)
    return len([k for k in ("_planted_a", "_planted_b") if k in w])


def main() -> int:
    t0 = time.thread_time()
    p0 = time.process_time()

    coord_path = st.PACKAGE_DIR / "coordinator.py"
    coord_src = coord_path.read_text(encoding="utf-8")
    trees_base = [
        (p, ast.parse(p.read_text(encoding="utf-8"), str(p)))
        for p in sorted(st.PACKAGE_DIR.rglob("*.py"))
    ]

    # Hook 1: baseline tests/structure.py:module_reach_sites
    base_w, base_sites = _measure_module_reach(coord_src, trees_base)

    # Perturbation 1: rewrite CoordinatorDiagnostics' 4 dict-bound attrgetter entries
    # (LEARNERS) and 3 cls._read(coord, "...") calls inline as attrgetter("...")(coord).
    # Note: LEARNERS and _read are rewritten strictly in memory; disk is untouched.
    pert_src = coord_src
    replacements = [
        (
            '        for name, read in cls.LEARNERS.items():\n'
            '            try:\n'
            '                summary = read(coord)',
            '        for name, read in (\n'
            '            ("accuracy", attrgetter("_accuracy.summary")(coord)),\n'
            '            ("comfort_learner", attrgetter("_comfort_learner.summary")(coord)),\n'
            '            ("curve_learner", attrgetter("_learned.curve_learner.summary")(coord)),\n'
            '            ("price_model", attrgetter("_price_model.summary")(coord)),\n'
            '        ):\n'
            '            try:\n'
            '                summary = read',
        ),
        (
            'cop_scale=cls._read(coord, "_learned.cop_scale"),',
            'cop_scale=attrgetter("_learned.cop_scale")(coord),',
        ),
        (
            'cop_samples=cls._read(coord, "_learned.cop_samples"),',
            'cop_samples=attrgetter("_learned.cop_samples")(coord),',
        ),
        (
            'house_heat_loss_scale=cls._read(coord, "_learned.house_heat_loss_scale"),',
            'house_heat_loss_scale=attrgetter("_learned.house_heat_loss_scale")(coord),',
        ),
    ]
    for old, new in replacements:
        assert pert_src.count(old) == 1, f"expected 1 match for {old!r}"
        pert_src = pert_src.replace(old, new)

    pert_w, pert_sites = _measure_module_reach(pert_src, trees_base)

    # Control: literal-tuple setattr loop on tests/structure.py:coordinator_writers
    loop_n = _check_literal_loop_setattr()

    print("baseline sites:")
    for s in base_sites:
        print(" ", s)
    print("perturbed sites:")
    for s in pert_sites:
        print(" ", s)

    p1 = time.process_time()
    t1 = time.thread_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    print(f"RESULT baseline_module_reach={base_w} count")
    print(f"RESULT perturbed_module_reach={pert_w} count")
    print(f"RESULT module_reach_delta={pert_w - base_w} count")
    print(f"RESULT loop_setattr_writers={loop_n} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
