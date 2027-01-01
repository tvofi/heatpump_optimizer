#!/usr/bin/env python3
"""Harness for D7-s1-72: Package.callee returns skip=1 for @staticmethod calls via self/cls.

Metric definition: number of misbound parameters on @staticmethod CoordinatorDiagnostics._read
in the live package, plus private_reach_weight on a synthetic staticmethod-delegation case,
before and after patching Package.callee to return skip=0 when _is_static(item).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/h_static_callee_skip.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  baseline_read_misbound=1 (params=['path']), patched_read_misbound=0 (params=['coord']),
  synth_baseline_secret_reach=0, synth_patched_secret_reach=3,
  synth_baseline_benign_misattributed=3, synth_patched_benign_misattributed=0.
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
from unittest.mock import patch

sys.path.insert(0, "tests")
import structure as st  # noqa: E402


def _make_fixed_callee(orig_callee):
    def fixed_callee(self, mod, cls, self_name, call):
        res = orig_callee(self, mod, cls, self_name, call)
        if res is not None and res[1] == 1 and st._is_static(res[0]):
            return res[0], 0
        return res

    return fixed_callee


def _eval_live_read(trees) -> list[str]:
    pkg = st.Package(trees)
    roles = st.CoordinatorRoles(pkg)
    for fid, (mod, cls, fn) in pkg.units.items():
        if mod == "coordinator" and cls == "CoordinatorDiagnostics" and fn.name == "_read":
            return sorted(roles.params.get(fid, ()))
    raise AssertionError("CoordinatorDiagnostics._read not found")


def _eval_synthetic() -> tuple[int, int, list[str], list[str]]:
    coord_src = "class HeatPumpOptimizerCoordinator:\n    pass\n"
    helper_src = (
        "from .coordinator import HeatPumpOptimizerCoordinator\n"
        "class Helper:\n"
        "    @staticmethod\n"
        "    def _touch(coord, other):\n"
        "        coord._secret = 1\n"
        "        other._benign = 2\n"
        "    @classmethod\n"
        "    def run(cls, coord: HeatPumpOptimizerCoordinator, other):\n"
        "        cls._touch(coord, other)\n"
    )
    trees = [
        (st.PACKAGE_DIR / "coordinator.py", ast.parse(coord_src)),
        (st.PACKAGE_DIR / "helper.py", ast.parse(helper_src)),
    ]
    pkg = st.Package(trees)
    roles = st.CoordinatorRoles(pkg)
    sites = st.private_reach_sites(roles)
    secret_w = st.reach_weight([s for s in sites if s[2] == "_secret"])
    benign_w = st.reach_weight([s for s in sites if s[2] == "_benign"])
    writers = sorted(st.coordinator_writers(roles))
    touch_params = []
    for fid, (mod, cls, fn) in pkg.units.items():
        if mod == "helper" and cls == "Helper" and fn.name == "_touch":
            touch_params = sorted(roles.params.get(fid, ()))
    return secret_w, benign_w, writers, touch_params


def main() -> int:
    t0 = time.thread_time()
    p0 = time.process_time()

    trees = [
        (p, ast.parse(p.read_text(encoding="utf-8"), str(p)))
        for p in sorted(st.PACKAGE_DIR.rglob("*.py"))
    ]
    orig_callee = st.Package.callee

    # Baseline on live package and synthetic case
    base_params = _eval_live_read(trees)
    base_sec, base_ben, synth_base_writers, synth_base_params = _eval_synthetic()

    # Perturbation: patch tests/structure.py:Package.callee in memory to return skip=0 for @staticmethod
    with patch.object(st.Package, "callee", _make_fixed_callee(orig_callee)):
        patch_params = _eval_live_read(trees)
        patch_sec, patch_ben, synth_patch_writers, synth_patch_params = _eval_synthetic()

    base_misbound = int(base_params != ["coord"])
    patch_misbound = int(patch_params != ["coord"])
    print(f"live CoordinatorDiagnostics._read params: baseline={base_params} patched={patch_params}")
    print(f"synthetic _touch params: baseline={synth_base_params} patched={synth_patch_params}")
    print(f"synthetic writers: baseline={synth_base_writers} patched={synth_patch_writers}")

    p1 = time.process_time()
    t1 = time.thread_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    print(f"RESULT baseline_read_misbound={base_misbound} count")
    print(f"RESULT patched_read_misbound={patch_misbound} count")
    print(f"RESULT synth_baseline_secret_reach={base_sec} count")
    print(f"RESULT synth_patched_secret_reach={patch_sec} count")
    print(f"RESULT synth_baseline_benign_misattributed={base_ben} count")
    print(f"RESULT synth_patched_benign_misattributed={patch_ben} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
