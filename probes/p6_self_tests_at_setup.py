"""A collection that ended before a restart, its self-tests cut off: what the real setup's repair stores for it.
Drives async_setup_entry itself (harness.ha_setup_entry), the home of tests/replay/install-away.json."""
import json, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import coordinator as cm, debugger, const, store_schema
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
doc = json.loads(Path("tests/replay/install-away.json").read_text())
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"])
t = datetime.fromisoformat(doc["window"]["start"]).astimezone(timezone.utc) + timedelta(hours=1)
dt_util.freeze(t)
class Hass(replay.Loop, FakeHass): pass
hass = Hass(); hass.config.path = lambda *a: str(Path(tempfile.gettempdir(), "none", *a))
rec = replay.Recording(doc["states"])
for eid in doc["inputs"]:
    row = rec.at(eid, t)
    if row: hass.states.set(eid, FakeState(row[1], last_updated=row[0], last_reported=t, attributes=row[2]))
entry = FakeEntry(data=doc["entry"]["data"], options={**doc["entry"]["options"], const.CONF_DEBUG_COLLECT: True})
worker = replay.InProcessWorker(); cm._ensure_worker = lambda: worker
rows = [{"t": (t - timedelta(hours=h)).isoformat(), "mode": "x", "payload_solve_time_ms": 900.0} for h in (9, 8)]
key = debugger.store_keys(entry.entry_id).get("debug") or debugger._store(hass, entry.entry_id)._key
storage._DISK[key] = json.dumps({"started_at": (t - timedelta(days=7, hours=1)).isoformat(), "final": True, "rows": rows})
real = cm.HeatPumpOptimizerCoordinator.__init__
def init(self, *a, **k):
    real(self, *a, **k)
    async def none(): self._open_meteo = None
    self._fetch_solar_forecast = none
    async def prices():
        self._prices = replay.fetched_prices(rec, doc["price_series_entity"], {}, rec.newest(), dt_util.now())
    self._fetch_tibber_prices = prices
cm.HeatPumpOptimizerCoordinator.__init__ = init
async def up(): return await ha_setup_entry(integration, hass, entry)
print("RESULT setup", hass.run(up())); hass.settle()
coord = entry.runtime_data; c = debugger.collector_for(coord)
print("RESULT final", c.final, "self_tests", None if c.self_tests is None else {k: {x: y for x, y in v.items() if x != "ms"} for k, v in c.self_tests.items() if k in ("solver", "accuracy")})
print("RESULT sensors.now", (c.self_tests or {}).get("sensors", {}).get("result", {}).get("now"))
print("RESULT a plan now", coord._optimization_result is not None, "task failures", hass.failed[:5])
if coord._optimization_result is None:
    coord.data = hass.run(coord._async_update_data()); hass.settle()
    print("RESULT a plan after a refresh", coord._optimization_result is not None)
print("RESULT the same self-test with a plan", {k: v for k, v in hass.run(debugger._solver_smoke(coord, rows)).items() if k != "wall_ms"})
hass.run(ha_unload_entry(integration, hass, entry)); hass.settle()
hass.run(up()); hass.settle(); c = debugger.collector_for(entry.runtime_data)
print("RESULT after one more setup, solver", {k: v for k, v in c.self_tests["solver"].items() if k != "ms"})
