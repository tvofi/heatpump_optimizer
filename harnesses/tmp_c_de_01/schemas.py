"""Render every options step in the chunk through the real options flow; dump fields with required/optional and selector config."""
import sys, os, json, asyncio
sys.path.insert(0, 'tests'); sys.argv = [sys.argv[0]]
import types
src = open('tests/config_flow_steps.py').read().rsplit('sys.exit(asyncio.run(main()))', 1)[0]
T = types.ModuleType('cfs'); T.__file__ = 'tests/config_flow_steps.py'; sys.modules['cfs'] = T
exec(compile(src, 'tests/config_flow_steps.py', 'exec'), T.__dict__)
SP = os.path.dirname(os.path.abspath(__file__)) + '/'
STEPS = ['assistant', 'entities_pump', 'factory_reset', 'grid_connection', 'grid_fees', 'hot_water_pumps', 'hot_water_tank', 'learning_features', 'modbus_prefill', 'scenario_savings', 'thermal_model_zones']
def walk(schema, out, prefix=''):
    import voluptuous as vol
    sch = getattr(schema, 'schema', schema)
    if not isinstance(sch, dict): return
    for k, v in sch.items():
        name = str(getattr(k, 'schema', k))
        sel = v
        info = {'kind': type(k).__name__, 'sel': type(sel).__name__}
        cfg = getattr(sel, 'config', None)
        if isinstance(cfg, dict): info['cfg'] = {a: (b if isinstance(b, (int, float, str, bool, type(None))) else str(b)[:300]) for a, b in cfg.items()}
        d = getattr(k, 'default', None)
        try: info['default'] = d() if callable(d) else d
        except Exception: pass
        if not isinstance(info.get('default'), (int, float, str, bool, type(None), list)): info['default'] = str(info.get('default'))[:80]
        out[name] = info
        inner = getattr(sel, 'schema', None)
        if inner is not None and type(sel).__name__ == 'section': walk(inner, out, name + '/')
async def main():
    await T.seed_base_entry()
    res = {}
    for s in STEPS:
        flow, entry, hass = T.fresh_options()
        try:
            r = await getattr(flow, 'async_step_' + s)(None)
            out = {}
            if r.get('data_schema') is not None: walk(r['data_schema'], out)
            res[s] = {'type': r.get('type'), 'step_id': r.get('step_id'), 'fields': out, 'menu': r.get('menu_options')}
        except Exception as e:
            res[s] = {'error': repr(e)[:200]}
    json.dump(res, open(SP + 'schemas.json', 'w'), default=str, indent=0)
    for s, v in res.items(): print(s, v.get('type'), v.get('step_id'), len(v.get('fields', {})), v.get('error', ''))
asyncio.run(main())
