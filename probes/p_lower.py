"""Mine: with two-zone mode off, does the lower floor's thermometer (row: not in use) reach the schedule? Real solves; lower at 20.5 and 17."""
import copy, dataclasses, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_solves as s, p_off as o
c = o.c; G = {c.CONF_ZONE_GROUPS: o.ZONES}
for n, st in {"groups, smart_write, layered, no hot water": {**G, c.CONF_MIXING_VALVE_MODE: "smart_write", c.CONF_COMBI_STORE: "layered", "dhw_enabled": False},
              "one zone, smart_write, tank in tank": {c.CONF_MIXING_VALVE_MODE: "smart_write", c.CONF_COMBI_STORE: "tank_in_tank"},
              "groups, no valve": {**G, c.CONF_MIXING_VALVE_MODE: "none"}, "control: two zones on": {c.CONF_TWO_ZONE_MODE: "on"}}.items():
    opt, inp = s.given({c.CONF_TWO_ZONE_MODE: "off", **st}, ()); out = []
    for low in (20.5, 17.0):
        i = copy.deepcopy(inp); i.state.lower_floor_temperature = low; out.append(s.solved(opt, i))
    print(n, out, "SAME" if out[0] == out[1] else "MOVED", flush=True)
