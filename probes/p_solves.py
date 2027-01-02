"""Does the value of a slot that the table calls not in use reach the plan? The real solve of one house, with only that value changed.

Args: the tree. Houses: two zone groups with two-zone mode off, no valve and no buffer probe (the buffer room's probe),
and the same house with the valve at 'none' and one zone (the valve target). Prints the plan's cost, its kWh and a hash.
"""
import copy
import dataclasses
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_table as t  # noqa: E402
import p_off as o  # noqa: E402
import asyncio  # noqa: E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402
from harness import FakeEntry, FakeState  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402

cm, rig, c = t.cmod, t.rig, o.c
KEPT = {}


class Stop(Exception):
    pass


async def take(hass, optimizer, inputs):
    KEPT["it"] = (copy.deepcopy(optimizer), copy.deepcopy(inputs))
    raise Stop


def given(settings, without):
    storage._reset_store_disk()
    t.inp_reset()
    rows = {k: v for k, v in t.K.items() if k not in without}
    options = {**t.FEATURES, **{k: row[0] for k, row in rows.items()}, **settings}
    entry = FakeEntry(data=dict(rig.BASE_DATA), options=options, entry_id="solve")
    states = {row[0]: FakeState(row[1], attributes=t.attrs(row[0], row[2]), last_updated=t.NOW - timedelta(minutes=1)) for row in rows.values()}
    for eid, temp in (("climate.r1", 21.0), ("climate.r2", 20.5)):
        states[eid] = FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "idle"}, last_updated=t.NOW)
    KEPT.clear()
    with mock.patch.object(rig, "BASE_STATES", {}):
        _hass, coord = rig.build_coord(entry, states)
    with mock.patch.object(cm, "_await_optimize", take):
        try:
            asyncio.run(coord._async_update_data())
        except Exception as err:  # noqa: BLE001 - the cycle is stopped where the solve would start
            if "it" not in KEPT:
                print("   no solve was asked for:", type(err).__name__, str(err)[:200])
    return KEPT["it"]


def solved(optimizer, inputs, **params):
    opt = copy.deepcopy(optimizer)
    opt.model.params = dataclasses.replace(opt.model.params, **params)
    got = t.optimize_in_process(opt, copy.deepcopy(inputs))
    power = np.asarray(got.power_schedule, dtype=float)
    return hashlib.sha256(np.round(power, 6).tobytes()).hexdigest()[:10], round(float(power.sum()), 3), round(float(getattr(got, "total_cost", 0.0) or 0.0), 4)


def main():
    which = sys.argv[2:] or ["groups", "target"]
    if "groups" in which:
        house = given({c.CONF_TWO_ZONE_MODE: "off", c.CONF_MIXING_VALVE_MODE: "none", c.CONF_ZONE_GROUPS: o.ZONES}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,))
        p = house[0].model.params
        print(f"two zone groups, two-zone mode off, no valve, no buffer probe: buffer_room_current {p.buffer_room_current}, two_zone_enabled {p.two_zone_enabled}", flush=True)
        for room in (18.0, 2.0, None):
            print("   the buffer's room at", room, "->", *solved(*house, buffer_room_current=room), flush=True)
    if "one" in which:
        for mode in ("off", "on"):
            house = given({c.CONF_TWO_ZONE_MODE: mode, c.CONF_MIXING_VALVE_MODE: "none", c.CONF_ZONE_GROUPS: o.ZONES[:1]}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,))
            p = house[0].model.params
            print(f"one zone group, two-zone mode {mode}, no valve, no buffer probe: several_zones {p.several_zones}, groups {len(p.zone_groups)}", flush=True)
            for room in (18.0, 2.0):
                print("   the buffer's room at", room, "->", *solved(*house, buffer_room_current=room), flush=True)
    if "target" in which:
        house = given({c.CONF_TWO_ZONE_MODE: "off", c.CONF_MIXING_VALVE_MODE: "none"}, ())
        for target in (24.0, 29.0):
            print("   one zone, valve mode none: the valve target at", target, "->", *solved(*house, mixing_valve_target=target), flush=True)


if __name__ == "__main__":
    main()
