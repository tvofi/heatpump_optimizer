"""D1.M5 harness (D1-s3-80): _shutdown_process_pool kill() unguarded and unreaped; _run_in_process load-err unreaped.

Metric: count of worker-lifecycle fault checks failing (kill OSError escape, missing wait after kill, missing wait on load-err).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_shutdown_pool.py
Expected: RESULT pool_guard_gaps=3 count (tolerance: exact)
Perturbation: --perturb applies bounded reap_killed semantics in memory (drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, "custom_components")
from heatpump_optimizer import coordinator


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run(perturb: bool) -> int:
    gaps = 0
    # 1. kill() raising OSError after wait(timeout=2) times out
    w1 = MagicMock()
    w1.poll.return_value = None
    w1.wait.side_effect = subprocess.TimeoutExpired("python", 2)
    w1.kill.side_effect = OSError("dead")
    coordinator._PROCESS_WORKER = w1
    try:
        if perturb:
            coordinator.worker_pipe.reap_killed(w1, 1.0)
            coordinator._PROCESS_WORKER = None
        else:
            coordinator._shutdown_process_pool(at_exit=False)
    except OSError:
        gaps += 1
        print("GAP shutdown_kill_oserror_escaped")
    finally:
        coordinator._PROCESS_WORKER = None

    # 2. wait(timeout=2) times out -> kill() succeeds without a following wait() to reap zombie
    w2 = MagicMock()
    w2.poll.return_value = None
    w2.wait.side_effect = [subprocess.TimeoutExpired("python", 2), 0]
    coordinator._PROCESS_WORKER = w2
    if perturb:
        coordinator.worker_pipe.reap_killed(w2, 1.0)
        w2.wait(timeout=1.0)
        coordinator._PROCESS_WORKER = None
    else:
        coordinator._shutdown_process_pool(at_exit=False)
    if w2.wait.call_count < 2:
        gaps += 1
        print(f"GAP shutdown_kill_unreaped wait_calls={w2.wait.call_count}")

    # 3. _run_in_process load-err branch clears _PROCESS_WORKER without reaping
    w3 = MagicMock()
    w3.stdin = MagicMock()
    w3.stdout = MagicMock()
    w3.poll.return_value = None
    with (
        patch.object(coordinator, "_ensure_worker", return_value=w3),
        patch.object(coordinator.worker_pipe, "send_job", return_value=None),
        patch.object(coordinator.worker_pipe, "read_reply", return_value=("load-err", ModuleNotFoundError("x"))),
    ):
        try:
            coordinator._run_in_process(abs, (-1,))
        except coordinator.ProcessWorkerUnavailable:
            if perturb:
                coordinator.worker_pipe.reap_killed(w3, 1.0)
    if w3.wait.call_count == 0:
        gaps += 1
        print("GAP load_err_unreaped")
    return gaps


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    gaps = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT pool_guard_gaps={gaps} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
