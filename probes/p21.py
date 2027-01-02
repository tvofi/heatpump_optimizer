"""Null control by value: with the clock held still, every sensor's state and every attribute of 14 houses, for a comparison of two trees.

p21.py <out.json> writes one tree's; p21.py <a.json> <b.json> compares two."""
import json, sys
if len(sys.argv) == 3:
    a, b = (json.load(open(f)) for f in sys.argv[1:])
    SKIP = ("solve_time", "_ms", "elapsed")
    def walk(x, y, at=""):
        if any(s in at.rsplit("/", 1)[-1] for s in SKIP): return
        if isinstance(x, dict) and isinstance(y, dict):
            for k in sorted(set(x) | set(y)):
                if k not in x: yield f"{at}/{k}: only in the second"
                elif k not in y: yield f"{at}/{k}: only in the first"
                else: yield from walk(x[k], y[k], f"{at}/{k}")
        elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
            for i, (p, q) in enumerate(zip(x, y)): yield from walk(p, q, f"{at}[{i}]")
        elif x != y: yield f"{at}: {str(x)[:60]} | {str(y)[:60]}"
    for house in a:
        found = list(walk(a[house], b[house])); n = sum(1 for _ in json.dumps(a[house]).split(","))
        print(f"{house:34s} {len(a[house])} sensors, about {n} values: {len(found)} differences", found[:4])
    sys.exit()

import datetime as _real
T0 = _real.datetime(2027, 1, 15, 20, 7, tzinfo=_real.timezone.utc)
class _Meta(type):
    def __instancecheck__(cls, x): return isinstance(x, _real.datetime)
    def __subclasscheck__(cls, c): return issubclass(c, _real.datetime)
class Still(_real.datetime, metaclass=_Meta):
    @classmethod
    def now(cls, tz=None): return T0.astimezone(tz) if tz else T0.replace(tzinfo=None)
    @classmethod
    def utcnow(cls): return T0.replace(tzinfo=None)
import lib
from lib import *
from homeassistant.util import dt as dt_util
import re, asyncio, os
from datetime import timedelta
from heatpump_optimizer import away as aw
for name, mod in list(sys.modules.items()):
    if name.startswith("heatpump_optimizer") or name == "lib":
        for attr in ("datetime", "_dt"):
            if getattr(mod, attr, None) is _real.datetime: setattr(mod, attr, Still)
dt_util.freeze(T0)
STR = json.load(open(os.path.join(os.path.dirname(integ.__file__), "strings.json")))["entity"]["sensor"]
slug = lambda s: re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", s.lower())).strip("_")
S = lambda v: FakeState(str(v), last_updated=T0 - timedelta(minutes=2))
A = za.ZoneAnswer
GROUPS = (A("Ground floor", ("sensor.g",), "slab", 60.0), A("Bedrooms", ("sensor.b",), "direct", 40.0, day_c=19.0), A("Cellar", (), "none", 30.0, day_c=12.0))
VALVE = {"buffer_tank_volume": 300.0, "mixing_valve_mode": "manual", "topology_layout": "single_tank_valve"}
DHW = {"buffer_tank_volume": 300.0, "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_tank_temp_entity": "sensor.dhw"}
HOUSES = {
    "one floor": ({}, {}, None), "buffer and hot water": (DHW, {"sensor.dhw": S(48)}, None), "valve": (VALVE, {}, None),
    "valve, slab direct": ({**VALVE, "topology_layout": "valve_upper_direct_slab"}, {}, None),
    "two floors": ({"two_zone_enabled": True, "lower_floor_temp_entity": "sensor.low"}, {"sensor.low": S(19.5)}, None),
    "two floors, hot water": ({**DHW, "two_zone_enabled": True, "lower_floor_temp_entity": "sensor.low"}, {"sensor.low": S(19.5), "sensor.dhw": S(44)}, None),
    "three rooms, no groups": ({"room_temperature_entities": ["sensor.g", "sensor.b"]}, {"sensor.g": S(21.2), "sensor.b": S(18.9)}, None),
    "no hot water, night lower": ({"night_min_offset": 2.0}, {}, None),
    "economy": ({}, {}, "economy"), "away": ({}, {}, "away"), "holiday": ({"holiday_calendar_entity": "calendar.h", "holiday_comfort_day": 17.0, "holiday_comfort_night": 16.5},
        {"calendar.h": FakeState("on", attributes={"start_time": "2027-01-15 00:00:00", "end_time": "2027-01-16 00:00:00"}, last_updated=T0)}, None),
    "indoor silent": ({}, {"sensor.indoor": S("unavailable")}, None),
    "three zone groups": ({}, {"sensor.g": S(21.2), "sensor.b": S(18.9)}, "groups"),
    "three zone groups, away": ({}, {"sensor.g": S(21.2), "sensor.b": S(18.9)}, "groups away"),
}
out = {}
for name, (extra, states, mode) in HOUSES.items():
    extra = dict(extra); extra.setdefault("room_temperature_entities", ["sensor.g", "sensor.b"] if mode and "groups" in mode else [])
    c, e = house(GROUPS if mode and "groups" in mode else (), {}, extra=extra, states=states)
    if mode == "economy": c._mode = "economy"
    if mode and "away" in mode: c._away_state = aw.AwayState(active=True, source="switch", setback_temperature=16.0, target_temperature=16.0)
    cycle(c); e.runtime_data = c; got = []
    asyncio.run(sn.async_setup_entry(c.hass, e, lambda ents, *a, **k: got.extend(ents)))
    st = {}
    for ent in got:
        key = getattr(ent, "_attr_translation_key", None) or ent._attr_unique_id.split("_", 1)[1]
        value, at = ent.native_value, getattr(ent, "extra_state_attributes", None) or {}
        st[slug((STR.get(key) or {}).get("name") or key)] = {"state": str(value), "attributes": json.loads(json.dumps(at, default=str))}
    out[name] = st
json.dump(out, open(sys.argv[1], "w")); print(len(out), "houses,", sum(map(len, out.values())), "sensors")
