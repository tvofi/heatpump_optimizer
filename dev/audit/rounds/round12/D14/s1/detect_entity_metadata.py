#!/usr/bin/env python3
"""D14-s1 detector for N-entity-metadata.

Metric: count of shipped entities whose (device_class, state_class,
native_unit_of_measurement) combination violates Home Assistant invariants
(e.g. MONETARY with MEASUREMENT, POWER with Wh, ENERGY with kW, TEMPERATURE with %).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_entity_metadata.py
Expected: metadata_violations=0 on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import asyncio

from custom_components.heatpump_optimizer import const, sensor
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from tests.harness import FakeEntry, FakeHass, FakeState

_BAD_RULES = [
    ("monetary", "measurement", None, "MONETARY requires TOTAL, not MEASUREMENT"),
    ("power", None, {"kWh", "Wh", "MWh"}, "POWER cannot use energy unit"),
    ("energy", None, {"kW", "W", "MW"}, "ENERGY cannot use power unit"),
    ("temperature", None, {"%", "kW", "kWh"}, "TEMPERATURE cannot use non-temp unit"),
    ("duration", None, {"°C", "kW", "kWh", "%"}, "DURATION cannot use non-time unit"),
]


def _check_entity(ent) -> str | None:
    dc = str(getattr(ent, "device_class", None) or "").lower().split(".")[-1]
    sc = str(getattr(ent, "state_class", None) or "").lower().split(".")[-1]
    unit = getattr(ent, "native_unit_of_measurement", None)
    for bad_dc, bad_sc, bad_units, msg in _BAD_RULES:
        if dc != bad_dc:
            continue
        if bad_sc is not None and sc == bad_sc:
            return msg
        if bad_units is not None and unit in bad_units:
            return f"{msg} ({unit!r})"
    return None


async def _collect_sensors(*, perturb: bool) -> tuple[int, list[str]]:
    hass = FakeHass()
    hass.config.currency = "SEK"
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    entry = FakeEntry(
        data={
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        },
        entry_id="d14_meta_probe",
    )
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    added: list = []
    await sensor.async_setup_entry(hass, entry, added.extend)
    if perturb and added:
        added[0]._attr_device_class = "monetary"
        added[0]._attr_state_class = "measurement"
    violations: list[str] = []
    for ent in added:
        ent.hass = hass
        err = _check_entity(ent)
        if err:
            violations.append(f"{type(ent).__name__}: {err}")
    return len(added), violations


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Set MONETARY+MEASUREMENT on one sensor in memory")
    ap.add_argument("--clean", action="store_true", help="Check a clean synthetic entity tuple")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        class _E:
            device_class = "monetary" if args.perturb else "temperature"
            state_class = "measurement"
            native_unit_of_measurement = "°C"
        v = _check_entity(_E())
        m = meter.finish()
        _common.emit_results([("entities_checked", 1, "count"), ("metadata_violations", int(v is not None), "count")], m)
        return 0

    checked, violations = asyncio.run(_collect_sensors(perturb=args.perturb))
    for v in violations:
        print(f"VIOLATION {v}")

    m = meter.finish()
    _common.emit_results([
        ("entities_checked", checked, "count"),
        ("metadata_violations", len(violations), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
