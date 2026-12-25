from e1common import *
def drive(lag, takes=True, duties="s" * 16, later=(), switch=True, before=(), edit="47"):
    """armed 40 in an earlier run, supply off, switch-on, the arbiter's write, a person's edit 5 min on, Off"""
    c = _PaCoord(_PA_TUYA, duties=duties)
    if switch:
        cfg(c, heat_pump_switch_entity="switch.hp")
        c.hass.states.set("switch.hp", FakeState("on", last_updated=at(-3600)))
    c.device("number.water_set", "40"); run(c, 0)
    if switch:
        c.hass.states.set("switch.hp", FakeState("off", last_updated=at(300)))
        c.device("number.water_set", "25"); run(c, 540)
        c.hass.states.set("switch.hp", FakeState("on", last_updated=at(600)))
    def passed(s, ok=True):
        asyncio.run(pa.apply(c, at(s)))
        for _d, _s, data in c.hass.services.calls:
            if data["entity_id"] != "number.water_set" or ok:
                c.device(data["entity_id"], str(data.get("option", data.get("value"))))
        c.hass.services.calls.clear()
    passed(600, takes)
    passed(600 + lag)
    for s in (660, 720, 780): passed(s)
    for s in before: passed(s)
    c.device("number.water_set", edit); passed(before[-1] + 60 if before else 900); passed(960 if not before else before[-1] + 120)
    for s in later: passed(s)
    base = armed(c)
    wrote = [v for e, v in off(c) if e == "water_set"]
    return f"baseline={base} Off_writes={wrote} water_after={state(c, 'number.water_set')}"
for lag in (0.0, 3.0, 25.0):
    print(f"TARGET lag {lag}: ", drive(lag))
print("TARGET dropped first write:", drive(3.0, takes=False))
print("OTHER  edit after a later plan write (00:31, idle step):", drive(3.0, duties="ss" + "-" * 6, before=(1860, 1920)))
print("ORDINARY no switch:", drive(3.0, switch=False))
