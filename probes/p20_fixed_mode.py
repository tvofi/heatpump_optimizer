"""p6's restart (self-tests cut off, Home Assistant started again) in a home that runs a mode
which solves nothing (comfort, boost or off): whether the owed self-tests ever run.

    python3 p20_fixed_mode.py comfort|auto
"""
import json, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry
import heatpump_optimizer as integration
from heatpump_optimizer import coordinator as cm, debugger, const
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
mode = sys.argv[1]
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"])
t = datetime.fromisoformat(doc["window"]["start"]).astimezone(timezone.utc) + timedelta(hours=6)
dt_util.freeze(t)
class Hass(replay.Loop, FakeHass): pass
hass = Hass(); hass.config.path = lambda *a: str(Path(tempfile.gettempdir(), "none", *a))
hass.bus.async_fire = lambda *a, **k: None
rec = replay.Recording(doc["states"])
def read(at):
    for eid in doc["inputs"]:
        row = rec.at(eid, at)
        if row: hass.states.set(eid, FakeState(row[1], last_updated=row[0], last_reported=at, attributes=row[2]))
read(t)
entry = FakeEntry(data=doc["entry"]["data"], options={**doc["entry"]["options"], const.CONF_DEBUG_COLLECT: True})
worker = replay.InProcessWorker(); cm._ensure_worker = lambda: worker
rows = [{"t": (t - timedelta(hours=h)).isoformat(), "mode": "x", "payload_solve_time_ms": 900.0} for h in (9, 8)]
key = debugger._store(hass, entry.entry_id)._key
storage._DISK[key] = json.dumps({"started_at": (t - timedelta(days=7, hours=1)).isoformat(), "final": True, "rows": rows})
real = cm.HeatPumpOptimizerCoordinator.__init__
def init(self, *a, **k):
    real(self, *a, **k); self._mode = mode
    async def none(): self._open_meteo = None
    self._fetch_solar_forecast = none
cm.HeatPumpOptimizerCoordinator.__init__ = init
print("RESULT setup", hass.run(ha_setup_entry(integration, hass, entry))); hass.settle()
coord = entry.runtime_data; c = debugger.collector_for(coord)
for n in range(6):
    at = t + timedelta(minutes=30 * (n + 1)); dt_util.freeze(at); read(at)
    coord.data = hass.run(coord._async_update_data()); coord.async_update_listeners(); hass.settle()
print("RESULT mode", coord._mode, "cycles 6, published solve_time_ms", coord.data.get("solve_time_ms"), "a plan", coord._optimization_result is not None,
      "self-tests stored", sorted(c.self_tests or {}), "still owed", c._owed, "failures", hass.failed[:3])
