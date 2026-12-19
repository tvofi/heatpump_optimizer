"""Shared enumerator for the g3_* D10 entity-rule harnesses (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674).

Enumerates EVERY entity the integration creates at the maximal feature
configuration: tests/golden.py coord_all_features + a room list + pump duty
observe + hybrid source enabled + two-zone masses + grid-fee rules, through a
real HeatPumpOptimizerCoordinator that completed one input-read cycle (the
tests/entities.py:_honest_coordinator recipe), and every platform in
const.PLATFORMS driven through its real async_setup_entry (the
tests/entities.py:collect recipe, copied because entities.py runs at import).

Run alone it is the enumerator: one line per entity, `<platform>:<translation_key>`.
    cd <repo> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g3_enum.py
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import importlib
import sys
import time
import json
from pathlib import Path

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

BASELINE = "20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674"
ROOT = Path("custom_components/heatpump_optimizer")


def max_config() -> dict:
    import golden
    from heatpump_optimizer import const
    cfg = dict(golden.coordinator_scenarios()["coord_all_features"])
    cfg.update(golden.coordinator_scenarios()["coord_two_zone"])
    cfg.update({k: v for k, v in golden.coordinator_scenarios()["coord_grid_fee"].items()})
    cfg.update(golden.coordinator_scenarios()["coord_dhw"])
    cfg["dhw_tank_volume"] = 200.0
    cfg.update({
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room_a", "sensor.room_b"],
        const.CONF_PUMP_DUTY_MODE: "observe",
        "hybrid_source_enabled": True,
        "pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.3,
        "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0,
        "away_enabled": True,
    })
    return cfg


def build_coordinator(cfg=None):
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    hass = FakeHass()
    for eid, st in (("sensor.indoor", "21.4"), ("sensor.outdoor", "-3.0"),
                    ("sensor.room_a", "20.5"), ("sensor.room_b", "21.0")):
        hass.states.set(eid, FakeState(st))
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg or max_config()))
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, coord


def collect_all(coord=None):
    """[(platform, entity)] for every platform's real async_setup_entry."""
    from heatpump_optimizer import const
    if coord is None:
        _, coord = build_coordinator()
    out = []
    for platform in const.PLATFORMS:
        mod = importlib.import_module(f"heatpump_optimizer.{platform}")
        hass = FakeHass()
        entry = FakeEntry(data=dict(coord.config_entry.data) if hasattr(coord, "config_entry") else {})
        entry.runtime_data = coord
        added = []

        def add(entities, *_a, **_k):
            for e in entities:
                e.hass = hass
            added.extend(entities)

        asyncio.run(mod.async_setup_entry(hass, entry, add))
        out.extend((platform, e) for e in added)
    return out


def prop(entity, name, default=None):
    """Read what HA reads: the property if the class has one, else _attr_."""
    try:
        return getattr(entity, name)
    except AttributeError:
        return getattr(entity, f"_attr_{name}", default)
    except Exception as exc:  # property raising on a cold payload
        return getattr(entity, f"_attr_{name}", default)


def tkey(entity):
    return getattr(entity, "_attr_translation_key", None)


def catalogues():
    cats = {"strings.json": json.loads((ROOT / "strings.json").read_text())}
    for p in sorted((ROOT / "translations").glob("*.json")):
        cats[f"translations/{p.name}"] = json.loads(p.read_text())
    return cats


def icons():
    return json.loads((ROOT / "icons.json").read_text())


def header(doc: str):
    print(doc.strip())
    print(f"baseline={BASELINE}")


def footer():
    pc, tc = time.process_time(), time.thread_time()
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    ents = collect_all()
    for p, e in ents:
        print(f"{p}:{tkey(e)}")
    print(f"RESULT entities={len(ents)}", file=sys.stderr)
