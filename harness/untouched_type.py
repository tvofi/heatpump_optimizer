"""cwd = tree. Finding C: every options page opened and saved without a change, for houses that never stored a tank type. Prints what the save adds or moves."""
import sys, asyncio, logging, inspect
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components', __file__.rsplit('/', 1)[0]]
logging.disable(logging.CRITICAL)
import types as _t
src = open(__file__.rsplit('/', 1)[0] + '/combi_refusals.py').read().split('async def main')[0]
ns = {'__file__': __file__, '__name__': 'cr'}; exec(compile(src, 'combi_refusals', 'exec'), ns)
save, tm = ns['save'], ns['tm']
V = {'mixing_valve_mode': 'smart_write', 'buffer_tank_volume': 500.0, 'dhw_enabled': True, 'dhw_tank_volume': 200.0, 'dhw_setpoint': 50.0}
up = lambda **k: tm.store_as_two_tanks({**V, 'dhw_combi_tank_enabled': True, **k})
H = {'no hot water, no tank': {'dhw_enabled': False}, 'separate tanks': V, 'separate, no valve, three zones': {**V, 'mixing_valve_mode': 'none', 'two_zone_mode': 'on'},
     'upgraded, no type (unasked)': up(), 'upgraded, coil': up(dhw_combi_tank_type='internal_coil'), 'upgraded, custom': up(dhw_combi_tank_type='custom'), 'upgraded, tank in tank': up(dhw_combi_tank_type='tank_in_tank')}
for k in ('layered', 'no_clear_difference', 'tank_in_tank', 'uniform'):
    vals = getattr(ns['c'], 'COMBI_STORE_VALUES', ()); 
    if k in vals: H['new question: ' + k] = {**V, 'combi_store': k}
print('values', getattr(ns['c'], 'COMBI_STORE_VALUES', None))
async def main():
    for n, o in H.items():
        for page in ('building', 'hot_water', 'hot_water_tank'):
            try: r, new = await save(dict(o), page, {})
            except Exception as e: print(f'{n:34s} {page:15s} EXC {e!r}'[:200]); continue
            ch = {k: (o.get(k, '<absent>'), new.get(k, '<gone>')) for k in set(o) | set(new) if o.get(k, '<absent>') != new.get(k, '<gone>')}
            print(f'{n:34s} {page:15s} {r[:60]:10s} type={new.get("dhw_combi_tank_type", "<absent>")} changed {dict(sorted(ch.items()))}'[:600])
asyncio.run(main())
