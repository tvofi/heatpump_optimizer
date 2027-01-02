"""The slot table against the real solve: where a row says nothing stands on a slot, does another value of it change the schedule?

Args: the tree, the seed, how many houses [, "combi" to draw only houses with a combined tank]. The houses are drawn from p_matrix.HOUSE. For each slot
whose row says "not in use" and whose value reaches the plan's inputs, the house is solved twice, with the two values. One line per slot and house.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_matrix as m  # noqa: E402
import p_solves as s  # noqa: E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402
import asyncio  # noqa: E402

p, o, c, t, slot_use = m.p, m.o, m.c, m.t, m.slot_use
KEYS = (c.CONF_BUFFER_ROOM_TEMP_ENTITY, c.CONF_DHW_INLET_ENTITY, c.CONF_DHW_TEMP_ENTITY, c.CONF_LOWER_FLOOR_TEMP_ENTITY)


def given(settings, without, override):
    """The optimizer and its inputs of the first cycle, one slot at another value or dead."""
    s.storage._reset_store_disk()
    t.inp_reset()
    rows = {k: v for k, v in t.K.items() if k not in without}
    options = {**t.FEATURES, **{k: row[0] for k, row in rows.items()}, **settings}
    entry = s.FakeEntry(data=dict(s.rig.BASE_DATA), options=options, entry_id="solve")
    states = {}
    for key, row in rows.items():
        value = override.get(key, row[1])
        states[row[0]] = s.FakeState("unavailable" if value is None else value, attributes=t.attrs(row[0], row[2]), last_updated=t.NOW - timedelta(minutes=1))
    for eid, temp in (("climate.r1", 21.0), ("climate.r2", 20.5)):
        states[eid] = s.FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "idle"}, last_updated=t.NOW)
    s.KEPT.clear()
    with mock.patch.object(s.rig, "BASE_STATES", {}):
        _hass, coord = s.rig.build_coord(entry, states)
    with mock.patch.object(s.cm, "_await_optimize", s.take):
        try:
            asyncio.run(coord._async_update_data())
        except Exception as err:  # noqa: BLE001 - the cycle is stopped where the solve would start
            if "it" not in s.KEPT:
                raise RuntimeError(f"no solve: {type(err).__name__} {str(err)[:120]}") from err
    named = {q["input"]: q["problem"] for q in coord._input_health.details()}
    return s.KEPT["it"], named


def main():
    rng = random.Random(int(sys.argv[2]))
    combi = "combi" in sys.argv[4:]
    for n in range(int(sys.argv[3])):
        pick = {k: rng.randrange(len(v)) for k, v in m.HOUSE.items()}
        settings = {}
        for k, i in pick.items():
            settings.update(m.HOUSE[k][i])
        if combi:
            settings.update({c.CONF_COMBI_STORE: rng.choice(("tank_in_tank", "layered", "uniform")), "dhw_enabled": True, c.CONF_BUFFER_TANK_VOLUME: 300.0,
                             c.CONF_TWO_ZONE_MODE: "off", c.CONF_MIXING_VALVE_MODE: "none", c.CONF_ZONE_GROUPS: None})
            settings.pop(c.CONF_ZONE_GROUPS)
        gone = [name for name in m.OUT if rng.random() < 0.3]
        if combi and "no buffer probe" not in gone:
            gone.append("no buffer probe")
        if combi:
            gone = [g for g in gone if g != "no hot water probe"]
        without = tuple(key for name in gone for key in m.OUT[name])
        config = {**t.FEATURES, **{k: row[0] for k, row in t.K.items() if k not in without}, **settings}
        house = ", ".join(f"{k}={'/'.join(str(x)[:12] for x in v.values())}" for k, v in ((k, m.HOUSE[k][i]) for k, i in pick.items()) if not (combi and k in ("zones", "valve", "hot water", "store", "tank")))
        if combi:
            house = f"one zone, no valve, combined tank {settings[c.CONF_COMBI_STORE]}; " + house
        house += "; " + ", ".join(gone)
        for key in KEYS:
            if key in without or slot_use.slot_in_use(config, key):
                continue
            try:
                (live, named), (other, _), (dead, dead_named) = (given(settings, without, v) for v in ({}, {key: m.OTHER[key]}, {key: None}))
                a, b, d = s.solved(*live), s.solved(*other), s.solved(*dead)
            except Exception as err:  # noqa: BLE001
                print(f"{n} {key}: RAISED {type(err).__name__} {str(err)[:200]} | {house}", flush=True)
                continue
            print(f"{n} {key}: one_store {live[0].model.params.one_store}; another value {'CHANGES' if a[0] != b[0] else 'same'}, dead {'CHANGES' if a[0] != d[0] else 'same'} the schedule "
                  f"{a} {b} {d}; named when dead: {dead_named.get(key)} | {house}", flush=True)


if __name__ == "__main__":
    main()
