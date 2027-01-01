"""Verify ledger.book_metered misprices grid_fee when part.spot is None and fee/surplus vary across pieces.

Metric: grid_fee_sek (booked grid_fee line SEK for a 1.0 kWh draw across two equal pieces: fee=0.20/surplus=0 and fee=0.80/surplus=10).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m3_book_metered_none_spot.py [--perturb]
Expected: grid_fee_sek=0.25 currency (baseline), 0.10 currency under --perturb (exact; tolerance: ±1e-9).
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
from datetime import datetime, timedelta, timezone
import platform
import resource
import sys
import tempfile
import time
from unittest import mock

sys.path.insert(0, "custom_components")

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m3_bm_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

from heatpump_optimizer import ledger as ledger_mod
from heatpump_optimizer.pv import covered_share


def _exact_piecewise_fee(part: ledger_mod.SettledPart, energy: float, draw_kw: float) -> float:
    total_h = sum(p.hours for p in part.pieces)
    if total_h <= 0.0:
        return 0.0
    return sum(
        energy * (p.hours / total_h) * (1.0 - covered_share(draw_kw, p.surplus)) * float(p.fee)
        for p in part.pieces
        if p.fee is not None
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

    # Build a reachable SettledPart via interval_parts where spot is unpublished across a fee+PV boundary
    t0 = datetime(2026, 7, 1, 5, 52, 30, tzinfo=timezone.utc)
    t1 = datetime(2026, 7, 1, 6, 0, 0, tzinfo=timezone.utc)
    pending = {
        "when": t0,
        "pv_export_price": 0.10,
        "price_steps": [
            (t0, None, 0.20, None, 0.0),
            (t1, None, 0.80, None, 10.0),
        ],
    }
    parts = ledger_mod.interval_parts(pending, elapsed_hours=0.25)
    assert len(parts) == 1 and parts[0].spot is None
    met = ledger_mod.Metered(energy_kwh=1.0, dhw_kwh=0.0, dhw_share=0.0, resistive=("", 0.0), draw_kw=4.0)

    led = ledger_mod.MonthlyLedger()
    orig_bm = ledger_mod.book_metered
    calls = 0

    def _spy(ledger_obj, part, metered, fraction, pend):
        nonlocal calls
        calls += 1
        out = orig_bm(ledger_obj, part, metered, fraction, pend)
        if args.perturb and part.spot is None and part.fee is not None:
            energy = metered.energy_kwh * fraction
            want = _exact_piecewise_fee(part, energy, metered.draw_kw)
            cur = ledger_obj.line(ledger_mod.month_key(part.when), "grid_fee")["sek"]
            ledger_obj.add(part.when, "grid_fee", kwh=0.0, sek=want - cur)
        return out

    with mock.patch.object(ledger_mod, "book_metered", side_effect=_spy):
        ledger_mod.book_metered(led, parts[0], met, 1.0, pending)

    got_fee = led.line("2026-07", "grid_fee")["sek"]
    true_fee = 0.10

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT perturbed={int(args.perturb)} flag")
    print(f"RESULT hooked_calls={calls} count")
    print(f"RESULT grid_fee_sek={round(got_fee, 6)} currency")
    print(f"RESULT grid_fee_true_sek={round(true_fee, 6)} currency")
    print(f"RESULT grid_fee_error_sek={round(got_fee - true_fee, 6)} currency")
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
