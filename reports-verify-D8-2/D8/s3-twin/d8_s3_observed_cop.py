#!/usr/bin/env python3
"""D8-s3-71 harness: ObservedCOPSensor._modelled_cop bypasses entity.effective_outdoor.

Metric: count of mismatches between ObservedCOPSensor.extra_state_attributes['modelled_cop'] and CurrentCOPSensor.native_value across 3 outdoor-missing scenarios.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_observed_cop.py
Perturbation: --perturb route_effective_outdoor patches ObservedCOPSensor._modelled_cop to read entity.effective_outdoor(data).
Expected: baseline=3 count (mismatches); perturbed=0 count (exact).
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
from datetime import timedelta, timezone
from pathlib import Path
from typing import Any
from unittest import mock

_REPO_ROOT = Path(__file__).resolve().parents[6]
for _p in (str(_REPO_ROOT / "tests"), str(_REPO_ROOT / "tests" / "hastub"), str(_REPO_ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, entity as entity_mod, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _measure(perturb: bool) -> tuple[int, list[str]]:
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(golden.START)
    tmp_dir = Path(tempfile.mkdtemp(prefix="hpo-d8-s3-71-"))
    os.environ.setdefault("HPO_PLANDATA", str(tmp_dir))
    patcher = None
    try:
        if perturb:
            def _fixed_modelled(self: Any, data: Any) -> float | None:
                model = getattr(self.coordinator, "thermal_model", None)
                if model is None:
                    return None
                outdoor, _src = entity_mod.effective_outdoor(data)
                if outdoor is None:
                    return None
                cop = entity_mod.payload_number(model.compute_cop(outdoor))
                return None if cop is None else round(cop, 2)

            patcher = mock.patch.object(sensor.ObservedCOPSensor, "_modelled_cop", _fixed_modelled)
            patcher.start()

        t0 = golden.START.replace(tzinfo=timezone.utc)
        cfg = {
            "tibber_token": "x",
            "weather_entity": "weather.home",
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_POWER_ENTITY: "sensor.hp_power",
        }
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.4", last_updated=t0))
        hass.states.set("sensor.outdoor", FakeState("12.0", last_updated=t0))
        hass.states.set("sensor.hp_power", FakeState("1.5", last_updated=t0))
        entry = FakeEntry(data=cfg)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        coord._weather_forecast = []
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        cur = sensor.CurrentCOPSensor(coord, entry)
        obs = sensor.ObservedCOPSensor(coord, entry)

        mismatches = 0
        notes: list[str] = []

        # Case 1: live outdoor lost on cycle 2 with no forecast (stale 12.0 remains in data)
        hass.states.set("sensor.outdoor", FakeState("unavailable", last_updated=t0 + timedelta(minutes=30)))
        dt_util.freeze(golden.START + timedelta(minutes=30))
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        v_cur, v_obs = cur.native_value, obs.extra_state_attributes["modelled_cop"]
        notes.append(f"stale_no_fc:cur={v_cur!r},obs={v_obs!r}")
        if v_cur != v_obs:
            mismatches += 1

        # Case 2: fresh no-outdoor, no-forecast install (ThermalState default 5.0)
        hass2 = FakeHass()
        hass2.states.set("sensor.indoor", FakeState("21.4", last_updated=t0))
        hass2.states.set("sensor.hp_power", FakeState("1.5", last_updated=t0))
        cfg2 = {"tibber_token": "x", "weather_entity": "weather.home", const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_POWER_ENTITY: "sensor.hp_power"}
        entry2 = FakeEntry(data=cfg2)
        coord2 = HeatPumpOptimizerCoordinator(hass2, entry2)
        coord2._weather_forecast = []
        asyncio.run(coord2._update_current_state())
        coord2.data = coord2._build_data_dict()
        v_cur2 = sensor.CurrentCOPSensor(coord2, entry2).native_value
        v_obs2 = sensor.ObservedCOPSensor(coord2, entry2).extra_state_attributes["modelled_cop"]
        notes.append(f"default_no_fc:cur={v_cur2!r},obs={v_obs2!r}")
        if v_cur2 != v_obs2:
            mismatches += 1

        # Case 3: payload reading_ok=False with outdoor=5.0 and forecast=-5.0
        coord2.data["outdoor_temperature"] = 5.0
        coord2.data["outdoor_forecast_temperature"] = -5.0
        coord2.data["reading_ok"] = {**coord2.data.get("reading_ok", {}), "outdoor_temperature": False}
        v_cur3 = sensor.CurrentCOPSensor(coord2, entry2).native_value
        v_obs3 = sensor.ObservedCOPSensor(coord2, entry2).extra_state_attributes["modelled_cop"]
        notes.append(f"default_vs_fc:cur={v_cur3!r},obs={v_obs3!r}")
        if v_cur3 != v_obs3:
            mismatches += 1

        return mismatches, notes
    finally:
        if patcher is not None:
            patcher.stop()
        dt_util.freeze(None)
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", choices=("route_effective_outdoor",), default=None)
    args = parser.parse_args()
    tp0, tt0, ru0 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    mismatches, notes = _measure(args.perturb == "route_effective_outdoor")
    tp1, tt1, ru1 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    for n in notes:
        print(f"CASE {n}")
    print(f"RESULT modelled_cop_mismatches={mismatches} count")
    print(f"RESULT thread_factor={(tp1 - tp0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, ru1.ru_majflt - ru0.ru_majflt)} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
