#!/usr/bin/env python3
"""D3-s3 M5 resource-use audit: rc=1 closure recordings and closure fan-out bloat.

Metric: count of tests/closures_recorded/ entries with rc!=0 (count), plus closure file counts and M2+M3+M4 module fan-out (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_m5_closures.py
Perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_m5_closures.py --perturb
Expected: closures_recorded_rc_nonzero=2 count (baseline); closures_recorded_rc_nonzero=0 count (--perturb filtering out rc!=0 entries in memory)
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

import json
import subprocess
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

    root = Path.cwd()
    cl = json.loads((root / "tests/closures.json").read_text())["closures"]
    rec_files = sorted((root / "tests/closures_recorded/tests").glob("*.json"))
    records = {p.name[:-5]: json.loads(p.read_text()) for p in rec_files}
    if perturb:
        records = {k: {**v, "rc": 0} for k, v in records.items()}

    rc_nonzero = sorted((k, v.get("rc"), v.get("seconds")) for k, v in records.items() if v.get("rc") != 0)
    for k, rc, sec in rc_nonzero:
        print(f"RC_NONZERO tests/{k} rc={rc} seconds={sec}")

    dev_audit_counts = {
        sc: sum(1 for f in cl[sc] if f.startswith("dev/audit/"))
        for sc in ("tests/class_ratchet.py", "tests/harness_headers.py", "tests/entities.py")
    }
    base = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
    out = subprocess.check_output(
        [sys.executable, str(root / "tools/audit/check_scopes.py"), "--repo", str(root), "--ref", base, "--seat", "D3-s3"],
        text=True,
    )
    m234_py = sorted(
        ln.split("\t")[2]
        for ln in out.splitlines()
        if ln.startswith("M2+M3+M4\t") and ln.split("\t")[2].startswith("custom_components/") and ln.split("\t")[2].endswith(".py")
    )
    fanouts = [sum(1 for sc, fs in cl.items() if f in fs) for f in m234_py]
    ge34 = sum(1 for n in fanouts if n >= 34)
    always = len(set.intersection(*({sc for sc, fs in cl.items() if f in fs} for f in m234_py)))

    # Orphans: in closures_recorded but not closures.json
    cl_names = {Path(sc).name for sc in cl}
    orphans = sorted(set(records) - cl_names)

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"ORPHAN_RECORDINGS {orphans}")
    print(f"RESULT closures_recorded_files={len(records)} count")
    print(f"RESULT closures_recorded_rc_nonzero={len(rc_nonzero)} count")
    print(f"RESULT closures_recorded_orphans={len(orphans)} count")
    print(f"RESULT class_ratchet_dev_audit_files={dev_audit_counts['tests/class_ratchet.py']} count")
    print(f"RESULT harness_headers_dev_audit_files={dev_audit_counts['tests/harness_headers.py']} count")
    print(f"RESULT entities_dev_audit_files={dev_audit_counts['tests/entities.py']} count")
    print(f"RESULT m234_py_modules={len(m234_py)} count")
    print(f"RESULT m234_py_fanout_ge34={ge34} count")
    print(f"RESULT m234_py_always_triggered={always} count")
    print(f"RESULT thread_factor={dt_cpu / dt_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
