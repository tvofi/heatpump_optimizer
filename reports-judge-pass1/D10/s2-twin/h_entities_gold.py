"""D10-s2-74 / Gold entity metadata harness (devices, categories, device classes, disabled-by-default, translations, icons, README).

Metric: counts discrepancies across README sensor table/header/no-DHW disabled count, plus Gold entity metadata invariants across all 92 entities.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py
Perturb: --perturb=fix-readme (for D10-s2-74) | --perturb=enable-dhw-switches (proves runtime hook on switch.BoostDhwSwitch/BlockDhwSwitch)
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  runtime_full_entities=92 count (exact)
  runtime_min_entities=84 count (exact)
  readme_sensor_header=62 count (exact)
  sensor_header_delta=6 count (exact)
  missing_sensor_table_rows=3 count (exact)
  min_disabled_runtime=28 count (exact)
  dhw_disabled_runtime=20 count (exact)
  no_dhw_extra_disabled_delta=2 count (exact)
  missing_repair_notices=1 count (exact)
  temp_delta_sensors=4 count (exact)
  non_deviceinfo_entities=0 count (exact)
  icon_internal_errors=0 count (exact)
  translation_parity_errors=0 count (exact)
Machine: linux x86_64 shared cloud container (counts are contention-immune).
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import json
import pathlib
import re
import resource
import sys
import time
from unittest.mock import patch

import yaml

ROOT = pathlib.Path("custom_components/heatpump_optimizer")
sys.path.insert(0, os.getcwd())
sys.path.insert(0, "tests")

import golden  # noqa: E402
from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.helpers.device_registry import DeviceInfo  # noqa: E402

from custom_components.heatpump_optimizer import (  # noqa: E402
    binary_sensor,
    button,
    climate,
    const,
    coordinator as coord_mod,
    datetime as dt_plat,
    sensor,
    switch,
)

PLATFORMS = (
    ("sensor", sensor),
    ("binary_sensor", binary_sensor),
    ("button", button),
    ("climate", climate),
    ("switch", switch),
    ("datetime", dt_plat),
)


def _enabled_default(ent: object) -> bool:
    prop = getattr(type(ent), "entity_registry_enabled_default", None)
    if isinstance(prop, property) and prop.fget is not None:
        return bool(prop.fget(ent))
    if hasattr(ent, "_attr_entity_registry_enabled_default"):
        return bool(getattr(ent, "_attr_entity_registry_enabled_default"))
    return True


async def _collect(cfg: dict[str, object]) -> list[tuple[str, object]]:
    hass = FakeHass()
    entry = FakeEntry(data=cfg, options={}, entry_id="audit_e1")
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    out: list[tuple[str, object]] = []
    for pname, mod in PLATFORMS:
        added: list[object] = []
        await mod.async_setup_entry(hass, entry, added.extend)
        out.extend((pname, e) for e in added)
    return out


def _check_icons_and_translations(strings: dict, icons: dict) -> tuple[int, int]:
    icon_errs = 0
    for plat, ents in icons.get("entity", {}).items():
        for key, spec in ents.items():
            default = spec.get("default")
            if default and not default.startswith("mdi:"):
                icon_errs += 1
            for st, ic in spec.get("state", {}).items():
                if ic == default or not ic.startswith("mdi:"):
                    icon_errs += 1
            rng = spec.get("range", {})
            if rng:
                nums = [float(k) for k in rng]
                if nums != sorted(nums):
                    icon_errs += 1
    svcs = yaml.safe_load((ROOT / "services.yaml").read_text()) or {}
    if set(svcs) != set(icons.get("services", {})):
        icon_errs += len(set(svcs) ^ set(icons.get("services", {})))

    tr_errs = 0
    for lf in sorted((ROOT / "translations").glob("*.json")):
        t = json.loads(lf.read_text())
        if t.get("device") is None or "heat_pump_optimizer" not in t.get("device", {}):
            tr_errs += 1
        for plat, ents in strings.get("entity", {}).items():
            for ek, ev in ents.items():
                if ek not in t.get("entity", {}).get(plat, {}):
                    tr_errs += 1
                for st in ev.get("state", {}):
                    if st not in t.get("entity", {}).get(plat, {}).get(ek, {}).get("state", {}):
                        tr_errs += 1
    return icon_errs, tr_errs


async def _run(perturb: str) -> dict[str, int]:
    strings = json.loads((ROOT / "strings.json").read_text())
    icons = json.loads((ROOT / "icons.json").read_text())
    readme = pathlib.Path("README.md").read_text()

    min_cfg = {
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
        const.CONF_TIBBER_TOKEN: "dummy-token-12345",
    }
    dhw_cfg = {**min_cfg, const.CONF_DHW_ENABLED: True}
    full_cfg = dict(golden.coordinator_scenarios()["coord_all_features"])
    full_cfg.update({
        const.CONF_HYBRID_SOURCE_ENABLED: True,
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1", "sensor.room2"],
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_temp",
        const.CONF_ECL110_STATE_TOPIC: "ecl/state",
        const.CONF_ECL110_COMMAND_TOPIC: "ecl/cmd",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_temp",
        const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf_temp",
        const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.ret_temp",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.low_temp",
        const.CONF_UPPER_EMITTER: const.EMITTER_FLOOR,
        const.CONF_LOWER_EMITTER: const.EMITTER_FLOOR,
        const.CONF_UPPER_FLOOR_THERMAL_MASS: 10.0,
        const.CONF_LOWER_FLOOR_THERMAL_MASS: 10.0,
        const.CONF_UPPER_FLOOR_HEAT_LOSS: 100.0,
        const.CONF_LOWER_FLOOR_HEAT_LOSS: 100.0,
        const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
        const.CONF_SOLAR_RADIATION_ENTITY: "sensor.solar_rad",
        "pump_duty_mode": "observe",
    })

    if perturb == "enable-dhw-switches":
        with (
            patch.object(switch.BoostDhwSwitch, "entity_registry_enabled_default", property(lambda _s: True)),
            patch.object(switch.BlockDhwSwitch, "entity_registry_enabled_default", property(lambda _s: True)),
        ):
            min_ents = await _collect(min_cfg)
            dhw_ents = await _collect(dhw_cfg)
            full_ents = await _collect(full_cfg)
            min_disabled = sum(1 for _p, e in min_ents if not _enabled_default(e))
            dhw_disabled = sum(1 for _p, e in dhw_ents if not _enabled_default(e))
    else:
        min_ents = await _collect(min_cfg)
        dhw_ents = await _collect(dhw_cfg)
        full_ents = await _collect(full_cfg)
        min_disabled = sum(1 for _p, e in min_ents if not _enabled_default(e))
        dhw_disabled = sum(1 for _p, e in dhw_ents if not _enabled_default(e))
    actual_extra_no_dhw = min_disabled - dhw_disabled

    if perturb == "fix-readme":
        readme = readme.replace("### Sensors (62 total)", "### Sensors (68 total)", 1)
        readme = re.sub(r"six\s+more\s+are\s+disabled\s+by\s+default\s+too", "eight more are disabled by default too", readme, count=1)
        readme = readme.replace(
            "| Model Restart Advisor |",
            "| Room Average Temperature | | | |\n| Room Temperature Spread | | | |\n| Room Separability | | | |\n| Slab Temperature, Upper Floor (Estimated) | | | |\n| Pump Duty Step | | | |\n| Model Restart Advisor |",
            1,
        )

    m_hdr = re.search(r"### Sensors \((\d+) total\)", readme)
    hdr_num = int(m_hdr.group(1)) if m_hdr else 0
    total_sensors = sum(1 for p, _e in full_ents if p == "sensor")
    word_map = {"six": 6, "seven": 7, "eight": 8}
    m_nodhw = re.search(r"(\w+)\s+more\s+are\s+disabled\s+by\s+default\s+too", readme)
    claimed_extra = word_map.get(m_nodhw.group(1).lower(), 0) if m_nodhw else 0

    # Check sensor tables (including conditional hybrid table) for every sensor name
    ent_sec = readme.split("## Entities", 1)[1].split("\n## ", 1)[0]
    table_lines = "\n".join(line for line in ent_sec.splitlines() if line.startswith("| "))
    missing_rows = 0
    for key, spec in strings["entity"]["sensor"].items():
        if spec["name"] not in table_lines:
            missing_rows += 1

    # Check repair notices in README vs strings.json issues
    rep_sec = readme.split("### Repair notices", 1)[1].split("\n## ", 1)[0]
    missing_repairs = 0
    for key, spec in strings["issues"].items():
        title = spec["title"]
        stem = re.split(r"\{[a-zA-Z0-9_]+\}", title)[0].strip()
        if title not in rep_sec and (len(stem) < 10 or stem not in rep_sec):
            missing_repairs += 1

    non_di = sum(1 for _p, e in full_ents if not isinstance(e.device_info, DeviceInfo))
    temp_delta = sum(
        1 for _p, e in full_ents
        if getattr(e, "device_class", None) is not None and "temperature_delta" in str(getattr(e, "device_class", ""))
    )
    missing_hen = sum(1 for _p, e in full_ents if not getattr(e, "_attr_has_entity_name", False))
    missing_uid = sum(1 for _p, e in full_ents if not getattr(e, "_attr_unique_id", None))
    icon_errs, tr_errs = _check_icons_and_translations(strings, icons)
    id_sets = len({frozenset(e.device_info["identifiers"]) for _p, e in full_ents})

    return {
        "runtime_full_entities": len(full_ents),
        "runtime_min_entities": len(min_ents),
        "runtime_total_sensors": total_sensors,
        "readme_sensor_header": hdr_num,
        "sensor_header_delta": total_sensors - hdr_num,
        "missing_sensor_table_rows": missing_rows,
        "min_disabled_runtime": min_disabled,
        "dhw_disabled_runtime": dhw_disabled,
        "no_dhw_extra_disabled_delta": actual_extra_no_dhw - claimed_extra,
        "missing_repair_notices": missing_repairs,
        "temp_delta_sensors": temp_delta,
        "non_deviceinfo_entities": non_di,
        "unique_device_id_sets": id_sets,
        "missing_has_entity_name": missing_hen,
        "missing_unique_id": missing_uid,
        "icon_internal_errors": icon_errs,
        "translation_parity_errors": tr_errs,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=["none", "fix-readme", "enable-dhw-switches"], default="none")
    args = ap.parse_args()

    res = asyncio.run(_run(args.perturb))
    for k, v in res.items():
        print(f"RESULT {k}={v} count")
    t_cpu = time.thread_time()
    p_cpu = time.process_time()
    tf = (p_cpu / t_cpu) if t_cpu > 0 else 1.0
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
