"""A person's change at a room's thermostat as one wish a room: what the two wish prototypes already answer.

Run from the root of a tree with both (r13-timed-wish-wip and r13-thermostat-wip's patch): PYTHONPATH=tests/hastub python3 wish.py
"""
import os
import sys
import types
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "custom_components")]
from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import optimizer as O, thermostat as T, wishes, zone_solver as Z  # noqa: E402
from heatpump_optimizer.zone_groups import zone_place  # noqa: E402

TZ = ZoneInfo("Europe/Berlin")
dt_util.DEFAULT_TIME_ZONE = TZ
ROOMS = [f"room{i:02d}" for i in range(20)]
cfg = O.OptimizationConfig(zones=tuple(Z.ZoneComfort(r, (r,), 21.0, 19.0, 18.0, 24.0) for r in ROOMS))
day, night, start, end = cfg._comfort_pair(datetime(2027, 1, 13, 12, tzinfo=TZ))
print(f"house: day from {start}, night from {end}")
print("1. the end of a change made at ... (C6: the next day or night, two hours at least)")
for at in ("2027-01-13T12:00", "2027-01-13T21:30", "2027-01-13T23:30", "2027-01-14T05:30", "2027-03-28T01:30", "2027-10-31T01:30"):
    now = datetime.fromisoformat(at).replace(tzinfo=TZ)
    till = T.rest_of(cfg, now)
    print(f"   {at}  {till.isoformat()}  {(till.timestamp() - now.timestamp()) / 3600:.1f} h")
now = datetime(2027, 1, 13, 12, tzinfo=TZ)
print("2. a room's own hours: rest_of(the room's config) differs from the house's:", T.rest_of(T.of_zone(cfg, zone_place("room03")), now) != T.rest_of(cfg, now),
      "; a zone's comfort record has hours:", any("start" in f or "hour" in f for f in Z.ZoneComfort.__dataclass_fields__))
book = wishes.Wishes()


def wish(room, value, until):
    book.put(wishes.Wish(wishes.ROOM, zone_place(room), None, until, value, value < 21.0))


def aims(rooms):
    import dataclasses
    c = dataclasses.replace(cfg, asked=T.asked_of(book))
    zs = Z.zone_configs(c)
    return {r: (zs[ROOMS.index(r)].asked_at(now), zs[ROOMS.index(r)].get_comfort_temp(12.0, now)) for r in rooms}


till = T.rest_of(cfg, now)
for r, v in (("room00", 12.0), ("room01", 19.5), ("room02", 23.0), ("room03", 27.0)):
    wish(r, v, till)
print("3. what the plan aims at where a thermostat was turned to ... (band 18 to 24)")
for r, (asked, aim) in aims(("room00", "room01", "room02", "room03")).items():
    print(f"   {book.get(wishes.ROOM, zone_place(r)).value:5.1f}: {aim:5.1f}")
T.settle(book, cfg, "auto", 22.0, T.HOUSE, now, dial=True)
print("4. the house is turned to 22 after that: room wishes left:", sum(k[1] != T.HOUSE for k in book.held), "; the house's:", sum(k[1] == T.HOUSE for k in book.held))
book = wishes.Wishes()
for r in ROOMS:
    wish(r, 17.0, till)
hass, entry, due = FakeHass(), FakeEntry(), []
pending = []
wishes.async_call_later = lambda h, s, cb: pending.append((s, cb)) or (lambda: None)
timer = wishes.EndTimer()
first = book.next_end()
timer.arm(first.until, now, hass, entry, lambda: due.append(len(book.lapse(till))))
for s, cb in pending:
    cb(till)
print(f"5. 20 wishes to one end: calls due {len(due)}, wishes ended in it {due}, seconds {pending[0][0]:.0f}")
