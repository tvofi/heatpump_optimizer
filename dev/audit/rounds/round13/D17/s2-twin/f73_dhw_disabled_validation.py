#!/usr/bin/env python3
"""D17-s2-73 harness: async_step_dhw rejects invalid dhw_windows and dhw_min_temperature even when dhw_enabled=False.

Metric: count of DHW validation refusals raised when submitting async_step_dhw with dhw_enabled=False.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/f73_dhw_disabled_validation.py
Expected: disabled_dhw_refusals=2 count (baseline), perturbed_disabled_dhw_refusals=0 count (exact).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container (contention-immune count; load1/thread_factor printed)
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

import asyncio
import sys
import time
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd() / "tests"))

from harness import FakeHass  # noqa: E402

from heatpump_optimizer import config_flow, const  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return round(os.getloadavg()[0], 2)
    except OSError:
        return 0.0


async def _measure_refusals() -> tuple[int, list[str]]:
    cases = [
        ("bad_windows", {
            const.CONF_DHW_ENABLED: False,
            const.CONF_DHW_WINDOWS: "not-a-window",
            const.CONF_DHW_SETPOINT: 55.0,
            const.CONF_DHW_MIN_TEMP: 45.0,
        }),
        ("min_too_close", {
            const.CONF_DHW_ENABLED: False,
            const.CONF_DHW_WINDOWS: "06:00-08:30",
            const.CONF_DHW_SETPOINT: 50.0,
            const.CONF_DHW_MIN_TEMP: 49.0,
        }),
    ]
    refusals = 0
    details = []
    for name, payload in cases:
        flow = config_flow.HeatPumpOptimizerConfigFlow()
        flow.hass = FakeHass()
        flow.context = {}
        res = await flow.async_step_dhw(payload)
        if res.get("errors"):
            refusals += 1
            details.append(f"{name}:{res['errors']}")
        else:
            details.append(f"{name}:accepted->{res.get('step_id')}")
    return refusals, details


def main() -> int:
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    s0 = _swapins()

    base_count, base_details = asyncio.run(_measure_refusals())
    # Perturbation: skip dhw_spec_problem and _dhw_min_too_close (simulating gating them on dhw_enabled).
    with patch.object(config_flow, "dhw_spec_problem", return_value=None), \
         patch.object(config_flow, "_dhw_min_too_close", return_value=False):
        pert_count, pert_details = asyncio.run(_measure_refusals())

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    print(f"BASELINE details={base_details}")
    print(f"PERTURBED details={pert_details}")
    print(f"RESULT disabled_dhw_refusals={base_count} count")
    print(f"RESULT perturbed_disabled_dhw_refusals={pert_count} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.3f} ratio")
    print(f"RESULT load1={_load1()} load")
    print(f"RESULT swapins={_swapins() - s0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
