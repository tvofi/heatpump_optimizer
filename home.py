"""One home over simulated days: the real notifier, floor-return watch, issues and message table of the checkout, a repair
registry that restarts as Home Assistant's does (reg.py), a clock of its own, and the shipped notifications blueprint's
three branches (message, end of quiet hours, start) as they are written there. Run from the root of a checkout:
PYTHONPATH=tests:tests/hastub python3 <probe>.py
Works at heads from b5d3054f28 on: where the blueprint names a reader, this home's automation does too.
"""
from __future__ import annotations

import asyncio
import inspect
import json
import pathlib
import sys
import types
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import reg  # noqa: E402
import harness  # noqa: E402,F401
from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.core import CoreState, Event  # noqa: E402
from homeassistant.util import dt as clock  # noqa: E402

REG = reg.install()
from heatpump_optimizer import issues, messages, notifier, rooms  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

READER = "reader" in inspect.signature(notifier.waiting).parameters
T0 = datetime(2027, 1, 11, 12, 0, tzinfo=timezone.utc)
TEXTS = {p.stem: json.loads(p.read_text("utf-8")) for p in (pathlib.Path(notifier.__file__).parent / "translations").glob("*.json")}


def texts(hass, language, category, integration=None):
    return {f"component.heatpump_optimizer.{category}.{k}.{part}": t for k, parts in TEXTS[language][category].items() for part, t in parts.items()}


class Coord:
    mode, last_update_success = "auto", True

    def __init__(self, config):
        self.effective_config, self.listeners, self.data = EntryConfig.from_mapping(config), [], None
        self.room, self.floor = 21.0, 20.0

    def async_add_listener(self, cb, context=None):
        self.listeners.append(cb)
        return lambda: self.listeners.remove(cb)

    def measured_beside_floor(self, now):
        return self.room, self.floor


GROUPS = ("house", "pump", "hot_water", "prices", "sensors", "plan", "manual", "money")


