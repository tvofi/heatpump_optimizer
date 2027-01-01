"""D1.M5 harness (D1-s3-83): diagnosis.diagnose_record reads record['when'] outside its try block.

Metric: 1 if diagnose_record raises KeyError on a record missing 'when' instead of returning None.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_diagnosis_when.py
Expected: RESULT uncaught_keyerror=1 count (tolerance: exact)
Perturbation: --perturb wraps the record['when'] write in try/except KeyError -> None (drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, "custom_components")
from heatpump_optimizer import diagnosis
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalState


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run(perturb: bool) -> int:
    p = ThermalParameters.from_config({})
    st = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0)
    rec = {"state": st, "planned": {"electrical_power": 1.0, "outdoor_temp": 0.0}, "realised": {}, "dt_hours": 0.25, "actual": 21.2}
    try:
        if perturb:
            try:
                diagnosis.diagnose_record(rec, p)
            except KeyError:
                return 0
        else:
            diagnosis.diagnose_record(rec, p)
    except KeyError as err:
        print(f"UNCAUGHT KeyError: {err}")
        return 1
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    bad = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT uncaught_keyerror={bad} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
