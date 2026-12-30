"""mutants.py <tree> <work dir> <out>: each repair taken out in a copy of the tree; its test file must then fail, on a check of this patch."""
import concurrent.futures as cf, os, re, shutil, subprocess, sys
tree, work, out = sys.argv[1:4]
C = 'custom_components/heatpump_optimizer/'; F = C + 'config_flow.py'; S = 'tests/config_flow_steps.py'; D = 'tests/doc_claims.py'
M = [
 ('null (nothing changed), options', F, None, None, S), ('null (nothing changed), docs', F, None, None, D),
 ('2: no refusal of a store that cannot work', C + 'comfort_band.py', 'return "combi_needs_store" if broken else None', 'return None', S),
 ('2: a store made broken later is not seen', C + 'comfort_band.py', '(before.one_store or answer != was)', '(answer != was)', S),
 ('2: a store that stood broken locks the page', C + 'comfort_band.py', 'broken = answer in COMBI_STORE_VALUES and (before.one_store or answer != was)', 'broken = answer in COMBI_STORE_VALUES', S),
 ('3: refused also when not made worse', C + 'comfort_band.py', 'if short[1] > short[0] else None', 'if short[1] > 0.0 else None', S),
 ('3: the tap minimum is not in the comparison', C + 'comfort_band.py', 'return max(params.dhw_setpoint, params.dhw_store.store_temp_for_tap(params.dhw_min_temp))', 'return params.dhw_setpoint', S),
 ('3: the type chosen in the save is not judged', F, '(_combi_preset_fill(dict(submit), current) if CONF_DHW_COMBI_TANK_TYPE in submit else submit)', 'submit', S),
 ('3: the options pages do not ask', F, ' or comfort_band.combi_store_errors(step, _combi_store_saved(cleaned, stored), stored)', '', S),
 ('3: the refusal sits on a field the page does not show', C + 'comfort_band.py', '"hot_water_tank": (CONF_DHW_TANK_VOLUME, CONF_DHW_INLET_TEMP)', '"hot_water_tank": (CONF_COMBI_STORE, CONF_BUFFER_MAX_TEMP)', S),
 ('3: the pre-fill does not ask', F, ' or comfort_band.combi_store_errors("modbus_prefill", {**current, **saved}, current)', '', S),
 ('3: the pages give no figures and no note', F, 'if step not in comfort_band.COMBI_STORE_PAGES:', 'if True:', S),
 ('3: the note is always empty', C + 'comfort_band.py', 'if params.one_store and store_short_of_tap(params, held):', 'if False:', S),
 ('3: the assistant gives no figures', C + 'assistant_flow.py', '**ctx.refusal_figures(submitted or {}, stored), ', '', S),
 ('3: one language names no temperature', C + 'translations/de.json', '{store_needed}', '?', S),
 ('5: an internal share is back in a text', C + 'translations/fi.json', 'varaajasi suunnitellaan näin.', 'varaajasi suunnitellaan näin (osuus 0).', S),
 ('5: the attribute that is gone is back in the docs', 'docs/architecture.md', 'the zone set-point attributes.', 'the zone set-point attributes and `dhw_split`.', D),
 ('5: a wrong held temperature in the docs', 'docs/configuration.md', 'holds up to 56 °C', 'holds up to 51 °C', D),
 ('5: the notice has no entry in README', 'README.md', '- **Tell us how your combi store behaves**', '- **A combi store**', D),
]
M.sort(key=lambda m: m[4] != D)
def run(i):
    name, f, a, b, test = M[i]; t = f'{work}/m{i}'; shutil.rmtree(t, ignore_errors=True)
    shutil.copytree(tree, t, symlinks=True, ignore=shutil.ignore_patterns('__pycache__'))
    if a is not None:
        s = open(f'{t}/{f}', encoding='utf-8').read(); assert a in s, (name, a); open(f'{t}/{f}', 'w', encoding='utf-8').write(s.replace(a, b))
    r = subprocess.run([sys.executable, test], cwd=t, env={**os.environ, 'PYTHONPATH': 'tests/hastub', 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}, capture_output=True, text=True)
    fails = [re.sub(r'\s+\[.*', '', x.strip())[:200] for x in r.stdout.splitlines() if x.strip().startswith('FAIL')]
    shutil.rmtree(t, ignore_errors=True)
    return f'{name}\n    {test} rc={r.returncode}, {len(fails)} FAIL\n' + ''.join(f'      {x}\n' for x in fails[:6])
with cf.ThreadPoolExecutor(3) as ex, open(out, 'w', encoding='utf-8') as o:
    for line in ex.map(run, range(len(M))): o.write(line); o.flush()
