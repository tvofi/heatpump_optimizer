"""The three steps over every kind of house: the list never moves as sensors are added, and ticks follow the ranking."""
import itertools, sys
from datetime import timedelta
sys.path[:0] = [sys.argv[1] + "/tests", sys.argv[1] + "/tests/hastub", sys.argv[1] + "/custom_components"]
from heatpump_optimizer import const as c, input_rank as r, topology
from heatpump_optimizer.thermal_model import probe_install

RANKED = {row.key for row in r.INPUTS} | {c.CONF_ROOM_TEMPERATURE_ENTITIES}

def first_steps(config):  # the prototype's own, as the card gets it; none once all are there
    return [(row["key"], row["done"]) for row in topology.describe_setup(config, "en", timedelta(0)).get("first_steps", [])]

B = {c.CONF_CARD_PAGE: False, c.CONF_TIBBER_TOKEN: "x", c.CONF_WEATHER_ENTITY: "weather.home"}
HW = {c.CONF_DHW_ENABLED: True}
H = {
 "finished at once": {},
 "no hot water": {c.CONF_DHW_ENABLED: False},
 "hot water tank": HW,
 "two zones": {"two_zone_mode": "on", c.CONF_DHW_ENABLED: False},
 "two zones, hot water": {"two_zone_mode": "on", **HW},
 "combi store": {c.CONF_COMBI_STORE: "layered", "buffer_tank_volume": 500, **HW},
 "buffer, manual valve": {"mixing_valve_mode": "manual", "buffer_tank_volume": 500},
 "buffer, smart valve": {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 750, **HW},
 "wood and two tanks": {"topology_layout": "two_tank_4way", "two_zone_mode": "on", "wood_tank_top_entity": "sensor.w", **HW},
 "switch only": {c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", **HW},
 "inverter, declared": {c.CONF_COMPRESSOR_MODULATION: "modulating", **HW},
 "on/off, declared": {c.CONF_COMPRESSOR_MODULATION: "on_off", c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", **HW},
 "set-point": {c.CONF_SPACE_SETPOINT_ENTITY: "number.s", **HW},
 "peak tariff": {"peak_tariff_enabled": True, c.CONF_DHW_ENABLED: False},
}
known = {getattr(c, n) for n in dir(c) if n.startswith("CONF_") and isinstance(getattr(c, n), str)}
for name, extra in H.items():
    unknown = set(extra) - known
    if unknown: print("NOT A SETTING:", name, unknown)
keys = sorted(RANKED)
bad = []
for name, extra in H.items():
    base = {**B, **extra}
    lists = set(); gone = 0
    for n in range(len(keys) + 1):
        for some in itertools.combinations(keys, n):
            cfg = {**base, **{k: ["sensor.a"] for k in some}}
            got = first_steps(cfg)
            if got: lists.add(tuple(k for k, _ in got))
            elif not n: bad.append((name, some, "no steps for an empty house"))
            left = [row.key for row in r.missing(cfg)]
            todo = [k for k, done in got if not done]
            if [k for k in left if k in todo] != todo: bad.append((name, some, "order"))
            if any(k in left for k, done in got if done): bad.append((name, some, "tick"))
            gone += not todo
    top = next(iter(lists))
    print(f"{name:22} {len(top)}  {' > '.join(k.removesuffix('_entity') for k in top)} | lists seen {len(lists)}, no step left in {gone} of {2**len(keys)} | writes {sorted(probe_install(base).writes)}")
print("broken:", len(bad), bad[:3])
