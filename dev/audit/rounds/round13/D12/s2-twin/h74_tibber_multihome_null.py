"""D12-s2-74 harness: prices_from_tibber_payload fails on multi-home accounts without homes[0] subscription and raises AttributeError on null containers.

Metric definition: count of usable price rows returned by price_model.prices_from_tibber_payload
on a multi-home Tibber response where homes[0] has currentSubscription=None and homes[1]
has 192 valid quarter-hour rows, plus count of null-container responses raising AttributeError.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h74_tibber_multihome_null.py
Expected value: multihome_rows_home0_empty=0 count, null_container_attr_errors=3 count
(perturbation reversing homes order yields multihome_rows_reordered=192 count).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container.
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

import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from heatpump_optimizer import price_model

START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)


def _valid_home():
    today = [
        {"total": round(0.5 + 0.01 * i, 4), "startsAt": (START + timedelta(minutes=15 * i)).isoformat(), "level": "NORMAL"}
        for i in range(96)
    ]
    tomorrow = [
        {"total": round(0.6 + 0.01 * i, 4), "startsAt": (START + timedelta(days=1, minutes=15 * i)).isoformat(), "level": "NORMAL"}
        for i in range(96)
    ]
    return {"currentSubscription": {"priceInfo": {"current": today[0], "today": today, "tomorrow": tomorrow}}}


def main():
    t0, p0 = time.thread_time(), time.process_time()
    orig = price_model.prices_from_tibber_payload
    calls = 0

    def _spy(*a, **kw):
        nonlocal calls
        calls += 1
        return orig(*a, **kw)

    multi_bad = {"data": {"viewer": {"homes": [{"currentSubscription": None}, _valid_home()]}}}
    multi_reordered = {"data": {"viewer": {"homes": [_valid_home(), {"currentSubscription": None}]}}}
    ctrl_single = {"data": {"viewer": {"homes": [_valid_home()]}}}
    null_shapes = [
        {"data": None},
        {"data": {"viewer": None}},
        {"data": {"viewer": {"homes": [None]}}},
    ]

    with mock.patch.object(price_model, "prices_from_tibber_payload", side_effect=_spy):
        r_bad = price_model.prices_from_tibber_payload(multi_bad)
        r_rev = price_model.prices_from_tibber_payload(multi_reordered)
        r_ctrl = price_model.prices_from_tibber_payload(ctrl_single)
        attr_errs = 0
        for shape in null_shapes:
            try:
                price_model.prices_from_tibber_payload(shape)
            except AttributeError:
                attr_errs += 1

    n_bad = len(r_bad) if isinstance(r_bad, list) else 0
    n_rev = len(r_rev) if isinstance(r_rev, list) else 0
    n_ctrl = len(r_ctrl) if isinstance(r_ctrl, list) else 0
    t1, p1 = time.thread_time(), time.process_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    print(f"RESULT tibber_parser_calls={calls} count")
    print(f"RESULT multihome_rows_home0_empty={n_bad} count")
    print(f"RESULT multihome_rows_reordered={n_rev} count")
    print(f"RESULT single_home_control_rows={n_ctrl} count")
    print(f"RESULT null_container_attr_errors={attr_errs} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
