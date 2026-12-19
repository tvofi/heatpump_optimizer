"""Derived slab mass / transfer / house mass per m2-scale: every structure x lower emitter at 100 m2, one zone."""
import sys; sys.path.insert(0, '.')
from custom_components.heatpump_optimizer import presets as p
for s in p.STRUCTURES:
    for e in p.EMITTERS:
        d = p.derive(p.BuildingPreset(structure=s, lower_emitter=e, upper_emitter=e, heated_area_m2=100.0))
        print(s, e, 'slab_mass', d['slab_thermal_mass'], 'slab_transfer', d.get('slab_heat_transfer'), 'house_mass', d.get('house_thermal_mass'), 'ua', d.get('house_heat_loss_coefficient'))
