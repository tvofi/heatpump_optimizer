"""The houses: 30 per store kind. Writes houses.json: v11.3.5's config, the head's own migration of it, and one plant for both.
    python3 houses.py <head tree> > houses.json"""
import itertools, json, sys
T = sys.argv[1]; sys.path[:0] = [T + p for p in ("/tests", "/tests/hastub", "/custom_components")]
from heatpump_optimizer import thermal_model as TM
from profiles import house
from house_plant import House
rows = []
for i, (vol, (loss, price), climate) in enumerate(itertools.product(
        (250.0, 400.0, 700.0),
        ((0.12, "winter_typical"), (0.16, "winter_narrow"), (0.20, "shoulder"), (0.24, "winter_moderate"), (0.20, "flat")),
        ("winter_cold", "winter_mild"))):
    base = house(house_heat_loss_coefficient=loss, buffer_tank_volume=vol, dhw_tank_volume=200.0, dhw_setpoint=50.0,
                 topology_layout="single_tank_valve" if i % 4 < 2 else "no_valve", dhw_enabled=True, mixing_valve_mode="manual",
                 dhw_legionella_enabled=True, dhw_legionella_temperature=60.0, dhw_legionella_interval_days=7,
                 dhw_free_disinfection_enabled=True, dhw_temp_entity="sensor.tank")
    for kind in ("layered", "uniform", "tank_in_tank", "separate"):
        old = dict(base)
        if kind != "separate":
            old.update(dhw_combi_tank_enabled=True, dhw_combi_tank_type="tank_in_tank" if kind == "tank_in_tank" else "internal_coil")
            if kind == "tank_in_tank":
                old.update(combi_dhw_effectiveness=0.95, combi_potable_volume_l=150.0)
        new = TM.store_as_two_tanks(old)
        if kind != "separate":
            assert new["combi_store"] in ("unasked", "tank_in_tank"); new["combi_store"] = kind
        p = TM.ThermalParameters.from_config(new); assert p.one_store == (kind != "separate"), (kind, i)
        h = House(new, p, 1, 40.0)
        plant = dict(ua_out=h.ua_out[0], c_air=h.c_air[0], ua=h.ua[1], k_slab=h.k_slab, c_slab=h.c_slab, area=h.area, pmax=float(p.max_electrical_power),
                     draw=[float(x) for x in h.draw], c_hot=float(p.dhw_tank_thermal_mass), c_low=float(p.buffer_tank_thermal_mass))
        rows.append(dict(id=f"{kind}-{i:02d}", kind=kind, i=i, vol=vol, loss=loss, price=price, climate=climate, old=old, new=new, plant=plant))
rows.sort(key=lambda r: ((r["i"] * 7) % 30, r["kind"]))  # a part of the list is a fair part of the houses
json.dump(rows, sys.stdout)
