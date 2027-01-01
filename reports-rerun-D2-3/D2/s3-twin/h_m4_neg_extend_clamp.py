"""Verify extend_price_series clamps negative model predictions to 0.0 when known prices are negative.

Metric: extended_mean_price (mean predicted price over unknown steps 24..95 for known prices [-0.5]*24 with trained model).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m4_neg_extend_clamp.py [--perturb]
Expected: extended_mean_price=0.0 currency_per_kwh (baseline), negative under --perturb (tolerance: ±1e-6).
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

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m4_ncl_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

import numpy as np

from heatpump_optimizer import price_model as pm

TZ = ZoneInfo("Europe/Stockholm")


def _extend_unclamped(known, n_steps, step_start_times, model, *, fallback=0.5):
    prices = list(known[:n_steps])
    known_count = len(prices)
    mask = np.zeros(n_steps, dtype=bool)
    mask[:known_count] = True
    sigma = np.zeros(n_steps, dtype=float)
    if known_count >= n_steps:
        return np.asarray(prices[:n_steps], dtype=float), mask, sigma
    if known_count == 0:
        return np.full(n_steps, fallback, dtype=float), mask, sigma
    level = float(np.mean(prices))
    last_known = float(prices[-1])
    if model is not None:
        shape_values = [
            float(model.shape_for(step_start_times[i])[step_start_times[i].hour % 24])
            for i in range(min(known_count, len(step_start_times)))
        ]
        shape_mean = float(np.mean(shape_values)) if shape_values else 1.0
        if shape_mean > 1e-6:
            level /= shape_mean
    for i in range(known_count, n_steps):
        when = step_start_times[i] if i < len(step_start_times) else step_start_times[-1]
        if model is None or model.confidence(when) <= 0.0:
            prices.append(last_known)
            continue
        prices.append(model.predict(when, level))
        sigma[i] = model.sigma(when, level)
    return np.asarray(prices[:n_steps], dtype=float), mask, sigma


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
    base = [0.5 + 0.5 * (h in range(7, 10) or h in range(17, 20)) for h in range(24)]
    for d in range(6):
        model.observe_day(start + timedelta(days=d), base)

    # Null control: unconfident model repeats -0.5 directly
    ext_null, _, _ = pm.extend_price_series([-0.5] * 24, 96, steps, None)

    calls = 0
    target = _extend_unclamped if args.perturb else pm.extend_price_series

    def _spy(*a, **kw):
        nonlocal calls
        calls += 1
        return target(*a, **kw)

    with mock.patch.object(pm, "extend_price_series", _spy):
        ext, _, _ = pm.extend_price_series([-0.5] * 24, 96, steps, model)

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT perturbed={int(args.perturb)} flag")
    print(f"RESULT hooked_calls={calls} count")
    print(f"RESULT extended_mean_price={round(float(np.mean(ext[24:])), 6)} currency_per_kwh")
    print(f"RESULT extended_min_price={round(float(np.min(ext[24:])), 6)} currency_per_kwh")
    print(f"RESULT null_untrained_mean={round(float(np.mean(ext_null[24:])), 6)} currency_per_kwh")
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
