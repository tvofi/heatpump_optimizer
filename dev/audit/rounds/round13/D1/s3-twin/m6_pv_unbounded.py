"""D1.M6 harness (D1-s3-75): parse_pv_forecast_attributes has no upper bound, letting 1e308 W reach pv.merge_forecast.

Metric: peak forecast_production_kwh emitted by parse_pv_forecast_attributes -> map_to_grid -> merge_forecast (peak_kw=0.0) on a 1e308 W sample.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m6_pv_unbounded.py
Expected: RESULT admitted_implausible=1 count (tolerance: exact)
Perturbation: --perturb patches replay_doc._pv_value to reject values above 1e6 W (admitted_implausible drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, "custom_components")
from heatpump_optimizer import pv, pv_forecast, replay_doc


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run(perturb: bool) -> tuple[int, float]:
    orig_pv_value = replay_doc._pv_value

    def _bounded_pv_value(raw: object) -> float | None:
        v = orig_pv_value(raw)
        return None if v is None or v > 1e6 else v

    now = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    attrs = {"watts": {now.isoformat(): 1e308, (now + timedelta(hours=1)).isoformat(): 1e308}}
    ctx = patch.object(replay_doc, "_pv_value", _bounded_pv_value) if perturb else patch.dict(os.environ, {})
    with ctx:
        rows, unit, kind, err = replay_doc.parse_pv_forecast_attributes(attrs)
    if err is not None or not rows:
        return 0, 0.0
    vals, cov, reason = pv_forecast.map_to_grid(rows, unit, kind, [now, now + timedelta(minutes=15)], 15)
    cfg = pv.PVConfig(enabled=True, peak_kw=0.0)
    surplus, summary = pv.merge_forecast(
        np.array([0.0, 0.0]), cfg, np.array([0.5, 0.5]), 0.25, user_kw=vals, covered=cov, reason=reason
    )
    peak = float(np.max(surplus))
    print(f"SURPLUS={surplus.tolist()} SUMMARY={summary}")
    return (1 if peak > 1e6 else 0), peak


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    admitted, peak = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT admitted_implausible={admitted} count")
    print(f"RESULT surplus_peak_kw={peak:.3e} kW")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
