"""cwd = tree (head or base). What the options flow does with a combi answer that cannot work, with a store too cool for the tap, and with the answer switched off."""
import sys, asyncio, logging
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; sys.path.insert(0, __file__.rsplit('/', 1)[0])
logging.disable(logging.CRITICAL)
import voluptuous as vol
from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow as cf, thermal_model as tm, const as c
HEAD = hasattr(tm, 'store_as_two_tanks')
def posted(schema):
    out = {}
    for k, v in schema.schema.items():
        inner = getattr(v, 'schema', None)
        if isinstance(inner, vol.Schema): out[str(k)] = posted(inner); continue
        d = getattr(k, 'default', vol.UNDEFINED)
        if d is not vol.UNDEFINED: out[str(k)] = d()
        elif (getattr(k, 'description', None) or {}).get('suggested_value') is not None: out[str(k)] = k.description['suggested_value']
    return out
def put(d, key, val):
    for k, v in d.items():
        if k == key: d[k] = val; return True
        if isinstance(v, dict) and put(v, key, val): return True
async def save(opts, step, chg):
    entry = FakeEntry(data={}, options=dict(opts)); hass = FakeHass()
    flow = cf.HeatPumpOptimizerOptionsFlow(entry); flow.hass = hass
    fn = getattr(flow, 'async_step_' + step); form = await fn(None); ui = posted(form['data_schema'])
    for k, v in chg.items():
        if not put(ui, k, v): ui[k] = v
    ui[cf.CONF_AFTER_SAVE] = cf.AFTER_SAVE_CLOSE
    res = await fn(ui)
    if res.get('errors'): return 'REFUSED ' + str(res['errors']), opts
    return 'saved', res['data']
def look(o):
    p = tm.ThermalParameters.from_config(o); on = p.one_store if HEAD else p.combi_tank_active
    r = dict(store=o.get('combi_store', o.get('dhw_combi_tank_enabled')), active=on, buffer=o.get('buffer_tank_volume'), dhw=o.get('dhw_tank_volume'), below=o.get('combi_charge_below'), eff=o.get('combi_dhw_effectiveness'))
    if HEAD and on: r |= dict(held=round(p.dhw_tank_setpoint, 1), tap=round(p.dhw_store.tap_temp_for_store(p.dhw_tank_setpoint), 1))
    return r
ON = {'combi_store': 'layered'} if HEAD else {'dhw_combi_tank_enabled': True}; OFF = {'combi_store': 'separate'} if HEAD else {'dhw_combi_tank_enabled': False}
V = {'mixing_valve_mode': 'smart_write', 'dhw_enabled': True, 'buffer_tank_volume': 500.0, 'dhw_tank_volume': 200.0, 'dhw_setpoint': 50.0}
def combi(**k):
    o = {**V, **k}
    return tm.store_as_two_tanks({**o, 'dhw_combi_tank_enabled': True}) if HEAD else {**o, 'dhw_combi_tank_enabled': True}
async def main():
    t = [('no valve, combi switched on', {**V, 'mixing_valve_mode': 'none'}, 'building', ON),
         ('35 L buffer, combi switched on', {**V, 'buffer_tank_volume': 35.0, 'dhw_tank_volume': 50.0}, 'building', ON),
         ('no hot water, combi switched on', {**V, 'dhw_enabled': False}, 'building', ON),
         ('valve and 500 L, combi switched on', V, 'building', ON),
         ('combi switched off again', {**combi(), **({'combi_store': 'layered', 'combi_charge_below': 0.0} if HEAD else {})}, 'building', OFF),
         ('combi, valve removed', combi(), 'building', {'mixing_valve_mode': 'none'}),
         ('eff .6 max 55, only tank room changed', combi(combi_dhw_effectiveness=.6, buffer_max_temperature=55.0), 'building', {'tank_room_temperature': 19.0}),
         ('eff .6 max 70, max lowered to 55', combi(combi_dhw_effectiveness=.6), 'building', {'buffer_max_temperature': 55.0}),
         ('eff .6 max 70 outlet 55, tank room changed', combi(combi_dhw_effectiveness=.6, heat_pump_max_outlet_temp=55.0), 'building', {'tank_room_temperature': 19.0}),
         ('eff .8 max 55, minimum raised to 50 on hot water page', combi(combi_dhw_effectiveness=.8, buffer_max_temperature=55.0), 'hot_water', {'dhw_min_temperature': 50.0}),
         ('eff .8 max 55, minimum raised on tank page', combi(combi_dhw_effectiveness=.8, buffer_max_temperature=55.0), 'hot_water_tank', {'dhw_min_temperature': 50.0}),
         ('combi eff .65, type chosen again as it was', combi(combi_dhw_effectiveness=.65, dhw_combi_tank_type='internal_coil'), 'building', {'dhw_combi_tank_type': 'internal_coil'})]
    for n, o, step, ch in t:
        try: r, new = await save(o, step, ch)
        except Exception as e: r, new = 'EXC ' + repr(e)[:150], o
        print(f'{n:52s} {r}\n{"":10s}before {look(o)}\n{"":10s}after  {look(new)}')
asyncio.run(main())
