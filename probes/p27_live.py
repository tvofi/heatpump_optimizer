"""A home lived through the real setup, unload and setup again, its sensors' changes, timers and
debug minutes at their own instants; then its own download. What each cycle published is kept, to
be laid beside the replay of that download (p28_beside.py).

    python3 p27_live.py plain|restart|options LIVE.json DOWNLOAD.json

--whole-weather: the forecast the home is told reaches past the download's end, as a weather service's does.
plain: twelve half-hour cycles. restart: Home Assistant off for 50 minutes in the middle of them,
without a recorder row, back two minutes before a cycle. options: a setting saved between two cycles.
"""
import json, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import coordinator as cm, debugger, const, diagnostics
from homeassistant.components import recorder
from homeassistant.components.recorder import history
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
arm, live_to, download_to = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
LATE = timedelta(seconds=17, microseconds=82000)  # a sensor writes off the clock's mark, as a recorder holds it
for rows in doc["states"].values():
    for r in rows: r[0] = (datetime.fromisoformat(r[0]) + LATE).isoformat()
ts, minute, step = datetime.fromisoformat, timedelta(minutes=1), timedelta(minutes=30)
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"])
START = datetime(2026, 1, 15, 3, tzinfo=timezone.utc); END = START + 12 * step
OFF, BACK, AGAIN = START + 5 * step + 8 * minute, START + 7 * step - 2 * minute, START + 7 * step
SAVE = START + timedelta(minutes=float(__import__("os").environ.get("SAVE_AT", "185")))
filled = {}
for eid, rows in doc["states"].items():
    attrs, out = None, []
    for r in rows:
        attrs = r[2] if r[2] is not None else attrs
        if eid == "select.heat_pump_mode" or ts(r[0]) < END + step or "--whole-weather" in sys.argv and eid == doc["entry"]["data"]["weather_entity"]: out.append([r[0], r[1], attrs, None])
    if arm == "restart":
        held = [r for r in out if ts(r[0]) <= BACK][-1]
        out = [r for r in out if ts(r[0]) < OFF] + [[BACK.isoformat(), "unavailable", {}, None],
              [(BACK + 40 * timedelta(seconds=1)).isoformat(), held[1], held[2], None]] + [r for r in out if ts(r[0]) > BACK + minute]
    filled[eid] = out
rec = replay.Recording(filled)
TOLD = replay.Recording({e: [r for r in rows if "--whole-weather" in sys.argv or ts(r[0]) <= END - step + 5 * minute] for e, rows in filled.items()})
class Hass(replay.Loop, FakeHass): pass
weather = doc["entry"]["data"]["weather_entity"]
worker = replay.InProcessWorker(); cm._ensure_worker = lambda: worker
real_init = cm.HeatPumpOptimizerCoordinator.__init__
def init(self, *a, **k):
    real_init(self, *a, **k)
    async def none(): self._open_meteo = None
    self._fetch_solar_forecast = none
cm.HeatPumpOptimizerCoordinator.__init__ = init
async def forecasts(call):
    now, out = dt_util.now(), []
    rows = TOLD.after(weather, now)
    for h in range(48):
        t = dt_util.as_utc(now) + timedelta(hours=h)
        row = next((r for r in reversed(rows) if r[0] <= t), rows[0] if rows else None)
        if row is None: break
        a = row[2]
        out.append({"datetime": t.isoformat(), "temperature": a.get("temperature"), "wind_speed": a.get("wind_speed", 0.0),
                    "precipitation": a.get("precipitation", 0.0), "condition": row[1]})
    return {weather: {"forecast": out}} if out else {}
def boot(at, first):
    hass = Hass(); hass.config.path = lambda *a: str(Path(tempfile.gettempdir(), "none", *a))
    hass.bus.async_fire = lambda *a, **k: None; hass.config.time_zone = doc["time_zone"]
    hass.services.async_register("weather", "get_forecasts", forecasts)
    for eid in doc["inputs"]:
        row = rec.at(eid, at)
        if row and (first or row[0] >= BACK):
            hass.states.set(eid, FakeState(row[1], last_updated=row[0], last_reported=at, attributes=row[2]))
    return hass
