#!/usr/bin/env python3
"""Verify D3-s4-72: valve_store.py:789 CLAMP_DROP () / (dt)) in _stores_backing is unpinned by tests/guard_pins.py.

Metric definition: wood_draw kW returned by valve_store._stores_backing for a two-tank call with T_wood=20.0001, T_buf=20.0, floor_temp=20.0, flow_set=20.0, drawn=1000.0, dt=1e-9, C_w=0.35 (baseline 35.0 kW vs CLAMP_DROP mutant 1000.0 kW; 28.57x jump, plus NaN at dt=0 when T_wood==floor_temp).
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_valve_store_wood_dt.py
Expected value: wood_draw_kw=35.0 kW (baseline), wood_draw_kw=1000.0 kW (--perturb mutant); backed_ratio=0.035 vs 1.0; dt0_nonfinite_wood_draw=0 vs 1.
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
TARGET_REL = "custom_components/heatpump_optimizer/valve_store.py"
OLD_LINE = "        ) / max(dt, 1e-6)"
NEW_LINE = "        ) / (dt)"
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


def _run_probe(copy_dir: Path) -> tuple[float, float, int]:
    code = (
        "import math, numpy as np\n"
        "from heatpump_optimizer import valve_store as vs\n"
        "from heatpump_optimizer.thermal_model import ThermalParameters\n"
        "p = ThermalParameters(two_zone_enabled=True, mixing_valve_mode='manual', mixing_valve_target=21.0, buffer_tank_volume=200.0, wood_tank_volume=300.0)\n"
        "bk, wd, _ = vs._stores_backing(p, (np.array([20.0]), np.array([20.0001]), np.array([20.0])), 20.0, np.array([1000.0]), np.array([0.0]), np.array([0.0]), np.array([0.0]), 1e-9, (0.23, 0.35))\n"
        "_, wd0, _ = vs._stores_backing(p, (np.array([20.0]), np.array([20.0]), np.array([20.0])), 20.0, np.array([1.0]), np.array([0.0]), np.array([0.0]), np.array([0.0]), 0.0, (0.23, 0.35))\n"
        "print(f'{float(wd[0]):.6f} {float(bk[0]):.8f} {int(not math.isfinite(float(wd0[0])))}')\n"
    )
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = f"{copy_dir / 'tests' / 'hastub'}:{copy_dir / 'custom_components'}"
    p = subprocess.run([sys.executable, "-c", code], cwd=copy_dir, env=env, capture_output=True, text=True, check=True)
    wd, bk, nan_flag = p.stdout.strip().split()
    return float(wd), float(bk), int(nan_flag)


def main() -> int:
    t0_p, t0_t = time.process_time(), time.thread_time()
    mutate = "--perturb" in sys.argv and "mutant" in sys.argv
    with_suite = "--with-suite" in sys.argv
    tmp_root = Path(tempfile.mkdtemp(prefix="d3s4_vs789_"))
    try:
        copy_dir = _make_copy(tmp_root, mutate=mutate)
        wd, bk, nan_flag = _run_probe(copy_dir)
        print(f"RESULT wood_draw_kw={wd:.6f} kW")
        print(f"RESULT backed_ratio={bk:.8f} ratio")
        print(f"RESULT dt0_nonfinite_wood_draw={nan_flag} count")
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
