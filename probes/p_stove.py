"""The stove sensor as an on/off entity, at any age, lost or odd: what the detector is told, what is named. And what naming costs. Args: the tree."""
import os
import sys
import time
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_table as t  # noqa: E402
import p_solves as s  # noqa: E402
import asyncio  # noqa: E402
from unittest import mock  # noqa: E402
from heatpump_optimizer import const as c  # noqa: E402

KEY, EID = c.CONF_EXTERNAL_HEAT_ENTITY, "binary_sensor.stove"


def cycle(settings, state, minutes, dead=()):
    """One update cycle; (coordinator, named problems)."""
    s.storage._reset_store_disk()
    t.inp_reset()
    rows = dict(t.K)
    options = {**t.FEATURES, **{k: row[0] for k, row in rows.items()}, KEY: EID, **settings}
    entry = s.FakeEntry(data=dict(s.rig.BASE_DATA), options=options, entry_id="stove")
    states = {}
    for key, row in rows.items():
        value = None if key in dead else row[1]
        states[row[0]] = s.FakeState("unavailable" if value is None else value, attributes=t.attrs(row[0], row[2]), last_updated=t.NOW - timedelta(minutes=1))
    if state is not None:
        at = t.NOW - timedelta(minutes=minutes)
        states[EID] = s.FakeState(state, last_updated=at, last_reported=at)
    for eid, temp in (("climate.r1", 21.0), ("climate.r2", 20.5)):
        states[eid] = s.FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "idle"}, last_updated=t.NOW)
    with mock.patch.object(s.rig, "BASE_STATES", {}):
        _hass, coord = s.rig.build_coord(entry, states)
    asyncio.run(coord._update_current_state())
    return coord


def told(coord):
    health = coord._input_health
    row = {q["input"]: q["problem"] for q in health.details()}
    return f"override {coord._external_heat.last_override if hasattr(coord._external_heat, 'last_override') else coord._external_heat_override(s.reader_of(coord)) if hasattr(s, 'reader_of') else '?'}, {KEY} {'named ' + str(row[KEY]) if KEY in row else 'not named'}, all named {sorted(row)}"


ON, OFF = {"wood_furnace_enabled": True, "external_heat_detection_enabled": True}, {"wood_furnace_enabled": False, "external_heat_detection_enabled": True}
for label, settings in (("furnace on, detection on", ON), ("furnace off", OFF)):
    for state, minutes in (("on", 1), ("on", 4320), ("off", 4320), ("unavailable", 1), ("unknown", 4320), ("maybe", 1), (None, 0), ("1", 4320), ("450", 90)):
        coord = cycle(settings, state, minutes)
        from heatpump_optimizer import inputs as i
        reader = i.entry_reader(coord.hass, coord._ctx._config, now=lambda: t.NOW)
        answer = coord._external_heat_override(reader)
        named = {q["input"]: q["problem"] for q in coord._input_health.details()}
        print(f"{label}: stove {state!r} {minutes} min old: the detector is told {answer}; {'named ' + str(named[KEY]) if KEY in named else 'not named'}; others named {sorted(set(named) - {KEY})}", flush=True)

DEAD = tuple(k for k in t.K if k != KEY)
coord = cycle(ON, "on", 1, DEAD)
health = coord._input_health
n = len(health.details())
best = 9.9
for _ in range(7):
    t0 = time.process_time()
    for _i in range(200):
        health.details()
    best = min(best, (time.process_time() - t0) / 200)
print(f"{n} sensors dead at once: one reading of the problem record takes {best * 1e3:.3f} ms of processor time", flush=True)
