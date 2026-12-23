import json,sys
a,b=[json.load(open(p)) for p in sys.argv[1:3]]
for n,x in(('base',a),('head',b)): print(n,{k:x[k] for k in x if k!='renders'},'values holding & < > or a quote:',sorted({s for r in x['renders'] for s in r.get('special',[])}))
ta,tb=[[r['text'] for r in x['renders']] for x in(a,b)]
assert ta and len(ta)==len(tb)
print(f'RESULT renders={len(ta)} byte_identical={sum(p.encode()==q.encode() for p,q in zip(ta,tb))}')
print('RESULT planted a < b differs:',a['planted a < b']!=b['planted a < b'])
for r in tb: print('-',' '.join(r.split())[:200])
