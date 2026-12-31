"""Verify PriceShapeModel.sigma returns negative dispersion for negative price levels.

Metric: min_sigma (minimum one-sigma dispersion across extended forecast steps when known prices are -0.5).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m4_neg_sigma.py [--perturb]
Expected: min_sigma=-0.834305 currency_per_kwh (baseline), +0.834305 currency_per_kwh under --perturb (tolerance: ±1e-6).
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
from datetime import datetime, timedelta
import platform
import resource
import sys
import tempfile
import time
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, "custom_components")

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m4_nsig_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

import numpy as np

from heatpump_optimizer import price_model as pm

TZ = ZoneInfo("Europe/Stockholm")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

    start = datetime(2026, 7, 1, 0, 0, tzinfo=TZ)
    steps = [start + timedelta(minutes=15 * i) for i in range(96)]
    model = pm.PriceShapeModel()
    base1 = [0.4 + 0.6 * (h in range(7, 10) or h in range(17, 20)) for h in range(24)]
    base2 = [0.2 + 1.2 * (h in range(8, 11) or h in range(18, 21)) for h in range(24)]
    for d in range(8):
        model.observe_day(start + timedelta(days=d), base1 if d % 2 == 0 else base2)

    orig_sigma = pm.PriceShapeModel.sigma
    calls = 0

    def _spy(self, when: datetime, level: float) -> float:
        nonlocal calls
        calls += 1
        return orig_sigma(self, when, abs(level) if args.perturb else level)

    with mock.patch.object(pm.PriceShapeModel, "sigma", _spy):
        _, _, sigma = pm.extend_price_series([-0.5] * 24, 96, steps, model)

    min_sig = float(np.min(sigma[24:]))
    max_sig = float(np.max(sigma[24:]))

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT perturbed={int(args.perturb)} flag")
    print(f"RESULT hooked_calls={calls} count")
    print(f"RESULT min_sigma={round(min_sig, 6)} currency_per_kwh")
    print(f"RESULT max_sigma={round(max_sig, 6)} currency_per_kwh")
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
