"""D1.M5 finding D1-s3-86: narrow except guards in accuracy.plan_promise and thermal_model.internal_gains_at miss OverflowError.

Metric: count of 7 inputs (4 huge-int sequences in plan_promise, 2 inf hours + 1 huge-int profile in internal_gains_at) that raise uncaught OverflowError.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_rem_overflow.py
Expected: RESULT overflow_crashes=7 count | RESULT affected_sites=2 count (tolerance: exact)
Perturbation: --perturb catches OverflowError at both seams (returning None / params.internal_gains); counts drop to 0.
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
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, "custom_components")
from heatpump_optimizer import accuracy, thermal_model

NOW = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run_cases(perturb: bool) -> tuple[int, int]:
    orig_pp = accuracy.plan_promise
    orig_ig = thermal_model.ThermalModel.internal_gains_at

    def _safe_pp(*args: object, **kw: object) -> object:
        try:
            return orig_pp(*args, **kw)  # type: ignore[arg-type]
        except OverflowError:
            return None

    def _safe_ig(self: thermal_model.ThermalModel, hour_of_day: float | None) -> float:
        try:
            return orig_ig(self, hour_of_day)
        except OverflowError:
            return self.params.internal_gains

    crashes = 0
    hit_sites: set[str] = set()

    def _exec(site: str, fn: object) -> None:
        nonlocal crashes
        try:
            fn()  # type: ignore[operator]
        except OverflowError:
            crashes += 1
            hit_sites.add(site)

    p_ctx = patch.object(accuracy, "plan_promise", _safe_pp) if perturb else patch.object(accuracy, "_noop_ov", None, create=True)
    i_ctx = patch.object(thermal_model.ThermalModel, "internal_gains_at", _safe_ig) if perturb else patch.object(thermal_model, "_noop_ov", None, create=True)

    with p_ctx, i_ctx:
        huge = 10**400
        for label, kw in (
            ("space", dict(start=NOW, dt_h=0.25, room=[20.0, 20.0], space=[huge], dhw=[], prices=[1.0])),
            ("dhw", dict(start=NOW, dt_h=0.25, room=[20.0, 20.0], space=[1.0], dhw=[huge], prices=[1.0])),
            ("prices", dict(start=NOW, dt_h=0.25, room=[20.0, 20.0], space=[1.0], dhw=[], prices=[huge])),
            ("room", dict(start=NOW, dt_h=0.25, room=[huge, 20.0], space=[1.0], dhw=[], prices=[1.0])),
        ):
            _exec("accuracy.py:583", lambda _kw=kw: accuracy.plan_promise(**_kw))  # type: ignore[arg-type]

        p = thermal_model.ThermalParameters.from_config({})
        p.internal_gains_profile = [0.5] * 24
        tm = thermal_model.ThermalModel(p)
        for h in (float("inf"), float("-inf")):
            _exec("thermal_model.py:3088", lambda _h=h: tm.internal_gains_at(_h))

        p2 = thermal_model.ThermalParameters.from_config({})
        p2.internal_gains_profile = [huge] * 24
        tm2 = thermal_model.ThermalModel(p2)
        _exec("thermal_model.py:3088", lambda: tm2.internal_gains_at(1.0))

    return crashes, len(hit_sites)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    crashes, sites = _run_cases(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT overflow_crashes={crashes} count")
    print(f"RESULT affected_sites={sites} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
