"""Mine: hot water off, the tank probe at 50 and at 30: any field of the solve's answer moves? Control: the same with hot water on."""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_solves as s, p_off as o, p_table as t
c = o.c; B = (c.CONF_BUFFER_TANK_TEMP_ENTITY,)
def flat(x): return {k: repr(v) for k, v in vars(x).items() if "time_ms" not in k and "timestamps" not in k and "work" not in k}
def go(n, st, wo):
    opt, inp = s.given({"wood_furnace_enabled": False, **st}, wo); r = []
    print("   input fields:", [k for k in vars(inp) if "state" in k or "dhw" in k][:12]) if "on" in sys.argv else None
    for v in (50.0, 30.0):
        i = copy.deepcopy(inp)
        for h in [i] + [getattr(i, k) for k in vars(i)]:
            if hasattr(h, "dhw_temperature"): h.dhw_temperature = v
        r.append(flat(t.optimize_in_process(copy.deepcopy(opt), i)))
    print(n, "moved:", sorted(k for k in r[0] if r[0][k] != r[1].get(k))[:8], flush=True)
W = {c.CONF_TWO_ZONE_MODE: "off", c.CONF_MIXING_VALVE_MODE: "smart_write"}
if sys.argv[2] == "on": go("control: hot water on, separate tanks", {**W}, ())
if sys.argv[2] == "off":
    go("hot water off, separate tanks", {**W, "dhw_enabled": False}, ())
    for st in ("layered", "tank_in_tank"): go(f"hot water off, {st}, no buffer probe", {**W, "dhw_enabled": False, c.CONF_COMBI_STORE: st}, B)
if sys.argv[2] == "combi": go("control: hot water on, layered", {**W, c.CONF_COMBI_STORE: "layered"}, B)
