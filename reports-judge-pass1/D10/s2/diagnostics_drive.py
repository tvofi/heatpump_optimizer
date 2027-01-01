"""D10-s2 diagnostics drive: Gold rule `diagnostics`.

Metric: planted private markers (location, token, entry name, presence ids)
found in the JSON of async_get_config_entry_diagnostics, over data-only,
options-only and both placements of the config.
Run:  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
      dev/audit/rounds/round13/D10/s2/diagnostics_drive.py
Expected: leaks=0, control_leaks>0 (redaction emptied in memory).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64, 4 CPU.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, sys
from pathlib import Path
from unittest import mock
sys.path[:0] = ["tests", "custom_components", str(Path(__file__).parent)]
from entity_census import merged_config
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const, diagnostics
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

HOME = {"latitude": 59.328172, "longitude": 17.654391}
SOLAR = {"latitude": 57.708873, "longitude": 11.974562}
SECRET = {const.CONF_TIBBER_TOKEN: "tok-MARKER-5551", "name": "Villa MARKER Storgatan",
          const.CONF_SOLAR_LOCATION: SOLAR,
          const.CONF_AWAY_PRESENCE_ENTITY: "person.marker_anna",
          const.CONF_AWAY_RETURN_ENTITY: "input_datetime.marker_return",
          const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.marker_family"}
MARKERS = ["59.328172", "17.654391", "57.708873", "11.974562", "MARKER", "marker_"]


def drive(place):
    hass = FakeHass()
    hass.config.latitude, hass.config.longitude = HOME.values()
    base = merged_config() | {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    data = base | (SECRET if place != "options" else {})
    options = dict(SECRET) if place != "data" else {}
    entry = FakeEntry(data=data, options=options)
    entry.title = SECRET["name"]
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    entry.runtime_data = coord
    doc = json.dumps(asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry)), default=str)
    return sum(doc.count(m) for m in MARKERS), len(doc), len(json.loads(doc))


leaks = sum(drive(p)[0] for p in ("data", "options", "both"))
size, keys = drive("both")[1:]
with mock.patch.object(diagnostics, "TO_REDACT", frozenset()), \
        mock.patch.object(diagnostics, "_without_private_ids", lambda v, *a, **k: v):
    control = drive("both")[0]
print(f"RESULT leaks={leaks} count\nRESULT control_leaks={control} count")
print(f"RESULT diagnostics_bytes={size} bytes\nRESULT top_level_keys={keys} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
