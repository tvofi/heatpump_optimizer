"""The houses, as entry config, the same for both trees (a combi goes through head's own entry migration)."""
import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(_v,"1")
R=os.getcwd(); sys.path[:0]=[R, R+"/tests", R+"/custom_components"]
import heatpump_optimizer.thermal_model as tm
def grp(i, kind="slab", peer=None):
    slab = dict(emitter_kind="slab", slab_mass_kwh_per_k=2.0, slab_transfer_kw_per_k=0.6) if kind=="slab" else dict(emitter_kind="direct")
    return dict(group_id=f"g{i}", label=f"g{i}", rooms=[f"sensor.r{i}"], thermal_mass_kwh_per_k=2.5, adjacency=[[peer,0.2]] if peer else [], **slab)
_combi=dict(dhw_combi_tank_enabled=True, dhw_combi_tank_type="tank_in_tank", buffer_tank_volume=500.0, buffer_max_temperature=70.0, mixing_valve_mode="manual")
PLANTS={ # name: (two_zone, dhw, config over tests/profiles.house)
 "slab_1z": (False, False, {}),
 "slab_1z_dhw": (False, True, {}),
 "radiators_1z": (False, False, {"lower_floor_emitter":"radiators"}),
 "no_tank_1z": (False, False, {"buffer_tank_volume":0.0}),
 "two_zone": (True, False, {}),
 "two_zone_dhw": (True, True, {}),
 "valve_1z": (False, False, {"mixing_valve_mode":"manual","buffer_tank_volume":300.0,"buffer_max_temperature":70.0}),
 "valve_2z": (True, False, {"mixing_valve_mode":"manual","buffer_tank_volume":300.0,"buffer_max_temperature":70.0}),
 "combi_1z": (False, True, _combi),
 "combi_2z": (True, True, _combi),
 "groups_3": (True, False, {"zone_groups":[grp(1), grp(2,"direct","g1"), grp(3)]}),
}
def config(name):
    from profiles import house
    two, dhw, over = PLANTS[name]
    cfg = house(two_zone=two, dhw=dhw, **over)
    if hasattr(tm, "store_as_two_tanks"): cfg = tm.store_as_two_tanks(cfg)
    return two, dhw, cfg
def params(name):
    two, dhw, cfg = config(name)
    cfg = {**cfg, "two_zone_mode": "on" if two else "off"}
    return tm.ThermalParameters.from_config(cfg)
