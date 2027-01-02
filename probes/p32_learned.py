"""A home that has learned for half a day, stopped and started again on a cycle's instant, and lived on;
then the replay of its later half, seeded as tools/replay/debug_replay.py seeds one (#5382).

    python3 p32_learned.py live LIVE.json DOWNLOAD.json STORES.json
    python3 p32_learned.py export|snapshot|none LIVE.json DOWNLOAD.json STORES.json

export: the stores as the home had them when it stopped, so the replay starts from what the home started
from, and every later cycle can be laid beside the home's. snapshot: the tool's own choice for a cut
window. none: nothing learned, the comparator. HOME_DOC=heated: install-away.json on fetched prices, a cycle
a quarter, stopped after two hours and lived for two more; else the committed hot-water home. SHOW=HH:MM prints that cycle's differing fields.
"""
import collections, json, math, os, re, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from heatpump_optimizer import coordinator as cm, debugger, const, diagnostics, snapshots
from homeassistant.helpers import storage as stub
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
arm, live_at, download_at, stores_at = sys.argv[1], *map(Path, sys.argv[2:5])
HEATED = os.environ.get("HOME_DOC") == "heated"
ts, minute, step = datetime.fromisoformat, timedelta(minutes=1), timedelta(minutes=15 if HEATED else 30)
START = datetime(2026, 10, 30, 15, tzinfo=timezone.utc) if HEATED else datetime(2026, 1, 15, 0, tzinfo=timezone.utc)
STOP, END = (START + 8 * step, START + 16 * step) if HEATED else (START + 24 * step, START + 44 * step)
def flat(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items(): flat(v, f"{path}.{k}", out)
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node): flat(v, f"{path}[{i}]", out)
    elif isinstance(node, bool) or node is None or isinstance(node, str): out[path] = node
    elif isinstance(node, (int, float)): out[path] = round(float(node), 6)
    return out
