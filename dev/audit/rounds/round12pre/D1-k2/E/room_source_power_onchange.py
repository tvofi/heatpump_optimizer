"""D1-k2 E: an on-change room-source power meter holding a steady value reads stale and freezes learning.

Metric: a room-source slot (kind air-to-air, slot a or b) with its power entity
reporting on change only (last_reported == last_updated, the usual Zigbee/Shelly
meter) holding 0 W through a 16-cycle half-hourly idle night: count the cycles
where the coordinator publishes `data["room_sources"][slot]["unknown"] is True`
and `_freeze_facts(coord).room_source_unknown` (the learning-freeze fact) is True.
Key: the value production delivers (room_source.observe_cycle via
coordinator._update_external_heat_detection -> _build_data_dict / _freeze_facts).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/room_source_power_onchange.py
Expected at baseline: unknown_published_a=13, frozen_a=13, unknown_published_b=13,
frozen_b=13 (exact; cycles at +0, +30 and +60 min are within the 60 min limit);
the same for a masonry slot's on-change surface probe holding 21.0 C:
unknown_published_surface_{a,b}=13, frozen_surface_{a,b}=13.
Null control: the same meter re-reporting its unchanged 0 W each cycle (a polling
source, last_reported advancing): unknown_published_*_null=0.
Perturbation (in memory, `--fix`): give CONF_ROOM_SOURCE_{A,B}_POWER_ENTITY the
on-change limit the heat pump's own power meter has (math.inf in
const.INPUT_ON_CHANGE_MAX_AGE_MINUTES): power counts -> 0; and the surface keys the
indoor probe's quiet-store limit (360 min): surface counts 13 -> 3 (+390..+450 min).
Baseline sha 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared sandbox, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import math
import resource
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402

T0 = datetime(2026, 1, 12, 22, 0, tzinfo=timezone.utc)
CYCLES = 16

if "--fix" in sys.argv:
    for k in (const.CONF_ROOM_SOURCE_A_POWER_ENTITY, const.CONF_ROOM_SOURCE_B_POWER_ENTITY):
        const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[k] = math.inf
    for k in (const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY, const.CONF_ROOM_SOURCE_B_SURFACE_ENTITY):
        const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[k] = const.QUIET_STORE_MAX_AGE_MINUTES


def run(slot: str, polling: bool, surface: bool = False) -> tuple[int, int]:
    dt_util.freeze(T0)
    hass = FakeHass()
    up = slot.upper()

    def fresh(t):
        hass.states.set("sensor.indoor", FakeState("21.4", last_updated=t))
        hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=t))
        # The meter wrote 0 W at T0; a polling meter re-reports it each cycle.
        hass.states.set("sensor.aa_power", FakeState(
            "0", last_updated=T0, last_reported=t if polling else T0, unit="W"))
        hass.states.set("sensor.stove_surface", FakeState(
            "21.0", last_updated=T0, last_reported=t if polling else T0, unit="°C"))

    fresh(T0)
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
           const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           getattr(const, f"CONF_ROOM_SOURCE_{up}_KIND"): "masonry" if surface else "air-to-air",
           getattr(const, f"CONF_ROOM_SOURCE_{up}_SURFACE_ENTITY" if surface else
                   f"CONF_ROOM_SOURCE_{up}_POWER_ENTITY"): "sensor.stove_surface" if surface else "sensor.aa_power"}
    coord = cmod.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    unknown = frozen = 0
    for i in range(CYCLES):
        t = T0 + timedelta(minutes=30 * i)
        dt_util.freeze(t)
        fresh(t)
        asyncio.run(coord._update_current_state())
        coord._update_external_heat_detection()
        view = coord._build_data_dict()["room_sources"][slot]
        unknown += int(bool(view["unknown"]))
        frozen += int(bool(cmod._freeze_facts(coord).room_source_unknown))
    dt_util.freeze(None)
    return unknown, frozen


c0, t0 = time.process_time(), time.thread_time()
for slot in ("a", "b"):
    u, f = run(slot, polling=False)
    print(f"RESULT unknown_published_{slot}={u} cycles")
    print(f"RESULT frozen_{slot}={f} cycles")
    u, f = run(slot, polling=True)
    print(f"RESULT unknown_published_{slot}_null={u} cycles")
    print(f"RESULT frozen_{slot}_null={f} cycles")
# A cold masonry stove's on-change surface probe holding the room's 21.0 C.
for slot in ("a", "b"):
    u, f = run(slot, polling=False, surface=True)
    print(f"RESULT unknown_published_surface_{slot}={u} cycles")
    print(f"RESULT frozen_surface_{slot}={f} cycles")
    u, f = run(slot, polling=True, surface=True)
    print(f"RESULT unknown_published_surface_{slot}_null={u} cycles")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
