#!/usr/bin/env python3
"""Enumerates every metric key in tests/structure_budgets.json (the D7.M1 universe).

Metric definition: one line per key in tests/structure_budgets.json excluding metadata key recorded_at.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/enumerate_m1.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: 25 lines (tolerance 0).
Machine: linux x86_64/arm64 cloud container, Python 3.14.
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

import json
from pathlib import Path


def main() -> int:
    budgets_path = Path("tests/structure_budgets.json")
    data = json.loads(budgets_path.read_text(encoding="utf-8"))
    for key in sorted(k for k in data if k != "recorded_at"):
        print(key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
