"""D1.M1 harness: coordinator._shutdown_process_pool leaves timed-out worker unreaped after kill().

Metric: unreaped_after_shutdown = 1 if worker.poll() is None immediately after _shutdown_process_pool(at_exit=False) returns following a SIGTERM timeout, else 0 (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m1_worker_unreaped.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): unreaped_after_shutdown=1 (exact); perturbed (HPO_PERTURB=1): unreaped_after_shutdown=0 (exact).
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: worker.poll() immediately on return from _shutdown_process_pool(at_exit=False) when child ignores SIGTERM.
"""
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import resource
import subprocess
import sys
import time
from unittest import mock

sys.path.insert(0, "custom_components")

from heatpump_optimizer import coordinator as coord_mod


def _spawn_sigterm_ignoring_child() -> subprocess.Popen[bytes]:
    code = (
        "import signal, sys, time; "
        "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
        "sys.stdout.write('R\\n'); sys.stdout.flush(); "
        "time.sleep(10)"
    )
    proc = subprocess.Popen(
        [sys.executable, "-c", code],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert proc.stdout is not None and proc.stdout.readline() == b"R\n"
    return proc


def _run_case(perturb: bool, ignore_sigterm: bool) -> tuple[int, int | None, int | None, bool, float]:
    if ignore_sigterm:
        proc = _spawn_sigterm_ignoring_child()
    else:
        proc = subprocess.Popen(
            [sys.executable, "-c", "import sys, time; sys.stdout.write('R\\n'); sys.stdout.flush(); time.sleep(10)"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )
        assert proc.stdout is not None and proc.stdout.readline() == b"R\n"

    orig_wait = proc.wait
    orig_kill = proc.kill

    def _kill_and_wait() -> None:
        orig_kill()
        orig_wait(timeout=coord_mod._SHUTDOWN_LOCK_TIMEOUT_S)

    coord_mod._PROCESS_WORKER = proc
    t0 = time.monotonic()
    try:
        if perturb:
            with mock.patch.object(proc, "kill", _kill_and_wait):
                coord_mod._shutdown_process_pool(at_exit=False)
        else:
            coord_mod._shutdown_process_pool(at_exit=False)
        elapsed = time.monotonic() - t0
        poll_imm = proc.poll()
        global_cleared = coord_mod._PROCESS_WORKER is None
        time.sleep(0.05)
        poll_later = proc.poll()
        return int(poll_imm is None), poll_imm, poll_later, global_cleared, elapsed
    finally:
        if proc.poll() is None:
            orig_kill()
        try:
            orig_wait(timeout=2)
        except Exception:
            pass
        if proc.stdin:
            proc.stdin.close()
        if proc.stdout:
            proc.stdout.close()
        coord_mod._PROCESS_WORKER = None


def main() -> None:
    perturb = os.environ.get("HPO_PERTURB") == "1"
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    unreaped, poll_imm, poll_later, global_cleared, elapsed = _run_case(perturb=perturb, ignore_sigterm=True)
    null_unreaped, null_poll_imm, _null_later, _null_cleared, _null_elapsed = _run_case(perturb=False, ignore_sigterm=False)

    dp = time.process_time() - t0_proc
    dt = max(time.thread_time() - t0_thr, 1e-9)
    sw1 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    load1 = os.getloadavg()[0]

    print(f"RESULT unreaped_after_shutdown={unreaped} count")
    print(f"RESULT poll_immediate={poll_imm} text")
    print(f"RESULT poll_after_50ms={poll_later} text")
    print(f"RESULT global_cleared={int(global_cleared)} count")
    print(f"RESULT shutdown_elapsed={elapsed:.3f} s")
    print(f"RESULT null_control_unreaped={null_unreaped} count")
    print(f"RESULT null_control_poll={null_poll_imm} text")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={sw1 - sw0} count")


if __name__ == "__main__":
    main()
