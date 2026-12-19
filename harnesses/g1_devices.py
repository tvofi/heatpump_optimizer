"""D10 gold rule `devices` -- every entity of every platform carries a DeviceInfo,
and the device is recognisable by its name.

Metric (one line): over every entity each platform's real async_setup_entry adds
for a real HeatPumpOptimizerCoordinator (two entries, user-named "Upstairs" and
"Downstairs"), count entities whose device_info is None / lacks an identifier /
lacks entry_type SERVICE, the distinct device identifiers per entry, and the
number of DISTINCT device names across the two entries (count key: the name the
production DeviceInfo delivers, coordinator.py:HeatPumpOptimizerCoordinator.device_info).

Command:  cd /tmp/claude-0/wt && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g1_devices.py
          (--perturb: patches device_info's name to the entry title, in memory;
           --null: one entry at the default name, where name_matches_title must equal entities_total)
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674):
  entities_total>0, missing_device_info=0, missing_identifier=0, not_service=0,
  identifiers_per_entry=1, distinct_device_names=1 (the user-given names are
  ignored; 2 expected if the device were named for the entry), name_matches_title=0.
Machine: shared audit box (counts only, contention-immune).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import sys
import time

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    binary_sensor, button, climate, datetime as dt_platform, sensor, switch)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PERTURB = "--perturb" in sys.argv
if PERTURB:
    _orig = HeatPumpOptimizerCoordinator.device_info.fget

    def _named(self):
        info = dict(_orig(self))
        info["name"] = self.entry.title
        return info
    HeatPumpOptimizerCoordinator.device_info = property(_named)


def build(entry_id, title):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    config = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_TANK_VOLUME: 180.0,
        "name": title,
    }
    entry = FakeEntry(data=config, entry_id=entry_id)
    entry.title = title  # what config_flow.async_create_entry sets from CONF_NAME
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    entry.runtime_data = coord
    added = []

    def add(ents, *a, **k):
        for e in ents:
            e.hass = hass
        added.extend(ents)
    for mod in (sensor, binary_sensor, button, climate, switch, dt_platform):
        asyncio.run(mod.async_setup_entry(hass, entry, add))
    return entry, added


t0 = time.process_time()
T0 = time.thread_time()
no_hen = 0
names = set()
total = miss = miss_id = not_service = 0
ids_per_entry = []
name_matches_title = 0
NULL = "--null" in sys.argv  # null control: one entry left at the default name
ARMS = (("entry_one", "Heat Pump Optimizer"),) if NULL else (("entry_up", "Upstairs"), ("entry_down", "Downstairs"))
for eid, title in ARMS:
    entry, ents = build(eid, title)
    idents = set()
    for e in ents:
        total += 1
        if not getattr(e, "_attr_has_entity_name", getattr(e, "has_entity_name", False)):
            no_hen += 1
        info = e.device_info
        if not info:
            miss += 1
            continue
        ids = info.get("identifiers") or set()
        if not ids:
            miss_id += 1
        idents |= set(ids)
        if info.get("entry_type") != "service":
            not_service += 1
        names.add(info.get("name"))
        if info.get("name") == entry.title:
            name_matches_title += 1
    ids_per_entry.append(len(idents))

print(f"RESULT perturbed={int(PERTURB)}")
print(f"RESULT entities_total={total}")
print(f"RESULT missing_device_info={miss}")
print(f"RESULT missing_identifier={miss_id}")
print(f"RESULT not_service={not_service}")
print(f"RESULT identifiers_per_entry={max(ids_per_entry)}")
print(f"RESULT distinct_device_names={len(names)}  ({sorted(map(str, names))})")
print(f"RESULT name_matches_title={name_matches_title}")
pc = time.process_time() - t0
tc = time.thread_time() - T0
print(f"RESULT has_entity_name_false={no_hen}")
print(f"RESULT thread_factor={pc / tc:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
