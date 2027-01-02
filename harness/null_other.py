"""The reviewer's null control: kinds of house the builder's harness has not, with every stored document compared to the
byte beside the commands, in order. null_other.py --record FILE | --compare FILE, from the tree's root. It drives the
builder's own life() (dev/audit/harnesses/r13_hold_ledger.py at the head) in houses of its own."""
import os, sys, json, asyncio, itertools, collections, re, importlib.util
H = os.environ["BUILDER_HARNESS"]
spec = importlib.util.spec_from_file_location("bh", H); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
P, FakeState = B.P, B.FakeState
from homeassistant.helpers import storage

def settle(hass):
    calls = list(hass.services.calls)
    for _d, service, data in calls:
        e = (data or {}).get("entity_id"); st = hass.states.get(e) if isinstance(e, str) else None
        if st is not None and e.startswith("climate."):
            if service == "set_temperature": st.attributes["temperature"] = data["temperature"]
            elif service in ("turn_on", "turn_off"): st.state = "heat" if service == "turn_on" else "off"
            elif service == "set_hvac_mode": st.state = data["hvac_mode"]
    hass.services.calls[:] = [c for c in calls if not str((c[2] or {}).get("entity_id")).startswith("climate.")]
    REAL(hass); hass.services.calls.clear()
    return calls
REAL = P._r11ar_settle; P._r11ar_settle = settle
B.sent = lambda calls: [[s, json.dumps({k: str(v) for k, v in (d or {}).items()}, sort_keys=True)] for _x, s, d in calls]  # in order, whole

OFF = dict.fromkeys(("heat_pump_mode_entity", "dhw_setpoint_entity", "space_setpoint_entity", "heat_pump_switch_entity", "compressor_freq_entity",
      "mixing_valve_write_entity", "vvc_pump_entity", "space_circulation_pump_entity", "heat_curve_displace_entity", "ecl110_displace_set_topic", "ecl110_command_topic"))
HOUSES = {
 "writes nothing": OFF,
 "writes nothing, no hot water": {**OFF, "dhw_enabled": False},
 "power switch only": {**OFF, "heat_pump_switch_entity": "switch.hp"},
 "power by input_boolean": {"heat_pump_switch_entity": "input_boolean.hp"},
 "power by climate": {"heat_pump_switch_entity": "climate.hp"},
 "room thermostat as set-point": {"space_setpoint_entity": "climate.room"},
 "one thermostat is power and set-point": {"space_setpoint_entity": "climate.hp", "heat_pump_switch_entity": "climate.hp"},
 "tank by climate": {"dhw_setpoint_entity": "climate.tank"},
 "circulation pumps only": {**OFF, "vvc_pump_entity": "switch.vvc", "space_circulation_pump_entity": "switch.space_pump"},
 "mqtt curve only": {**OFF, "ecl110_displace_set_topic": "ecl110/displace/set"},
 "frequency observed": {"compressor_freq_mode": "observe"},
 "on/off compressor": {"heat_pump_compressor_type": "on_off", "compressor_type": "on_off"},
 "frequency only": {**OFF, "compressor_freq_entity": "number.freq"},
 "disinfection switch": {"dhw_disinfection_switch_entity": "switch.dis"},
 "duty off": {"pump_duty_mode": "off"},
}
SIDES = {"plain": {}, "alarm known, quiet": {"heat_pump_fault_entity": "binary_sensor.fault"}, "two zones, floor": {"two_zone_mode": "on", "emitter_type": "floor_heating"}, "tank 300": {"buffer_tank_volume": 300}}

def plant(over, n):
    hass, entry = B.plant(over, n)
    for e, s, a in (("input_boolean.hp", "on", {}), ("climate.hp", "heat", {"temperature": 45, "min_temp": 20, "max_temp": 60, "target_temp_step": 1}),
                    ("climate.room", "heat", {"temperature": 21, "min_temp": 5, "max_temp": 30, "target_temp_step": .5}),
                    ("climate.tank", "heat", {"temperature": 50, "min_temp": 30, "max_temp": 60, "target_temp_step": 1}), ("switch.dis", "off", {}), ("binary_sensor.fault", "off", {})):
        hass.states.set(e, FakeState(s, attributes=a))
    return hass, entry

got, writes = {}, collections.Counter()
for n, ((h, a), (s, b)) in enumerate(itertools.product(HOUSES.items(), SIDES.items())):
    storage._DISK.clear(); name = f"{h} / {s}"
    try: got[name] = asyncio.run(B.life(*plant({**a, **b}, n)))
    except Exception as err: got[name] = {"error": repr(err)[:300]}
    finally: B.dt_util.freeze(None)
    writes[h] += sum(len(v) for k, v in got[name].items() if k not in ("reads", "error"))
    got[name]["stores"] = {k.split(f"house_{n}_", 1)[-1]: (v if isinstance(v, str) else json.dumps(v, sort_keys=True)) for k, v in storage._DISK.items()}
if "--record" in sys.argv:
    json.dump(got, open(sys.argv[-1], "w")); print("recorded", len(got), dict(writes), [k for k, v in got.items() if "error" in v][:3], [v["error"] for v in got.values() if "error" in v][:2]); sys.exit()
base = json.load(open(sys.argv[-1])); got = json.loads(json.dumps(got)); ORDER = collections.Counter(); moved, st = [], collections.Counter()
for name, now in got.items():
    was = base[name]
    bad = [p for p in now if p != "stores" and now[p] != was.get(p)]
    bad_order = [p for p in bad if sorted(map(str, now[p])) == sorted(map(str, was.get(p, [])))]; ORDER[bool(bad_order)] += bool(bad); bad = [p for p in bad if p not in bad_order]
    if bad: moved.append((name, bad[0], was.get(bad[0]) if bad[0] == "error" else [x for x in was[bad[0]] if x not in now[bad[0]]][:3], [x for x in now[bad[0]] if x not in was[bad[0]]][:3]))
    for side in (was, now):
        if "pump_duty" in side["stores"]:
            d = json.loads(side["stores"]["pump_duty"]); assert d.pop("night_before", {}) == {}, name; side["stores"]["pump_duty"] = json.dumps(d)
    for k in now["stores"].keys() | was["stores"].keys():
        if now["stores"].get(k) != was["stores"].get(k): st[k, name.split(" / ")[0]] += 1; EX = (was["stores"].get(k), now["stores"].get(k)); globals().setdefault("SEEN", {}).setdefault(k, EX)
print(f"RESULT houses={len(got)} moved in commands or readings={len(moved)} calls={sum(writes.values())} same calls in another order={ORDER[True]}")
for m in moved[:12]: print("   ", str(m)[:500])
by = collections.defaultdict(list)
for (k, h), v in st.items(): by[k].append(h)
for k, hs in by.items(): print("   store", k, "differs in", sorted(hs)); print("       base", str(SEEN[k][0])[:260]); print("       head", str(SEEN[k][1])[:260])
