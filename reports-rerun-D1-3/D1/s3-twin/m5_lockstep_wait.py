"""D1.M5 harness (D1-s3-84): lockstep._Lane.stop() waits without deadline on back.get() and thread.join().

Metric: 1 if _Lane.stop() returns within 0.5 s when a lane stalls inside work() (0 means unbounded hang).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_lockstep_wait.py
Expected: RESULT stop_returned_within_cap=0 count (tolerance: exact)
Perturbation: --perturb bounds back.get and thread.join with timeout=0.1 (rises to 1).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import queue
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, "custom_components")
from heatpump_optimizer import lockstep


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run(perturb: bool) -> int:
    entered = threading.Event()
    release = threading.Event()

    def _silent_work() -> str:
        entered.set()
        release.wait(timeout=3.0)
        return "done"

    lane = lockstep._Lane(_silent_work)
    lane.thread.start()
    pt = threading.Thread(target=lane.proceed, daemon=True)
    pt.start()
    entered.wait(timeout=1.0)

    def _bounded_stop() -> None:
        if lane.thread.ident is None:
            return
        lane.answer = lockstep._Stopped()
        lane.go.put(None)
        try:
            lane.back.get(timeout=0.1)
        except queue.Empty:
            return
        lane.thread.join(timeout=0.1)

    t0 = time.monotonic()
    stopper = threading.Thread(target=_bounded_stop if perturb else lane.stop, daemon=True)
    stopper.start()
    stopper.join(timeout=0.5)
    returned = not stopper.is_alive()
    elapsed = time.monotonic() - t0
    release.set()
    print(f"STOP_ELAPSED_S={elapsed:.2f}")
    return 1 if returned else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    returned = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT stop_returned_within_cap={returned} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
