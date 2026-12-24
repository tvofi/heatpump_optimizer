import json,sys,collections,re
sys.path.insert(0,'tools/audit/seat'); import roster_lib as rl
d=json.load(open(sys.argv[1])); G={g['group']:g for g in d['groups']}
print(collections.Counter((g.get('resume') or {}).get('stage') for g in G.values()))
for n,g in G.items():
    r=g.get('resume') or {}
    if r.get('stage')=='carries-open':
        p=rl.pending_carries(g,{})
        print(f"{n} pr={r.get('pr')} commit={str(r.get('commit'))[:10]} carries={len(g.get('carry') or [])} pending={p} issues={g.get('issues')} discharged={rl.discharged(g,{})}")
        for i in p: print("   ",i,g['carry'][i][:160].replace('\n',' '))
for n in G:
    if n.startswith('R12') or 'R12' in n: print("R12 group:",n,G[n].get('resume'))
