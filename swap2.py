"""A power meter replaced in one step, and in two: taken out and saved, the new one chosen later. cwd: an export of the tree."""
import os, sys
sys.path.insert(0, os.getcwd())
from custom_components.heatpump_optimizer import const as c, fabric_learning as fl
ids = lambda p: fl.learner_entities({c.CONF_INDOOR_TEMP_ENTITY: "sensor.in", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", c.CONF_POWER_ENTITY: p})
for name, steps in (("one step", ("sensor.old", "sensor.new")), ("two steps", ("sensor.old", "", "sensor.new")), ("no swap", ("sensor.old", "sensor.old"))):
    print(name, [len(fl.swapped_learners(ids(a), ids(b))) for a, b in zip(steps, steps[1:])], [k for a, b in zip(steps, steps[1:]) for k in fl.swapped_learners(ids(a), ids(b))][:9])
