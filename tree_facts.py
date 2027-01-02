"""What the tree at the base says about a room that has a plain thermometer and a valve, and about the new options key. Run from the tree's root."""
import os, sys, datetime as dt
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub")]
import numpy as np
from custom_components.heatpump_optimizer import room_history as rh, zone_groups as zg, zone_learning as zl
from custom_components.heatpump_optimizer.rooms import RoomReading
import inspect, dataclasses
print("RoomReading fields:", [f.name for f in dataclasses.fields(RoomReading)])
base = [{"group_id": "bed", "label": "Bedroom", "rooms": ["sensor.bed"], "actuation_slot": {"climate_entities": [], "valve_entities": ["valve.bed"], "control_mode": "valve", "min_flow_share": 0.25}},
        {"group_id": "liv", "label": "Living", "rooms": ["climate.liv"]}]
g = zg.deserialize_zone_groups(base); print("a 12.0.0 slot with control_mode valve loads:", g[0].actuation_slot)
try: zg.deserialize_zone_groups([dict(base[0], accepted=True), base[1]]); print("an unknown key in a group: taken")
except ValueError as e: print("an unknown key in a group: refused:", e)
bad = [dict(base[0], actuation_slot=dict(base[0]["actuation_slot"], curve="linear")), base[1]]
try: zg.deserialize_zone_groups(bad); print("an unknown key in a slot: taken")
except ValueError as e: print("an unknown key in a slot: refused:", e)
mk = lambda e, call: RoomReading(**{**{f.name: None for f in dataclasses.fields(RoomReading)}, "entity_id": e, "calling": call})
print("group_calls, a room with a plain thermometer beside one with a thermostat that calls:", zl.group_calls(g, (mk("sensor.bed", None), mk("climate.liv", True))))
print(inspect.signature(rh.separability)); print([n for n in dir(rh) if n[0].isupper()][:40])
H = rh.History
print("History:", inspect.signature(H) if not dataclasses.is_dataclass(H) else [f.name for f in dataclasses.fields(H)])
print(inspect.getsource(rh.call_fractions))