class Home:
    """``quiet``: start and end hour, local time = UTC here. ``each(home)`` runs in each cycle before the listeners, as the
    coordinator's own checks do."""

    def __init__(self, name="h", quiet=(22.0, 7.0), each=None, **config):
        self.name, self.quiet, self.now, self.ticks, self.each = name, quiet, T0, 0.0, each
        self.config = {"indoor_temp_entity": "sensor.indoor", **config}
        self.phone, self.log, self.waits, self.ran = [], [], [], None
        self.hass = None

    async def start(self):
        """Home Assistant started at ``now``, its automation armed; the start branch of the blueprint with it."""
        REG.restart()
        self.hass, self.entry = FakeHass(), FakeEntry(entry_id=self.name)
        self.entry.title = "Home"
        self.hass.state, self.hass.config.language = CoreState.running, "en"
        self.coord, self.saves, self.waits = Coord(self.config), [], []
        self.entry.async_create_background_task = lambda hass, coro, name, eager_start=True: self.saves.append(coro)
        self.silence = issues.FloorReturnWatch(self.hass, self.name) if hasattr(issues, "FloorReturnWatch") else None
        clock.freeze(self.now)
        await notifier.async_setup_notifier(self.hass, self.entry, self.coord)
        await self.settle()
        await self.timers()
        ended = self.ended()
        if not self.is_quiet() and (READER or self.ran is not None and self.ran < ended):
            self.waits.append((self.now + timedelta(minutes=15), ended))
        self.ran = self.now  # the run has begun: last_triggered is set, whatever its conditions then say
        self.say("start")
        return self

    def say(self, what):
        self.log.append(f"{self.now:%d %H:%M} {what}")

    def is_quiet(self, at=None):
        a, b = self.quiet
        h = (at or self.now).hour + (at or self.now).minute / 60
        return (a <= b and a <= h < b) or (a > b and (h >= a or h < b))

    def ended(self):
        end = self.now.replace(hour=int(self.quiet[1]), minute=0, second=0)
        return end if self.now >= end else end - timedelta(days=1)

    async def settle(self):
        while self.saves:
            await self.saves.pop(0)

    async def timers(self):
        """Run what was armed for a moment that has come; a short wait (the start's minute, a burst's ten seconds) counts as over."""
        ahead = getattr(self, "ahead", [])
        for timer in list(getattr(self.hass, "timers", [])):
            if not any(timer is t for t, _due in ahead):
                ahead.append((timer, self.ticks + (0.0 if timer[0] <= 60.0 else timer[0])))
        armed = {id(t) for t in getattr(self.hass, "timers", [])}
        due = [(t, at) for t, at in ahead if at <= self.ticks and id(t) in armed]
        self.ahead = [(t, at) for t, at in ahead if at > self.ticks and id(t) in armed]
        for timer, _at in due:
            if timer in self.hass.timers:
                self.hass.timers.remove(timer)
                timer[1](self.now)
        await self.settle()

    def _heard(self, since):
        for event, data in self.hass.bus.fired[since:]:
            if event==notifier.EVENT_MESSAGE:
                self.ran = self.now
                quiet = self.is_quiet()
                self.say(f"told {data['id']} ({data['urgency']}{', quiet' if quiet else ''})")
                if data["group"] in GROUPS and (data["urgency"]=="act_now" or not quiet):
                    self.phone.append((self.now, data["id"], data["message"]))

    async def _ask(self, until):
        a, b = self.quiet
        began = until.replace(hour=int(a), minute=int(a % 1 * 60)) - timedelta(days=1 if a > b else 0)
        asked = (notifier.waiting(self.entry, began, min(until, self.now), GROUPS, "automation." + self.name) if READER
                 else notifier.waiting(self.coord, began, until))
        for m in asked:
            if m["group"] in GROUPS:
                self.phone.append((self.now, m["id"], m["message"]))
                self.say(f"asked: {m['id']}")

    async def cycle(self, minutes=15, failed=False, **data):
        """One coordinator update ``minutes`` on, or a ``failed`` one; the end of quiet hours and a start's wait fall where they fall."""
        before = self.now
        self.now += timedelta(minutes=minutes)
        self.ticks += minutes * 60.0
        end = self.now.replace(hour=int(self.quiet[1]), minute=0, second=0)
        if before < end <= self.now:
            clock.freeze(end)
            keep, self.now = self.now, end
            self.ran = end
            self.say("quiet hours end")
            await self._ask(end)
            self.now = keep
        for at, until in [w for w in self.waits if w[0] <= self.now]:
            self.waits.remove((at, until))
            self.say("the start's wait is over")
            await self._ask(until)
        clock.freeze(self.now)
        since = len(self.hass.bus.fired)
        n = len(REG.log)
        self.coord.data = {"plan_stale": False, "input_problems": [], **data}
        if hasattr(rooms, "was_read"):
            rooms.was_read(self.coord)
        if failed:  # Home Assistant tells its listeners of the first failed update only
            first, self.coord.last_update_success = self.coord.last_update_success, False
            if first:
                for cb in list(self.coord.listeners):
                    cb()
            await self.settle()
            await self.timers()
            self._heard(since)
            return
        self.coord.last_update_success = True
        if self.silence is not None:
            self.silence.handle(self.coord.data)
        if self.each is not None:
            self.each(self)
        for cb in list(self.coord.listeners):
            cb()
        if len(REG.log) > n:
            for cb in self.hass.bus.listeners_for("repairs_issue_registry_updated"):
                cb(Event("repairs_issue_registry_updated", {"domain": "heatpump_optimizer", "issue_id": "x", "action": "create"}))
        await self.settle()
        await self.timers()
        self._heard(since)

    def stop(self, minutes=5):
        self.say("stop")
        self.now += timedelta(minutes=minutes)
        self.ticks += minutes * 60.0

    def on_phone(self, what):
        return [f"{at:%d %H:%M}" for at, oid, _m in self.phone if oid.startswith(what)]


def world(home_of):
    """Run ``home_of`` under the shipped texts and the home's own run clock."""
    homes = []

    def made(*a, **k):
        REG.issues.clear()
        homes.append(Home(*a, **k))
        return homes[-1]
    ticks = types.SimpleNamespace(monotonic=lambda: homes[-1].ticks if homes else 0.0)
    with mock.patch.object(notifier, "async_get_cached_translations", texts), mock.patch.object(notifier, "time", ticks):
        try:
            return asyncio.run(home_of(made))
        finally:
            clock.freeze(None)
