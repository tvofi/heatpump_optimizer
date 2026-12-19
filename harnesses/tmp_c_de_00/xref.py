"""Cross-reference check, chunk c_de_00: where an en.json sentence names an option by its en label
(a data label of >=2 words, capitalised), the de.json sentence at the same key must name that option by its de label.
Prints one line per (unit, en label) with OK/MISS; RESULT miss=<n>."""
import json,re,sys
S=sys.argv[1]; P='custom_components/heatpump_optimizer/translations/'
sys.path.insert(0,'tools/audit'); import text_ledger as tl
de=json.load(open(P+'de.json')); en=json.load(open(P+'en.json'))
pairs={}
def walk(a,b,p):
    if isinstance(a,dict):
        for k in a:
            if k in b: walk(a[k],b[k],p+(k,))
    elif isinstance(a,str) and isinstance(b,str):
        if p[-2:-1]==('data',) or (len(p)>=3 and p[-3]=='selector' ) :
            pass
        if len(p)>=2 and p[-2]=='data':
            pairs.setdefault(a.strip(),set()).add(b.strip())
walk(en,de,())
labs={k:v for k,v in pairs.items() if len(k.split())>=2 and k[0].isupper() and len(k)<60}
print(len(pairs),len(labs),list(labs.items())[:3])
m=json.load(open(S+'/tmp_c_de_00/map.json'))
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_de_00')]
byid={r['uid']:r for r in m}
seen=set(); miss=0; ok=0
for n,i in enumerate(ids):
    r=byid[i]
    if 'description' not in r['kp'] or (r['kp'],) in seen: continue
    seen.add((r['kp'],))
    for L,v in labs.items():
        dl=sorted(v)
        if re.search(r'(?<![\w-])'+re.escape(L)+r'(?![\w-])',r['en']):
            if any(x.lower() in r["deleaf"].lower() for x in dl): ok+=1
            else:
                miss+=1; print('MISS',r['kp'],'|',L,'->',dl)
print(f'RESULT ok={ok} miss={miss}')
