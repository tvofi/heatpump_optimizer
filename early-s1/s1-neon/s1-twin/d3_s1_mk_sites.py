import sys,json,collections
sys.path.insert(0,'tests')
import mutation_table as m
F={l.split()[0] for l in open('/tmp/audit-r13-s1/files.txt')}
b=m.load_budgets(); kb,tr,sv=b['killed_by'],b['survivor_triage'],m.load_survivors()
out=[]
for s in m.inventory():
    if s['file'] not in F: continue
    a=s['anchor']
    st='killed' if m.disposition_matches(kb.get(a),s) else 'triaged' if m.disposition_matches(tr.get(a),s) else 'unrecorded'
    owner=(tr.get(a) or {}).get('owner') if st=='triaged' and tr[a].get('verdict')=='gap' else (sv.get(a) or {}).get('owner') if st=='unrecorded' and (sv.get(a) or {}).get('old')==s['old'] else None
    if isinstance(owner,str) and owner.startswith('debt:D3-'): st=owner
    d=dict(s); d['state']=st; d['killed_by']=(kb.get(a) or {}).get('killed_by') if st=='killed' else None
    d['verdict']=(tr.get(a) or {}).get('verdict') if st!='killed' else None
    out.append(d)
for i,d in enumerate(out): d['site_id']=f"s1_{i:04d}"
json.dump(out,open('/tmp/audit-r13-s1/sites_all.json','w'))
print(len(out), collections.Counter(d['state'] for d in out))
print(collections.Counter(d['killed_by'] for d in out).most_common(40))
