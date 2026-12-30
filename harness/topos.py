"""topos.py <out.json>; cwd = tree. The setup topology the integration publishes, per kind of combi store and one, two and three zones."""
import sys, json, logging
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
from heatpump_optimizer import topology as t, thermal_model as tm
B = {'dhw_enabled': True, 'mixing_valve_mode': 'smart_write', 'buffer_tank_volume': 265.0, 'dhw_tank_volume': 265.0, 'indoor_temp_entity': 'sensor.livingroom', 'dhw_tank_temp_entity': 'sensor.top', 'buffer_tank_temp_entity': 'sensor.low'}
Z = {'1z': {}, '2z': {'two_zone_mode': 'on', 'lower_floor_temp_entity': 'sensor.l', 'upper_floor_emitter': 'radiators', 'lower_floor_emitter': 'floor'},
     '3z': {'zone_groups': [{'group_id': g, 'label': n, 'rooms': []} for g, n in (('up', 'Upstairs'), ('low', 'Downstairs'), ('annex', 'Annex'))]}}
out = {}
for k in ('layered', 'uniform', 'tank_in_tank', 'unasked', 'separate'):
    for z, zc in Z.items():
        c = {**B, **zc, **({} if k == 'separate' else {'combi_store': k})}
        d = out[f'{k}-{z}'] = t.describe_setup(c); p = tm.ThermalParameters.from_config(c)
        print(k, z, 'one_store', p.one_store, d['dhw_source'], d['layout'], [list(e) for e in d['edges']], {q: d[q] for q in d if 'store' in q or 'variant' in q or 'combi' in q})
json.dump(out, open(sys.argv[1], 'w'), default=str)
