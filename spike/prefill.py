"""What the house slots are pre-filled with, over every combination of its inputs. Run in main and in the spike: the two outputs must be the same."""
import hashlib, itertools
from heatpump_optimizer import const as C, flow_meter
opt = {C.CONF_MIXING_VALVE_MODE: (None, "none", "manual", "smart_read", "smart_write"), C.CONF_BUFFER_TANK_TEMP_ENTITY: (None, "sensor.b"), C.CONF_BUFFER_TANK_VOLUME: (None, 35.0, 60.0, 200.0),
       C.CONF_TWO_ZONE_MODE: (None, "on", "off"), C.CONF_TOPOLOGY_LAYOUT: (None, "no_valve", "single_tank_valve", "two_tank_4way", "valve_upper_direct_slab"), C.CONF_WOOD_TANK_TOP_ENTITY: (None, "sensor.w"),
       C.CONF_VALVE_OUTLET_TEMP_ENTITY: (None, "sensor.v"), C.CONF_FLOOR_RETURN_TEMP_ENTITY: (None, "sensor.f")}
base = {C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.ps", C.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.pr"}
out = [sorted(flow_meter.house_probe_suggestions({**base, **{k: v for k, v in zip(opt, c) if v is not None}}).items()) for c in itertools.product(*opt.values())]
print(len(out), "combinations", hashlib.sha256(repr(out).encode()).hexdigest()[:16])
