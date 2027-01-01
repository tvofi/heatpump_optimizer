#!/usr/bin/env python3
"""D3-s3 check that cannot fail: unconditional R.check(..., True) at tests/entities.py:17495.

Metric: count of top-level R.check(msg, True) calls in tests/entities.py (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_naked_true.py
Perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_naked_true.py --perturb
Expected: naked_true_checks=1 count (baseline); naked_true_checks=0 count (--perturb replacing literal True with a non-constant expression)
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container, Python 3.14.7
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import ast
import sys
import time
from pathlib import Path


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return float(Path("/proc/loadavg").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return -1.0


def main() -> int:
    perturb = "--perturb" in sys.argv[1:]
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    target = Path.cwd() / "tests/entities.py"
    src = target.read_text()
    if perturb:
        src = src.replace(
            'R.check(\n    "the coordinator publishes the currency for the card",\n    True,',
            'R.check(\n    "the coordinator publishes the currency for the card",\n    bool(currency_ok),',
            1,
        )
    tree = ast.parse(src, str(target))
    hits = []
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if (
                isinstance(call.func, ast.Attribute)
                and call.func.attr == "check"
                and isinstance(call.func.value, ast.Name)
                and call.func.value.id == "R"
                and len(call.args) >= 2
                and isinstance(call.args[1], ast.Constant)
                and call.args[1].value is True
            ):
                hits.append((call.lineno, ast.unparse(call)[:100]))
    for ln, txt in hits:
        print(f"NAKED_TRUE tests/entities.py:{ln} {txt}")

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"RESULT naked_true_checks={len(hits)} count")
    print(f"RESULT thread_factor={dt_cpu / dt_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
