import sys; sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import presets as p
for st in p.STRUCTURES:
  for em in ('floor','radiators'):
    d=p.derive(p.BuildingPreset(structure=st,heated_area_m2=100,lower_emitter=em))
    print(st,em,{k:round(v,3) for k,v in d.items() if k in('house_thermal_mass','slab_thermal_mass','slab_heat_transfer','house_heat_loss_coefficient')})
