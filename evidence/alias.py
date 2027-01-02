"""The fault and its null through other entities: mode by input_select, the power switch as climate or input_boolean, a pump with a fault or defrost flag."""
import json
import rf
import plants as P
from harness import FakeState
real = P._r11ar_hass
def hass(*a, **k):
    h = real(*a, **k)
    h.states.set("input_select.pump_mode", h.states.get("select.pump_mode"))
    for e in ("climate.hp", "input_boolean.hp"): h.states.set(e, h.states.get("switch.hp"))
    h.states.set("binary_sensor.defrost", FakeState("off"))
    return h
P._r11ar_hass = hass
K = {"select": {}, "input_select": {"heat_pump_mode_entity": "input_select.pump_mode"}, "climate": {"heat_pump_switch_entity": "climate.hp"},
     "input_boolean": {"heat_pump_switch_entity": "input_boolean.hp"}, "defrost": {"heat_pump_defrost_entity": "binary_sensor.defrost"},
     "wood": {"topology_layout": "two_tank_4way", "wood_furnace_enabled": True, "wood_tank_volume": 750.0}, "combi": {"combi_store": "layered", "dhw_combi_tank_enabled": True, "buffer_tank_volume": 500.0}}
S = ["d---", "----", "dd--", "d---", "----", "----", "dd--", "d---"]
for n, x in K.items():
    for opts in ("single", "nocomb", "both"):
        for out in (0.0, 8.0):
            # the idle step of the old plan is turned into hot water 5 min into it: heating from the hold is 4 min old
            r = rf.run(rf.changing(["d---", "-d--", "d---", "-d--", "d---", "-d--", "d---", "----"]), out=out, every=30, land=8, extra=x, opts=opts, tank0=34.0, minutes=150)
            s = rf.summary(r); print(n, opts, out, {q: s[q] for q in ("heat_mode_in_dhw", "heat_run_in_dhw", "d_starts", "kwh_s", "kwh_d", "room_end", "tank_end", "modes")}, flush=True)
