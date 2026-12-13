"""Reviewer's instrument (not the finder's): does the thermal-battery view's buffer
standing loss follow ThermalParameters.buffer_room_temp (the probe) or tank_room_temp?"""
import sys
from dataclasses import replace
from heatpump_optimizer import battery, const
from heatpump_optimizer import mixing_valve as MV
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalState
base = replace(ThermalParameters.from_config({}), two_zone_enabled=True,
               mixing_valve_mode=MV.MODE_MANUAL, buffer_tank_volume=300.0)
assert base.buffer_is_store, "buffer must be a store"
state = ThermalState(upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                     slab_temperature=25.0, buffer_tank_temperature=50.0)
def loss(p):
    v = battery.build(p, state, comfort_min=20.0, comfort_max=22.0, dhw_min=40.0, dhw_max=55.0, cop=3.0, slab_max=27.0)
    return {c.name: round(c.standing_loss_kw, 6) for c in v.components if c.name == "buffer_tank"}
rows = {"no probe, number unset (20)": base,
        "probe live -10 C": replace(base, buffer_room_current=-10.0),
        "number 8 C, no probe": replace(ThermalParameters.from_config({const.CONF_TANK_ROOM_TEMP: 8.0}), two_zone_enabled=True, mixing_valve_mode=MV.MODE_MANUAL, buffer_tank_volume=300.0)}
for k, p in rows.items():
    print(f"{k:32s} buffer_room_temp={p.buffer_room_temp:6.1f}  battery buffer loss={loss(p)}  model loss={p.buffer_tank_heat_loss_coefficient*(50.0-p.buffer_room_temp):.6f}")
