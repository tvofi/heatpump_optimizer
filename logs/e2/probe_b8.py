import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
import itertools
from heatpump_optimizer import zone_learning as zl

base = coordinator()
params = base._ctx._thermal_params
cfg = base._ctx._config
seen = {}
for two, lower in itertools.product((False, True), (None, "sensor.lower")):
    p = co.replace(params, two_zone_enabled=two)
    k = co.replace(cfg, lower_floor_temp_entity=lower)
    seen[(two, lower)] = len(zl.split_zones(p, k))
show("len(split_zones) per (two_zone_enabled, lower thermometer)", seen)
show("configured groups on the built params", len(params.zone_groups))

from heatpump_optimizer import store as st
doc = {"zone_loss_ratios": {"lower": 1.4}, "zone_loss_samples": {"lower": 3}, "lower_floor_loss_ratio": 1.2}
name = "thermal_learning"
show("ORDINARY admitted(lower_floor_loss_ratio)", st.admitted(name, {"lower_floor_loss_ratio": 1.2}))
show("off_domain of a doc holding zone_loss_*", st.off_domain(base._thermal_learning_store._store_key, doc))
c = coordinator()
put(c._thermal_learning_store, doc)
run(c._async_load_thermal_learning())
show("loaded splits", c._splits)
