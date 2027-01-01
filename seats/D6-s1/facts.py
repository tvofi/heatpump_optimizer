#!/usr/bin/env python3
"""Runtime facts that decide README.md and docs/configuration.md rows.

Metric: entities created by async_setup_entry per platform, and every options-page field with its rendered default and range.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/facts.py
Expected: RESULT lines for baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, exact. Machine: cloud box B1, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, json, sys
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeCoordinator, FakeEntry, FakeHass
from heatpump_optimizer import config_flow as cf

names = json.load(open("custom_components/heatpump_optimizer/translations/en.json"))


def entities():
    out = {}
    for plat in ("sensor", "binary_sensor", "button", "climate", "switch", "datetime"):
        mod = importlib.import_module(f"heatpump_optimizer.{plat}")
        entry, added = FakeEntry(), []
        entry.runtime_data = FakeCoordinator({"mode": "auto"})
        asyncio.run(mod.async_setup_entry(FakeHass(), entry, lambda e, *a, **k: added.extend(e)))
        rows = []
        for e in added:
            key = getattr(e, "_attr_translation_key", None) or getattr(e, "translation_key", None)
            nm = (names["entity"].get(plat, {}).get(key) or {}).get("name", key)
            try:
                unit = e.native_unit_of_measurement
            except Exception:
                unit = None
            rows.append((nm, unit, getattr(e, "entity_registry_enabled_default", None),
                         str(getattr(e, "entity_category", None))))
        out[plat] = rows
    return out


def fields():
    hass = FakeHass()
    rows = []
    for page in cf._OPTION_PAGES:
        schema = cf._page_schema(page.step, {}, hass)
        for sec, m, w in cf.settings_index._fields(schema):
            d = getattr(m, "default", None)
            d = d() if callable(d) else None
            sug = (getattr(m, "description", None) or {}).get("suggested_value")
            c = getattr(w, "config", {}) or {}
            rows.append((page.step, sec, str(m), d, sug, c.get("min"), c.get("max"), c.get("step"), c.get("unit_of_measurement")))
    return rows


if __name__ == "__main__":
    for plat, rows in entities().items():
        for r in rows:
            print("ENT", plat, *r, sep="\t")
        print(f"RESULT {plat}_entities={len(rows)} count")
    f = fields()
    for r in f:
        print("FIELD", *r, sep="\t")
    print(f"RESULT option_pages={len(cf._OPTION_PAGES)} count\nRESULT option_fields={len(f)} count")
