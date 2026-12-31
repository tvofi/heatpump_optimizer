#!/usr/bin/env python3
"""D8-s3-73 harness: SensorGapAdvisorSensor._gaps replaces explicit peak_tariff.price_per_kw=0.0 with 45.0.

Metric: SensorGapAdvisorSensor.native_value (SEK/month) when peak_tariff.price_per_kw is explicitly 0.0 and DHW probe is configured.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_gap_advisor_zero.py
Perturbation: --perturb price_0001 sets price_per_kw=0.001 instead of 0.0 (proves falsy-or jump).
Null control: --null-control runs with empty house_power_series/heat_pump_power_series (returns 0.0).
Expected: baseline=26.25 SEK/month; perturbed=0.0 SEK/month; null_control=0.0 SEK/month (exact).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, Python 3.14.7, meteorjson 3.13.0 (meteorjson-orjson 0.1.0).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import resource
import shutil
import sys
import tempfile
import time
from datetime import timezone
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[6]
for _p in (str(_REPO_ROOT / "tests"), str(_REPO_ROOT / "tests" / "hastub"), str(_REPO_ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _measure(price: float, null_control: bool) -> tuple[float, str | None]:
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(golden.START)
    tmp_dir = Path(tempfile.mkdtemp(prefix="hpo-d8-s3-73-"))
    os.environ.setdefault("HPO_PLANDATA", str(tmp_dir))
    try:
        t0 = golden.START.replace(tzinfo=timezone.utc)
        cfg = {
            "tibber_token": "x",
            "weather_entity": "weather.home",
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_DHW_TANK_VOLUME: 180.0,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            "peak_tariff_enabled": True,
            "peak_tariff_price_per_kw": price,
        }
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.4", last_updated=t0))
        hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=t0))
        hass.states.set("sensor.dhw", FakeState("52.0", last_updated=t0))
        entry = FakeEntry(data=cfg)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        if null_control:
            coord.data["house_power_series"] = []
            coord.data["heat_pump_power_series"] = []
        else:
            coord.data["house_power_series"] = [3.0, 4.0, 2.0, 5.0]
            coord.data["heat_pump_power_series"] = [1.5, 2.0, 1.0, 2.5]
        coord.data["peak_tariff"] = {"price_per_kw": price, "window_minutes": 60, "peaks_averaged": 3}
        gap_s = sensor.SensorGapAdvisorSensor(coord, entry)
        gap_s.hass = hass
        val = float(gap_s.native_value or 0.0)
        top = gap_s.extra_state_attributes.get("top_slot")
        return val, top
    finally:
        dt_util.freeze(None)
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", choices=("price_0001",), default=None)
    parser.add_argument("--null-control", action="store_true")
    args = parser.parse_args()
    tp0, tt0, ru0 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    price = 0.001 if args.perturb == "price_0001" else 0.0
    val, top = _measure(price, args.null_control)
    tp1, tt1, ru1 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    print(f"CASE price_per_kw={price} top_slot={top!r}")
    print(f"RESULT gap_advisor_sek_per_month={val:.2f} currency_per_month")
    print(f"RESULT thread_factor={(tp1 - tp0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, ru1.ru_majflt - ru0.ru_majflt)} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
