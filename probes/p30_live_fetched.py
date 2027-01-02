"""A heated home on fetched prices lived through the real setup, every change, report, timer and debug
minute at its own instant; then its own download. What each cycle published is kept, to be laid beside
the replay of that download (p28_beside.py with STEP=15).

    python3 p30_live_fetched.py whole|hole|reload LIVE.json DOWNLOAD.json [fee]

HOME_DOC=tank (default): the committed synthetic-dhw-only.json with its price fetched, 03:00Z on, every half hour;
HOME_DOC=heated: install-away.json, 15:00Z on, every quarter. CYCLES: how many. The home is told the price list a price
service gives (today and, from 13 o'clock, tomorrow); its price sensor shows the quarter's own price some
seconds after the quarter begins. hole: Home Assistant off for 40 minutes, no recorder row. reload: an
options save on a cycle's instant. fee: the home also pays a grid fee by rules.
"""
import json, math, os, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import coordinator as cm, debugger, const, diagnostics
from homeassistant.components import recorder
from homeassistant.components.recorder import history
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
arm, live_to, download_to, fee = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), "fee" in sys.argv[4:]
HEATED, CYCLES = os.environ.get("HOME_DOC", "tank") == "heated", int(os.environ.get("CYCLES", "12"))
doc = json.loads(Path("tests/replay", "install-away.json" if HEATED else "synthetic-dhw-only.json").read_text())
ts, minute, step, quarter = datetime.fromisoformat, timedelta(minutes=1), timedelta(minutes=15 if HEATED else 30), timedelta(minutes=15)
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"])
START = datetime(2026, 10, 30, 15, tzinfo=timezone.utc) if HEATED else datetime(2026, 1, 15, 3, tzinfo=timezone.utc)
END = START + CYCLES * step
if not HEATED:  # the same home, its price fetched: the sensor shows the hour's price, some seconds late
    for rows in doc["states"].values():
        for r in rows: r[0] = (ts(r[0]) + timedelta(seconds=17, microseconds=82000)).isoformat()
    for k in ("price_entity",): doc["entry"]["data"].pop(k, None); doc["entry"]["options"].pop(k, None)
    doc["entry"]["data"]["price_source"] = "tibber"; doc["entry"]["options"].pop("price_source", None)
    doc["price_series_entity"] = "sensor.price"
    for r in doc["states"]["sensor.price"]: r[2] = {"unit_of_measurement": "SEK/kWh"} if r[2] is not None else None
OFF, BACK = START + 6 * step + 4 * minute, START + 9 * step - minute
AGAIN = START + 9 * step
SAVE = START + 8 * step
SENSOR = doc["price_series_entity"]
filled = {}
for eid, rows in doc["states"].items():
    attrs, out = None, []
    for r in rows:
        attrs = r[2] if r[2] is not None else attrs
        if ts(r[0]) <= END or eid == "select.heat_pump_mode": out.append([r[0], r[1], attrs or {}, r[3] if len(r) > 3 else None])
    if arm == "hole":
        cut = []
        for r in out:
            if OFF <= ts(r[0]) < BACK: continue
            if ts(r[0]) < OFF and r[3] and ts(r[3]) > OFF: r = [r[0], r[1], r[2], (OFF - timedelta(seconds=20)).isoformat()]
            cut.append(r)
        held = [r for r in out if ts(r[0]) <= BACK][-1:]
        back = [[BACK.isoformat(), "unavailable", {}, None], [(BACK + timedelta(seconds=40)).isoformat(), held[0][1], held[0][2], held[0][3] if held[0][3] and ts(held[0][3]) > BACK + minute else None]] if held else []
        out = [r for r in cut if ts(r[0]) < BACK] + back + [r for r in cut if ts(r[0]) > BACK + minute]
    filled[eid] = out
rec = replay.Recording(filled)
whole = replay.Recording({e: [[r[0], r[1], r[2], None] for r in rows] for e, rows in doc["states"].items()})
def true_price(t):
    """The price of the quarter that begins at ``t``: what the sensor showed in it, else a made curve."""
    inside = [float(r[1]) for r in whole.rows[SENSOR] if t <= r[0] < t + quarter and replay._num(r[1]) is not None]
    if inside: return inside[-1]
    stood = [float(r[1]) for r in whole.rows[SENSOR] if r[0] <= t and replay._num(r[1]) is not None]
    if stood and t <= whole.rows[SENSOR][-1][0]: return stood[-1]
    return round(2.0 + 1.2 * math.sin(t.timestamp() / 86400 * 2 * math.pi) + 0.3 * math.sin(t.timestamp() / 9000), 4)
def price_list(now):
    day0 = dt_util.as_utc(dt_util.as_local(now).replace(hour=0, minute=0, second=0, microsecond=0))
    days = 2 if dt_util.as_local(now).hour >= 13 else 1
    return [{"total": true_price(day0 + n * quarter), "starts_at": dt_util.as_local(day0 + n * quarter).isoformat(), "level": "NORMAL"}
            for n in range(96 * days)]
class Hass(replay.Loop, FakeHass): pass
config = {**doc["entry"]["data"], **doc["entry"]["options"]}
weather = config["weather_entity"]
worker = replay.InProcessWorker(); cm._ensure_worker = lambda: worker
real_init = cm.HeatPumpOptimizerCoordinator.__init__
def init(self, *a, **k):
    real_init(self, *a, **k)
    async def none(): self._open_meteo = None
    async def prices(): self._prices = price_list(dt_util.utcnow())
    self._fetch_solar_forecast, self._fetch_tibber_prices = none, prices
