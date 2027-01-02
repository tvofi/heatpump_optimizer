"""Topologies, each with the hang and its null arm."""
import asyncio
from rig import OR, run
from s1 import show
Z = {"zone_groups": [{"id": "a", "name": "A", "share": 0.5}, {"id": "b", "name": "B", "share": 0.5}]}
T = {"two zones": {"two_zone_mode": "two_zone", "two_zone_enabled": True},
     "buffer and tap-water tank": {"buffer_tank_volume": 750.0, "dhw_tank_volume": 300.0},
     "one combined store": {"combi_store": True, "buffer_tank_volume": 500.0},
     "second heat source": {"hybrid_source_enabled": True, "hybrid_source_cost": 1.2, "hybrid_source_capacity_kw": 9.0},
     "zone groups": Z, "peak guard": {"peak_guard_enabled": True, "house_power_entity": "sensor.house"}}
for n, cfg in T.items():
    for a in ("hang", "fail"):
        for d in ("off", "control"):
            show(f"{n}, {d}, {a}", cfg=cfg, duty=d, hang="weather", arm=a)
