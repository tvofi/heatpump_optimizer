#!/usr/bin/env python3
"""Metric: every ratchet row as tests/structure.py:measure reads it, beside its budget, and the budget's headroom.

Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/baseline.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores. Expected: exact.
"""
import json
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402

got = lib.S.measure()
budget = json.loads(pathlib.Path("tests/structure_budgets.json").read_text())
for k, v in sorted(got["metrics"].items()):
    lib.result(k, v)
    if v != budget.get(k):
        print(f"DIFF {k} measured {v} budget {budget.get(k)}")
print("TABLES", {k: (type(v).__name__, len(v) if hasattr(v, "__len__") else v) for k, v in got["tables"].items()})
lib.tail()
