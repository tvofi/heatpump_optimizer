"""cwd = head. Submit the options building page as rendered (defaults), changing only tank_room_temp."""
import sys, asyncio
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import voluptuous as vol
from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow as cf, const, thermal_model as tm
cfg = tm.store_as_two_tanks({'dhw_enabled': True, 'mixing_valve_mode': 'smart_write', 'dhw_combi_tank_enabled': True,
    'dhw_combi_tank_type': 'internal_coil', 'buffer_tank_volume': 500.0, 'combi_potable_volume_l': 20, 'dhw_setpoint': 50.0})

def posted(schema):
    out = {}
    for k, v in schema.schema.items():
        inner = getattr(v, 'schema', None)
        if isinstance(inner, vol.Schema):
            out[str(k)] = posted(inner); continue
        d = getattr(k, 'default', vol.UNDEFINED)
        if d is not vol.UNDEFINED: out[str(k)] = d()
        elif (k.description or {}).get('suggested_value') is not None: out[str(k)] = k.description['suggested_value']
    return out

async def main():
    entry = FakeEntry(data=cfg)
    flow = cf.HeatPumpOptimizerOptionsFlow(entry); flow.hass = FakeHass()
    form = await flow.async_step_building(None)
    ui = posted(form['data_schema'])
    def put(d, key, val):
        for k, v in d.items():
            if k == key: d[k] = val; return True
            if isinstance(v, dict) and put(v, key, val): return True
    print('posted', ui)
    if not put(ui, const.CONF_TANK_ROOM_TEMP, 19.0): ui[const.CONF_TANK_ROOM_TEMP] = 19.0
    ui[const.CONF_AFTER_SAVE] = const.AFTER_SAVE_CLOSE if hasattr(const, 'AFTER_SAVE_CLOSE') else cf.AFTER_SAVE_CLOSE
    res = await flow.async_step_building(ui)
    print('type', res.get('type'), 'errors', res.get('errors'))
    before = dict(entry.data); after = {**entry.data, **(res.get('data') or {})}
    print('options stored', res.get('data'))
    print('changed', {k: (before.get(k, '<absent>'), after.get(k)) for k in after if before.get(k, '<absent>') != after.get(k)})
    for label, c in (('before', before), ('after', after)):
        p = tm.ThermalParameters.from_config(c)
        print(label, 'combi_store', c.get('combi_store'), 'charge_below', c.get('combi_charge_below'), 'one_store', p.one_store, 'read_lower', p.combi_read_lower_probe, 'eps', p.dhw_effectiveness)
asyncio.run(main())
