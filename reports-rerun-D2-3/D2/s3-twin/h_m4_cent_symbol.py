"""Verify inputs.normalize_price_per_kwh omits the cent symbol '¢', causing price_per_kwh to read raw 100x values.

Metric: normalized_price (currency/kWh returned by inputs.price_per_kwh(15.0, "¢/kWh")).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m4_cent_symbol.py [--perturb]
Expected: normalized_price=15.0 currency_per_kwh (baseline), 0.15 currency_per_kwh under --perturb (exact; tolerance: ±1e-12).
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

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m4_cent_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

from heatpump_optimizer import inputs as inputs_mod


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

    orig = inputs_mod.PRICE_MINOR_UNITS
    minor = orig | frozenset({"¢"}) if args.perturb else orig
    calls = 0
    orig_norm = inputs_mod.normalize_price_per_kwh

    def _spy(value: float, unit):
        nonlocal calls
        calls += 1
        return orig_norm(value, unit)

    with mock.patch.object(inputs_mod, "PRICE_MINOR_UNITS", minor), mock.patch.object(
        inputs_mod, "normalize_price_per_kwh", side_effect=_spy
    ):
        got_sym = inputs_mod.price_per_kwh(15.0, "¢/kWh")
        got_norm = inputs_mod.normalize_price_per_kwh(15.0, "¢/kWh")
        got_null = inputs_mod.price_per_kwh(15.0, "c/kWh")

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT perturbed={int(args.perturb)} flag")
    print(f"RESULT hooked_calls={calls} count")
    print(f"RESULT normalized_price={got_sym} currency_per_kwh")
    print(f"RESULT raw_normalize_none={int(got_norm is None)} flag")
    print(f"RESULT null_c_kwh_price={got_null} currency_per_kwh")
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
