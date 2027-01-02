"""No wish anywhere: the published data, every entity, every service call, every MQTT publish and every stored document, over three cycles. p10.py OUT first step"""
import json, sys, asyncio, hashlib
sys.path.insert(0, "dev/audit/rounds/round13/D8/s1")
import d8common as d
from dataclasses import replace
from heatpump_optimizer import work, coordinator as cm
from heatpump_optimizer.optimizer import optimize_in_process
from homeassistant.helpers import storage


async def solve(_hass, optimizer, inputs, *_a, **_k):
    return optimize_in_process(optimizer, replace(inputs, limits=replace(inputs.limits, work_budget=work.LEAST_UNITS / 4)))

cm._await_optimize = solve
ACT = {"heat_pump_switch_entity": "switch.hp", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "dhw_setpoint_entity": "number.dhw",
       "ecl110_command_topic": "ecl/cmd", "ecl110_displace_set_topic": "ecl/set"}
d.TOGGLES["comfort_dhw_only"] = ({**d.DHW, "heat_pump_mode_entity": "select.hp_mode"}, {"select.hp_mode": "DHW"}, "comfort")
d.TOGGLES["boost_cool"] = ({**d.DHW, "heat_pump_mode_entity": "select.hp_mode"}, {"select.hp_mode": "cool"}, "boost")
d.TOGGLES["comfort_presence"] = (d.TOGGLES["away"][0], d.TOGGLES["away"][1], "comfort")
d.TOGGLES["boost_presence"] = (d.TOGGLES["away"][0], d.TOGGLES["away"][1], "boost")
d.TOGGLES["off_presence"] = (d.TOGGLES["away"][0], d.TOGGLES["away"][1], "off")
d.TOGGLES["economy_presence"] = (d.TOGGLES["away"][0], d.TOGGLES["away"][1], "economy")


def plain(x):
    return json.loads(json.dumps(x, default=str, sort_keys=True))


def run(top, tog):
    storage._reset_store_disk(); box = {}
    from harness import FakeState
    def prepare(coord): box["c"] = coord
    def tick(coord, i):
        now = d.T0
        for e, v, a in (("switch.hp", "on", {}), ("number.flow", "35", {"min": 20, "max": 55, "step": 1}), ("number.dhw", "50", {"min": 40, "max": 63, "step": 1})):
            coord.hass.states.set(e, FakeState(v, attributes=a, last_updated=now))
    rows = d.run_cell(top, tog, extra_config=ACT, prepare=prepare, cycles=3, tick=tick)
    hass = box["c"].hass
    return {"data": [plain(x[0]) for x in rows], "ents": [plain(x[1]) for x in rows], "calls": [plain([a, b, c]) for a, b, c in hass.services.calls],
            "disk": {k: json.loads(v) for k, v in storage._DISK.items()}}

out = {}
for top, tog in d.cells()[int(sys.argv[2])::int(sys.argv[3])]:
    try:
        out[f"{top}/{tog}"] = run(top, tog)
    except Exception as e:
        out[f"{top}/{tog}"] = repr(e)
    print(top, tog, len(out[f"{top}/{tog}"].get("calls", [])) if isinstance(out[f"{top}/{tog}"], dict) else out[f"{top}/{tog}"][:200], flush=True)
json.dump(out, open(sys.argv[1], "w"))
