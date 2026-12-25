from e1common import *
def drive(age, reads="25"):
    """first space arm: the switch went on ``age`` s ago and the pump still shows its off number"""
    c = _PaCoord(_PA_TUYA, duties="s" * 16)
    cfg(c, heat_pump_switch_entity="switch.hp")
    c.hass.states.set("switch.hp", FakeState("on", last_updated=at(-age)))
    c.device("number.water_set", reads)
    w = [v for e, v in run(c, 0) if e == "water_set"]
    base = armed(c)
    o = [v for e, v in off(c) if e == "water_set"]
    return f"baseline={base} wrote={w} Off_writes={o}"
print("TARGET switched on 3 s ago  :", drive(3))
print("ORDINARY settled an hour ago:", drive(3600, reads="45"))
