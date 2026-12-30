"""station.py; cwd = tree. What the published plant says of a combi store by the way it makes hot water, for the process view."""
import sys, logging; sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
from heatpump_optimizer import topology as t, thermal_model as tm
B = {'dhw_enabled': True, 'mixing_valve_mode': 'smart_write', 'buffer_tank_volume': 500.0, 'dhw_combi_tank_enabled': True, 'combi_potable_volume_l': 40.0}
up = getattr(tm, 'store_as_two_tanks', dict)
for k in ('internal_coil', 'tank_in_tank', 'external_station', 'custom'):
    for z in ({}, {'two_zone_mode': 'on'}):
        d = t.describe_setup(up({**B, 'dhw_combi_tank_type': k, **z})); p = d.get('plant') or {}
        parts = p.get('parts', p) ; parts = parts if isinstance(parts, list) else [parts]
        print(k, 'two zones' if z else 'one zone', d['dhw_source'], [{q: x.get(q) for q in ('id', 'kind', 'variant', 'volume_l', 'heated_by', 'inside') if q in x} for x in parts if isinstance(x, dict) and ('tank' in str(x.get('kind', '')) or 'station' in str(x) or 'dhw' in str(x.get('id', '')))])
