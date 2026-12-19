"""c_en_01 label/key harness: every options.step.<step>[.sections.<g>].data(_description).<key> unit of
the chunk must name a field the options flow renders on that page (registry row with that step and
section group; for quick_setup/modbus_prefill/factory_reset/assistant the page's own field set), an
'(optional)' label must not be a vol.Required field, and a '(unit)' label must equal the widget unit.
Run from the worktree root: PYTHONPATH=tests/hastub:. python3 THIS [CHUNK_PATHS_TSV] [--only IDX,...]
Prints one line per unit checked and RESULT false_rows=<n>."""
import sys, re, json, inspect
from custom_components.heatpump_optimizer import config_flow as cf, const, quick_setup, modbus_prefill
T = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else __file__.rsplit('/',1)[0] + '/chunk_paths.tsv'
only = None
if '--only' in sys.argv:
    only = {int(x) for x in sys.argv[sys.argv.index('--only')+1].split(',')}
rows = {}
for r in cf._OPTION_FIELDS:
    rows.setdefault((r.step, r.key), []).append(r)
src = inspect.getsource(cf)
def qs_keys():
    import voluptuous as vol
    try:
        sch = cf._quick_setup_schema({}, None) if cf._quick_setup_schema.__code__.co_argcount >= 1 else None
    except Exception as e:
        sch = None
    return sch
UNIT_RE = re.compile(r"\(([^()]*(?:°C|kW|kWh|min|L|K|Hz|m²|%)[^()]*)\)\s*$")
bad = 0; n = 0
for line in open(T):
    idx, uid, path, text = line.rstrip('\n').split('\t', 3)
    idx = int(idx)
    if only is not None and idx not in only: continue
    p = path.split('.')
    if p[0] != 'options' or len(p) < 5: continue
    step = p[2]
    if p[3] == 'sections':
        group, kind, key = p[4], p[5] if len(p) > 5 else None, p[6] if len(p) > 6 else None
    else:
        group, kind, key = None, p[3], p[4] if len(p) > 4 else None
    if kind not in ('data', 'data_description') or key in (None, 'after_save'):
        continue
    n += 1
    if step in ('assistant',):
        ok = key in {r.key for r in cf._OPTION_FIELDS if r.suggest} or key in ('assistant_answer', 'ai_task_entity')
        cand = [r for r in cf._OPTION_FIELDS if r.key == key]
    elif step in ('quick_setup', 'modbus_prefill', 'factory_reset', 'building_preset') and (step, key) not in rows:
        consts = {v for k, v in vars(const).items() if k.startswith('CONF_') and isinstance(v, str)}
        ok = key in consts or key in quick_setup.FIELD_QUESTIONS or key in ('scope', 'confirm', cf._PREFILL_DEVICE)
        # building_preset questionnaire keys are _DYNAMIC rows
        cand = [r for r in cf._OPTION_FIELDS if r.key == key]
    else:
        cand = rows.get((step, key), [])
        ok = bool(cand) and (group is None or any(r.group == group for r in cand))
    msg = 'key-ok' if ok else 'KEY-MISSING-OR-WRONG-SECTION'
    if kind == 'data' and '(optional)' in text and cand:
        req = any(r.required for r in cand)
        msg += ' optional-ok' if not req else ' OPTIONAL-BUT-REQUIRED'
        ok = ok and not req
    m = UNIT_RE.search(text) if kind == 'data' else None
    if m and cand:
        units = {dict(getattr(r.widget, 'config', {}) or {}).get('unit_of_measurement') for r in cand}
        want = m.group(1)
        okU = want in units or (want == 'min' and 'min' in units)
        msg += f' unit {want} vs {units}' + ('' if okU else ' UNIT-MISMATCH')
        ok = ok and okU
    if not ok: bad += 1
    print(f'{idx}\t{step}.{group or "-"}.{kind}.{key}\t{msg}')
print(f'RESULT checked={n} false_rows={bad}')
