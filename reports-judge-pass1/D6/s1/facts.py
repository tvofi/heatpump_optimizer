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
            on = getattr(e, "_attr_entity_registry_enabled_default", None)
            if on is None:
                on = getattr(e, "entity_registry_enabled_default", True)
            rows.append((nm, unit, True if on is None else bool(on),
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


def readme_tables(ents):
    """(entity, attribute, README, runtime) for every entity-table row that differs, and the disabled-by-default list."""
    import re
    text = open("README.md").read()
    part = text.split("\n## Entities")[1].split("\n### Conditional hybrid entities")[0]
    doc = {}
    for l in part.splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if l.startswith("| ") and len(c) >= 2 and c[0] not in ("Sensor", "Binary sensor", "Button", "Entity"):
            doc[c[0]] = c[1]
    run = {r[0]: (p, r) for p, rows in ents.items() for r in rows}
    bad = [(n, "missing from README", "", "") for n in run if n not in doc] + [(n, "not created", "", "") for n in doc if n not in run]
    for n, u in doc.items():
        if n in run and run[n][0] == "sensor":
            unit = (run[n][1][1] or "—").replace("SEK", "CUR")
            if u != unit:
                bad.append((n, "unit", u, unit))
    listed = re.split(r",\s*|\s+and\s+", re.sub(r"\s+", " ", part.split("\nDisabled by default:")[1].split(".\n")[0]).strip())
    no_probe = {r[0] for p in ("sensor", "binary_sensor") for r in ents[p] if not r[2]}
    dhw = {"DHW Cost (lifetime)", "DHW Energy (lifetime)", "DHW Heating Cost (next 24 h)", "DHW Heating Schedule", "DHW Setpoint Advisor", "Plan DHW Heating (next 24 h)"}
    bad += [(n, "disabled-by-default list", "listed" if n in listed else "absent", "disabled" if n in no_probe else "enabled")
            for n in sorted(set(listed) ^ (no_probe - dhw))]
    return doc, listed, bad


if __name__ == "__main__":
    for plat, rows in entities().items():
        for r in rows:
            print("ENT", plat, *r, sep="\t")
        print(f"RESULT {plat}_entities={len(rows)} count")
    doc, listed, bad = readme_tables(entities())
    for b in bad:
        print("DIFF", *b, sep="\t")
    print(f"RESULT readme_entity_rows={len(doc)} count\nRESULT readme_disabled_listed={len(listed)} count\nRESULT readme_entity_differences={len(bad)} count")
    f = fields()
    for r in f:
        print("FIELD", *r, sep="\t")
    print(f"RESULT option_pages={len(cf._OPTION_PAGES)} count\nRESULT option_fields={len(f)} count")
