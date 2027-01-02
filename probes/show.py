import json,sys,collections
pre,a,b=sys.argv[1:4]; r={}
for k in range(4): r.update(json.load(open(f'~/p/{pre}.{k}.json')))
bad=[c for c,v in r.items() if 'raised' in v]; print('houses',len(r),'raised',[(c,r[c]['raised']) for c in bad][:5])
keys=('score','bill','under','below','tank','starts')
moved=[c for c,v in r.items() if c not in bad and a in v and b in v and any(abs(v[a][k]-v[b][k])>1e-9 for k in ('score','bill','under','tank'))]
print(a,'->',b,'moved',len(moved))
by=collections.defaultdict(list)
for c in r:
    if c in bad or a not in r[c] or b not in r[c]: continue
    x,y=r[c][a],r[c][b]; by[c.split('|')[0]].append([y[k]-x[k] for k in keys]+[y['rows']/max(x['rows'],1),c in moved])
for k,v in by.items():
    m=[sum(x[i] for x in v)/len(v) for i in range(7)]
    if any(x[-1] for x in v): print(f"{k:15s} n={len(v)} mean d: "+' '.join(f'{n} {q:+.3f}' for n,q in zip(keys+('rows_ratio',),m)))
t=[(r[c][a],r[c][b]) for c in r if c not in bad and a in r[c] and b in r[c]]
print('rows total ratio',sum(y['rows'] for x,y in t)/sum(x['rows'] for x,y in t),'cpu',sum(y['cpu'] for x,y in t)/sum(x['cpu'] for x,y in t))
print('mean d score',sum(y['score']-x['score'] for x,y in t)/len(t), 'better',sum(y['score']<x['score']-1e-3 for x,y in t),'worse',sum(y['score']>x['score']+1e-3 for x,y in t))
print('WORSE in something:')
for c in moved:
    x,y=r[c][a],r[c][b]; d=[y[k]-x[k] for k in keys]
    if d[0]>.05 or d[1]>.5 or d[2]>.05 or d[4]>.1 or d[5]>0: print(f"  {c:24s}",' '.join(f'{k} {x[k]:.3f}->{y[k]:.3f}' for k in keys))
