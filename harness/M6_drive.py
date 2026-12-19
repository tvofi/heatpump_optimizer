#!/usr/bin/env python3
# M6_drive.py -- a short production driver for M6_sentinel.py: one real coordinator input cycle,
# every platform's async_setup_entry (sensor, binary_sensor, button, climate, switch, datetime),
# the climate entity's properties read, the options flow's init step, and the package
# __init__.async_setup_entry path is NOT run (needs a real HA). Prints the entity count it added.
# Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_sentinel.py [--perturb] /home/user/out/harness/M6_drive.py
# (run from the repository root; it imports tests/harness.py)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path("tests").resolve()))
sys.path.insert(0, str(Path("custom_components").resolve()))
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

P = "heatpump_optimizer"
const = importlib.import_module(f"{P}.const")
coordmod = importlib.import_module(f"{P}.coordinator")

hass = FakeHass()
hass.states.set("sensor.indoor", FakeState("21.4"))
hass.states.set("sensor.outdoor", FakeState("-3.0"))
config = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
          const.CONF_DHW_TANK_VOLUME: 180.0}
entry = FakeEntry(data=config)
coord = coordmod.HeatPumpOptimizerCoordinator(hass, entry)
asyncio.run(coord._update_current_state())
coord.data = coord._build_data_dict()
entry.runtime_data = coord
added = []


def add_entities(entities, *a, **k):
    for e in entities:
        e.hass = hass
    added.extend(entities)


for plat in ("sensor", "binary_sensor", "button", "climate", "switch", "datetime"):
    mod = importlib.import_module(f"{P}.{plat}")
    try:
        asyncio.run(mod.async_setup_entry(hass, entry, add_entities))
    except Exception as e:  # noqa: BLE001
        print(f"platform {plat}: {type(e).__name__}: {e}")
for e in added:
    for attr in ("native_value", "extra_state_attributes", "hvac_mode", "available", "device_info"):
        try:
            getattr(e, attr, None)
        except Exception:  # noqa: BLE001
            pass
cf = importlib.import_module(f"{P}.config_flow")
try:
    flow = cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    asyncio.run(flow.async_step_init(None))
except Exception as e:  # noqa: BLE001
    print(f"options flow: {type(e).__name__}: {e}")
print(f"RESULT entities_added={len(added)} count")
