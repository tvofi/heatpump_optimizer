"""Build the hand-made configs once, in BASE, and write hand.json (used by both trees)."""
import sys, os, json
os.chdir(sys.argv[1]); sys.path[:0]=['tests/hastub','tests','custom_components']
from profiles import house
from heatpump_optimizer import const, zone_groups as zg, mixing_valve as mv
from heatpump_optimizer.thermal_model import ThermalParameters
OFF, ON = const.TWO_ZONE_MODE_OFF, const.TWO_ZONE_MODE_ON
UE, LE, F, R = const.CONF_UPPER_EMITTER, const.CONF_LOWER_EMITTER, const.EMITTER_FLOOR, const.EMITTER_RADIATORS
def cfg(two=False, dhw=True, **o):
    c = house(two_zone=two, dhw=dhw)
    c.update({const.CONF_TWO_ZONE_MODE: ON if two else OFF, const.CONF_DHW_ENABLED: dhw,
              const.CONF_MIXING_VALVE_MODE: mv.MODE_NONE}); c.update(o); return c
def groups(slab_bypass):
    g = lambda i, kind, n, **k: zg.ZoneGroupSpec(i, i, thermal_mass_kwh_per_k=3.0+n, ua_share=0.05+0.01*n,
        emitter_share=1/3, area_share=50.0+10*n, emitter_kind=kind, **k)
    return zg.serialize_zone_groups((
        g("a", "radiator", 0) if False else g("a", RAD, 0), g("b", RAD, 1),
        g("c", "slab", 2, slab_mass_kwh_per_k=4.0, slab_transfer_kw_per_k=0.6, bypasses_valve=slab_bypass)))
p0 = ThermalParameters.from_config(cfg(two=True, **{UE: R, LE: F}))
RAD = zg.legacy_zone_groups(p0)[0].emitter_kind
valved = {const.CONF_MIXING_VALVE_MODE: mv.MODE_MANUAL, const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_SINGLE_TANK_VALVE,
          const.CONF_BUFFER_TANK_VOLUME: 300.0}
H = {
 "h1_dhw200_valved300": cfg(**valved, dhw_tank_volume=200.0),
 "h2_no_dhw_no_tank": cfg(dhw=False, buffer_tank_volume=35.0),
 "h3_floor_1zone": cfg(**{UE: F, LE: F}),
 "h4_radiators_1zone": cfg(**{UE: R, LE: R}),
 "h5_2floor_rad_over_slab": cfg(two=True, **{UE: R, LE: F}),
 "h6_3groups_dhw_valved": cfg(two=True, **valved, dhw_tank_volume=200.0, zone_groups=groups(False)),
 "h7_3groups_one_bypass": cfg(two=True, **{**valved, const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}, zone_groups=groups(True)),
 "h8_wood_2tank_4way": cfg(two=True, **{**valved, const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_TWO_TANK_4WAY,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.matrix_wood_tank_top", const.CONF_WOOD_TANK_VOLUME: 500.0}),
 "h9_warm_no_demand": cfg(),
}
for k, c in H.items():
    p = ThermalParameters.from_config(c)
    print(k, "tz", p.two_zone_enabled, "groups", [(g.emitter_kind, g.bypasses_valve) for g in p.zone_groups or ()],
          "valve", p.mixing_valve_mode, "layout", p.topology_layout, "wood", p.wood_tank_configured)
json.dump([{"i": k, "row": {}, "cfg": c, "warm": k == "h9_warm_no_demand"} for k, c in H.items()], open(sys.argv[2], "w"), sort_keys=True)