def live():
    from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
    import heatpump_optimizer as integration
    from homeassistant.components import recorder
    from homeassistant.helpers import entity_registry as er
    from homeassistant.components.recorder import history
    snapshots.SNAPSHOT_INTERVAL_DAYS = 0.25
    doc = json.loads(Path("tests/replay", "install-away.json" if HEATED else "synthetic-dhw-only.json").read_text())
    late = timedelta(0) if HEATED else timedelta(seconds=17, microseconds=82000)
    filled = {}
    for eid, rows in doc["states"].items():
        attrs, out = None, []
        for r in rows:
            attrs = r[2] if r[2] is not None else attrs
            out.append([(ts(r[0]) + late).isoformat(), r[1], attrs or {}, r[3] if HEATED and len(r) > 3 else None])
        filled[eid] = out
    dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"])
    rec = replay.Recording(filled)
    told = replay.Recording({e: [r for r in rows if ts(r[0]) <= END - step + 5 * minute] for e, rows in filled.items()})
    weather = {**doc["entry"]["data"], **doc["entry"]["options"]}["weather_entity"]
    sensor, quarter = doc.get("price_series_entity"), timedelta(minutes=15)
    def true_price(t):
        """The quarter's own price: what the sensor showed in it, else what stood, past the recording a made curve."""
        rows = rec.rows[sensor]
        inside = [float(r[1]) for r in rows if t <= r[0] < t + quarter and replay._num(r[1]) is not None]
        if inside: return inside[-1]
        stood = [float(r[1]) for r in rows if r[0] <= t and replay._num(r[1]) is not None]
        if stood and t <= rows[-1][0]: return stood[-1]
        return round(2.0 + 1.2 * math.sin(t.timestamp() / 86400 * 2 * math.pi) + 0.3 * math.sin(t.timestamp() / 9000), 4)
    def price_list(now):
        day0 = dt_util.as_utc(dt_util.as_local(now).replace(hour=0, minute=0, second=0, microsecond=0))
        return [{"total": true_price(day0 + n * quarter), "starts_at": dt_util.as_local(day0 + n * quarter).isoformat(), "level": "NORMAL"}
                for n in range(96 * (2 if dt_util.as_local(now).hour >= 13 else 1))]
    def heard(eid, at):
        row = rec.at(eid, at)
        return None if row is None else at if not HEATED else min(at, row[3]) if row[3] else row[0]
    class Hass(replay.Loop, FakeHass): pass
    worker = replay.InProcessWorker(); cm._ensure_worker = lambda: worker
    real_init = cm.HeatPumpOptimizerCoordinator.__init__
    def init(self, *a, **k):
        real_init(self, *a, **k)
        async def none(): self._open_meteo = None
        self._fetch_solar_forecast = none
        async def prices(): self._prices = price_list(dt_util.utcnow())
        if HEATED: self._fetch_tibber_prices = prices
    cm.HeatPumpOptimizerCoordinator.__init__ = init
    async def forecasts(call):
        now, out = dt_util.now(), []
        rows = told.after(weather, now)
        for h in range(48):
            t = dt_util.as_utc(now) + timedelta(hours=h)
            row = next((r for r in reversed(rows) if r[0] <= t), rows[0] if rows else None)
            if row is None: break
            a = row[2]
            out.append({"datetime": t.isoformat(), "temperature": a.get("temperature"), "wind_speed": a.get("wind_speed", 0.0),
                        "precipitation": a.get("precipitation", 0.0), "condition": row[1]})
        return {weather: {"forecast": out}} if out else {}
    disk = Path(tempfile.mkdtemp()); (disk / ".storage").mkdir()
    def boot(at):
        hass = Hass(); hass.config.path = lambda *a: str(Path(disk, *a))
        hass.bus.async_fire = lambda *a, **k: None; hass.config.time_zone = doc["time_zone"]
        hass.services.async_register("weather", "get_forecasts", forecasts)
        if HEATED: er.async_get(hass).add(sensor, unique_id="96a14971", platform="tibber", translation_key="electricity_price")
        for eid in doc["inputs"]:
            row = rec.at(eid, at)
            if row: hass.states.set(eid, FakeState(row[1], last_updated=row[0], last_reported=heard(eid, at), attributes=row[2]))
        return hass
    published = {}
    def keep(at, coord): published[at.isoformat()] = flat(coord.data or {}, "", {})
    def through(hass, coord, since, until):
        marks = [(row[0], 0, eid, row) for eid, row in rec.changes(doc["inputs"], since, until)]
        at = since + minute
        while at <= until: marks.append((at, 1, "", None)); at += minute
        for at, kind, eid, row in sorted(marks, key=lambda m: m[:3]):
            hass.ring(at); dt_util.freeze(at)
            if kind: debugger.collector_for(coord).sample(at, {}); continue
            new = FakeState(row[1], last_updated=at, attributes=row[2])
            old = hass.states.get(eid); hass.states.set(eid, new); hass.fire(eid, old, new)
        hass.ring(until)
        for eid in doc["inputs"]:
            if (state := hass.states.get(eid)) is not None: state.last_reported = heard(eid, until)
        dt_util.freeze(until)
    entry = FakeEntry(data=doc["entry"]["data"], options={**doc["entry"]["options"], const.CONF_DEBUG_COLLECT: True})
    entry.version, entry.minor_version = doc["entry"]["version"], doc["entry"]["minor_version"]
    def setup(hass, at):
        dt_util.freeze(at)
        if not hass.run(integration.async_migrate_entry(hass, entry)): raise SystemExit("migration refused")
        assert hass.run(ha_setup_entry(integration, hass, entry)); hass.settle()
        coord = entry.runtime_data
        if coord._optimization_result is None: hass.run(coord.async_refresh()); hass.settle()
        keep(at, coord); return coord
    hass = boot(START); coord = setup(hass, START); t = START
    while t + step <= END - step:
        until = t + step; through(hass, coord, t, until)
        if until == STOP:
            hass.run(ha_unload_entry(integration, hass, entry)); hass.settle()
            stores_at.write_text(json.dumps({k: json.loads(v) for k, v in stub._DISK.items()}))
            hass = boot(STOP); coord = setup(hass, STOP)
        else:
            hass.run(coord.async_refresh()); hass.settle(); keep(until, coord)
        t = until
    recorder.install(hass)
    for eid, rows in filled.items():
        history.record(hass, eid, [FakeState(r[1], last_updated=ts(r[0]), last_reported=ts(r[3]) if r[3] else ts(r[0]), attributes=r[2]) for r in rows if ts(r[0]) <= t])
    dt_util.freeze(t + 5 * minute)
    for key, text in stub._DISK.items(): (disk / ".storage" / key).write_text(json.dumps({"version": 1, "data": json.loads(text)}))
    payload = hass.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    download_at.write_text(json.dumps({"home_assistant": {"version": "2026.12.0"}, "custom_components": {}, "integration_manifest": {}, "setup_times": {}, "data": payload}, default=str))
    live_at.write_text(json.dumps({"published": published}))
    debug = payload.get("debug") or {}
    print("RESULT live cycles", len(published), "stores at the stop", sorted(k.split("_", 3)[-1] for k in json.loads(stores_at.read_text())),
          "stores in the download", len(debug.get("stores") or {}), "window", (debug.get("replay") or {}).get("window"), "failures", hass.failed[:3])
