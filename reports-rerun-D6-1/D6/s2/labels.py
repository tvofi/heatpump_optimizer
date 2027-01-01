"""Labels of strings.json against what production renders.
Metric: label leaves whose key production renders (flow steps, entity names/states, selectors), and labels whose bracketed unit differs from the widget's.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s2/labels.py
Expected: see RESULT lines in REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
"""
import os
for v in ('OMP', 'OPENBLAS', 'MKL', 'NUMEXPR', 'VECLIB_MAXIMUM'):
    os.environ.setdefault(v + '_NUM_THREADS' if v != 'VECLIB_MAXIMUM' else 'VECLIB_MAXIMUM_THREADS', '1')
import asyncio, json, sys
sys.path[:0] = ['tests', 'custom_components', 'dev/audit/rounds/round13/D6/s2', 'tools/audit']
sys.argv0 = list(sys.argv); sys.argv = [sys.argv[0]]
import types
def load_flow_helpers():
    """tests/config_flow_steps.py runs its suite on import; take its definitions only."""
    src = open('tests/config_flow_steps.py').read()
    head, tail = src.rsplit('sys.exit(asyncio.run(main()))', 1)
    m = types.ModuleType('config_flow_steps'); m.__file__ = os.path.abspath('tests/config_flow_steps.py')
    sys.modules['config_flow_steps'] = m
    exec(compile(head.rsplit('_brc_cf_pins()', 1)[0], m.__file__, 'exec'), m.__dict__)
    return m
C = load_flow_helpers()
from heatpump_optimizer import config_flow, const
import voluptuous as vol

def walk(schema, sec=None, out=None):
    out = {} if out is None else out
    for m, w in (schema.schema.items() if schema is not None else ()):
        key = str(getattr(m, 'schema', m))
        inner = getattr(w, 'schema', None)
        if isinstance(w, C.section) or type(w).__name__ == 'section':
            walk(inner, key, out)
        else:
            out[(sec, key)] = w
    return out

async def render():
    seen = {}; menus = {}; fails = {}
    await C.seed_base_entry()
    seeds = [{}, dict(C.BASE_ENTRY_DATA), dict(C.REGISTRY_RENDER_SEED), {**C.REGISTRY_RENDER_SEED, **C.FANS_SEED}]
    F = config_flow.HeatPumpOptimizerOptionsFlow; G = config_flow.HeatPumpOptimizerConfigFlow
    for flow_kind, cls in (('options', F), ('config', G)):
        for name in sorted(n for n in dir(cls) if n.startswith('async_step_')):
            step = name[11:]
            for s in seeds:
                try:
                    if flow_kind == 'options':
                        f = C.bare_options(s)
                    else:
                        f = C.fresh_flow(data=dict(s)) if s else C.fresh_flow()
                    r = await getattr(f, name)(None)
                except Exception as e:
                    fails.setdefault((flow_kind, step), repr(e)[:150]); continue
                sid = r.get('step_id', step)
                if r.get('type') == 'menu':
                    menus.setdefault((flow_kind, sid), set()).update(r['menu_options'])
                elif r.get('type') == 'form':
                    for k, w in walk(r.get('data_schema')).items():
                        seen.setdefault((flow_kind, sid), {})[k] = w
    return seen, menus, fails

if __name__ == '__main__':
    seen, menus, fails = asyncio.run(render())
    import pickle
    for k in sorted(fails):
        if k not in seen and k not in menus: print('norender', k, fails[k])
    S = json.load(open('custom_components/heatpump_optimizer/strings.json'))
    miss = []; ok = 0
    for fk in ('options', 'config'):
        for step, body in S[fk]['step'].items():
            r = seen.get((fk, step), {}); keys = {k for _, k in r}; secs = {s for s, _ in r}
            for sec, b in [(None, body)] + list(body.get('sections', {}).items()):
                if sec and sec not in secs: miss.append((fk, step, sec, 'SECTION'))
                elif sec: ok += 1
                for part in ('data', 'data_description'):
                    for k in b.get(part, {}):
                        if (sec, k) in r: ok += 1
                        else: miss.append((fk, step, sec, part, k))
            for k in body.get('menu_options', {}):
                if k in menus.get((fk, step), ()): ok += 1
                else: miss.append((fk, step, 'menu', k))
    if '--write' in sys.argv0:
        # every label leaf production shows: on its own page, or the same key with the same text rendered on another page
        import unitmap as U
        bykey = {}
        for (fk, step), r in seen.items():
            b = S[fk]['step'].get(step, {})
            for sec, k in r: bykey.setdefault(k, set()).add((b.get('sections', {}).get(sec, {}) if sec else b).get('data', {}).get(k))
        ok_paths = set(); consts = {v for k, v in vars(const).items() if k.startswith('CONF_') and isinstance(v, str)}
        for p, t in U.leaves(S):
            q = '/'.join(p)
            if not U.is_label(p) or p[0] not in ('config', 'options'): continue
            fk, step = p[0], p[2] if len(p) > 2 else ''
            shown = (fk, step) in seen or (fk, step) in menus
            if p[-2] == 'menu_options': good = p[-1] in menus.get((fk, step), ()) or 'async_step_' + p[-1] in dir(config_flow.HeatPumpOptimizerOptionsFlow) + dir(config_flow.HeatPumpOptimizerConfigFlow)
            elif p[-2] == 'data': good = t in bykey.get(p[-1], ()) or p[-1] in consts
            elif p[-1] == 'name': good = p[-2] in {x for x, _ in seen.get((fk, step), {})}
            else: good = shown or hasattr(config_flow.HeatPumpOptimizerConfigFlow if fk == 'config' else config_flow.HeatPumpOptimizerOptionsFlow, 'async_step_' + step)
            if good: ok_paths.add(q)
            else: print('notshown', q, t[:60])
        open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rendered.txt'), 'w').write('\n'.join(sorted(ok_paths)))
        print('RESULT label_paths_shown=%d count' % len(ok_paths))
    for m in miss: print('unrendered', *m)
    print('RESULT rendered_labels=%d count' % ok); print('RESULT unrendered_labels=%d count' % len(miss))
    # every form field and menu entry must carry a label
    nolabel = 0
    for (fk, step), r in seen.items():
        b = S[fk]['step'].get(step, {})
        for (sec, k) in r:
            d = (b.get('sections', {}).get(sec, {}) if sec else b).get('data', {})
            if k not in d: nolabel += 1; print('nolabel', fk, step, sec, k)
    print('RESULT unlabelled_fields=%d count' % nolabel)
    # units
    for (fk, step), r in sorted(seen.items()):
        b = S[fk]['step'].get(step, {})
        for (sec, k), w in r.items():
            cfg = getattr(w, 'config', None) or {}
            t = (b.get('sections', {}).get(sec, {}) if sec else b)
            if isinstance(cfg, dict):
                u = {x: cfg.get(x) for x in ('min', 'max', 'step', 'unit_of_measurement') if cfg.get(x) is not None}
                if u: print('unit', fk, step, sec, k, '|', t.get('data', {}).get(k), '|', u)
