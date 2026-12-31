"""D1.M5 harness (D1-s3-81): coordinator._solar_location never clears its log_held latch on recovery.

Metric: count of WARNING logs emitted on recurrence of malformed solar_location after a valid reading recovered.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_solar_latch.py
Expected: RESULT recurrence_warnings=0 count (tolerance: exact)
Perturbation: --perturb clears log_held('solar_location', False) on valid location (recurrence_warnings rises to 1).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import logging
import sys
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, "custom_components")
from heatpump_optimizer import coordinator, log_latch


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run(perturb: bool) -> int:
    records: list[tuple[str, str]] = []

    class _Cap(logging.Handler):
        def emit(self, r: logging.LogRecord) -> None:
            records.append((r.levelname, r.getMessage()))

    lg = logging.getLogger("heatpump_optimizer.log_latch")
    handler = _Cap()
    lg.addHandler(handler)
    old_lvl = lg.level
    lg.setLevel(logging.DEBUG)
    try:
        fc = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
        fc.hass = SimpleNamespace(config=SimpleNamespace(latitude=59.3, longitude=18.0))
        # 1. bad
        fc._ctx = SimpleNamespace(_config=SimpleNamespace(solar_location={"latitude": "bad", "longitude": 18.0}))
        fc._solar_location()
        # 2. good (recovery)
        fc._ctx = SimpleNamespace(_config=SimpleNamespace(solar_location={"latitude": 59.3, "longitude": 18.0}))
        fc._solar_location()
        if perturb:
            log_latch.log_held(fc, "solar_location", False)
        before_recur = len([r for r in records if r[0] == "WARNING"])
        # 3. bad again
        fc._ctx = SimpleNamespace(_config=SimpleNamespace(solar_location={"latitude": "bad", "longitude": 18.0}))
        fc._solar_location()
        after_recur = len([r for r in records if r[0] == "WARNING"])
    finally:
        lg.removeHandler(handler)
        lg.setLevel(old_lvl)
    print(f"LOGS={records}")
    return after_recur - before_recur


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    recur_warns = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT recurrence_warnings={recur_warns} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
