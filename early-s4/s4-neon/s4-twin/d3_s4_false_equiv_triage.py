#!/usr/bin/env python3
"""Verify D3-s4-74: two valve_store.py CLAMP_DROP entries triaged 'equivalent' are non-equivalent and killed by the suite.

Metric definition: count of D3-s4 CLAMP_DROP sites carrying survivor_triage verdict='equivalent' that move under their exact CLAMP_DROP mutant and fail their recorded test assertion (2 when mutated, 0 on unmutated control --perturb restore).
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_false_equiv_triage.py
Expected value: false_equiv_killed=2 count (mutated), false_equiv_killed=0 count (--perturb restore).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import json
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
_CHECK_FAIL = re.compile(r"^\s*FAIL\s+", re.M)

CASES = [
    (
        "valve_store_242_direct_limits",
        "custom_components/heatpump_optimizer/valve_store.py",
        "    sure = min(ua, float((zones.c_node / np.maximum(zones.emitter_share * dt_hours, 1e-6)).min()))",
        "    sure = (ua)",
        "tests/mutation_ledger/survivor_triage/valve_store.py/direct_limits.CLAMP_DROP.424ee08a.json",
        "tests/guard_pins.py",
        (
            "from heatpump_optimizer import valve_store as vs\n"
            "from heatpump_optimizer.thermal_model import ThermalParameters\n"
            "dl = vs.direct_limits(ThermalParameters(room_thermal_mass=0.05), 100.0, held=True)\n"
            "print(int(not (dl.sure < 0.99 * dl.ua)))\n"
        ),
    ),
    (
        "valve_store_757_wood_share",
        "custom_components/heatpump_optimizer/valve_store.py",
        "    hp_deficiency = np.maximum(0.0, flow_set - hp_temp)",
        "    hp_deficiency = (0.0)",
        "tests/mutation_ledger/survivor_triage/valve_store.py/wood_share.CLAMP_DROP.4bbfb99d.json",
        "tests/setup_check.py",
        (
            "from heatpump_optimizer import valve_store as vs\n"
            "w3 = float(vs.wood_share(wood_temp=39.0, hp_temp=39.0, flow_set=40.0, floor_temp=20.0, margin=2.0))\n"
            "print(int(not (abs(w3 - 0.25) < 1e-9)))\n"
        ),
    ),
]


def _swapins() -> int:
    vm = Path("/proc/vmstat")
    if vm.is_file():
        for ln in vm.read_text().splitlines():
            if ln.startswith("pswpin "):
                return int(ln.split()[1])
    return 0


def main() -> int:
    t0_p, t0_t = time.process_time(), time.thread_time()
    restore = "--perturb" in sys.argv and "restore" in sys.argv
    with_suite = "--with-suite" in sys.argv
    tmp_root = Path(tempfile.mkdtemp(prefix="d3s4_feq_"))
    killed = 0
    suite_killed = 0
    try:
        for name, rel, old, new, triage_rel, suite_script, probe_code in CASES:
            triage = json.loads((ROOT / triage_rel).read_text())
            verdict = triage.get("verdict")
            copy_dir = tmp_root / name
            shutil.copytree(ROOT, copy_dir, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
            if not restore:
                dst = copy_dir / rel
                text = dst.read_text()
                if text.count(old) != 1:
                    raise RuntimeError(f"Expected 1 occurrence of old line in {rel} for {name}")
                dst.write_text(text.replace(old, new, 1))
            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONPATH"] = f"{copy_dir / 'tests' / 'hastub'}:{copy_dir / 'custom_components'}"
            p = subprocess.run([sys.executable, "-c", probe_code], cwd=copy_dir, env=env, capture_output=True, text=True, check=True)
            failed = int(p.stdout.strip())
            if verdict == "equivalent" and failed == 1:
                killed += 1
            print(f"CASE {name} verdict={verdict} mutated={int(not restore)} check_failed={failed}")
            if with_suite:
                senv = dict(os.environ)
                senv["PYTHONDONTWRITEBYTECODE"] = "1"
                senv["PYTHONPATH"] = "tests/hastub"
                senv["TMPDIR"] = str(tmp_root)
                sp = subprocess.run([sys.executable, suite_script], cwd=copy_dir, env=senv, capture_output=True, text=True)
                nf = len(_CHECK_FAIL.findall(sp.stdout + "\n" + sp.stderr))
                if verdict == "equivalent" and sp.returncode != 0 and nf > 0:
                    suite_killed += 1
                print(f"SUITE {name} script={suite_script} rc={sp.returncode} fails={nf}")
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
    print(f"RESULT false_equiv_killed={killed} count")
    if with_suite:
        print(f"RESULT false_equiv_suite_killed={suite_killed} count")
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    dp = max(time.process_time() - t0_p, 1e-9)
    dt = max(time.thread_time() - t0_t, 1e-9)
    print(f"RESULT thread_factor={dp / dt:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
