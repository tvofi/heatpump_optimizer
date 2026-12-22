"""Shared runtime measurement helpers for D14-s1 round-12 detectors.

Thread-pin variables must be set via pin_threads() before importing numpy or
scipy so BLAS thread pools cannot inflate CPU ratios.
"""
from __future__ import annotations

import os
import platform
import sys
import time
from pathlib import Path

THREAD_ENV_VARS = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
)


def pin_threads() -> None:
    """Pin BLAS/OpenMP thread counts to 1 before numpy/scipy imports."""
    for name in THREAD_ENV_VARS:
        os.environ.setdefault(name, "1")
    cwd = os.getcwd()
    if cwd not in sys.path:
        sys.path.insert(0, cwd)


def read_swapins() -> int:
    """Return cumulative swap-in count from /proc/vmstat, or -1 if unavailable."""
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return -1


def read_load1() -> float:
    """Return 1-minute load average, or -1.0 if unavailable."""
    try:
        return round(os.getloadavg()[0], 2)
    except OSError:
        return -1.0


def machine_tag() -> str:
    """Return short machine description without hostnames or local paths."""
    return f"linux-{platform.machine()}-py{platform.python_version()}"


class Meter:
    """Measures process_time / thread_time ratio and swapins over a detector run."""

    def __init__(self) -> None:
        self._p0 = time.process_time()
        self._t0 = time.thread_time()
        self._w0 = time.perf_counter()
        self._s0 = read_swapins()

    def finish(self, *, deliberate_thread_cpu: float = 0.0) -> dict[str, float | int]:
        p = max(time.process_time() - self._p0, 1e-9)
        t = max(time.thread_time() - self._t0, 1e-9)
        w = max(time.perf_counter() - self._w0, 1e-9)
        s1 = read_swapins()
        swapins = (s1 - self._s0) if (self._s0 >= 0 and s1 >= 0) else -1
        adj_p = max(p - deliberate_thread_cpu, 0.0)
        return {
            "wall_s": round(w, 4),
            "process_cpu_s": round(p, 4),
            "thread_cpu_s": round(t, 4),
            "thread_factor": round(adj_p / t, 4),
            "load1": read_load1(),
            "swapins": swapins,
        }


def emit_results(metrics: list[tuple[str, object, str]], meter_data: dict[str, float | int]) -> None:
    """Print standard RESULT lines complying with the audit harness contract."""
    for name, val, unit in metrics:
        print(f"RESULT {name}={val} {unit}".rstrip())
    print(f"RESULT thread_factor={meter_data['thread_factor']} ratio")
    print(f"RESULT load1={meter_data['load1']} load")
    print(f"RESULT swapins={meter_data['swapins']} count")


def load_w_set(path: str | None) -> set[str] | None:
    """Load optional W path filter file (one repo-relative path per line)."""
    if not path:
        return None
    p = Path(path)
    if not p.is_file():
        return None
    return {line.strip() for line in p.read_text(encoding="utf-8").splitlines() if line.strip()}
