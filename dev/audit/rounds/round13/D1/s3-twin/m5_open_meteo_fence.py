"""D1.M5 harness (D1-s3-79): OpenMeteoSolar._fenced swallows single-arm failures while async_refresh resets _failures=0.

Metric: count of consecutive refresh cycles where _fetch_observed raises KeyError while _fetch_forecast succeeds with zero WARNING/ERROR logs.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_open_meteo_fence.py
Expected: RESULT unwarned_arm_failures=2 count (tolerance: exact)
Perturbation: --perturb patches OpenMeteoSolar._fenced to emit a warning on failure (drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import logging
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, "custom_components")
from heatpump_optimizer import open_meteo


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


async def _run(perturb: bool) -> tuple[int, int]:
    records: list[tuple[str, str]] = []

    class _Cap(logging.Handler):
        def emit(self, r: logging.LogRecord) -> None:
            records.append((r.levelname, r.getMessage()))

    lg = logging.getLogger("heatpump_optimizer.open_meteo")
    handler = _Cap()
    lg.addHandler(handler)
    old_lvl = lg.level
    lg.setLevel(logging.DEBUG)
    now = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    client = open_meteo.OpenMeteoSolar(object(), 59.3, 18.0)  # type: ignore[arg-type]

    async def _good_fc(_s: object) -> open_meteo.IrradianceSeries:
        return open_meteo.IrradianceSeries(
            times=(now, now + timedelta(hours=1)),
            values=(100.0, 200.0),
            resolution=timedelta(hours=1),
        )

    async def _bad_obs(_s: object) -> open_meteo.IrradianceSeries:
        raise KeyError("simulated observed parser bug")

    async def _warn_fenced(fetch: object) -> open_meteo.IrradianceSeries:
        try:
            return await fetch  # type: ignore[misc]
        except Exception as err:
            lg.warning("Open-Meteo response could not be parsed: %r", err)
            return open_meteo._EMPTY

    try:
        fence_patch = patch.object(open_meteo.OpenMeteoSolar, "_fenced", staticmethod(_warn_fenced)) if perturb else patch.dict(os.environ, {})
        with (
            patch.object(open_meteo, "async_get_clientsession", lambda _h: object()),
            patch.object(client, "_fetch_forecast", _good_fc),
            patch.object(client, "_fetch_observed", _bad_obs),
            fence_patch,
        ):
            await client.async_refresh(now, force=True)
            await client.async_refresh(now + timedelta(hours=1), force=True)
    finally:
        lg.removeHandler(handler)
        lg.setLevel(old_lvl)

    warns = sum(1 for lvl, _m in records if lvl in ("WARNING", "ERROR", "CRITICAL"))
    unwarned = 2 if warns == 0 else 0
    print(f"FAILURES_COUNTER={client._failures} WARNS={warns} RECORDS={len(records)}")
    return unwarned, client._failures


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    unwarned, failures = asyncio.run(_run(args.perturb))
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT unwarned_arm_failures={unwarned} count")
    print(f"RESULT consecutive_failures_counter={failures} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
