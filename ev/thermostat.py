import sys
sys.argv = ["cs.py", "none"]
src = open("cs.py").read().split("dt_util.freeze(NOW)\n{")[0]
exec(src)
from heatpump_optimizer import inputs as inp_mod
dt_util.freeze(NOW)
for sensor in ("climate.living", "sensor.living"):
    g = (group(0, sensor_entity=sensor), group(1))
    c = coord({"target_temperature": 21.0, "min_temperature": 19.0, "zone_groups": zg.serialize_zone_groups(g)}, room=21.0, zones=(21.0, 21.5))
    stored = c._ctx._thermal_params.zone_groups[0].sensor_entity
    st = FakeState("heat", attributes={"current_temperature": 23.0, "temperature": 21.0}, last_updated=NOW) if sensor.startswith("climate") else FakeState("23.0", unit="°C", last_updated=NOW)
    c.hass.states.set(sensor, st)
    read = inp_mod.read_groups(cm._live_reader(c), c._ctx._thermal_params.zone_groups, 21.0)
    c.hass.state_listeners = []
    held = ec.CutoffState()
    cut(c, 1.0, 21.0, {"g0": [21.0] * 9, "g1": [21.0] * 9})
    asyncio.run(ec.arm(held, c.arbiter_inputs, boost.held_for(c), lambda _f: None, NOW, entry=c.entry, spawn=lambda coro, **_k: coro.close()))
    with mock.patch.object(ec, "_exempt", lambda *_a: None):
        for ids, act in list(c.hass.state_listeners):
            act(NS(data={"new_state": st}))
    print(sensor, "stored as", stored, "| the learner and the plan read", read, "| listens to", [i for i, _ in c.hass.state_listeners], "| at 23.0 the pump is", "cut" if held.cut_this_cycle else f"not cut ({held.last_held})")
