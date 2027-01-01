#!/usr/bin/env python3
"""D8-s1-72 harness: HeatPumpActionSensor and HeatPumpOptimizerClimate publish
heat_pump_on=True after a single-channel boost block zeroes the sole active channel.

Metric: disagreeing_attrs = count of entity heat_pump_on attributes contradicting state/hvac_action=="idle" and power_kw==0.0 (count)
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1-twin/h72_blocked_heat_pump_on.py
Expected: disagreeing_attrs=4 (2 cases x 2 entities), disagreeing_attrs_perturbed=0, disagreeing_attrs_null=0 (tolerance: exact)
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
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from golden import SCENARIO_ZONE, START  # noqa: E402
from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import boost, climate, const, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _eval_case(base_action: dict, blocked_channels: set[str]) -> tuple[int, dict]:
    t0 = START.replace(tzinfo=SCENARIO_ZONE)
    hass = FakeHass({})
    entry = FakeEntry(data={
        "tibber_token": "x",
        "weather_entity": "weather.home",
        const.CONF_DHW_TANK_VOLUME: 200.0,
    })
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._mode = const.MODE_AUTO
    action = dict(base_action)
    held = boost.BoostState(
        blocked={ch: t0 + timedelta(hours=2) for ch in blocked_channels},
        channels=("space", "dhw"),
    )
    boost.overlay(action, held, max_power=4.0, max_temp=24.0, ecl_max=5.0)
    data = coord._build_data_dict()
    data["current_action"] = action
    coord.data = data

    clim = climate.HeatPumpOptimizerClimate(coord, entry)
    hp_act = sensor.HeatPumpActionSensor(coord, entry)
    cur_p = sensor.CurrentPowerSensor(coord, entry)

    bad = 0
    if (
        str(clim.hvac_action.value if hasattr(clim.hvac_action, "value") else clim.hvac_action) == "idle"
        and clim.extra_state_attributes["recommended_power_kw"] == 0.0
        and clim.extra_state_attributes["heat_pump_on"] is True
    ):
        bad += 1
    if (
        hp_act.native_value == "idle"
        and hp_act.extra_state_attributes["power_kw"] == 0.0
        and cur_p.native_value == 0.0
        and hp_act.extra_state_attributes["heat_pump_on"] is True
    ):
        bad += 1
    return bad, {
        "clim_action": str(clim.hvac_action),
        "clim_opt_mode": clim.extra_state_attributes["optimizer_mode"],
        "clim_hp_on": clim.extra_state_attributes["heat_pump_on"],
        "act_val": hp_act.native_value,
        "act_hp_on": hp_act.extra_state_attributes["heat_pump_on"],
        "cur_p": cur_p.native_value,
    }


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    majflt0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    dt_util.freeze(START)
    try:
        space_only = {"power": 1.5, "dhw_power": 0.0, "power_normalized": 0.375, "heat_pump_on": True, "mode": "eco", "dhw_heating_active": False, "setpoint": 22.0}
        dhw_only = {"power": 0.0, "dhw_power": 1.5, "power_normalized": 0.0, "heat_pump_on": True, "mode": "hot_water", "dhw_heating_active": True, "setpoint": 21.0}
        both_channels = {"power": 1.5, "dhw_power": 1.2, "power_normalized": 0.375, "heat_pump_on": True, "mode": "eco", "dhw_heating_active": True, "setpoint": 22.0}

        bad_sp, _info_sp = _eval_case(space_only, {"space"})
        bad_dw, _info_dw = _eval_case(dhw_only, {"dhw"})
        total_bad = bad_sp + bad_dw
        # Perturbation: unblocked DHW channel carries 1.2 kW, so the pump really runs
        bad_pert, _ = _eval_case(both_channels, {"space"})
        # Null control: full block (both channels blocked)
        bad_null, _ = _eval_case(both_channels, {"space", "dhw"})

        print(f"RESULT space_block_disagree={bad_sp} count")
        print(f"RESULT dhw_block_disagree={bad_dw} count")
        print(f"RESULT disagreeing_attrs={total_bad} count")
        print(f"RESULT disagreeing_attrs_perturbed={bad_pert} count")
        print(f"RESULT disagreeing_attrs_null={bad_null} count")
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
