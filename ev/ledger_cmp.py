"""Reviewer's own: every ledger row the PR adds at head equals exactly one measured pin-shard row, both directions."""
import json,subprocess,sys
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,check=True).stdout
base,head=sys.argv[1:3]
rows={}
for l in g('diff','--no-renames','--name-status',base,head,'--','tests/mutation_ledger').splitlines():
    s,p=l.split('\t')
    if s=='D': print('DELETED by the PR',p); continue
    d=json.loads(g('show',f'{head}:{p}')); rows[p]=(s,d)
pins={}
for r in g('for-each-ref','--format=%(refname)','refs/remotes/pins4857').split():
    if g('show',r+':status').strip()!='measured' or not g('show',r+':head').strip().startswith('07d9785d'): print('BAD REF',r)
    for k,v in json.loads(g('show',r+':pins.json')).items():
        if k in pins and pins[k][1]!=v: print('SHARDS DISAGREE',k)
        pins[k]=(r.rsplit('/',1)[1],v)
print('statuses',{s for s,_ in rows.values()},'rows',len(rows),'pins',len(pins))
print('sample',next(iter(rows.items())))
used=set();bad=0
for p,(s,d) in rows.items():
    m=[k for k,(r,v) in pins.items() if all(d.get(f)==v[f] for f in('killed_by','old','reason')) and k.split('/')[-1].split(':')[0] in p and p.rsplit('.',2)[-2]==k.split()[-1] and k.split()[-2] in p and k.split(':')[1].split()[0] in p]
    if len(m)!=1: bad+=1; print('NO/AMBIG MATCH',p,m,d)
    else: used.add(m[0])
print('unmatched rows',bad,'unused pins',sorted(set(pins)-used))
