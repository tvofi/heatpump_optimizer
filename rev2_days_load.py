"""The v12.0.0 zone-group record of 200 windows through ThermalLearning._load_folds of a coordinator. argv: <record>; cwd = a tree."""
import json, logging, sys
logging.disable(logging.ERROR)
from harness import FakeEntry, FakeHass, learners_of
from heatpump_optimizer import emitters as em
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.zone_groups import ZoneGroupSpec as G
import golden
from dataclasses import replace
src = golden.make(two_zone=False, dhw=False, config_overrides={"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "lower_floor_emitter": "radiators"})["optimizer"].model.params
coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={"weather_entity": "weather.home", "indoor_temp_entity": "sensor.up", "heat_pump_power_entity": "sensor.power", "mixing_valve_mode": "manual"}, entry_id="g"))
groups = (G("a", "a", emitter_share=.5, ua_share=.5, area_share=.5), G("b", "b", emitter_share=.5, ua_share=.5, area_share=.5))
for p in (coord._thermal_model.params, coord._ctx._thermal_params):
    for k in ("max_electrical_power", "cop_nominal", "heat_loss_coefficient", "emitter_design_delta_t", "internal_gains"): setattr(p, k, getattr(src, k))
    p.zone_groups = groups
plate = sum(em.zone_conductances(coord._thermal_model.params))
learners_of(coord)._load_folds({"emitter_output": json.load(open(sys.argv[1]))})
p = coord._thermal_model.params
print("count, days", learners_of(coord).emitter_learner.count, learners_of(coord).emitter_learner.zone_counts, "published", bool(p.emitter_output), f"modelled/true {sum(em.zone_conductances(p)) / float(sys.argv[2]) / plate:.3f}")
