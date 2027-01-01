"""Verify dhw_planner.shortfall_price breaks money-scale invariance via its additive +1.0 term.

Metric: scale_ratio_001_vs_100 (ratio of price_weight * shortfall_price(prices * S) at S=0.01 vs S=100.0 with price_weight=1/S).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m4_shortfall_scale.py [--perturb]
Expected: scale_ratio_001_vs_100>50.0 ratio (baseline), 1.0 ratio under --perturb (tolerance: ±1e-6).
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

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m4_sf_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

import numpy as np

from heatpump_optimizer import dhw_planner


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

    base_prices = np.array([0.5, 1.0, 2.0, 0.8])
    req = np.array([50.0, 50.0, 50.0, 50.0])
    tank = np.array([50.0, 48.0, 48.0, 48.0, 48.0])

    orig = dhw_planner.shortfall_price
    calls = 0

    def _spy(prices: np.ndarray) -> float:
        nonlocal calls
        calls += 1
        if args.perturb:
            peak = float(np.max(np.abs(prices)))
            return 1000.0 * (peak if peak > 0.0 else 1.0)
        return orig(prices)

    with mock.patch.object(dhw_planner, "shortfall_price", _spy):
        b_small = dhw_planner.hot_water_breach_cost(req, tank, base_prices * 0.01) * (1.0 / 0.01)
        b_unit = dhw_planner.hot_water_breach_cost(req, tank, base_prices * 1.0) * 1.0
        b_large = dhw_planner.hot_water_breach_cost(req, tank, base_prices * 100.0) * (1.0 / 100.0)

    ratio = b_small / b_large if b_large else float("nan")

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT perturbed={int(args.perturb)} flag")
    print(f"RESULT hooked_calls={calls} count")
    print(f"RESULT breach_scaled_001={round(b_small, 6)} obj")
    print(f"RESULT breach_scaled_1={round(b_unit, 6)} obj")
    print(f"RESULT breach_scaled_100={round(b_large, 6)} obj")
    print(f"RESULT scale_ratio_001_vs_100={round(ratio, 6)} ratio")
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
