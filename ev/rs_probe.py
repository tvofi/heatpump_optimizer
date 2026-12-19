import json
from heatpump_optimizer import topology as t
base = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5, "dhw_tank_volume": 200.0,
        "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0}
wood = {"none": {}, "wood1": {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt"},
        "wood2": {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt", "topology_layout": "two_tank_4way"}}
src = {"none": {}, "kindnone_probes": {"room_source_a_kind": "none", "room_source_a_surface_entity": "sensor.s",
                                       "room_source_b_flag_entity": "binary_sensor.f"},
       "A_stored": {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s"},
       "A_instant": {"room_source_a_kind": "air-to-air"},
       "AB": {"room_source_a_kind": "stove", "room_source_b_kind": "electric-panel", "room_source_b_power_entity": "sensor.p"}}
out = {f"{w}|{s}|{lang}": t.describe_setup({**base, **wc, **sc}, lang)
       for w, wc in wood.items() for s, sc in src.items() for lang in ("en", "sv")}
print(json.dumps(out, sort_keys=True, default=str))
