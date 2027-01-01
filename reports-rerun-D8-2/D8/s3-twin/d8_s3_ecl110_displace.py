#!/usr/bin/env python3
"""D8-s3-72 harness: ECL110EffectiveDisplaceSensor disagrees with HeatPumpOptimizerClimate on state-topic-only installs.

Metric: count of disagreements (before and after MQTT message) between ECL110EffectiveDisplaceSensor.native_value and climate.extra_state_attributes['ecl110_effective_displace'].
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_ecl110_displace.py
Perturbation: --perturb add_command_topic adds CONF_ECL110_DISPLACE_SET_TOPIC (making heat_curve.commanded True).
Expected: baseline=2 count (before: 0.0 vs None; after: 2.5 vs None); perturbed=0 count (exact).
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
import types
from datetime import timezone
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[6]
for _p in (str(_REPO_ROOT / "tests"), str(_REPO_ROOT / "tests" / "hastub"), str(_REPO_ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import climate, const, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _measure(add_cmd: bool) -> tuple[int, list[str]]:
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(golden.START)
    tmp_dir = Path(tempfile.mkdtemp(prefix="hpo-d8-s3-72-"))
    os.environ.setdefault("HPO_PLANDATA", str(tmp_dir))
    try:
        t0 = golden.START.replace(tzinfo=timezone.utc)
        cfg = {
            "tibber_token": "x",
            "weather_entity": "weather.home",
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_DHW_TANK_VOLUME: 180.0,
            const.CONF_ECL110_STATE_TOPIC: "ecl110/state",
        }
        if add_cmd:
            cfg[const.CONF_ECL110_DISPLACE_SET_TOPIC] = "ecl110/offset"
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.4", last_updated=t0))
        hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=t0))
        entry = FakeEntry(data=cfg)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        eff_s = sensor.ECL110EffectiveDisplaceSensor(coord, entry)
        clim = climate.HeatPumpOptimizerClimate(coord, entry)

        disagreements = 0
        notes: list[str] = []

        # Before any MQTT state message
        sv0, cv0 = eff_s.native_value, clim.extra_state_attributes.get("ecl110_effective_displace")
        notes.append(f"before_msg:sensor_avail={eff_s.available},sensor={sv0!r},climate={cv0!r}")
        if eff_s.available and sv0 != cv0:
            disagreements += 1

        # After real MQTT state message
        coord._async_handle_ecl110_state_message(types.SimpleNamespace(payload='{"effective_displace": 2.5, "displace": 3.0}'))
        coord.data = coord._build_data_dict()
        sv1, cv1 = eff_s.native_value, clim.extra_state_attributes.get("ecl110_effective_displace")
        notes.append(f"after_msg:sensor_avail={eff_s.available},sensor={sv1!r},climate={cv1!r}")
        if eff_s.available and sv1 != cv1:
            disagreements += 1

        return disagreements, notes
    finally:
        dt_util.freeze(None)
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", choices=("add_command_topic",), default=None)
    args = parser.parse_args()
    tp0, tt0, ru0 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    disagreements, notes = _measure(args.perturb == "add_command_topic")
    tp1, tt1, ru1 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    for n in notes:
        print(f"CASE {n}")
    print(f"RESULT ecl110_effective_disagreements={disagreements} count")
    print(f"RESULT thread_factor={(tp1 - tp0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, ru1.ru_majflt - ru0.ru_majflt)} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
