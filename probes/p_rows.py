"""Mine: rows that say 'not in use' while the value sits in the plan's inputs: does the schedule move? Real solves."""
import copy, dataclasses, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_solves as s, p_off as o
c = o.c; G = {c.CONF_ZONE_GROUPS: o.ZONES}; B = (c.CONF_BUFFER_TANK_TEMP_ENTITY,); F = {"wood_furnace_enabled": False}
def two(n, st, wo, state=None, params=None):
    opt, inp = s.given({c.CONF_TWO_ZONE_MODE: "off", **F, **st}, wo); out = []
    for v in (0, 1):
        i = copy.deepcopy(inp)
        for k, x in (state or {}).items(): setattr(i.state, k, x[v])
        out.append(s.solved(opt, i, **{k: x[v] for k, x in (params or {}).items()}))
    print(n, out, "SAME" if out[0] == out[1] else "MOVED", flush=True)
W = {"mode": c.CONF_MIXING_VALVE_MODE}["mode"]
which = sys.argv[2]
D = {"dhw_temperature": (50.0, 30.0)}
if which == "a":
    for store in ("layered", "tank_in_tank"):
        for z in ({}, G):
            two(f"hot water off, {store}, groups={bool(z)}, no buffer probe", {**z, c.CONF_COMBI_STORE: store, W: "smart_write", "dhw_enabled": False}, B, D)
else:
    two("hot water off, two zone mode on, separate tanks", {c.CONF_TWO_ZONE_MODE: "on", "dhw_enabled": False}, (), D)
    two("hot water off: cold water", {"dhw_enabled": False}, (), None, {"dhw_inlet_current": (8.0, 18.0)})
    two("one zone, no valve, no probe: the tank's room", {W: "none"}, B, None, {"buffer_room_current": (18.0, 2.0)})
    two("control, hot water on", {}, (), D)
