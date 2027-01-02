"""A week of debug data ends, and an options save reloads the entry before its self-tests ran
(the real setup, unload and setup again, in one running Home Assistant). What the repaired
next setup stores as the solver's self-test.

    python3 p15_reload_self_tests.py
"""
import json, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import coordinator as cm, debugger, const
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"])
t = datetime.fromisoformat(doc["window"]["start"]).astimezone(timezone.utc) + timedelta(hours=6)
dt_util.freeze(t)
class Hass(replay.Loop, FakeHass): pass
hass = Hass(); hass.config.path = lambda *a: str(Path(tempfile.gettempdir(), "none", *a))
rec = replay.Recording(doc["states"])
for eid in doc["inputs"]:
    row = rec.at(eid, t)
    if row: hass.states.set(eid, FakeState(row[1], last_updated=row[0], last_reported=t, attributes=row[2]))
entry = FakeEntry(data=doc["entry"]["data"], options={**doc["entry"]["options"], const.CONF_DEBUG_COLLECT: True})
worker = replay.InProcessWorker(); cm._ensure_worker = lambda: worker
real = cm.HeatPumpOptimizerCoordinator.__init__
def init(self, *a, **k):
    real(self, *a, **k)
    async def none(): self._open_meteo = None
    self._fetch_solar_forecast = none
cm.HeatPumpOptimizerCoordinator.__init__ = init
when = []
finalize = debugger.DebugCollector.finalize
def noted(self, coordinator):
    when.append({"a plan": coordinator._optimization_result is not None, "published solve_time_ms": (coordinator.data or {}).get("solve_time_ms")})
    return finalize(self, coordinator)
debugger.DebugCollector.finalize = noted
print("RESULT setup", hass.run(ha_setup_entry(integration, hass, entry))); hass.settle()
first = entry.runtime_data; c = debugger.collector_for(first)
if first._optimization_result is None:
    first.data = hass.run(first._async_update_data()); hass.settle()
print("RESULT first run: a plan", first._optimization_result is not None, "solve_time_ms", first.data.get("solve_time_ms"), "rows", len(c.rows), "final", c.final)
async def save_options():
    c.finalize(first)  # the week ended, or its button was pressed
    await ha_unload_entry(integration, hass, entry)  # the options save's reload, before the tests ran
hass.run(save_options()); hass.settle()
print("RESULT cut off: self_tests", c.self_tests)
dt_util.freeze(t + timedelta(seconds=3)); when.clear()
print("RESULT setup again", hass.run(ha_setup_entry(integration, hass, entry))); hass.settle()
second = entry.runtime_data; c2 = debugger.collector_for(second)
print("RESULT another coordinator", second is not first, "self-tests begun", when)
if c2.self_tests is None:
    second.data = hass.run(second._async_update_data()); second.async_update_listeners(); hass.settle()
    print("RESULT begun after the next solve", when)
print("RESULT stored solver self-test", ((c2.self_tests or {}).get("solver") or {}).get("result"), "failures", hass.failed[:3])
print("RESULT the same test with a plan", {k: v for k, v in hass.run(debugger._solver_smoke(second, c2.rows)).items()})
