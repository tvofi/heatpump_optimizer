"""D1.M6 harness (D1-s3-74): debugger._read_stores omits _finite scrub, leaking NaN/inf into diagnostics bundles.

Metric: count of corrupted store JSON files whose loaded data causes json.dumps(capped(bundle), allow_nan=False) to fail.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m6_debugger_nan.py
Expected: RESULT nonfinite_bundles=2 count (tolerance: exact)
Perturbation: --perturb wraps debugger._read_stores values through debugger._finite (drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, "custom_components")
from heatpump_optimizer import debugger

STORES = {
    "nan_store": '{"version": 1, "data": {"x": NaN}}',
    "inf_store": '{"version": 1, "data": {"x": 1e999}}',
    "healthy_store": '{"version": 1, "data": {"x": 1.5}}',
}


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run(perturb: bool) -> int:
    bad = 0
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        for name, text in STORES.items():
            (folder / name).write_text(text, encoding="utf-8")
        loaded = debugger._read_stores(folder, list(STORES))
        for name, (_v, data) in loaded.items():
            if perturb:
                data = debugger._finite(data)
            bundle = {
                "schema": debugger.BUNDLE_SCHEMA,
                "manifest": {"replay": None},
                "stores": {name: data},
                "payload_snapshots": [],
                "trace": [],
                "cycle_rows": [],
                "lifecycle": [],
            }
            capped = debugger.capped(bundle, "test", 1_000_000)
            try:
                json.dumps(capped, allow_nan=False)
            except ValueError as err:
                bad += 1
                print(f"NONFINITE_BUNDLE {name}: {err}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    bad = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT tested_stores={len(STORES)} count")
    print(f"RESULT nonfinite_bundles={bad} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
