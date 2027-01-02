"""The five older events, which old blueprints and the owner's own automations hear: the same payloads, restarts included, through
the notifier of two checkouts. Prints one line an event kind and a digest of all of them; equal digests mean nothing changed."""
import asyncio
import collections
import hashlib
import json
import pathlib
import random
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import reg
import harness  # noqa: F401
from harness import FakeEntry, FakeHass
try:
    from homeassistant.core import CoreState
except ImportError:  # an older checkout's stub: its notifier does not ask
    CoreState = None
from homeassistant.util import dt as clock

REG = reg.install()
from heatpump_optimizer import notifier
from heatpump_optimizer.entry_config import EntryConfig

OLD = ("monthly_receipt", "comfort_at_risk", "input_stale", "plan_stale", "manual_plan_released")
NOW = datetime(2027, 1, 11, 12, 0, tzinfo=timezone.utc)


class Bus:
    def __init__(self):
        self.fired = []

    def async_fire(self, event, data=None, *more, **named):
        self.fired.append((event, dict(data or {})))

    def async_listen(self, *what, **named):
        return lambda: None

    async_listen_once = async_listen


class Coord:
    mode, last_update_success = "auto", True

    def __init__(self):
        self.effective_config, self.listeners, self.data = EntryConfig.from_mapping({"indoor_temp_entity": "sensor.i"}), [], None

    def async_add_listener(self, cb, context=None):
        self.listeners.append(cb)
        return lambda: None

    def measured_beside_floor(self, now):
        return 21.0, 20.0


def payload(r, at, seen):
    data = {}
    if r.random() < 0.95:
        data["plan_stale"], data["plan_age_minutes"] = r.random() < 0.2, r.choice((None, 95.0, 300.0))
    if r.random() < 0.95:
        data["input_problems"] = [
            {"input": i, "entity_id": "sensor." + i, "problem": r.choice(("stale", "stale", "unavailable", "range")), "age_minutes": r.choice((None, 31.0, 400.0)), "max_age_minutes": 30.0}
            for i in ("indoor_temp_entity", "dhw_temp_entity", "floor_return_temp_entity") if r.random() < 0.25]
    if r.random() < 0.9:
        room = r.choice((19.4, 19.96, 20.0, 20.5))
        data["min_temperature"], data["peak_guard_suppressing"] = 20.0, r.random() < 0.3
        data["horizon"] = {"t": [at.isoformat()], "room": [r.choice((room, None))], "space_reason": [r.choice(("idle_fuse", "", "price"))]}
    if at < datetime.fromisoformat(seen["ends"]):  # the payload names a manual plan for as long as it is in force
        data["manual_plan"] = {"expires_at": seen["ends"], "released_space": [{"step": i, "reason": "safety"} for i in range(r.randrange(3))],
                               "released_dhw": [{"step": 1, "reason": "safety"}] if r.random() < 0.3 else []}
    if r.random() < 0.02:
        seen["ends"] = (at + timedelta(hours=5)).isoformat()
    if r.random() < 0.9:
        data["insight"] = {"monthly_report": {"month": seen["month"], "total_sek": 812.4} if r.random() < 0.9 else None}
        data["savings_months"], data["currency"] = [{"month": seen["month"], "savings_sek": r.choice((None, 120.0, -15.0)), "savings_pct": 13.0}], "SEK"
    if r.random() < 0.01:
        seen["month"] = f"2027-{r.randrange(1, 13):02d}"
    return data


async def main():
    digest, kinds, n = hashlib.sha256(), collections.Counter(), 0
    for seed in range(40):
        r, at, seen = random.Random(seed), NOW, {"ends": (NOW + timedelta(hours=3)).isoformat(), "month": "2026-12"}
        for run in range(4):
            REG.restart()
            hass, entry, saves = FakeHass(), FakeEntry(entry_id=f"e{seed}"), []
            hass.bus = Bus()
            entry.title, hass.state, hass.config.language = "Home", CoreState and CoreState.running, "en"
            entry.async_create_background_task = lambda h, coro, name, eager_start=True: saves.append(coro)
            clock.freeze(at)
            coord = Coord()
            await notifier.async_setup_notifier(hass, entry, coord)
            for _ in range(r.randrange(5, 60)):
                at += timedelta(minutes=15)
                clock.freeze(at)
                coord.data = payload(r, at, seen)
                for cb in list(coord.listeners):
                    cb()
                while saves:
                    await saves.pop(0)
                n += 1
            for event, data in hass.bus.fired:
                kind = event.removeprefix("heatpump_optimizer_")
                if kind in OLD:
                    kinds[kind] += 1
                    digest.update(json.dumps([seed, run, kind, data], sort_keys=True, default=str).encode())
    clock.freeze(None)
    print(f"{n} payloads, 160 runs: {dict(sorted(kinds.items()))} digest {digest.hexdigest()[:16]}")
asyncio.run(main())
