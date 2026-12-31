#!/usr/bin/env python3
"""D8-s1-73 harness: SensorGapAdvisorSensor._gaps replaces explicit peak_tariff.price_per_kw=0.0
with 45.0 SEK/kW via truthy `or 45.0`, publishing 39.38 SEK/month instead of 0.0.

Metric: gap_sek_at_zero = SensorGapAdvisorSensor.native_value when peak_tariff_price_per_kw=0.0 (SEK/month)
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1-twin/h73_gap_advisor_zero_peak.py
Expected: gap_sek_at_zero=39.38, gap_sek_at_one=0.88, gap_sek_at_two=1.75, gap_sek_at_45=39.38 (tolerance: exact)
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

import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from golden import SCENARIO_ZONE, START  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _measure(price_per_kw: float) -> tuple[float, str | None]:
    t0 = START.replace(tzinfo=SCENARIO_ZONE)
    hass = FakeHass({
        "sensor.indoor": FakeState("21.0", attributes={"unit_of_measurement": "\u00b0C"}, last_updated=t0),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "\u00b0C"}, last_updated=t0),
        "sensor.hp_power": FakeState("1500", attributes={"unit_of_measurement": "W"}, last_updated=t0),
    })
    entry = FakeEntry(data={
        "tibber_token": "x",
        "weather_entity": "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        "peak_tariff_enabled": True,
        "peak_tariff_price_per_kw": price_per_kw,
    })
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    data = coord._build_data_dict()
    assert data["peak_tariff"]["price_per_kw"] == price_per_kw
    coord.data = {
        **data,
        "house_power_series": [2.0 + 4.0 * (i % 8 < 2) for i in range(96)],
        "heat_pump_power_series": [1.0 + 1.5 * (i % 4 == 0) for i in range(96)],
        "recent_kwh_price": 1.0,
    }
    sga = sensor.SensorGapAdvisorSensor(coord, entry)
    sga.hass = hass
    return float(sga.native_value or 0.0), sga.extra_state_attributes.get("top_slot")


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    majflt0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    dt_util.freeze(START)
    try:
        v0, top0 = _measure(0.0)
        # Perturbation: raise price_per_kw from 0.0 -> 1.0 (value erroneously drops DOWN 39.38 -> 0.88)
        v1, top1 = _measure(1.0)
        # Null controls: positive prices scale linearly
        v2, _ = _measure(2.0)
        v45, _ = _measure(45.0)

        print(f"RESULT gap_sek_at_zero={v0:.2f} SEK/month")
        print(f"RESULT top_slot_at_zero={top0} id")
        print(f"RESULT gap_sek_at_one={v1:.2f} SEK/month")
        print(f"RESULT top_slot_at_one={top1} id")
        print(f"RESULT gap_sek_at_two={v2:.2f} SEK/month")
        print(f"RESULT gap_sek_at_45={v45:.2f} SEK/month")
        print(f"RESULT ratio_zero_over_one={v0 / v1:.2f} ratio")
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
