"""Summary of results/decomp.jsonl (no measurement of its own). Command: python3 dev/audit/rounds/round13/D0/s3/decomp_sum.py"""
import json,collections
R=[json.loads(l) for l in open('dev/audit/rounds/round13/D0/s3/results/decomp.jsonl')]
print(len(R),'err',[r['cell']+r['error'] for r in R if 'error' in r][:5])
G=[r for r in R if 'J' in r]; D=[r for r in G if r.get('move')=='ran']
I=[r for r in G if abs(r.get('iter_gain',0))>1e-4]
print('dhw ran',len(D),'iter moved',len(I),'extra pass',sum(r.get('max_pass',-1)>0 for r in G),[(r['cell'],round(r['iter_gain'],3),r['max_pass']) for r in sorted(I,key=lambda r:-r['iter_gain'])[:6]])
B=[r for r in D if r['breach'][0]>0]; print('breach>0',len(B),'removed by moves',sum(r['breach'][1]==0 for r in B), 'window_min<45',sum(r['window_min'][0]<44.95 for r in D),min(r['window_min'][0] for r in D))
print(collections.Counter('/'.join(r['cell'].split('/')[:2]) for r in B).most_common(30))
g=lambda r:r['obj'][0]-r['obj'][1]
N=[r for r in D if r['breach'][0]==0]
for p in sorted({r['cell'].split('/')[0] for r in D}):
    v=[r for r in N if r['cell'].startswith(p+'/')]
    if v: print(p,len(v),'obj gain sum',round(sum(map(g,v)),2),'max',round(max(map(g,v)),3),'share of bill %',round(100*sum(map(g,v))/max(1e-9,sum(abs(r['cost']) for r in v)),2),'n>0.5%',sum(g(r)>5e-3*max(1,abs(r['cost'])) for r in v))
for r in sorted(N,key=lambda r:-g(r))[:10]: print(r['cell'],'bill',round(r['cost'],2),[round(x,3) for x in r['obj']],[round(x,2) for x in r['dhw_sek']],[round(x,2) for x in r['window_min']],r['evals'])
b = lambda p: '/'.join(p.split('/')[:1])
print('terminal credit: with it minus without it (docstring: without it the plan coasts the tail down and reports borrowed heat as saving)')
for h in ('6h', '24h', '48h'):
    v = [r for r in G if r['cell'].endswith('/' + h) and 'noterm' in r]
    d = lambda k: [r['term'][k] - r['noterm'][k] for r in v]
    print(h, len(v), 'end room K mean', round(sum(d('end_room')) / len(v), 3), 'min', round(min(d('end_room')), 3), '| tail kWh mean', round(sum(d('tail_kwh')) / len(v), 3), '| lower end room with credit', sum(x < -0.05 for x in d('end_room')), '| deferred SEK mean', round(sum(d('deferred')) / len(v), 3), '| floor breached without', sum(r['noterm']['min_room'] < r['noterm']['floor'] - .05 for r in v), 'with', sum(r['term']['min_room'] < r['term']['floor'] - .05 for r in v), '| bill minus deferral-adjusted', round(sum((r['term']['cost'] + r['term']['deferred']) - (r['noterm']['cost'] + r['noterm']['deferred']) for r in v), 1))
for r in sorted((r for r in G if 'noterm' in r), key=lambda r: r['term']['end_room'] - r['noterm']['end_room'])[:4]: print('  lowest', r['cell'], {k: (round(r['term'][k], 2), round(r['noterm'][k], 2)) for k in ('end_room', 'end_slab', 'kwh', 'cost')})
