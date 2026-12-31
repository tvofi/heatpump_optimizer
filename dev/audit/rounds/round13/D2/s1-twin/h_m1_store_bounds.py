#!/usr/bin/env python3
"""D2.M1 coverage harness: store-bounds x50 via tests/golden.py:capture.

Runs all 50 golden scenarios through golden.capture and checks that every
simulated store trajectory stays within physical bounds and finite values.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h_m1_store_bounds.py
Expected: store_bounds_fails = 0 across 50 scenarios.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64-4cpu
"""
import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import math
import sys
import time

sys.path.insert(0, ".")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import tests.golden as g
from heatpump_optimizer.const import WOOD_TANK_MAX_TEMP


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        return 0
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    sw0 = _swapins()
    fails = 0
    checked = 0
    nonempty_series = 0
    for name, spec in g.SCENARIOS.items():
        built = g.make(**spec)
        p = built["optimizer"].model.params
        cap = g.capture(name, spec)
        checked += 1
        dhw_lo = min(p.dhw_inlet_reference, p.tank_room_temp, p.buffer_room_temp) - 1e-6
        checks = [
            ("buffer_temp_trajectory", 0.0, p.buffer_max_temp + 1e-6),
            ("wood_temp_trajectory", 0.0, WOOD_TANK_MAX_TEMP + 1e-6),
            ("dhw_temp_trajectory", dhw_lo, p.dhw_hard_max_temp + 1e-6),
            ("room_temp_trajectory", -20.0, 60.0),
            ("slab_temp_trajectory", -20.0, 80.0),
            ("upper_temp_trajectory", -20.0, 60.0),
            ("lower_temp_trajectory", -20.0, 60.0),
        ]
        for key, lo, hi in checks:
            arr = cap.get(key)
            if not arr:
                continue
            vals = [float(x) for x in arr if x is not None]
            if not vals:
                continue
            nonempty_series += 1
            if any(not math.isfinite(x) for x in vals) or min(vals) < lo or max(vals) > hi:
                fails += 1
                print(f"  BOUND FAIL {name} {key}: min={min(vals):.3f} max={max(vals):.3f} allowed=[{lo:.1f}, {hi:.1f}]")

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-12)
    tf = dt_proc / dt_thr
    sw = max(0, _swapins() - sw0)

    print(f"RESULT store_bounds_checked={checked} count")
    print(f"RESULT store_bounds_series={nonempty_series} count")
    print(f"RESULT store_bounds_fails={fails} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={sw} count")


if __name__ == "__main__":
    main()
