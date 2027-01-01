"""The published emitter figures (diagnostics_view) of a house with radiators whose learner has folded nothing yet."""
import json
from custom_components.heatpump_optimizer import emitter_learning as el, thermal_model as tm
p=tm.ThermalParameters(mixing_valve_mode="manual",two_zone_enabled=True,upper_floor_emitter="radiators",lower_floor_emitter="floor")
l=el.EmitterLearner(); v=l.diagnostics_view(p)
print("weight",l.excess_weight,"windows",v["windows"],json.dumps(v["outputs_at_c"]))
