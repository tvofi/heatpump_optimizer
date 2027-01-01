"""Reviewer: what adding (not replacing) one optional sensor voids, and which learned records a replaced room sensor leaves."""
import logging; logging.disable(50)
from heatpump_optimizer import fabric_learning as F, const as K
keys = ["heat_pump_power_entity","heat_pump_thermal_power_entity","flow_meter_entity","heat_pump_return_temp_entity","solar_radiation_entity","house_flow_meter_entity","house_supply_temp_entity","valve_outlet_temp_entity","heat_pump_supply_temp_entity","buffer_tank_temp_entity","lower_floor_temp_entity"]
base = {k: "" for k in F.SENSOR_LEARNERS}
for k in keys:
    was = {**base, "indoor_temp_entity": "a", "outdoor_temp_entity": "b"}
    now = {**was, k: "new"}
    print("ADD", k, F.swapped_learners(was, now) if k in was else ())
was = {**base, "indoor_temp_entity": "a"}; now = {**was, "indoor_temp_entity": "b"}
doc = {k: {"x": 1} for k in ("accuracy","comfort","emitter_output","joint_gains_moments","room_source","curve_learner","vent_cusum")}
print("SWAP indoor keeps", sorted(F.without_swapped(doc, was, now)))
