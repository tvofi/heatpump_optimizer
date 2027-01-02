"""A home over simulated days: the real notifier, outbox, cold watch, issues and table; timers fire when due."""
import asyncio, json, pathlib, sys, types
from datetime import datetime, timedelta, timezone
from unittest import mock
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import reg
import harness  # noqa: F401
from harness import FakeEntry, FakeHass
from homeassistant.core import CoreState, Event
from homeassistant.util import dt as clock
REG = reg.install()
from heatpump_optimizer import issues, messages, notifier, rooms
from heatpump_optimizer.entry_config import EntryConfig
TEXTS = {p.stem: json.loads(p.read_text("utf-8")) for p in (pathlib.Path(notifier.__file__).parent / "translations").glob("*.json")}
def texts(hass, language, category, integration=None):
    return {f"component.heatpump_optimizer.{category}.{k}.{part}": t for k, parts in TEXTS[language][category].items() for part, t in parts.items() if isinstance(t, str)}
NOW = {"ticks": 0.0}
class Coord:
    mode = "auto"; last_update_success = True
    def __init__(s, config): s.effective_config, s.listeners, s.data, s.room, s.floor = EntryConfig.from_mapping(config), [], None, 21.0, 20.0
    def async_add_listener(s, cb, context=None):
        s.listeners.append(cb); return lambda: s.listeners.remove(cb)
    def measured_beside_floor(s, now): return s.room, s.floor
class Home:
    def __init__(s, t0=datetime(2027, 1, 11, 12, tzinfo=timezone.utc), eid="h", **config):
        s.now, s.eid, s.config, s.timers, s.saves, s.out = t0, eid, {"indoor_temp_entity": "sensor.indoor", **config}, [], [], []
    async def start(s):
        REG.restart(); s.hass, s.entry = FakeHass(), FakeEntry(entry_id=s.eid); s.entry.title = "Home"
        s.hass.state, s.hass.config.language = CoreState.running, "en"; s.coord = Coord(s.config); s.seen = 0; s.timers = []; s.nlog = len(REG.log)
        s.entry.async_create_background_task = lambda hass, coro, name=None, eager_start=True: s.saves.append(coro)
        clock.freeze(s.now)
        def later(hass, delay, action):
            row = [s.now + timedelta(seconds=float(delay)), action]; s.timers.append(row)
            return lambda: s.timers.remove(row) if row in s.timers else None
        notifier.async_call_later = later
        await notifier.async_setup_notifier(s.hass, s.entry, s.coord); await s.flush(); return s
    async def flush(s):
        while s.saves: await s.saves.pop(0)
        if len(REG.log) > s.nlog:
            s.nlog = len(REG.log)
            for cb in s.hass.bus.listeners_for("repairs_issue_registry_updated"):
                cb(Event("repairs_issue_registry_updated", {"domain": "heatpump_optimizer", "issue_id": "x", "action": "create"}))
            while s.saves: await s.saves.pop(0)
        fired = s.hass.bus.fired
        for ev, d in fired[s.seen:]:
            if ev == notifier.EVENT_MESSAGE: s.out.append((s.now, d["id"], d["urgency"], d["group"], d["message"]))
        s.seen = len(fired)
    async def cycle(s, minutes=30, cycles=True, **data):
        end = s.now + timedelta(minutes=minutes)
        while due := sorted((t for t in s.timers if t[0] <= end), key=lambda t: t[0]):
            row = due[0]; s.timers.remove(row); NOW["ticks"] += max(0.0, (row[0] - s.now).total_seconds()); s.now = max(s.now, row[0]); clock.freeze(s.now); row[1](s.now); await s.flush()
        NOW["ticks"] += (end - s.now).total_seconds(); s.now = end; clock.freeze(s.now)
        if cycles:
            rooms.was_read(s.coord)
            s.coord.data = {"mode": s.coord.mode, "plan_stale": False, "input_problems": [], **data}
            for cb in list(s.coord.listeners): cb()
        await s.flush()
def run(body):
    REG.issues.clear()
    with mock.patch.object(notifier, "async_get_cached_translations", texts), mock.patch.object(notifier, "time", types.SimpleNamespace(monotonic=lambda: NOW["ticks"])):
        try: return asyncio.run(body())
        finally: clock.freeze(None)
