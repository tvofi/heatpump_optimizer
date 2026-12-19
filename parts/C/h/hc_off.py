"""D6-s1 harness: docs/heat-curve.md off-mode claims vs coordinator behaviour.
Run from a worktree root: PYTHONPATH=tests/hastub python3 <this> [repo_root]
Drives HeatPumpOptimizerCoordinator.async_set_mode(MODE_OFF) after one publish,
records the displace that reaches each MQTT topic and the entity on off, and
compares with the doc's sentences:
  A "off [commands] your minimum"  -> off-mode displace == ecl110_displace_min
  B "The MQTT topics are not written on off." -> zero MQTT publishes on off
Key: the mqtt.publish / number.set_value service calls the coordinator makes.
"""
import asyncio, json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, os.path.join(root, "custom_components"))
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.const import MODE_OFF
doc = " ".join(open(os.path.join(root, "docs/heat-curve.md")).read().split())
hass = FakeHass()
hass.states.set("number.heating_offset", FakeState("0", attributes={"unit_of_measurement": "K", "min": -20.0, "max": 20.0, "step": 0.5}))
cfg = {"tibber_token": "x", "weather_entity": "weather.home", "heat_curve_displace_entity": "number.heating_offset",
       "ecl110_displace_set_topic": "ecl/set", "ecl110_command_topic": "ecl/cmd", "ecl110_displace_min": -7.0}
c = Coord(hass, FakeEntry(data=cfg, entry_id="d6s1_off"))
asyncio.run(c.async_publish_ecl110_command(3.0, True))
before = len(hass.services.calls)
asyncio.run(c.async_set_mode(MODE_OFF, refresh=False))
off_calls = hass.services.calls[before:]
mqtt = [(d["topic"], d["payload"]) for dom, s, d in off_calls if dom == "mqtt"]
ent = [d.get("value") for dom, s, d in off_calls if s == "set_value"]
vals = sorted({int(p) if t == "ecl/set" else json.loads(p)["command"]["displace"] for t, p in mqtt} | {int(v) for v in ent})
claim_a = bool(re.search(r"off your minimum", doc))
claim_b = "The MQTT topics are not written on off." in doc
mis_a = int(claim_a and vals != [-7])
mis_b = int(claim_b and len(mqtt) > 0)
print(f"off_mode mqtt_publishes={len(mqtt)} entity_writes={len(ent)} displaces_on_off={vals} displace_min=-7")
print(f"claim_A_present={claim_a} claim_B_present={claim_b}")
# null control: the doc's 'Switching the optimizer to off writes 0 to the entity' (true)
null_claim = "Switching the optimizer to off writes 0 to the entity" in doc
print(f"NULL entity_off_writes_0 claim_present={null_claim} mismatch={int(null_claim and ent != [0])}")
print(f"RESULT mismatches={mis_a + mis_b}")
