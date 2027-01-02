"""Verify duplicate final price timestamps drop the last slot(s) in covering_index.

Metric: dropped_steps_hourly (count of 15-min steps in final hour dropped from known_prices_for when raw_today and today both publish hourly dict rows).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m4_dup_last_slot.py [--perturb]
Expected: dropped_steps_hourly=4 count (baseline), 0 count under --perturb (exact; tolerance: exact).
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
from bisect import bisect_right
from datetime import datetime, timedelta
import platform
import resource
import sys
import tempfile
import time
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, "custom_components")

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m4_dup_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

from heatpump_optimizer import plan_step
from heatpump_optimizer import price_model as pm
from heatpump_optimizer.drift import utc_instant

TZ = ZoneInfo("Europe/Stockholm")


def _fixed_covering_index(starts, now, lone_span, last_span=None):
    key = utc_instant if isinstance(now, datetime) else None
    point = now if key is None else key(now)
    i = bisect_right(starts, point, key=key) - 1
    if i < 0:
        return None
    if i + 1 < len(starts):
        return i
    if last_span is not None:
        span = last_span
    else:
        start = starts[i] if key is None else key(starts[i])
        j = i - 1
        while j >= 0:
            prev = starts[j] if key is None else key(starts[j])
            if prev < start:
                span = start - prev
                break
            j -= 1
        else:
            span = lone_span
    return i if point < start + span else None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

    start = datetime(2026, 1, 15, 0, 0, tzinfo=TZ)
    steps96 = [start + timedelta(minutes=15 * i) for i in range(96)]
    hours24 = [start + timedelta(hours=h) for h in range(24)]

    attrs_96 = {
        "unit_of_measurement": "SEK/kWh",
        "raw_today": [{"start": s.isoformat(), "value": 1.0} for s in steps96],
        "today": [{"start": s.isoformat(), "value": 1.0} for s in steps96],
    }
    attrs_24h = {
        "unit_of_measurement": "SEK/kWh",
        "raw_today": [{"start": s.isoformat(), "value": 1.0} for s in hours24],
        "today": [{"start": s.isoformat(), "value": 1.0} for s in hours24],
    }

    calls = 0
    target = _fixed_covering_index if args.perturb else plan_step.covering_index

    def _spy(starts, now, lone_span, last_span=None):
        nonlocal calls
        calls += 1
        return target(starts, now, lone_span, last_span)

    with mock.patch.object(pm, "covering_index", side_effect=_spy):
        rows96 = pm.entity_rows(attrs_96)
        known96 = pm.known_prices_for(rows96, steps96)
        cov96_last = bool(pm.known_prices_for(rows96, [steps96[-1]]))

        rowsh = pm.entity_rows(attrs_24h)
        knownh = pm.known_prices_for(rowsh, steps96)
        covh_last = bool(pm.known_prices_for(rowsh, [steps96[-3]]))

    dropped_96 = len(steps96) - len(known96)
    dropped_h = len(steps96) - len(knownh)

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT perturbed={int(args.perturb)} flag")
    print(f"RESULT hooked_calls={calls} count")
    print(f"RESULT dropped_steps_15min={dropped_96} count")
    print(f"RESULT dropped_steps_hourly={dropped_h} count")
    print(f"RESULT covers_now_last_15min={int(cov96_last)} flag")
    print(f"RESULT covers_now_last_hour={int(covh_last)} flag")
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
