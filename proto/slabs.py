"""One kWh in the upper floor's emitter store against one kWh in the lower slab: what the plan's end credit and the savings row
give for each. usage: slabs.py <tree>; PYTHONPATH as rows.py. Two like floors with floor heating, 0 C outside, target 21."""
import dataclasses as dc, heatpump_optimizer.thermal_model as tm
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, slab_settlement_cap
from profiles import house
p = dc.replace(tm.ThermalParameters.from_config(house(two_zone=True)), upper_floor_area_ratio=.5, upper_floor_heat_loss=.09, lower_floor_heat_loss=.09,
               upper_floor_thermal_mass=3. + 5., lower_floor_thermal_mass=3., slab_thermal_mass=5., slab_heat_transfer=.8, internal_gains=.2)
opt = HeatPumpOptimizer(tm.ThermalModel(p), OptimizationConfig.from_mapping(house(two_zone=True)))
caps = {"room": 21., "slab": slab_settlement_cap(p, 21., 0.)}
base = tm.ThermalState(room_temperature=21., upper_floor_temperature=21., lower_floor_temperature=21., slab_temperature=21.)
def credit(**kw): return opt._stored_thermal_energy(dc.replace(base, **kw), include_dhw=False, caps=caps) - opt._stored_thermal_energy(base, include_dhw=False, caps=caps)
print(f"today: 1 kWh in the lower slab counts {credit(slab_temperature=21.2):.2f}, in the upper floor's emitter mass {credit(upper_floor_temperature=21. + 1/8):.2f}")
# Part 2: one list of slabs, each with its own mass, transfer, floor loss and gains; its cap by the one formula, on its own floor
def cap(loss, share, k): return min(21. + max(0., loss * p.house_heat_loss_scale * 21. - p.internal_gains * share) / k, p.buffer_max_temp)
slabs = {"lower": (5., cap(p.lower_floor_heat_loss_learned, .5, .8)), "upper": (5., cap(p.upper_floor_heat_loss, .5, .8))}
assert abs(slabs["lower"][1] - caps["slab"]) < 1e-9  # the lower slab keeps today's cap
for name, (m, c) in slabs.items(): print(f"Part 2: 1 kWh in the {name} slab counts {m * (min(21.2, c) - 21.):.2f}, cap {c:.2f} C")
