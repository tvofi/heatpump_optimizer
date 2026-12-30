import sys, json, logging
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
from heatpump_optimizer import thermal_model as tm, topology as t
B = {'dhw_enabled': True, 'mixing_valve_mode': 'smart_write', 'buffer_tank_volume': 500.0, 'indoor_temp_entity': 'sensor.livingroom', 'dhw_tank_temp_entity': 'sensor.top', 'buffer_tank_temp_entity': 'sensor.low'}
Z = {'two_zone_mode': 'on', 'lower_floor_temp_entity': 'sensor.l', 'upper_floor_emitter': 'radiators', 'lower_floor_emitter': 'floor'}
C = {'dhw_combi_tank_enabled': True}
out = {}
for n, c in (('combi-one-zone', {**B, **C}), ('combi-two-zones', {**B, **Z, **C}), ('separate-two-zones', {**B, **Z})):
    out[n] = t.describe_setup(tm.store_as_two_tanks(c)); print(n, out[n]['dhw_source'], out[n]['layout'], [list(e) for e in out[n]['edges']], file=sys.stderr)
json.dump(out, open(sys.argv[1], 'w'), default=str)
