"""The reviewer's own rows through m6_solver.py: the setups the note leaves out, hot water beside every emitter, the low-load rows."""
import sys
import m6_solver as m6
D, R = m6._derived(), m6._derived(emitter=m6.EMITTER_RADIATORS)
TZ = dict(two_zone=True, mixing_valve_mode="smart_write", buffer_tank_volume=300.0)
m6.SETUPS.update({
    "rad_dhw": (R, True, "radiators", {"dhw_enabled": True}),
    "zone_dhw": (dict(two_zone=True), True, "zones shut", {"dhw_enabled": True}),
    "valve_dhw": (dict(D, buffer_tank_volume=500.0, mixing_valve_mode="smart_write"), True, "buffer", {"buffer_is_store": True}),
    "light_dhw": (m6._derived(m6.STRUCTURE_TIMBER_CRAWLSPACE), True, "light house", {}),
    "heavy_dhw": (m6._derived(m6.STRUCTURE_MASONRY), True, "heavy house", {}),
    "upper_valve": (dict(TZ, topology_layout="valve_upper_direct_slab"), False, "buffer", {"topology_layout": "valve_upper_direct_slab"}),
    "shunt": (dict(TZ, topology_layout="slab_shunt"), False, "buffer", {"topology_layout": "slab_shunt"}),
    "two_tank": (dict(TZ, wood_tank_top_entity="sensor.w", topology_layout="two_tank_4way"), False, "buffer", {"topology_layout": "two_tank_4way"}),
    "combi": (dict(D, buffer_tank_volume=500.0, mixing_valve_mode="smart_write", dhw_combi_tank_enabled=True), True, "buffer", {"combi_tank_active": True}),
})
for s, name in enumerate(m6.SETUPS):
    for i, (price, wx) in enumerate((*m6.SERIES, ("winter_extreme", "winter_cold"))):
        m6.ROWS.setdefault(f"{name}/{price}", {"setup": name, "price": price, "weather": wx, "cell": m6.CELLS[(s + i) % 3]})
if __name__ == "__main__":
    sys.exit(m6.main())
