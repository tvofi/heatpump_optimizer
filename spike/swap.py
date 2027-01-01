"""Which learned values outlive the sensor they were fitted on (#5120). Counts, per replaced sensor, the emitter, COP, solar and
hot-water accuracy records still loaded. NULL: the same ids, and a store from before a key was recorded, void nothing."""
from heatpump_optimizer import fabric_learning as F
READS = {"emitter_output": "indoor_temp_entity outdoor_temp_entity buffer_tank_temp_entity heat_pump_supply_temp_entity heat_pump_return_temp_entity flow_meter_entity house_flow_meter_entity house_supply_temp_entity valve_outlet_temp_entity heat_pump_power_entity heat_pump_thermal_power_entity",
 "cop_scale": "outdoor_temp_entity heat_pump_supply_temp_entity heat_pump_return_temp_entity flow_meter_entity heat_pump_power_entity heat_pump_thermal_power_entity",
 "solar_aperture": "indoor_temp_entity outdoor_temp_entity solar_radiation_entity", "dhw_accuracy": "dhw_temp_entity"}
from heatpump_optimizer import const
keys = {v for k, v in vars(const).items() if k.startswith("CONF_") and isinstance(v, str)}
left = pairs = 0
for learner, sensors in READS.items():
    for s in sensors.split():
        assert s in keys, s
        pairs += 1; was = {k: "a" for k in {*F.SENSOR_LEARNERS, s}}; now = {**was, s: "b"}
        left += learner in F.without_swapped({learner: {"x": 1}}, was, now)
doc = {k: {"x": 1} for k in READS}; ids = {k: "a" for k in F.SENSOR_LEARNERS}
print(f"RESULT outlive={left} of {pairs}; null same ids voided={len(doc) - len(F.without_swapped(doc, ids, ids))}, upgrade voided={len(doc) - len(F.without_swapped(doc, {}, ids))}")
