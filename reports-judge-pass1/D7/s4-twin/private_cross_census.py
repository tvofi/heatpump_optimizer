#!/usr/bin/env python3
"""Measure private_cross_module baseline (manual_plan._pin_is_free) and rename perturbation.

Metric: count of distinct private cross-module crossings from archscore.metrics.layering.measure.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/private_cross_census.py
Expected: private_cross_module=2 count (exact), renamed_private_cross_module=0 count (exact), renamed_dS=+1.5850 score
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.14.7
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
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from archscore import score  # noqa: E402
from archscore.metrics import common as C, layering  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _call_sites(pkg_dir: Path, sym: str) -> int:
    total = 0
    for mod in ("dhw_planner.py", "optimizer.py"):
        tree = ast.parse((pkg_dir / mod).read_text())
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == sym:
                total += 1
    return total


def main() -> int:
    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    base = layering.measure(ROOT)
    crossings = base["details"]["crossings"]
    base_n = base["private_cross_module"]
    pkg_dir = ROOT / C.PKG_REL
    calls = _call_sites(pkg_dir, "_pin_is_free")

    # Perturbation: rename `_pin_is_free` -> `pin_is_free` in manual_plan, dhw_planner, optimizer (temp copy).
    # Note: ABOUT.md marks renaming private -> public as private_cross_module's cheapest move (attempt 59).
    with tempfile.TemporaryDirectory(prefix="d7-s4-pcm-") as tmp:
        copy_root = Path(tmp)
        shutil.copytree(pkg_dir, copy_root / C.PKG_REL, ignore=shutil.ignore_patterns("__pycache__"))
        for fname in ("manual_plan.py", "dhw_planner.py", "optimizer.py"):
            p = copy_root / C.PKG_REL / fname
            text = p.read_text()
            assert "_pin_is_free" in text, f"missing _pin_is_free in {fname}"
            p.write_text(text.replace("_pin_is_free", "pin_is_free"))
        C.reset_caches()
        pert = layering.measure(copy_root)

    w = score.weights()
    ds = score.term(w["private_cross_module"], base_n, pert["private_cross_module"])

    for c in crossings:
        print(f"CROSSING {c}")
    print(f"RESULT private_cross_module={base_n} count")
    print(f"RESULT pin_is_free_call_sites={calls} count")
    print(f"RESULT renamed_private_cross_module={pert['private_cross_module']} count")
    print(f"RESULT renamed_dS={ds:.4f} score")

    dp, dt = time.process_time() - p0, time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
