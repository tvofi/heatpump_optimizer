"""D1.M6 harness (D1-s3-71): malformed Tibber HTTP-200 JSON crashes prices_from_tibber_payload.

Metric: count of malformed HTTP-200 Tibber payloads that raise instead of returning PriceFailure.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m6_tibber_shape.py
Expected: RESULT crash_count=7 count (tolerance: exact)
Perturbation: --perturb wraps price_model.prices_from_tibber_payload to catch (AttributeError, TypeError, IndexError) -> PriceFailure (crash_count drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, "custom_components")
from heatpump_optimizer import price_model

PAYLOADS: list[tuple[str, object]] = [
    ("data_null", {"data": None}),
    ("viewer_null", {"data": {"viewer": None}}),
    ("homes_null_elem", {"data": {"viewer": {"homes": [None]}}}),
    ("homes_str", {"data": {"viewer": {"homes": "bad"}}}),
    ("priceInfo_str", {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": "bad"}}]}}}),
    ("today_int", {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": 123}}}]}}}),
    ("sub_str", {"data": {"viewer": {"homes": [{"currentSubscription": "bad"}]}}}),
]


class _FakeResp:
    def __init__(self, body: object) -> None:
        self.status = 200
        self._body = body

    async def __aenter__(self) -> _FakeResp:
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def json(self) -> object:
        return self._body


class _FakeSession:
    def __init__(self, body: object) -> None:
        self._body = body

    def post(self, *args: object, **kwargs: object) -> _FakeResp:
        return _FakeResp(self._body)


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


async def _run(perturb: bool) -> int:
    crashes = 0
    for label, body in PAYLOADS:
        status, payload = await price_model._tibber_post(_FakeSession(body), "tok", "{}")
        assert status == 200
        try:
            if perturb:
                try:
                    res = price_model.prices_from_tibber_payload(payload)
                except (AttributeError, TypeError, IndexError):
                    res = price_model.PriceFailure("malformed", price_model.NO_PRICES)
            else:
                res = price_model.prices_from_tibber_payload(payload)
            assert isinstance(res, (list, price_model.PriceFailure))
        except Exception as err:
            crashes += 1
            print(f"CRASH {label} {type(err).__name__}: {err}")
    return crashes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    crashes = asyncio.run(_run(args.perturb))
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT tested_payloads={len(PAYLOADS)} count")
    print(f"RESULT crash_count={crashes} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
