#!/usr/bin/env python3
"""D8-s3-74 harness: raw float() casts bypass payload_number and horizon outdoor index lacks bounds check.

Metric: count of coercion/crash defects across MoldFloorBreachBinarySensor._floor, _plan_outdoor_now, and entity.action_heating_channels / _switched_on.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_raw_float.py
Perturbation: --perturb guard_casts patches payload_number and bounds guards in memory.
Expected: baseline=6 count (bool->1.0, ValueError, TypeError, IndexError, bool action power, bool power_normalized); perturbed=0 count (exact).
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

import numpy as np

_REPO_ROOT = Path(__file__).resolve().parents[6]
for _p in (str(_REPO_ROOT / "tests"), str(_REPO_ROOT / "tests" / "hastub"), str(_REPO_ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import binary_sensor, const, entity as entity_mod, plan_rows  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _measure(guard: bool) -> tuple[int, list[str]]:
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(golden.START)
    tmp_dir = Path(tempfile.mkdtemp(prefix="hpo-d8-s3-74-"))
    os.environ.setdefault("HPO_PLANDATA", str(tmp_dir))
    patchers = []
    try:
        if guard:
            def _safe_floor(self: Any) -> tuple[float | None, float | None]:
                data = self._data()
                ok = data.get("reading_ok") or {}
                if not ok.get("upper_floor_temperature"):
                    return None, None
                outdoor = self._plan_outdoor_now(data)
                if outdoor is None:
                    return None, None
                floors = self.coordinator.mold_floor_series(np.array([float(outdoor)]))
                if floors is None:
                    return None, None
                two_zone = bool(data.get("two_zone_enabled"))
                raw_room = entity_mod.payload_number(data.get("upper_floor_temperature" if two_zone else "indoor_temperature"))
                if raw_room is None:
                    return None, None
                floor = float(floors[0])
                return round(floor, 2), round(floor - float(raw_room), 2)

            def _safe_outdoor(data: Any) -> float | None:
                if data.get("plan_stale"):
                    return None
                horizon = plan_rows.horizon_of(data)
                stamps = horizon.get("t") or []
                outdoors = horizon.get("outdoor") or []
                now = dt_util.utcnow()
                for i, (first, following) in enumerate(zip(stamps, stamps[1:])):
                    if i >= len(outdoors):
                        return None
                    start = dt_util.parse_datetime(str(first))
                    end = dt_util.parse_datetime(str(following))
                    if start is None or end is None:
                        continue
                    if dt_util.as_utc(start) <= now < dt_util.as_utc(end):
                        return const.finite_float(outdoors[i])
                return None

            def _safe_channels(action: Any) -> tuple[bool, bool]:
                action = action or {}
                space = entity_mod.payload_number(action.get("power")) or 0.0
                dhw = entity_mod.payload_number(action.get("dhw_power")) or 0.0
                runs = [entity_mod._switched_on(action)]
                return entity_mod.channel_heating_steps([float(space)], runs=runs)[0], entity_mod.channel_heating_steps([float(dhw)], runs=runs)[0]

            def _safe_switched(action: Any) -> bool:
                pn = entity_mod.payload_number(action.get("power_normalized"))
                return (pn is not None and float(pn) > 0.1) or bool(action.get("heat_pump_on"))

            patchers = [
                mock.patch.object(binary_sensor.MoldFloorBreachBinarySensor, "_floor", _safe_floor),
                mock.patch.object(binary_sensor.MoldFloorBreachBinarySensor, "_plan_outdoor_now", staticmethod(_safe_outdoor)),
                mock.patch.object(entity_mod, "action_heating_channels", _safe_channels),
                mock.patch.object(entity_mod, "_switched_on", _safe_switched),
            ]
            for p in patchers:
                p.start()

        t0 = golden.START.replace(tzinfo=timezone.utc)
        cfg = {
            "tibber_token": "x",
            "weather_entity": "weather.home",
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_MOLD_GUARD_ENABLED: True,
        }
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.4", last_updated=t0))
        entry = FakeEntry(data=cfg)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        now = dt_util.utcnow()
        coord.data["plan_stale"] = False
        coord.data["horizon"] = {"t": [now.isoformat(), (now + timedelta(hours=1)).isoformat()], "outdoor": [-10.0, -10.0]}
        coord.data["reading_ok"] = {**coord.data["reading_ok"], "upper_floor_temperature": True}
        coord._mold_floor_series = lambda arr: np.array([18.5])
        mb = binary_sensor.MoldFloorBreachBinarySensor(coord, entry)

        defects = 0
        notes: list[str] = []

        # 1. bool indoor_temperature -> False alert as 1.0 C
        coord.data["indoor_temperature"] = True
        got = mb.is_on
        notes.append(f"mold_bool:is_on={got!r}")
        if got:
            defects += 1

        # 2. str indoor_temperature -> ValueError
        coord.data["indoor_temperature"] = "bad"
        try:
            mb.is_on
            notes.append("mold_str:ok")
        except ValueError:
            notes.append("mold_str:ValueError")
            defects += 1

        # 3. None indoor_temperature -> TypeError
        coord.data["indoor_temperature"] = None
        try:
            mb.is_on
            notes.append("mold_none:ok")
        except TypeError:
            notes.append("mold_none:TypeError")
            defects += 1

        # 4. Short horizon outdoor array -> IndexError
        coord.data["indoor_temperature"] = 15.0
        coord.data["horizon"] = {"t": [now.isoformat(), (now + timedelta(hours=1)).isoformat()], "outdoor": []}
        try:
            mb.is_on
            notes.append("mold_short_outdoor:ok")
        except IndexError:
            notes.append("mold_short_outdoor:IndexError")
            defects += 1

        # 5. entity.action_heating_channels accepts bool power=True as 1.0 kW
        ch = entity_mod.action_heating_channels({"power": True, "dhw_power": 0.0, "heat_pump_on": True})
        notes.append(f"action_channels_bool_power:{ch!r}")
        if ch[0]:
            defects += 1

        # 6. entity._switched_on accepts bool power_normalized=True as 1.0 > 0.1
        sw = entity_mod._switched_on({"power_normalized": True, "heat_pump_on": False})
        notes.append(f"switched_on_bool_pnorm:{sw!r}")
        if sw:
            defects += 1

        return defects, notes
    finally:
        for p in patchers:
            p.stop()
        dt_util.freeze(None)
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", choices=("guard_casts",), default=None)
    args = parser.parse_args()
    tp0, tt0, ru0 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    defects, notes = _measure(args.perturb == "guard_casts")
    tp1, tt1, ru1 = time.process_time(), time.thread_time(), resource.getrusage(resource.RUSAGE_SELF)
    for n in notes:
        print(f"CASE {n}")
    print(f"RESULT raw_float_and_bounds_defects={defects} count")
    print(f"RESULT thread_factor={(tp1 - tp0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, ru1.ru_majflt - ru0.ru_majflt)} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
