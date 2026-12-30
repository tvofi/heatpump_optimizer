"""cwd = head. What the two layers of a combi store may be charged to, for the texts that say so."""
import sys
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
from heatpump_optimizer import thermal_model as tm
for sp, mx, em in ((50., 70., 'floor'), (50., 70., 'radiators'), (45., 65., 'radiators')):
    p = tm.ThermalParameters.from_config(tm.store_as_two_tanks({'dhw_enabled': True, 'mixing_valve_mode': 'smart_write', 'dhw_combi_tank_enabled': True, 'buffer_tank_volume': 500., 'dhw_setpoint': sp, 'dhw_min_temperature': 40., 'buffer_max_temperature': mx, 'lower_floor_emitter': em}))
    print(f'set-point {sp}, maximum {mx}, {em}: hot-water part held to {p.dhw_tank_setpoint:.1f}, heating part may be charged to {p.buffer_charge_max_c}')