def beside():
    import debug_ingest, debug_replay, home_download
    bundle = debug_ingest.load_bundle(download_at); half = home_download.replay_half(bundle)
    doc = debug_replay.trim_replay({**half, "issued_prices": home_download.issued_prices(bundle)}, STOP, END)
    stores = {}
    if arm == "export":
        held = {k: v for k, v in json.loads(stores_at.read_text()).items() if k in bundle["stores"] or os.environ.get("ALL")}
        print("RESULT stores at the stop the download does not carry", sorted(set(json.loads(stores_at.read_text())) - set(bundle["stores"])))
        stores, restarted = home_download.seed_documents({**bundle, "stores": held}); print("RESULT learners restarted", restarted)
    elif arm == "snapshot":
        bundle["stores"], restarted = home_download.seed_documents(bundle)
        stores, lines, void = debug_replay.seed_for(bundle, STOP, ts(half["window"]["end"]), cut=True)
        print("RESULT learners restarted", restarted, lines, "void", void)
    seen = {}
    real = cm.HeatPumpOptimizerCoordinator._async_update_data
    async def tick(self):
        data = await real(self); seen[dt_util.utcnow().isoformat()] = flat(data, "", {}); return data
    cm.HeatPumpOptimizerCoordinator._async_update_data = tick
    out = debug_replay.run_seeded(doc, stores or None, int(step.total_seconds() // 60))
    print("RESULT offenders", {k: v for k, v in out["counts"].items() if v}, "cycles", out["cycles"])
    for name, lines in out["results"].items():
        for line in lines[:3] if isinstance(lines, list) else (): print("RESULT named", name, str(line)[:200])
    skip = re.compile(r"(_ms\b|wall|cpu|elapsed|work_|version|next_optimization|_age|ages|last_run|cycle_cost)")
    def differ(a, b):
        if isinstance(a, float) and isinstance(b, float): return abs(a - b) > max(1e-3, 1e-3 * max(abs(a), abs(b)))
        return a != b
    for at, a in sorted(json.loads(live_at.read_text())["published"].items()):
        if ts(at) < STOP: continue
        b = seen.get(at)
        if b is None: print("RESULT", at[11:16], "no such cycle in the replay"); continue
        d = {k: (a.get(k), b.get(k)) for k in {*a, *b} if differ(a.get(k), b.get(k)) and not skip.search(k)}
        tops = collections.Counter(re.split(r"[.\[]", k)[1] for k in d)
        print("RESULT", at[11:16], "fields", len(a), "differ", len(d), dict(tops.most_common(9)))
        if os.environ.get("SHOW") and os.environ["SHOW"] in at[11:16]:
            firsts = {}
            for k in sorted(d): firsts.setdefault(re.sub(r"\[\d+\]", "[]", k), (k, d[k]))
            for k, v in firsts.values(): print("      ", k, v)
live() if arm == "live" else beside()