cm.HeatPumpOptimizerCoordinator.__init__ = init
TOLD = replay.Recording({weather: [r for r in filled[weather] if ts(r[0]) <= END - step + 5 * minute]})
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
def last_report(eid, at):
    row = rec.at(eid, at)
    return None if row is None else (min(at, row[3]) if row[3] else row[0])
def boot(at, first):
    hass = Hass(); hass.config.path = lambda *a: str(Path(tempfile.gettempdir(), "none", *a))
    hass.bus.async_fire = lambda *a, **k: None; hass.config.time_zone = doc["time_zone"]
    hass.services.async_register("weather", "get_forecasts", forecasts)
    er.async_get(hass).add(SENSOR, unique_id="96a14971", platform="tibber", translation_key="electricity_price")
    for eid in doc["inputs"]:
        row = rec.at(eid, at)
        if row and (first or row[0] >= BACK):
            hass.states.set(eid, FakeState(row[1], last_updated=row[0], last_reported=last_report(eid, at), attributes=row[2]))
    return hass
def flat(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items(): flat(v, f"{path}.{k}", out)
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node): flat(v, f"{path}[{i}]", out)
    elif isinstance(node, bool) or node is None or isinstance(node, str): out[path] = node
    elif isinstance(node, (int, float)): out[path] = round(float(node), 6)
    return out
published, listed = {}, {}
def keep(at, coord):
    published[at.isoformat()] = flat(coord.data or {}, "", {})
    listed[at.isoformat()] = {ts(r["starts_at"]).timestamp(): r["total"] for r in coord._prices or ()}
    print("cycle", at.isoformat()[11:16], len(published), flush=True)
def through(hass, coord, since, until):
    """Every recorded change, armed timer and debug minute in (since, until]."""
    marks = [(row[0], 0, eid, row) for eid, row in rec.changes(doc["inputs"], since, until)]
    at = since.replace(second=0, microsecond=0) + minute
    while at <= until: marks.append((at, 1, "", None)); at += minute
    for at, kind, eid, row in sorted(marks, key=lambda m: m[:3]):
        hass.ring(at); dt_util.freeze(at)
        if kind: debugger.collector_for(coord).sample(at, {}); continue
        new = FakeState(row[1], last_updated=at, attributes=row[2])
        old = hass.states.get(eid); hass.states.set(eid, new); hass.fire(eid, old, new)
    hass.ring(until)
    for eid in doc["inputs"]:
        state = hass.states.get(eid)
        if state is not None: state.last_reported = last_report(eid, until)
    dt_util.freeze(until)
options = {**doc["entry"]["options"], const.CONF_DEBUG_COLLECT: True}
if fee: options |= {"grid_fee_mode": "rules", "grid_fee_rules": "06:00-22:00 = 0.75, 22:00-06:00 = 0.25"}
entry = FakeEntry(data=doc["entry"]["data"], options=options)
entry.version, entry.minor_version = doc["entry"]["version"], doc["entry"]["minor_version"]
def setup(hass, at):
    dt_util.freeze(at)
    if not hass.run(integration.async_migrate_entry(hass, entry)): raise SystemExit("migration refused")
    assert hass.run(ha_setup_entry(integration, hass, entry)); hass.settle()
    coord = entry.runtime_data
    if coord._optimization_result is None:  # the background first refresh
        hass.run(coord.async_refresh()); hass.settle()
    keep(at, coord); return coord
hass = boot(START, True); coord = setup(hass, START); t = START; events = []
while t + step <= END - step:
    until = t + step
    if arm == "hole" and t < OFF <= until:
        through(hass, coord, t, OFF); hass.run(ha_unload_entry(integration, hass, entry)); hass.settle()
        events.append(["off", OFF.isoformat()]); hass = boot(BACK + 41 * timedelta(seconds=1), False)
        coord = setup(hass, AGAIN); events.append(["on", AGAIN.isoformat()]); t = AGAIN; continue
    through(hass, coord, t, until)
    if arm == "reload" and until == SAVE:
        hass.run(ha_unload_entry(integration, hass, entry)); hass.settle()
        entry.options = {**entry.options, "price_weight": 4.0}
        coord = setup(hass, SAVE); events.append(["saved", SAVE.isoformat()]); t = until; continue
    hass.run(coord.async_refresh()); hass.settle(); keep(until, coord); t = until
recorder.install(hass)
for eid, rows in filled.items():
    history.record(hass, eid, [FakeState(r[1], last_updated=ts(r[0]), last_reported=ts(r[3]) if r[3] else ts(r[0]), attributes=r[2]) for r in rows if ts(r[0]) <= t])
dt_util.freeze(t + 5 * minute)
payload = hass.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
download_to.write_text(json.dumps({"home_assistant": {"version": "2026.12.0"}, "custom_components": {}, "integration_manifest": {}, "setup_times": {}, "data": payload}, default=str))
live_to.write_text(json.dumps({"published": published, "prices": listed, "events": events, "start": START.isoformat(), "end": (t + step).isoformat(), "options": entry.options}))
debug = payload.get("debug") or {}
half = debug.get("replay") or {}
print("RESULT live", arm, "fee" if fee else "no fee", "cycles", len(published), "events", events, "rows", len(debug.get("cycle_rows") or []),
      "replay half", sorted(half) if isinstance(half, dict) else half, "price series", half.get("price_series_entity"), "failures", hass.failed[:3])
print("RESULT manifest", str((debug.get("manifest") or {}).get("replay"))[:300])
