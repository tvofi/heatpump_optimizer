#!/usr/bin/env python3
"""What each created entity of README.md's tables publishes about itself on a default install.

Metric: entities whose category is diagnostic, whose registry default is off, that keep attributes out of the recorder; per-entry store files.
Hooks heatpump_optimizer.<platform>:async_setup_entry and heatpump_optimizer.store_schema:DOMAINS.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/entity_rows.py [--perturb]
--perturb marks Optimization Status as non-diagnostic in memory: entities_diagnostic falls by one.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, json, sys, time
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeCoordinator, FakeEntry, FakeHass
from heatpump_optimizer import debugger, sensor
from heatpump_optimizer.store_schema import DOMAINS

names = json.load(open("custom_components/heatpump_optimizer/translations/en.json"))["entity"]
if "--perturb" in sys.argv:
    sensor.OptimizationStatusSensor._attr_entity_category = None
t0, c0 = time.process_time(), time.thread_time()
diag = off = unrec = total = 0
for plat in ("sensor", "binary_sensor", "button", "climate", "switch", "datetime"):
    entry, added = FakeEntry(), []
    entry.runtime_data = FakeCoordinator({"mode": "auto"})
    asyncio.run(importlib.import_module(f"heatpump_optimizer.{plat}").async_setup_entry(FakeHass(), entry, lambda e, *a, **k: added.extend(e)))
    for e in added:
        get = lambda a, d=None: getattr(e, a, d)
        key = get("_attr_translation_key") or get("translation_key")
        cat = str(get("_attr_entity_category") or get("entity_category") or "")
        on = get("_attr_entity_registry_enabled_default")
        on = get("entity_registry_enabled_default", True) if on is None else on
        rec = sorted(get("_unrecorded_attributes") or ())
        try:
            avail = bool(e.available)
        except Exception as err:
            avail = type(err).__name__
        try:
            val = e.native_value if plat == "sensor" else e.is_on if plat in ("binary_sensor", "switch") else None
        except Exception as err:
            val = type(err).__name__
        total += 1; diag += "diagnostic" in cat.lower(); off += not on; unrec += bool(rec)
        print("ENT", plat, (names[plat].get(key) or {}).get("name", key), type(e).__name__, cat.split(".")[-1] or "-", "on" if on else "off",
              str(get("_attr_device_class") or "-").split(".")[-1], str(get("_attr_state_class") or "-").split(".")[-1], f"avail={avail}", f"val={str(val)[:24]}", ",".join(rec)[:110], sep="\t")
per_entry = debugger.store_keys("x")
print(f"RESULT entities={total} count\nRESULT entities_diagnostic={diag} count\nRESULT entities_off={off} count\nRESULT entities_unrecorded={unrec} count")
print(f"RESULT store_domains={len(DOMAINS)} count\nRESULT store_keys_excluding_debug={len(per_entry)} count")
print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.2f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")) + " count")
