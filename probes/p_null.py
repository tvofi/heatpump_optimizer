"""Mine: null control over whole cycles with real solves. Eight half-hour cycles a house; every sensor lives and moves. Dumps, per cycle, the
service calls, the state, what is published, and the store's bytes at the end. Args: the tree, the house names (none: all), OUT env = folder.
MODE env: the pump's mode each cycle ('steady' = Heating all through, 'dhw' = hot water in cycles 3 and 6)."""
import asyncio, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_table as t, p_off as o  # noqa
from datetime import timedelta
from unittest import mock
from harness import FakeEntry, FakeState
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
cm, rig, c = t.cmod, t.rig, o.c
G3 = [dict(z) for z in o.ZONES]
OWN = [{**z, "sensor_entity": f"sensor.z{i}"} for i, z in enumerate(G3)]
none_furnace = {"wood_furnace_enabled": False, "external_heat_detection_enabled": False, c.CONF_WOOD_TANK_VOLUME: 0.0}
WOOD = (c.CONF_WOOD_TANK_TOP_ENTITY, c.CONF_WOOD_TANK_BOTTOM_ENTITY, c.CONF_EXTERNAL_HEAT_ENTITY)
BUF = (c.CONF_BUFFER_TANK_TEMP_ENTITY,)
H = {
 "full_two_floors": ({}, ()),
 "groups_own_sensors_valve": ({c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: OWN}, ()),
 "groups_own_sensors_no_valve": ({c.CONF_TWO_ZONE_MODE: "off", c.CONF_ZONE_GROUPS: OWN, c.CONF_MIXING_VALVE_MODE: "none", **none_furnace}, WOOD),
 "slab_one_zone_no_dhw": ({c.CONF_TWO_ZONE_MODE: "off", "emitter_type": "floor", "dhw_enabled": False, c.CONF_MIXING_VALVE_MODE: "none", **none_furnace}, WOOD + BUF),
 "radiator_one_zone_cooling": ({c.CONF_TWO_ZONE_MODE: "off", "emitter_type": "radiator", c.CONF_MIXING_VALVE_MODE: "none", "_mode": "Cooling", **none_furnace}, WOOD + BUF),
 "slab_two_floors_cooling": ({"_mode": "Cooling", "mold_guard_enabled": True, **none_furnace}, WOOD),
 "combi_tank_in_tank": ({c.CONF_TWO_ZONE_MODE: "off", c.CONF_COMBI_STORE: "tank_in_tank", **none_furnace}, WOOD),
 "combi_layered_valve_write": ({c.CONF_COMBI_STORE: "layered", c.CONF_MIXING_VALVE_MODE: "smart_write", **none_furnace}, WOOD),
 "two_tanks_manual_valve": ({c.CONF_MIXING_VALVE_MODE: "manual"}, (c.CONF_MIXING_VALVE_TARGET_ENTITY,)),
 "on_off_pump_no_dhw_hybrid": ({c.CONF_COMPRESSOR_MODULATION: "on_off", "dhw_enabled": False, **none_furnace}, WOOD),
}
RNG = {}
def value(key, v, i):
    try: x = float(v)
    except ValueError: return v
    if key in (c.CONF_ENERGY_ENTITY, c.CONF_HEAT_ENERGY_ENTITY): return str(round(x + 0.8 * i, 2))
    r = random.Random(f"{key}{i}"); return str(round(x * (1 + 0.02 * r.uniform(-1, 1)), 3))
def run(name):
    settings, without = H[name]; settings = dict(settings); mode0 = settings.pop("_mode", "Heating")
    storage._reset_store_disk(); t.inp_reset()
    rows = {k: v for k, v in t.K.items() if k not in without}
    options = {**t.FEATURES, **{k: r[0] for k, r in rows.items()}, **settings}
    entry = FakeEntry(data=dict(rig.BASE_DATA), options=options, entry_id="null")
    def at(now, i):
        out = {}
        for k, r in rows.items():
            v = value(k, r[1], i)
            if k == c.CONF_HEAT_PUMP_MODE_ENTITY: v = "Hot water" if os.environ.get("MODE") == "dhw" and i in (3, 6) else mode0
            out[r[0]] = FakeState(v, attributes=t.attrs(r[0], r[2]), last_updated=now, last_reported=now)
        for j, (e, temp) in enumerate((("climate.r1", 21.0), ("climate.r2", 20.5))):
            out[e] = FakeState("heat", attributes={"current_temperature": temp + 0.1 * (i % 3), "temperature": 21.0, "hvac_action": "idle"}, last_updated=now, last_reported=now)
            out[f"sensor.z{j}"] = FakeState(str(temp - 0.1 * (i % 2)), attributes={"unit_of_measurement": "°C", "device_class": "temperature"}, last_updated=now, last_reported=now)
        return out
    with mock.patch.object(rig, "BASE_STATES", {}): hass, coord = rig.build_coord(entry, at(t.NOW, 0))
    dump = []
    async def go():
        for i in range(8):
            now = t.NOW + timedelta(minutes=30 * i); dt_util.freeze(now)
            for e, s in at(now, i).items(): hass.states.set(e, s)
            n = len(hass.services.calls)
            data = await coord._async_update_data()
            dump.append({"calls": repr(hass.services.calls[n:]), "state": t.flat(coord._ctx._current_state), "data": t.flat(data),
                         "problems": [p["input"] for p in coord._input_health.details()]})
        if hasattr(coord, "_learned"): await coord._learned.async_save()
    with mock.patch.object(cm, "_await_optimize", rig._inline): asyncio.run(go())
    json.dump({"cycles": dump, "disk": dict(storage._DISK)}, open(os.path.join(os.environ["OUT"], name + ".json"), "w"), default=str, indent=0)
    print(name, "calls", sum(len(d["calls"]) > 2 for d in dump), "problems", dump[-1]["problems"], "stores", len(storage._DISK), flush=True)
for n in sys.argv[2:] or H:
    try: run(n)
    except Exception as e:
        import traceback; traceback.print_exc(); print(n, "RAISED", type(e).__name__, str(e)[:200], flush=True)
