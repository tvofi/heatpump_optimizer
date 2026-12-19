import json,sys,re,collections
S=sys.argv[1]; T=S+'/tmp_c_da_01'
d=json.load(open(T+'/checks.json')); rows=[l.rstrip('\n').split('\t') for l in open(S+'/ledger/rows_c_da_01.tsv')]
beh=[]
for r in rows:
    u=r[0]; c=d[u]
    if r[2]!='claim': continue
    if 'num_checks' in r[3] or 'card_labels' in r[3] or 'gridfee' in r[3] or 'git show' in r[3] or r[4].startswith('label says optional'): continue
    da=c['da'].strip().lower()
    if re.fullmatch(r'valgfri(t|e)?\.?',da): continue
    p=c['path'].split('/')
    if p[-2]=='data' or p[-1] in ('name','title'): 
        continue  # label with unit: unit checked vs selector
    beh.append(u)
json.dump(beh,open(T+'/beh.json','w'))
g=collections.Counter()
for u in beh:
    p=d[u]['path'].split('/'); g['/'.join(p[:2] if p[0]!='options' else p[:3])]+=1
print(len(beh), len(set(d[u]['en'] for u in beh)))
for k,v in sorted(g.items(), key=lambda x:-x[1])[:80]: print(v,k)
