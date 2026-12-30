import re, io, contextlib
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer import topology, const
base = {"mixing_valve_mode": "manual", "buffer_tank_volume": 504., "dhw_enabled": True, "dhw_setpoint": 55., "dhw_legionella_temperature": 65.}
for name, x in (("one_store key (the check's)", {"one_store": True, "combi_potable_volume_l": 0.}), ("combi_store layered, 0 l", {"combi_store": "layered", "combi_potable_volume_l": 0.}),
        ("combi_store layered, 40 l", {"combi_store": "layered", "combi_potable_volume_l": 40.}), ("uniform 0 l", {"combi_store": "uniform", "combi_potable_volume_l": 0.}), ("dhw_combi_tank_enabled", {"dhw_combi_tank_enabled": True, "combi_potable_volume_l": 0.})):
    p = ThermalParameters.from_config({**base, **x}); print(f"{name:28} one_store={getattr(p,'one_store',None)} combi={getattr(p,'combi_tank_active',None)} cycle={p.legionella_cycle_active} dhw litres={p.dhw_tank_volume} buffer={p.buffer_tank_volume}")
    print("     edges", topology.describe_setup({**base, **x}).get("dhw_source"), [list(e) for e in topology.describe_setup({**base, **x})["edges"]])
