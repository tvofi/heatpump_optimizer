"""Where the product's step puts 6 kW of emitter heat for each stored share. usage: combos.py <tree>"""
import sys, types
_pkg = types.ModuleType("heatpump_optimizer"); _pkg.__path__ = [sys.argv[1] + "/custom_components/heatpump_optimizer"]; sys.modules["heatpump_optimizer"] = _pkg
from heatpump_optimizer import thermal_model as tm
r = .5
for name, share in (("radiators / floor", r), ("floor / floor", 0.), ("radiators / radiators", 1.), ("floor / radiators, r = 0.3", .7)):
    p = tm.ThermalParameters(two_zone_enabled=True, radiator_power_fraction=share, inter_zone_transfer=.01, internal_gains=0.)
    def day(kw):
        m = tm.ThermalModel(p); s = tm.ThermalState(room_temperature=21., slab_temperature=21., outdoor_temperature=21., upper_floor_temperature=21., lower_floor_temperature=21.)
        for _ in range(8): s = m.simulate_step(s, electrical_power=0., outdoor_temp=21., dt_hours=.25, external_heat_kw=kw)
        return ((s.upper_floor_temperature - 21.) * p.upper_floor_thermal_mass, (s.lower_floor_temperature - 21.) * p.lower_floor_thermal_mass + (s.slab_temperature - 21.) * p.slab_thermal_mass)
    up, lo = day(6.)
    print(f"{name:28s} share {share:.1f}: of the heat in the house, upper floor {up/(up+lo):.2f}, lower floor and its slab {lo/(up+lo):.2f}")