def flat(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items(): flat(v, f"{path}.{k}", out)
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node): flat(v, f"{path}[{i}]", out)
    elif isinstance(node, bool) or node is None or isinstance(node, str): out[path] = node
    elif isinstance(node, (int, float)): out[path] = round(float(node), 6)
    return out
published = {}
def keep(at, coord): published[at.isoformat()] = flat(coord.data or {}, "", {})
def through(hass, coord, since, until):
    """Every recorded change, armed timer and debug minute in (since, until]."""
    marks = [(row[0], 0, eid, row) for eid, row in rec.changes(doc["inputs"], since, until)]
    at = since.replace(second=0, microsecond=0) + minute
    while at <= until: marks.append((at, 1, "", None)); at += minute
    for at, kind, eid, row in sorted(marks, key=lambda m: m[:3]):
        if hasattr(hass, "ring"): hass.ring(at)
        dt_util.freeze(at)
        if kind: debugger.collector_for(coord).sample(at, {}); continue
        new = FakeState(row[1], last_updated=at, attributes=row[2])
        old = hass.states.get(eid); hass.states.set(eid, new); hass.fire(eid, old, new)
    if hasattr(hass, "ring"): hass.ring(until)
    for eid in doc["inputs"]:  # a sensor that reports an unchanged value moves last_reported alone
        state = hass.states.get(eid)
        if state is not None and state.state not in ("unavailable",): state.last_reported = until
    dt_util.freeze(until)
entry = FakeEntry(data=doc["entry"]["data"], options={**doc["entry"]["options"], const.CONF_DEBUG_COLLECT: True})
entry.version, entry.minor_version = doc["entry"]["version"], doc["entry"]["minor_version"]
def setup(hass, at):
    dt_util.freeze(at)
    if not hass.run(integration.async_migrate_entry(hass, entry)): raise SystemExit("migration refused")
    assert hass.run(ha_setup_entry(integration, hass, entry)); hass.settle()
    coord = entry.runtime_data
    if not hass.run(asleep()) and coord._optimization_result is None:  # the background first refresh
        hass.run(coord.async_refresh()); hass.settle()
    keep(at, coord); return coord
async def asleep(): return False
hass = boot(START, True); coord = setup(hass, START); t = START; events = []
while t + step <= END - step:
    until = t + step
    if arm == "restart" and t < OFF <= until:
        through(hass, coord, t, OFF); hass.run(ha_unload_entry(integration, hass, entry)); hass.settle()
        events.append(["off", OFF.isoformat()]); hass = boot(AGAIN - 2 * minute + 41 * timedelta(seconds=1), False)
        coord = setup(hass, AGAIN); events.append(["on", AGAIN.isoformat()]); t = AGAIN; continue
    if arm == "options" and t < SAVE <= until:
        through(hass, coord, t, SAVE); hass.run(ha_unload_entry(integration, hass, entry)); hass.settle()
        entry.options = {**entry.options, const.CONF_DHW_TEMP_MAX if hasattr(const, "CONF_DHW_TEMP_MAX") else "dhw_max_temperature": 52.0}
        coord = setup(hass, SAVE); events.append(["saved", SAVE.isoformat()]); through(hass, coord, SAVE, until)
        if SAVE == until: t = until; continue  # the setup's own first solve is this cycle
    else:
        through(hass, coord, t, until)
    hass.run(coord.async_refresh()); hass.settle(); keep(until, coord); t = until
recorder.install(hass)
for eid, rows in filled.items():
    history.record(hass, eid, [FakeState(r[1], last_updated=ts(r[0]), last_reported=ts(r[0]), attributes=r[2]) for r in rows if ts(r[0]) <= t])
dt_util.freeze(t + 5 * minute)
payload = hass.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
download_to.write_text(json.dumps({"home_assistant": {"version": "2026.12.0"}, "custom_components": {}, "integration_manifest": {}, "setup_times": {}, "data": payload}, default=str))
live_to.write_text(json.dumps({"published": published, "events": events, "start": START.isoformat(), "end": (t + step).isoformat(), "options": entry.options}))
debug = payload.get("debug") or {}
print("RESULT live", arm, "cycles", len(published), "events", events, "rows", len(debug.get("cycle_rows") or []), "lifecycle", debug.get("lifecycle"),
      "replay half", sorted((debug.get("replay") or {})) if isinstance(debug.get("replay"), dict) else debug.get("replay"), "failures", hass.failed[:3])
