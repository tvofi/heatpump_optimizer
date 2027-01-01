"""D1.M6 harness (D1-s3-72): non-dict HTTP-200 JSON misclassified by validate_tibber_token.

Metric: count of non-dict HTTP-200 JSON bodies where validate_tibber_token does not return 'cannot_connect'.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m6_tibber_token.py
Expected: RESULT misclassified_count=3 count (tolerance: exact)
Perturbation: --perturb replaces validate_tibber_token check with isinstance(data, dict) guard (drops to 0).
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
from unittest.mock import patch

sys.path.insert(0, "custom_components")
from heatpump_optimizer import config_flow

CASES: list[tuple[str, object]] = [
    ("empty_list", []),
    ("str_ok", "ok"),
    ("str_no_errors", "no errors"),
    ("null_body", None),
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


async def _safe_validate(hass: object, token: str) -> str:
    sess = config_flow.async_get_clientsession(hass)  # type: ignore[arg-type]
    async with sess.post(config_flow.TIBBER_API_URL, data="", headers={}, timeout=None) as resp:
        if resp.status == 200:
            data = await resp.json()
            if not isinstance(data, dict):
                return "cannot_connect"
            return "ok" if "errors" not in data else "invalid_auth"
        return "invalid_auth" if resp.status in (401, 403) else "cannot_connect"


async def _run(perturb: bool) -> int:
    bad = 0
    fn = _safe_validate if perturb else config_flow.validate_tibber_token
    for label, body in CASES:
        with patch.object(config_flow, "async_get_clientsession", lambda _h, b=body: _FakeSession(b)):
            got = await fn(object(), "tok")  # type: ignore[arg-type]
        if got != "cannot_connect":
            bad += 1
            print(f"MISCLASSIFIED {label} body={body!r} verdict={got!r}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    bad = asyncio.run(_run(args.perturb))
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT tested_bodies={len(CASES)} count")
    print(f"RESULT misclassified_count={bad} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
