"""Every option against every planned move, game, corpus commit and merge, from stored vectors. opts.py PIN_TREE S3_DIR EV_DIR"""
import json,sys,math,csv
from pathlib import Path
P,S,E=map(Path,sys.argv[1:4]); sys.path.insert(0,str(P/'tools/audit'))
from archscore import score
W=score.weights(); ALL=list(W)
def dl(b,c,k=1,pu=1.0):
    r=[m for m in b if not m.startswith('_') and b[m] is not None and c.get(m) is not None and c[m]>b[m]]
    s=sum((W[m] if m!='public_unused' else pu)*math.log2((b[m]+k)/(c[m]+k)) for m in ALL if b.get(m) is not None and c.get(m) is not None)
    s=round(s,4); return s,('WORSENS' if r or s<0 else 'IMPROVES' if s>0 else 'NULL'),r
O={'today':(1,1.0),'fold':(1,0.0),'+10':(10,1.0),'fold+10':(10,0.0)}
print('sum of weights',round(sum(W.values()),3),'target 30% today',round(math.log2(1/.7)*sum(W.values()),2),'without public_unused',round(math.log2(1/.7)*(sum(W.values())-1),2))
for f in('moves.json','moves-three-counters.json'):
    d=json.load(open(S/'data'/f)); print('\n== moves,',f); V=d['vectors']
    for n,a,b in d['pairs']:
        x=[dl(V[a],V[b],*o) for o in O.values()]
        ch={k:(V[a][k],V[b][k]) for k in V[b] if not k.startswith('_') and V[a].get(k)!=V[b][k]}
        print(f'{n:26}',*[f'{k} {s:+.3f} {v[:4]}' for k,(s,v,_) in zip(O,x)],ch)
for f in('games.json','games-corrected-counters.json','games-three-counters.json'):
    g=json.load(open(S/'data'/f)); base=g['null_none'].get('vector'); print('\n== games,',f, 'keys',len(g))
    if not base: print('no base'); continue
    for n,x in g.items():
        if 'moved' not in x or x.get('kind')!='pay' and n not in('all_pay',): continue
        c={**base,**{k:v[1] for k,v in x['moved'].items()}}
        print(f'{n:26}',*[f'{k} {dl(base,c,*o)[0]:+.3f} {dl(base,c,*o)[1][:4]}' for k,o in O.items()])
ev=[json.loads(l) for l in open(E/'data/merges.jsonl')]; ev=[m for m in ev if m.get('vector_before') and m.get('vector_after')]
print('\n== merges',len(ev))
for k,o in O.items():
    from collections import Counter
    r=[dl(m['vector_before'],m['vector_after'],*o) for m in ev]; t=[dl(m['vector_before'],m['vector_after'],1,1.0) for m in ev]
    print(k,dict(Counter(v for _,v,_ in r)),'verdict changed',[(m.get('pr'),b[1],a[1]) for m,a,b in zip(ev,r,t) if a[1]!=b[1]])
print('public_unused falls',[(m.get('pr'),m['vector_before']['public_unused'],m['vector_after']['public_unused'],m['vector_before']['dead_members'],m['vector_after']['dead_members']) for m in ev if m['vector_before'].get('public_unused') is not None and m['vector_after']['public_unused']!=m['vector_before']['public_unused']])
A=P/'tools/audit/archscore/calibration'; cv=json.load(open(A/'corpus_vectors.json')); rows=list(csv.DictReader(open(A/'corpus.tsv'),delimiter='\t')); ok=lambda l,v:score.expected_ok(l,v)
print('\n== corpus',len(rows))
for k,o in O.items(): print(k,'right',sum(ok(r['label'],dl(cv[r['parent']],cv[r['sha']],*o)[1]) for r in rows),'verdict changed',[r['sha'][:9] for r in rows if dl(cv[r['parent']],cv[r['sha']],*o)[1]!=dl(cv[r['parent']],cv[r['sha']])[1]])
print('corpus public_unused moves',[(r['sha'][:9],r['label'],cv[r['parent']]['public_unused'],cv[r['sha']]['public_unused'],cv[r['parent']]['dead_members'],cv[r['sha']]['dead_members']) for r in rows if cv[r['parent']].get('public_unused')!=cv[r['sha']].get('public_unused')])
