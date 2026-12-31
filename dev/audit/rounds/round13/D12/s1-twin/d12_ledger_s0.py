#!/usr/bin/env python3
"""Shard 0/9 of d12_ledger_checks.py for fast product_reads.py generality runs.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/d12_ledger_s0.py
Expected: checks_failed=0 (exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64, 4 vCPU, Python 3.14 (venv-ci)
"""
import sys
from pathlib import Path

_DIR = str(Path(__file__).resolve().parent)
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import d12_ledger_checks

if __name__ == "__main__":
    sys.exit(d12_ledger_checks.run_shard(0, 9))
