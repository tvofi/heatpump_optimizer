"""Verify _plateau_aware_topk_sum uses peak - s[-k-1] instead of s[-k] - s[-k-1], killing smoothing on tied k>1 runner-ups.

Metric: fd_down_tied_runnerup (downward FD derivative of peak_cost_smooth at a tied runner-up window when excess=[5,5,5,5,10], k=3).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m4_topk_plateau_gap.py [--perturb]
Expected: fd_down_tied_runnerup=0.0 currency_per_kw (baseline), >0.0 under --perturb (tolerance: ±1e-6).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux-6.18.65-x86_64-with-glibc2.39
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

import argparse
import platform
import resource
import sys
import tempfile
import time
from unittest import mock

sys.path.insert(0, "custom_components")

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m4_topk_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

import numpy as np

from heatpump_optimizer import tariff

def _fixed_plateau_topk(excess: np.ndarray, k: int) -> float:
    s = np.sort(excess)
    peak = float(s[-1])
    exact = peak if k == 1 else float(np.sum(s[-k:]))
    if s.size <= k:
        return exact
    w: float = tariff._tie_blend(float(s[-k]) - float(s[-k - 1]))
    if w:
        return (1.0 - w) * exact + w * tariff._smooth_topk_sum(excess, k, tariff._PEAK_SMOOTH_TAU)
    return exact


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

    bill = tariff.PeakBilling(
        price_per_kw=20.0,
        threshold_kw=0.0,
        peaks_averaged=3,
        window_minutes=60,
        dt_hours=1.0,
        window_days=np.arange(5),
        distinct_days=True,
    )
    x = np.array([5.0, 5.0, 5.0, 5.0, 10.0])
    zeros = np.zeros_like(x)
    eps = 1e-4
    x_down = x.copy()
    x_down[0] -= eps
    x_up = x.copy()
    x_up[0] += eps

    orig = tariff._plateau_aware_topk_sum
    calls = 0

    def _spy(excess: np.ndarray, k: int) -> float:
        nonlocal calls
        calls += 1
        return _fixed_plateau_topk(excess, k) if args.perturb else orig(excess, k)

    with mock.patch.object(tariff, "_plateau_aware_topk_sum", _spy):
        v0 = tariff.peak_cost_smooth(x, zeros, bill)
        vd = tariff.peak_cost_smooth(x_down, zeros, bill)
        vu = tariff.peak_cost_smooth(x_up, zeros, bill)
        # Also verify batch twin agrees
        batch_v0 = float(tariff.peak_cost_batch(x[None, :], zeros, bill)[0]) if not args.perturb else v0

    fd_down = (v0 - vd) / eps
    fd_up = (vu - v0) / eps

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT perturbed={int(args.perturb)} flag")
    print(f"RESULT hooked_calls={calls} count")
    print(f"RESULT val_center={round(v0, 6)} currency")
    print(f"RESULT batch_val_center={round(batch_v0, 6)} currency")
    print(f"RESULT fd_down_tied_runnerup={round(fd_down, 6)} currency_per_kw")
    print(f"RESULT fd_up_tied_runnerup={round(fd_up, 6)} currency_per_kw")
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
