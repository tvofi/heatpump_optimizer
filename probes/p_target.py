"""The valve target's row: with no valve (mode none) the table says nothing stands on it. Real solves of houses that differ only in that value.

Args: the tree. Every house has valve mode none and hot water. One line per house: the schedule with the target at 24, at 29 and with the entity dead,
what is named when it is dead, and (the control) the same house behind a valve that writes its set-point, where the target must matter or be named.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_matrix2 as q  # noqa: E402

s, o, c, slot_use, t = q.s, q.o, q.c, q.slot_use, q.t
KEY = c.CONF_MIXING_VALVE_TARGET_ENTITY
NO_BUFFER = (c.CONF_BUFFER_TANK_TEMP_ENTITY,)
HOUSES = {
    "two zones on": ({c.CONF_TWO_ZONE_MODE: "on"}, ()),
    "two zones on, no buffer probe": ({c.CONF_TWO_ZONE_MODE: "on"}, NO_BUFFER),
    "two zone groups": ({c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: o.ZONES}, ()),
    "two zone groups, two-zone mode on": ({c.CONF_TWO_ZONE_MODE: "on", c.CONF_ZONE_GROUPS: o.ZONES}, NO_BUFFER),
    "one zone, combined tank in tank": ({c.CONF_TWO_ZONE_MODE: "off", c.CONF_COMBI_STORE: "tank_in_tank", c.CONF_BUFFER_TANK_VOLUME: 300.0}, NO_BUFFER),
    "two zones on, combined layered tank": ({c.CONF_TWO_ZONE_MODE: "on", c.CONF_COMBI_STORE: "layered", c.CONF_BUFFER_TANK_VOLUME: 300.0}, NO_BUFFER),
}


def line(name, settings, without):
    config = {**t.FEATURES, **{k: row[0] for k, row in t.K.items() if k not in without}, **settings}
    runs = []
    for v in (24.0, 29.0, None):
        try:
            live, named = q.given(settings, without, {KEY: v})
            runs.append((s.solved(*live), named.get(KEY), getattr(live[0].model.params, "mixing_valve_target", None)))
        except Exception as err:  # noqa: BLE001
            runs.append((f"RAISED {type(err).__name__} {str(err)[:160]}", None, None))
    print(f"{name}: row says in use {slot_use.slot_in_use(config, KEY)}; at 24 {runs[0][0]}, at 29 {runs[1][0]}, dead {runs[2][0]}; "
          f"given to the model {[r[2] for r in runs]}; named when dead {runs[2][1]}", flush=True)


for name, (settings, without) in HOUSES.items():
    line(name + ", valve none", {**settings, c.CONF_MIXING_VALVE_MODE: "none"}, without)
line("control: two zones on, valve smart_write", {c.CONF_TWO_ZONE_MODE: "on", c.CONF_MIXING_VALVE_MODE: "smart_write"}, ())
line("control: two zones on, valve passive", {c.CONF_TWO_ZONE_MODE: "on", c.CONF_MIXING_VALVE_MODE: "passive"}, ())
