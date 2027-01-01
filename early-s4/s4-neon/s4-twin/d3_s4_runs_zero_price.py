#!/usr/bin/env python3
"""Verify D3-s4-73: runs.py:282 CLAMP_DROP removes the 1e-6 floor on OUT_OF_BAND penalty at all-zero prices.

Metric definition: tracked flag (1 or 0) returned by runs.commit for q=[0.0, 1.0, 1.0, 0.0] at all-zero prices, start_cost=1e-6, floor=1.0, caps=2.0, band=1, dt=1.0 (baseline 1, CLAMP_DROP mutant 0).
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_runs_zero_price.py
Expected value: tracked_zero_price=1 count (baseline), tracked_zero_price=0 count (--perturb mutant).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

ROOT = Path.cwd()
TARGET_REL = "custom_components/heatpump_optimizer/runs.py"
OLD_LINE = "    fine = OUT_OF_BAND * max(float(np.max(np.abs(price))), 1e-6)"
NEW_LINE = "    fine = OUT_OF_BAND * (float(np.max(np.abs(price))))"
_CHECK_FAIL = re.compile(r"^\s*FAIL\s+", re.M)


def _swapins() -> int:
    vm = Path("/proc/vmstat")
    if vm.is_file():
        for ln in vm.read_text().splitlines():
            if ln.startswith("pswpin "):
                return int(ln.split()[1])
    return 0


def _make_copy(tmp_root: Path, mutate: bool) -> Path:
    copy_dir = tmp_root / "repo"
    shutil.copytree(ROOT, copy_dir, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
    if mutate:
        dst = copy_dir / TARGET_REL
        text = dst.read_text()
        if text.count(OLD_LINE) != 1:
            raise RuntimeError(f"Expected exactly 1 occurrence of OLD_LINE in {TARGET_REL}")
        dst.write_text(text.replace(OLD_LINE, NEW_LINE, 1))
    return copy_dir


def _run_probe(copy_dir: Path) -> tuple[int, int]:
    code = (
        "import numpy as np\n"
        "from heatpump_optimizer import runs\n"
        "m0, t0 = runs.commit(np.array([0.0, 1.0, 1.0, 0.0]), np.zeros(4), 1.0, np.full(4, 2.0), 1e-6, 1, dt=1.0)\n"
        "m1, _ = runs.commit(np.array([0.2, 0.2, 0.2, 0.2]), np.zeros(4), 1.0, np.full(4, 2.0), 0.0, 0, dt=1.0)\n"
        "print(f'{int(t0)} {int(np.sum(m1))}')\n"
    )
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = f"{copy_dir / 'tests' / 'hastub'}:{copy_dir / 'custom_components'}"
    p = subprocess.run([sys.executable, "-c", code], cwd=copy_dir, env=env, capture_output=True, text=True, check=True)
    t0, on_steps = p.stdout.strip().split()
    return int(t0), int(on_steps)


def main() -> int:
    t0_p, t0_t = time.process_time(), time.thread_time()
    mutate = "--perturb" in sys.argv and "mutant" in sys.argv
    with_suite = "--with-suite" in sys.argv
    tmp_root = Path(tempfile.mkdtemp(prefix="d3s4_runs282_"))
    try:
        copy_dir = _make_copy(tmp_root, mutate=mutate)
        t0, on_steps = _run_probe(copy_dir)
        print(f"RESULT tracked_zero_price={t0} count")
        print(f"RESULT band0_on_steps={on_steps} count")
        if with_suite:
            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONPATH"] = "tests/hastub"
            env["TMPDIR"] = str(tmp_root)
            p = subprocess.run([sys.executable, "tests/guard_pins.py"], cwd=copy_dir, env=env, capture_output=True, text=True)
            out = p.stdout + "\n" + p.stderr
            fails = len(_CHECK_FAIL.findall(out))
            print(f"RESULT suite_rc={p.returncode} rc")
            print(f"RESULT suite_fails={fails} count")
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    dp = max(time.process_time() - t0_p, 1e-9)
    dt = max(time.thread_time() - t0_t, 1e-9)
    print(f"RESULT thread_factor={dp / dt:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
