"""Check 13's direct-slab install after 24 h, at finer and finer steps: which tree is near the limit? Also the booked reference's cost."""
import dataclasses, sys
from profiles import replay_install, house
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
p = dataclasses.replace(ThermalParameters.from_config({**replay_install(), "topology_layout": "valve_upper_direct_slab", "wood_tank_top_entity": None, "wood_tank_bottom_entity": None}), charge_offset_space_k=0.)
print("flows", [p and ThermalModel(p).flow_target_for_indoor(21., o) for o in (5., -5., -15.)], "direct", p.slab_fed_direct)
for k in (1, 6, 30, 120):
    m = ThermalModel(p); s = ThermalState(room_temperature=21., slab_temperature=22., outdoor_temperature=-5., upper_floor_temperature=21., lower_floor_temperature=21., buffer_tank_temperature=40., wood_tank_temperature=20.)
    for _ in range(96*k): s = m.simulate_step(s, p.max_electrical_power, -5., 3., 0., 0., .25/k)
    print(f"step {900/k:.1f} s: upper {s.upper_floor_temperature:.4f} lower {s.lower_floor_temperature:.4f} slab {s.slab_temperature:.4f} tank {s.buffer_tank_temperature:.2f}")
