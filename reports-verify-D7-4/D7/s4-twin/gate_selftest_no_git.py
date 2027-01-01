#!/usr/bin/env python3
"""Verify archscore.gate.self_test() fails inside a git-less audit export due to unconditional merge-base.

Metric: count of failing/crashing self-test checks when archscore.gate.self_test() runs against a git-less export vs with subprocess.run stubbed.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/gate_selftest_no_git.py
Expected: unpatched_raised=1 count, patched_passed=10 count, patched_failed=0 count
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

import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest import mock

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from archscore import gate, score  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def main() -> int:
    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    # Point score.REPO at a guaranteed git-less temp dir so the harness reproduces the export failure anywhere.
    with tempfile.TemporaryDirectory(prefix="d7-s4-nogit-") as tmp:
        nogit = Path(tmp)
        with mock.patch.object(score, "REPO", nogit):
            try:
                gate.self_test()
                raised = 0
                err_msg = ""
            except subprocess.CalledProcessError as exc:
                raised = 1
                err_msg = f"CalledProcessError rc={exc.returncode}"

            # Perturbation: stub git merge-base inside drive_main/self_test since vector_at is already stubbed.
            fake = subprocess.CompletedProcess(args=["git"], returncode=0, stdout="0" * 40 + "\n", stderr="")
            with mock.patch.object(gate.subprocess, "run", return_value=fake):
                cases = gate.self_test()
            passed = sum(1 for _name, ok in cases if ok)
            failed = sum(1 for _name, ok in cases if not ok)

    print(f"UNPATCHED_ERROR {err_msg}")
    print(f"RESULT unpatched_raised={raised} count")
    print(f"RESULT patched_cases={len(cases)} count")
    print(f"RESULT patched_passed={passed} count")
    print(f"RESULT patched_failed={failed} count")

    dp, dt = time.process_time() - p0, time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
