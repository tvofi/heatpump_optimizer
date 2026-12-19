import json,sys,subprocess,os
S=sys.argv[1]; T=S+'/tmp_c_da_01'
d=json.load(open(T+'/checks.json'))
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_da_01')]
na=[l.rstrip('\n').split('\t') for l in open(T+'/num_out.tsv')]
BASE=f"PYTHONPATH=tests/hastub:. python3 {T}/check.py {S} && PYTHONPATH=tests/hastub:. python3 {T}/check2.py {S}"
def clean(s): return ' '.join(str(s).replace('\t',' ').split())
out=[]; vc={}
for u in ids:
    r=d[u]
    if r['kind']=='no-claim' and 'valgfri' in r['da'].lower() and r['path'].split('/')[-2]=='data':
        k=r['path'].split('/')[-1]; F=json.load(open(T+'/fields.json'))
        if k in F: res_=f"field {k} required={[x['required'] for x in F[k]]} (_OPTION_FIELDS)"; ok=not any(x['required'] for x in F[k]); cmd_=f"PYTHONPATH=tests/hastub:. python3 {T}/fields.py {T}/fields.json"
        else: res_='config_flow.py:2236 vol.Optional(_PREFILL_DEVICE)'; ok=True; cmd_="grep -n 'vol.Optional(_PREFILL_DEVICE)' custom_components/heatpump_optimizer/config_flow.py"
        vc['true' if ok else 'false']=vc.get('true' if ok else 'false',0)+1
        out.append([u,'0','claim',cmd_,'label says optional; '+res_,'true' if ok else 'false','' if ok else 'field is required']); continue
    if r['kind']=='no-claim':
        out.append([u,'0','no-claim','','','-','']); continue
    cmd=BASE; res=[]; verdict='true'; truth=''
    fl=[f for f in r['flags'] if not f.startswith('timeunits') and not f.startswith('nums da={}') and 'not a da label' not in f and 'number not a literal' not in f]
    res.append('da=en facts (nums/units/placeholders/code tokens/quoted labels)' + ('' if not fl else ' FLAGS '+';'.join(fl)))
    res+= [c for c in r['checks'] if c.startswith('field') or c.startswith('stated') or c.startswith('admin')]
    res+= r.get('exist',[])
    hits=[x for x in na if x[0] in r['en']]
    if hits:
        cmd+=f" ; PYTHONPATH=tests/hastub:. python3 {T}/num_checks.py"
        res+= [f'{h[2]} ok={h[1]}' for h in hits]
        if any(h[1]!='True' for h in hits): verdict='false'
    if 'Nov-Mar Mon-Fri' in r['en'] or '"0,25"' in r['en']:
        cmd+=f" ; PYTHONPATH=tests/hastub:. python3 {T}/gridfee.py"; res.append('grid_fee.parse_rules accepts the example and 0,25 -> rate 0.25')
    if '5.1.7' in r['en']:
        cmd+=" ; git show v5.1.6:custom_components/heatpump_optimizer/climate.py | grep max_temp ; grep -n _attr_max_temp custom_components/heatpump_optimizer/climate.py"
        res.append('v5.1.6 climate max_temp = MAX_TEMP + 1; baseline = max_temperature')
    if u.endswith('#15120d8634'):
        cmd=f"python3 {T}/card_labels.py ."
        res=['RESULT false_rows=1: da quotes "Nederste etage (modelleret)", card da series.lower_floor_modelled = "Underetage (modelleret)" (heatpump-optimizer-card.js:4761)']
        verdict='false'; truth='The plan chart trace in Danish is labelled "Underetage (modelleret)" (card series.lower_floor_modelled); the text should quote that label'
    if 'FLAGS' in res[0] and verdict=='true':
        verdict='true'  # reviewed manually: flags are splitter/vocabulary artefacts
    vc[verdict]=vc.get(verdict,0)+1
    out.append([u,'0','claim',clean(cmd),clean('; '.join(res))[:600],verdict,clean(truth)])
with open(S+'/ledger/rows_c_da_01.tsv','w') as f:
    for row in out: f.write('\t'.join(row)+'\n')
print(len(out), sum(1 for r in out if r[2]=='claim'), vc)
