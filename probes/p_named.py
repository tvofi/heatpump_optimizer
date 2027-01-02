"""Notes 9's two rows through the real coordinator: is a dead sensor named in each house? Args: the tree."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_matrix2 as q  # noqa: E402

o, c, t = q.o, q.c, q.t
B, H = c.CONF_BUFFER_ROOM_TEMP_ENTITY, c.CONF_INDOOR_HUMIDITY_ENTITY
bare = {c.CONF_MIXING_VALVE_MODE: "none"}
for name, key, settings, without in (
    ("one zone group, two-zone mode off, no buffer probe", B, {**bare, c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: o.ZONES[:1]}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,)),
    ("one zone group, two-zone mode on, no buffer probe", B, {**bare, c.CONF_TWO_ZONE_MODE: "on", c.CONF_ZONE_GROUPS: o.ZONES[:1]}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,)),
    ("one zone group and a buffer probe", B, {**bare, c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: o.ZONES[:1]}, ()),
    ("one zone group behind a valve, no buffer probe", B, {c.CONF_MIXING_VALVE_MODE: "smart_write", c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: o.ZONES[:1]}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,)),
    ("two zone groups, two-zone mode off, no buffer probe", B, {**bare, c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: o.ZONES}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,)),
    ("two zone groups, two-zone mode on, no buffer probe", B, {**bare, c.CONF_TWO_ZONE_MODE: "on", c.CONF_ZONE_GROUPS: o.ZONES}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,)),
    ("two floors, no buffer probe", B, {**bare, c.CONF_TWO_ZONE_MODE: "on"}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,)),
    ("one zone, no buffer probe", B, {**bare, c.CONF_TWO_ZONE_MODE: "off"}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,)),
    ("mould guard on", H, {"mold_guard_enabled": True}, ()),
    ("mould guard off", H, {"mold_guard_enabled": False}, ()),
):
    (_opt, _in), named = q.given(settings, without, {key: None})
    print(f"{name}: a dead {key} is {'named ' + str(named[key]) if key in named else 'not named'}", flush=True)
