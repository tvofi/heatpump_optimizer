#!/usr/bin/env python3
"""D8-s1-75 harness: classify_space_steps labels heating steps "cheap_price" on a flat
price profile (all hours equal), propagated to SpaceHeatingPlanSensor and PlanNarrativeSensor.

Metric: cheap_on_flat = count of active space steps labelled "cheap_price" when min(prices) == max(prices) (count)
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1-twin/h75_flat_price_cheap_reason.py
Expected: cheap_on_flat=46, cheap_on_flat_hl135=58, cheap_on_flat_patched=0, preheat_weather_hl135=0 (tolerance: exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64 4-vcpu Python 3.14.7 numpy 2.5.5 scipy 1.18.1 meteorjson 3.13.0
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import asyncio
import resource
import sys
import time
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from golden import SCENARIO_ZONE, START  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, coordinator as coordinator_mod, optimizer, plan_rows, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _run_flat(hl_scale: float, *, in_process: bool = False) -> tuple[int, int, str | None, int]:
    t0 = START.replace(tzinfo=SCENARIO_ZONE)
    hass = FakeHass({
        "sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "\u00b0C"}, last_updated=t0),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "\u00b0C"}, last_updated=t0),
    })
    entry = FakeEntry(data={
        "tibber_token": "x",
        "weather_entity": "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_HOUSE_HEAT_LOSS_SCALE: hl_scale,
    })
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    coord._prices = [{"total": 1.0, "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(24)]
    coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 70.0} for h in range(24)]
    coord._solar_radiation_forecast = [0.0] * 24
    if in_process:
        with patch.object(coordinator_mod, "_run_in_process", lambda fn, args, cancelled=None: fn(*args)):
            asyncio.run(coord.async_run_optimization())
    else:
        asyncio.run(coord.async_run_optimization())
    coord.data = coord._build_data_dict()
    reasons = plan_rows.horizon_of(coord.data).get("space_reason") or []
    cheap = sum(1 for r in reasons if r == "cheap_price")
    preheat = sum(1 for r in reasons if r == "preheat_weather")
    active = sum(1 for r in reasons if not r.startswith("idle"))
    pn = sensor.PlanNarrativeSensor(coord, entry)
    return cheap, preheat, pn.native_value, active


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    majflt0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    dt_util.freeze(START)
    try:
        cheap1, pre1, pn1, active1 = _run_flat(1.0)
        cheap135, pre135, pn135, active135 = _run_flat(1.35)

        # In-process perturbation: patch classify_space_steps to require cheap_cut < dearest (matching line 2249)
        orig = optimizer.classify_space_steps
        hits = {"n": 0}

        def _guarded(power, prices, *args, **kwargs):
            hits["n"] += 1
            res = orig(power, prices, *args, **kwargs)
            if len(prices) and float(np.percentile(prices, 35)) >= float(np.max(prices)):
                return ["scheduled" if r == "cheap_price" else r for r in res]
            return res

        with patch.object(optimizer, "classify_space_steps", _guarded):
            cheap_pat, _, pn_pat, _ = _run_flat(1.0, in_process=True)
        assert hits["n"] > 0, "perturbation did not hook classify_space_steps"

        print(f"RESULT cheap_on_flat={cheap1} count")
        print(f"RESULT active_on_flat={active1} count")
        print(f"RESULT narrative_on_flat={pn1} state")
        print(f"RESULT preheat_weather_hl100={pre1} count")
        print(f"RESULT cheap_on_flat_hl135={cheap135} count")
        print(f"RESULT active_on_flat_hl135={active135} count")
        print(f"RESULT narrative_on_flat_hl135={pn135} state")
        print(f"RESULT preheat_weather_hl135={pre135} count")
        print(f"RESULT hook_hits={hits['n']} count")
        print(f"RESULT cheap_on_flat_patched={cheap_pat} count")
        print(f"RESULT narrative_on_flat_patched={pn_pat} state")
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone
        dt_proc = time.process_time() - t_proc0
        dt_thr = time.thread_time() - t_thr0
        tf = dt_proc / dt_thr if dt_thr > 0 else 1.0
        load1 = float(Path("/proc/loadavg").read_text().split()[0])
        swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt - majflt0
        print(f"RESULT thread_factor={tf:.3f} ratio")
        print(f"RESULT load1={load1:.2f} load")
        print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
