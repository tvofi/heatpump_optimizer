from e1common import *
def build():
    c = _PaCoord(_PA_TUYA, duties="s" * 16)
    cfg(c, heat_pump_switch_entity="switch.hp")
    c.hass.states.set("switch.hp", FakeState("on", last_updated=at(-3600)))
    run(c, 0); run(c, 60)
    plan_v = float(state(c, "number.water_set"))
    c.hass.states.set("switch.hp", FakeState("off", last_updated=at(300))); run(c, 300)
    c.device("number.water_set", "25")           # what the pump reports after the switch-on
    c.hass.states.set("switch.hp", FakeState("on", last_updated=at(600)))
    return c, plan_v
def first_rewrite(times):
    c, plan_v = build()
    for s in times:
        w = [v for e, v in run(c, 600 + s) if e == "water_set"]
        if w: return f"rewrite {w[0]} at +{s}s misses={pa.state_for(c).misses.get('space_setpoint')}"
    return "no rewrite"
print("TARGET pass every second:", first_rewrite(range(0, 200)))
print("TARGET switch-on pass + minute ticks:", first_rewrite([0, 60, 120, 180]))
c = _PaCoord(_PA_TUYA, duties="s" * 16); run(c, 0); c.device("number.water_set", "25")
print("ORDINARY settled, no switch:", [(s, run(c, s)) for s in (10, 30)], pa.state_for(c).misses)
