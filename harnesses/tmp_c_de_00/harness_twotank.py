#!/usr/bin/env python3
"""D6 c_de_00 harness: de.json (quick_setup wood_buffer_tank, config and options) says the optimizer plans with the
two-tank model once a wood-tank probe is assigned and a throttling mixing valve is set up.
Drives thermal_model:ThermalParameters.from_config(...).two_tank_modelled for probe + valve, with the two-zone
model off and on. Run from a tree root: PYTHONPATH=.:tests/hastub python3 <this>
Key: the two_tank_modelled the production property returns. RESULT false_rows=2 (the two units) when probe + valve
alone do not turn the model on."""
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters as T
zones = {'upper_floor_thermal_mass': 3.0, 'lower_floor_thermal_mass': 8.0, 'upper_floor_heat_loss': 0.1, 'lower_floor_heat_loss': 0.1}
base = {'wood_furnace_enabled': True, 'wood_tank_top_entity': 'sensor.wood_top', 'mixing_valve_mode': 'manual', **zones}
res = {}
for tz in ('off', 'on'):
    p = T.from_config({**base, 'two_zone_mode': tz})
    res[tz] = p.two_tank_modelled
    print(f'probe+valve two_zone={tz}: layout={p.topology_layout} two_tank_modelled={p.two_tank_modelled}')
print(f'RESULT false_rows={0 if res["off"] else 2} one_zone={res["off"]} two_zone={res["on"]}')
