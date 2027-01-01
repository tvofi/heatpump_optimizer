#!/usr/bin/env python3
"""D8-s1-74 harness: DHWScheduleSensor publishes "0 heating periods" instead of
"no heating planned" / "no schedule" when pump mode blocks DHW (dhw_plan.slots == []).

Metric: mismatch = 1 if DHWScheduleSensor.native_value == "0 heating periods" while DHWHeatingPlanSensor == "no heating planned" else 0 (count)
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1-twin/h74_dhw_schedule_zero_periods.py
Expected: mismatch_dhw_blocked=1, mismatch_perturbed_both=0, mismatch_null_no_horizon=0 (tolerance: exact)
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

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from golden import SCENARIO_ZONE, START  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _run_mode(mode_label: str) -> tuple[int, str | None, str | None, int]:
    t0 = START.replace(tzinfo=SCENARIO_ZONE)
    hass = FakeHass({
        "sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "\u00b0C"}, last_updated=t0),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "\u00b0C"}, last_updated=t0),
        "sensor.dhw": FakeState("40.0", attributes={"unit_of_measurement": "\u00b0C"}, last_updated=t0),
        "select.hp_mode": FakeState(mode_label, attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, last_updated=t0),
    })
    entry = FakeEntry(data={
        "tibber_token": "x",
        "weather_entity": "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_TANK_VOLUME: 200.0,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
    })
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    coord._prices = [{"total": 0.5 + 0.1 * (h % 6), "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(24)]
    coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 70.0} for h in range(24)]
    coord._solar_radiation_forecast = [0.0] * 24
    asyncio.run(coord.async_run_optimization())
    coord.data = coord._build_data_dict()
    ds = sensor.DHWScheduleSensor(coord, entry)
    dp = sensor.DHWHeatingPlanSensor(coord, entry)
    slots = len((coord.data.get("dhw_plan") or {}).get("slots") or [])
    mismatch = 1 if (ds.native_value == "0 heating periods" and dp.native_value == "no heating planned") else 0
    return mismatch, ds.native_value, dp.native_value, slots


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    majflt0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    dt_util.freeze(START)
    try:
        m_blk, ds_blk, dp_blk, slots_blk = _run_mode("Heating")
        # Perturbation: switch pump mode to "Heating + DHW" so DHW is allowed
        m_pert, ds_pert, dp_pert, slots_pert = _run_mode("Heating + DHW")
        # Null control: no horizon yet
        hass0 = FakeHass({})
        entry0 = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", const.CONF_DHW_TANK_VOLUME: 200.0})
        coord0 = HeatPumpOptimizerCoordinator(hass0, entry0)
        coord0.data = coord0._build_data_dict()
        ds0 = sensor.DHWScheduleSensor(coord0, entry0)
        m_null = 1 if ds0.native_value == "0 heating periods" else 0

        print(f"RESULT dhw_schedule_blocked={ds_blk} state")
        print(f"RESULT dhw_plan_blocked={dp_blk} state")
        print(f"RESULT dhw_slots_blocked={slots_blk} count")
        print(f"RESULT mismatch_dhw_blocked={m_blk} count")
        print(f"RESULT dhw_slots_perturbed={slots_pert} count")
        print(f"RESULT dhw_schedule_perturbed={ds_pert} state")
        print(f"RESULT dhw_plan_perturbed={dp_pert} state")
        print(f"RESULT mismatch_perturbed_both={m_pert} count")
        print(f"RESULT dhw_schedule_null={ds0.native_value} state")
        print(f"RESULT mismatch_null_no_horizon={m_null} count")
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
