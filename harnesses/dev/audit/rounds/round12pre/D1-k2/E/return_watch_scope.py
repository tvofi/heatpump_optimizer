"""D1-k2 E: inputs read on the external-heat reader are outside the return watch.

coordinator._update_current_state arms `_input_returns` (inputs.InputReturnWatch)
on the main reader's health, then calls `_update_external_heat_detection`, which
reads the room-source probes (CONF_ROOM_SOURCE_{A,B}_{SURFACE,POWER,FLAG}_ENTITY),
CONF_VALVE_OUTLET_TEMP_ENTITY and CONF_WOOD_TANK_{TOP,BOTTOM}_ENTITY on a reader
of its own whose health is never armed nor published: the Input Problem
binary sensor (data problem_inputs / input_problems / stale_inputs) never names them. A room-source probe missing at one read
sets `room_source_unknown`, which freezes the learners, and its return asks for
no re-read: the freeze holds to the next scheduled update.
Metric: per input missing at one cycle (state absent), then returning: whether
the production watch tracks it (`coord._input_returns._entities`) and how many
refresh requests its return event produces (`_on_event` -> `request`).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/return_watch_scope.py [--fix]
Expected at baseline: unwatched=8 and unflagged=8 (of the 8 external-heat-reader
slots listed; CONF_WOOD_TANK_BOTTOM_ENTITY rides the same reader), requests_<key>=0
and watchdog_flags_<key>=0 for each; control CONF_SOLAR_RADIATION_ENTITY (main
reader): watched=1, requests=1, watchdog_flags=1.
Perturbation (`--fix`, in memory): the external-heat reader records into the
cycle's health (`_input_health`) and the watch re-arms after it:
unwatched -> 0, unflagged -> 0, each requests_<key> -> 1.
Baseline sha 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared sandbox, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import resource
import sys
import time
from datetime import datetime, timezone
from types import SimpleNamespace

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402

T0 = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)

if "--fix" in sys.argv:
    _orig_ext = cmod.HeatPumpOptimizerCoordinator._update_external_heat_detection
    _orig_reader = cmod.entry_reader

    def _ext(self):
        def shared(hass, config, *, now=None):
            r = _orig_reader(hass, config, now=now)
            r.health = self._input_health
            return r
        cmod.entry_reader = shared
        try:
            _orig_ext(self)
        finally:
            cmod.entry_reader = _orig_reader
        self._input_returns.arm(self._input_health)
    cmod.HeatPumpOptimizerCoordinator._update_external_heat_detection = _ext

C = const
CASES = [
    ("CONF_SOLAR_RADIATION_ENTITY", {C.CONF_SOLAR_RADIATION_ENTITY: "sensor.x"}, "400", "W/m²"),
    ("CONF_ROOM_SOURCE_A_POWER_ENTITY", {C.CONF_ROOM_SOURCE_A_KIND: "air-to-air", C.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.x"}, "500", "W"),
    ("CONF_ROOM_SOURCE_B_POWER_ENTITY", {C.CONF_ROOM_SOURCE_B_KIND: "air-to-air", C.CONF_ROOM_SOURCE_B_POWER_ENTITY: "sensor.x"}, "500", "W"),
    ("CONF_ROOM_SOURCE_A_SURFACE_ENTITY", {C.CONF_ROOM_SOURCE_A_KIND: "masonry", C.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.x"}, "40", "°C"),
    ("CONF_ROOM_SOURCE_B_SURFACE_ENTITY", {C.CONF_ROOM_SOURCE_B_KIND: "masonry", C.CONF_ROOM_SOURCE_B_SURFACE_ENTITY: "sensor.x"}, "40", "°C"),
    ("CONF_ROOM_SOURCE_A_FLAG_ENTITY", {C.CONF_ROOM_SOURCE_A_KIND: "stove", C.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "sensor.x"}, "off", None),
    ("CONF_ROOM_SOURCE_B_FLAG_ENTITY", {C.CONF_ROOM_SOURCE_B_KIND: "stove", C.CONF_ROOM_SOURCE_B_FLAG_ENTITY: "sensor.x"}, "off", None),
    ("CONF_VALVE_OUTLET_TEMP_ENTITY", {C.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.x"}, "40", "°C"),
    ("CONF_WOOD_TANK_TOP_ENTITY", {C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.x"}, "60", "°C"),
]


def run(extra, value, unit):
    dt_util.freeze(T0)
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=T0))
    hass.states.set("sensor.outdoor", FakeState("-5.0", last_updated=T0))
    cfg = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", **extra}
    coord = cmod.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asked = []
    coord._input_returns.request = lambda: asked.append(1)
    asyncio.run(coord._update_current_state())  # sensor.x absent: missing_entity
    watched = "sensor.x" in coord._input_returns._entities
    frozen = bool(cmod._freeze_facts(coord).room_source_unknown)
    d = coord._build_data_dict()
    flagged = "sensor.x" in repr((d.get("problem_inputs"), d.get("input_problems"), d.get("stale_inputs")))
    back = FakeState(value, last_updated=T0, unit=unit)
    hass.states.set("sensor.x", back)
    coord._input_returns._on_event(SimpleNamespace(data={"entity_id": "sensor.x", "new_state": back}))
    dt_util.freeze(None)
    return watched, len(asked), frozen, flagged


c0, t0 = time.process_time(), time.thread_time()
unwatched = unflagged = 0
for key, extra, value, unit in CASES:
    watched, requests, frozen, flagged = run(extra, value, unit)
    print(f"RESULT watchdog_flags_{key}={int(flagged)}")
    print(f"RESULT watched_{key}={int(watched)}")
    print(f"RESULT requests_{key}={requests} requests")
    print(f"RESULT room_source_unknown_{key}={int(frozen)}")
    if key != "CONF_SOLAR_RADIATION_ENTITY":
        unwatched += int(not watched)
        unflagged += int(not flagged)
print(f"RESULT unwatched={unwatched} slots")
print(f"RESULT unflagged={unflagged} slots")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
