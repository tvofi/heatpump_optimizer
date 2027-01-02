"""p15 with the program's own solve worker (a real child process) and a real executor, as Home
Assistant gives them: the loop is free while the first solve after an options save runs, so the
self-tests begun at that solve's start edge meet no plan.

    python3 p16_reload_worker.py
"""
import asyncio, json, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import coordinator as cm, debugger, const
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"])
t = datetime.fromisoformat(doc["window"]["start"]).astimezone(timezone.utc) + timedelta(hours=6)
dt_util.freeze(t)
class Hass(replay.Loop, FakeHass):
    async def async_add_executor_job(self, target, *args):
        return await asyncio.get_running_loop().run_in_executor(None, target, *args)
hass = Hass(); hass.config.path = lambda *a: str(Path(tempfile.gettempdir(), "none", *a))
hass.bus.async_fire = lambda *a, **k: None
rec = replay.Recording(doc["states"])
for eid in doc["inputs"]:
    row = rec.at(eid, t)
    if row: hass.states.set(eid, FakeState(row[1], last_updated=row[0], last_reported=t, attributes=row[2]))
entry = FakeEntry(data=doc["entry"]["data"], options={**doc["entry"]["options"], const.CONF_DEBUG_COLLECT: True})
real = cm.HeatPumpOptimizerCoordinator.__init__
def init(self, *a, **k):
    real(self, *a, **k)
    async def none(): self._open_meteo = None
    self._fetch_solar_forecast = none
cm.HeatPumpOptimizerCoordinator.__init__ = init
when = []
smoke = debugger._solver_smoke
async def noted(coordinator, rows):
    before = {"a plan": coordinator._optimization_result is not None, "solving": coordinator.optimization_running}
    answer = await smoke(coordinator, rows)
    when.append({**before, "error": answer["error"], "cost_delta": answer["cost_delta"]})
    return answer
debugger._solver_smoke = noted
print("RESULT setup", hass.run(ha_setup_entry(integration, hass, entry))); hass.settle()
first = entry.runtime_data; c = debugger.collector_for(first)
if first._optimization_result is None:
    first.data = hass.run(first._async_update_data()); hass.settle()
print("RESULT first run: a plan", first._optimization_result is not None, "solve_time_ms", first.data.get("solve_time_ms"))
async def save_options():
    c.finalize(first)
    await ha_unload_entry(integration, hass, entry)
hass.run(save_options()); hass.settle()
print("RESULT cut off: self_tests", c.self_tests)
dt_util.freeze(t + timedelta(seconds=3)); when.clear()
print("RESULT setup again", hass.run(ha_setup_entry(integration, hass, entry))); hass.settle()
second = entry.runtime_data; c2 = debugger.collector_for(second)
print("RESULT another coordinator", second is not first, "the solver's self-test ran", when)
if second._optimization_result is None:
    second.data = hass.run(second._async_update_data()); second.async_update_listeners(); hass.settle()
print("RESULT a plan now", second._optimization_result is not None, "the solver's self-test ran", when)
print("RESULT stored solver self-test", ((c2.self_tests or {}).get("solver") or {}).get("result"), "failures", hass.failed[:3])
print("RESULT still owed", c2._owed)
cm._shutdown_worker() if hasattr(cm, "_shutdown_worker") else None
import os, sys; sys.stdout.flush(); os._exit(0)
