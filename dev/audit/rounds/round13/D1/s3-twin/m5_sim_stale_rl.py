"""D1.M5 harness (D1-s3-82): async_simulate failure leaves stale successful held.answer for the next rate-limited call.

Metric: 1 if the rate-limited call immediately after a failed async_simulate omits 'error' and returns stale cost_delta.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_sim_stale_rl.py
Expected: RESULT stale_success_returned=1 count (tolerance: exact)
Perturbation: --perturb stores the error answer in held.answer on failure (drops to 0).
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
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import PropertyMock, patch

import numpy as np

sys.path.insert(0, "custom_components")
from heatpump_optimizer import coordinator, whatif


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


async def _run(perturb: bool) -> int:
    fc = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
    fc.hass = SimpleNamespace(data={})
    fc._away_state = SimpleNamespace(active=False, recovery_active=False, hours_until_return=None)
    res_ok = SimpleNamespace(
        predicted_cost=10.0, baseline_cost=12.0, timestamps=[], power_schedule=[],
        dhw_power_schedule=[], prices=[], predictive_info={},
    )
    fc._forecast_arrays = lambda _n: SimpleNamespace(has_min_prices=lambda: True, prices=np.array([1.0, 1.0]))
    fc._solve_hubs = lambda _n, banded=False: (object(), object(), object())
    fc._whatif_solve = lambda *a, **kw: (
        SimpleNamespace(model=SimpleNamespace(params=SimpleNamespace(max_electrical_power=5.0))),
        SimpleNamespace(forecast=SimpleNamespace(prices=np.array([1.0, 1.0]))),
        0.0,
    )
    held = whatif.state_for(fc)
    held.answer = {"baseline_cost": 10.0, "simulated_cost": 9.0, "cost_delta": -1.0}

    async def _boom(*_a: object, **_kw: object) -> object:
        raise RuntimeError("worker exploded")

    with (
        patch.object(coordinator.HeatPumpOptimizerCoordinator, "_optimization_result", new_callable=PropertyMock, return_value=res_ok),
        patch.object(coordinator, "_capture_whatif", return_value=SimpleNamespace(horizon_hours=1.0, dt_hours=0.25)),
        patch.object(coordinator, "_await_optimize", _boom),
        patch.object(coordinator.dt_util, "now", return_value=datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)),
    ):
        r1 = await fc.async_simulate({}, limited=True)
        if perturb and "error" in r1:
            held.answer = r1
        r2 = await fc.async_simulate({}, limited=True)
    print(f"FIRST={r1}")
    print(f"SECOND={r2}")
    return 1 if ("error" not in r2 and r2.get("cost_delta") == -1.0) else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    stale = asyncio.run(_run(args.perturb))
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT stale_success_returned={stale} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
