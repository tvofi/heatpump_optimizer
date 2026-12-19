"""Cross-reference check, chunk c_de_00: an en.json description that names an option, entity, page or
menu by its en label (>=2 words, capitalised) must name it in de.json, at the same key, by the de label.
Labels: config/options data labels, step titles, menu options, entity names, selector option labels.
Prints MISS lines and `RESULT ok=<n> miss=<n>`."""
import json,re,sys
S=sys.argv[1]; P='custom_components/heatpump_optimizer/translations/'
de=json.load(open(P+'de.json')); en=json.load(open(P+'en.json'))
pairs={}
def walk(a,b,p):
    if isinstance(a,dict):
        for k in a:
            if isinstance(b,dict) and k in b: walk(a[k],b[k],p+(k,))
    elif isinstance(a,str) and isinstance(b,str):
        if (len(p)>=2 and p[-2] in ('data','menu_options','options')) or p[-1] in ('title','name'):
            pairs.setdefault(a.strip(),set()).add(b.strip())
walk(en,de,())
labs={k:v for k,v in pairs.items() if len(k.split())>=2 and k[0].isupper() and len(k)<60 and '{' not in k}
m=json.load(open(S+'/tmp_c_de_00/map.json'))
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_de_00')]
byid={r['uid']:r for r in m}; seen=set(); miss=0; ok=0
for n,i in enumerate(ids):
    r=byid[i]
    if not ('description' in r['kp'] or r['kp'].startswith('exceptions')) or r['kp'] in seen: continue
    seen.add(r['kp'])
    for L,v in labs.items():
        if re.search(r'(?<![\w-])'+re.escape(L)+r'(?![\w-])',r['en']):
            cands=[x for x in v]
            if any(x.lower() in r['deleaf'].lower() for x in cands) or any(re.sub(r'\s*\(.*\)$','',x).lower() in r['deleaf'].lower() for x in cands): ok+=1
            else: miss+=1; print('MISS',r['kp'],'|',L,'->',sorted(v))
print(f'RESULT ok={ok} miss={miss}')
