#!/usr/bin/env python3
"""Verify D3-s4-71: setup_check.py:172 CLAMP_DROP (before = x[(0):i]) is non-equivalent and survives tests/setup_check.py.

Metric definition: count of valid hot-water runs returned by setup_check._moves when x[0] is NaN and the run begins at index 5 (baseline 1, CLAMP_DROP mutant 0), plus tests/setup_check.py exit status when run on an isolated mutated copy.
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_setup_check_moves.py
Expected value: moves_kept=1 count (baseline), moves_kept=0 count (--perturb mutant); mutant_suite_fails=0 count (--with-suite).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import importlib.util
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

import numpy as np  # noqa: E402

ROOT = Path.cwd()
TARGET_REL = "custom_components/heatpump_optimizer/setup_check.py"
OLD_LINE = "        before, during = x[max(0, i - 2):i], x[i:i + 4][hot_water[i:i + 4] == 1]"
NEW_LINE = "        before, during = x[(0):i], x[i:i + 4][hot_water[i:i + 4] == 1]"
_CHECK_FAIL = re.compile(r"^\s*FAIL\s+", re.M)


def _swapins() -> int:
    vm = Path("/proc/vmstat")
    if vm.is_file():
        for ln in vm.read_text().splitlines():
            if ln.startswith("pswpin "):
                return int(ln.split()[1])
    return 0


def _make_mutated_copy(tmp_root: Path, mutate: bool) -> Path:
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
    """Run setup_check._moves in a subprocess importing from copy_dir so no module state leaks."""
    code = (
        "import numpy as np\n"
        "from heatpump_optimizer import setup_check as sc\n"
        "hw = np.array([0, 0, 0, 0, 0, 1, 1, 1, 0])\n"
        "x_nan = np.array([np.nan, 30.0, 30.0, 30.0, 30.0, 45.0, 48.0, 46.0, 32.0])\n"
        "x_clean = np.array([30.0, 30.0, 30.0, 30.0, 30.0, 45.0, 48.0, 46.0, 32.0])\n"
        "tank = np.full_like(x_clean, 55.0)\n"
        "m_nan = sc._moves(sc.Evidence(entity={}, c={'pump_supply': x_nan, 'hot_water': tank}, hot_water=hw), 'pump_supply', hw)\n"
        "m_clean = sc._moves(sc.Evidence(entity={}, c={'pump_supply': x_clean, 'hot_water': tank}, hot_water=hw), 'pump_supply', hw)\n"
        "print(f'{len(m_nan)} {len(m_clean)}')\n"
    )
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = f"{copy_dir / 'tests' / 'hastub'}:{copy_dir / 'custom_components'}"
    p = subprocess.run([sys.executable, "-c", code], cwd=copy_dir, env=env, capture_output=True, text=True, check=True)
    nan_n, clean_n = p.stdout.strip().split()
    return int(nan_n), int(clean_n)


def main() -> int:
    t0_p, t0_t = time.process_time(), time.thread_time()
    mutate = "--perturb" in sys.argv and "mutant" in sys.argv
    with_suite = "--with-suite" in sys.argv
    tmp_root = Path(tempfile.mkdtemp(prefix="d3s4_sc172_"))
    try:
        copy_dir = _make_mutated_copy(tmp_root, mutate=mutate)
        nan_n, clean_n = _run_probe(copy_dir)
        print(f"PROBE mutate={int(mutate)} early_nan_moves_kept={nan_n} null_clean_moves_kept={clean_n}")
        print(f"RESULT moves_kept={nan_n} count")
        print(f"RESULT null_clean_moves_kept={clean_n} count")
        if with_suite:
            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONPATH"] = "tests/hastub"
            env["TMPDIR"] = str(tmp_root)
            p = subprocess.run([sys.executable, "tests/setup_check.py"], cwd=copy_dir, env=env, capture_output=True, text=True)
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
