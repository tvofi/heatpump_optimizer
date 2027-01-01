"""A sensor replaced between two runs: which stored evidence starts again? Every sensor slot the learners read, both trees.

cwd: a tree. For each slot: the stored ids name sensor.old, the configuration sensor.new; prints the evidence the load voids.
"""
import sys

sys.path[:0] = ["tests", "custom_components"]
import harness  # noqa: E402,F401

from heatpump_optimizer import const as c, fabric_learning as fl  # noqa: E402

SLOTS = [n for n in ("CONF_INDOOR_TEMP_ENTITY", "CONF_LOWER_FLOOR_TEMP_ENTITY", "CONF_OUTDOOR_TEMP_ENTITY", "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY",
                     "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY", "CONF_POWER_ENTITY", "CONF_THERMAL_POWER_ENTITY", "CONF_FLOW_METER_ENTITY",
                     "CONF_COP_ENTITY", "CONF_HEAT_ENERGY_ENTITY", "CONF_ENERGY_ENTITY", "CONF_SOLAR_RADIATION_ENTITY", "CONF_BUFFER_TANK_TEMP_ENTITY",
                     "CONF_DHW_TEMP_ENTITY", "CONF_HEAT_PUMP_DUTY_ENTITY", "CONF_HEAT_PUMP_MODE_ENTITY") if hasattr(c, n)]
for name in SLOTS:
    key = getattr(c, name)
    was = {**fl.learner_entities({}), key: "sensor.old"}
    now = fl.learner_entities({key: "sensor.new"})
    gone = fl.swapped_learners(was, now) if hasattr(fl, "swapped_learners") else "no such function"
    print(f"{name:34} {', '.join(gone) if gone and not isinstance(gone, str) else gone or 'NOTHING'}")
