"""D10-s2 entity census: Gold rules devices, entity-category, entity-device-class,
entity-disabled-by-default, entity-translations, icon-translations.

Metric: per entity the real async_setup_entry registers (six platforms, all
coordinator scenarios merged), the metadata Home Assistant would register.
Run:  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
      dev/audit/rounds/round13/D10/s2/entity_census.py [--table]
Expected: see REPORT.md, exact counts.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64, 4 CPU.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, json, re, sys, time
from pathlib import Path
sys.path[:0] = ["tests", "custom_components"]
P0, T0 = time.process_time(), time.thread_time()
import golden
from harness import FakeEntry, FakeHass, FakeState
import heatpump_optimizer as integration
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.util import dt as dt_util

ROOT = Path("custom_components/heatpump_optimizer")


def merged_config():
    cfg = {}
    for c in golden.coordinator_scenarios().values():
        cfg.update(c)
    return cfg


def attr(e, name, default=None):
    v = getattr(e, name, None)
    if v is None:
        v = getattr(e, "_attr_" + name, None)
    return default if v is None else v


def val(v):
    return getattr(v, "value", v)


def census(extra=None):
    hass = FakeHass()
    cfg = merged_config() | {"indoor_temp_entity": "sensor.indoor",
                             "outdoor_temp_entity": "sensor.outdoor"} | (extra or {})
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    entry = FakeEntry(data=cfg)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    entry.runtime_data = coord
    rows = []
    for platform in integration.PLATFORM_LIST:
        mod = importlib.import_module(f"heatpump_optimizer.{val(platform)}")
        added = []
        asyncio.run(mod.async_setup_entry(hass, entry, lambda es, *a, **k: added.extend(es)))
        for e in added:
            e.hass = hass
            enabled = getattr(e, "entity_registry_enabled_default", None)
            if enabled is None:
                enabled = getattr(e, "_attr_entity_registry_enabled_default", True)
            try:
                value = val(getattr(e, "native_value", None))
            except Exception as err:  # reported, never hidden
                value = f"!{type(err).__name__}"
            rows.append(dict(
                platform=val(platform), cls=type(e).__name__,
                key=attr(e, "translation_key"), uid=attr(e, "unique_id"),
                category=val(attr(e, "entity_category")),
                device_class=val(attr(e, "device_class")),
                state_class=val(attr(e, "state_class")),
                unit=str(attr(e, "native_unit_of_measurement", "")),
                enabled=bool(enabled), icon=attr(e, "icon"),
                has_name=attr(e, "has_entity_name"),
                device=attr(e, "device_info"), value=str(value)[:28]))
    return rows


#: The options that register the eight conditional entities.
CONDITIONAL = {"room_temperature_entities": ["sensor.indoor", "sensor.outdoor"], "pump_duty_mode": "observe",
               "hybrid_source_enabled": True, "two_zone_enabled": True, "two_floors": True,
               "upper_floor_emitter": "floor", "lower_floor_emitter": "floor"}


def main():
    base = census()
    rows = census(CONDITIONAL)
    print(f"RESULT entities_default={len(base)} count")
    print(f"RESULT disabled_default={sum(not r['enabled'] for r in base)} count")
    strings = json.loads((ROOT / "strings.json").read_text())["entity"]
    icons = json.loads((ROOT / "icons.json").read_text())["entity"]
    langs = {p.stem: json.loads(p.read_text())["entity"]
             for p in sorted((ROOT / "translations").glob("*.json"))}
    if "--table" in sys.argv:
        for r in rows:
            print("|".join(str(r[k]) for k in ("platform", "key", "category", "device_class",
                  "state_class", "unit", "enabled", "value")),
                  "ICON" if r["key"] in icons.get(r["platform"], {}) else "-")
    ents = {(r["platform"], r["key"]) for r in rows}
    out = {
        "entities": len(rows),
        "unique_ids": len({(r["platform"], r["uid"]) for r in rows}),
        "no_device_info": sum(not r["device"] for r in rows),
        "distinct_device_ids": len({str(r["device"].get("identifiers")) for r in rows if r["device"]}),
        "no_translation_key": sum(r["key"] is None for r in rows),
        "untranslated_strings": sum("name" not in strings.get(p, {}).get(k, {}) for p, k in ents),
        "attr_icon_pins": sum(r["icon"] is not None for r in rows),
        "no_icon_and_no_device_class": sum(r["key"] not in icons.get(r["platform"], {})
                                           and not r["device_class"] and r["platform"] != "climate" for r in rows),
        "icon_rows_without_entity": sum((p, k) not in ents for p, ks in icons.items() for k in ks),
        "string_rows_without_entity": sum((p, k) not in ents for p, ks in strings.items() for k in ks),
        "disabled_by_default": sum(not r["enabled"] for r in rows),
        "diagnostic": sum(r["category"] == "diagnostic" for r in rows),
        "config": sum(r["category"] == "config" for r in rows),
        "value_errors": sum(r["value"].startswith("!") for r in rows),
    }
    for lang, d in langs.items():
        out[f"untranslated_{lang}"] = sum(not d.get(p, {}).get(k, {}).get("name") for p, k in ents)
    for k, v in out.items():
        print(f"RESULT {k}={v} count")
    d = next(r["device"] for r in rows if r["device"])
    print("RESULT device_fields=" + ",".join(sorted(d)) + " names")
    print("orphans:", sorted(f"{p}.{k}" for p, ks in {**icons}.items() for k in ks if (p, k) not in ents),
          sorted(f"{p}.{k}" for p, ks in strings.items() for k in ks if (p, k) not in ents))
    cpu, thr = time.process_time() - P0, time.thread_time() - T0
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=" + re.search(r"pswpin (\d+)", Path("/proc/vmstat").read_text())[1] + " count")


if __name__ == "__main__":
    main()
