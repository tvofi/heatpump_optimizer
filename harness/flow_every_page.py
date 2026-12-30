"""cwd = tree. Save every options page of a migrated, unasked combi store with one field changed, through both endings; what happens to the answer."""
import sys, asyncio
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import voluptuous as vol
from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow as cf, const, thermal_model as tm, entry_config as ec
BASE = {'dhw_enabled': True, 'mixing_valve_mode': 'smart_write', 'dhw_combi_tank_enabled': True, 'dhw_combi_tank_type': 'internal_coil',
        'buffer_tank_volume': 500.0, 'combi_potable_volume_l': 20, 'dhw_setpoint': 50.0, 'combi_dhw_effectiveness': 0.77}
def posted(schema):
    out = {}
    for k, v in schema.schema.items():
        inner = getattr(v, 'schema', None)
        if isinstance(inner, vol.Schema): out[str(k)] = posted(inner); continue
        d = getattr(k, 'default', vol.UNDEFINED)
        if d is not vol.UNDEFINED: out[str(k)] = d()
        elif (getattr(k, 'description', None) or {}).get('suggested_value') is not None: out[str(k)] = k.description['suggested_value']
    return out
def bump(d):
    """change the first plain number that is not a combi one"""
    for k, v in d.items():
        if isinstance(v, dict):
            r = bump(v)
            if r: return r
        elif isinstance(v, (int, float)) and not isinstance(v, bool) and 'combi' not in k and 'interval' not in k:
            d[k] = v + 1; return k
    for k, v in d.items():
        if isinstance(v, bool): d[k] = not v; return k
async def one(step, close, start):
    entry = FakeEntry(data={}, options=dict(start)); hass = FakeHass()
    def upd(e, **kw):
        for a, b in kw.items(): setattr(e, a, dict(b) if isinstance(b, dict) else b)
    hass.config_entries.async_update_entry = upd
    flow = cf.HeatPumpOptimizerOptionsFlow(entry); flow.hass = hass
    fn = getattr(flow, 'async_step_' + step)
    form = await fn(None)
    if not form.get('data_schema'): return 'no form'
    ui = posted(form['data_schema']); ch = bump(ui)
    ui[const.CONF_AFTER_SAVE if hasattr(const,'CONF_AFTER_SAVE') else cf.CONF_AFTER_SAVE] = cf.AFTER_SAVE_CLOSE if close else cf.AFTER_SAVE_MENU
    res = await fn(ui)
    new = res.get('data') if close and res.get('type') == 'create_entry' else entry.options
    if res.get('errors'): return f'changed {ch}: refused {res["errors"]}'
    diff = {k: (start.get(k, '<absent>'), new.get(k, '<absent>')) for k in set(start) | set(new) if start.get(k, '<absent>') != new.get(k, '<absent>')}
    return f"changed {ch}: combi_store={new.get('combi_store')} diff={diff}"
async def main():
    for label, cfg in (('unasked', dict(BASE)), ('tank_in_tank', {**BASE, 'dhw_combi_tank_type': 'tank_in_tank', 'combi_potable_volume_l': 200})):
        start = tm.store_as_two_tanks(cfg); print('##', label, start)
        for step in cf._SAVES:
            for close in (True, False):
                try: r = await one(step, close, start)
                except Exception as e: r = 'EXC ' + repr(e)[:200]
                bad = 'BAD ' if f"combi_store={start['combi_store']}" not in r else ''
                print(f"{bad}{step:22s} {'close' if close else 'menu ':5s} {r}"[:420])
asyncio.run(main())
