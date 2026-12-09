import json, subprocess, sys, collections
sys.path[:0]=['tests','tests/hastub']
import mutation_table as m
from pathlib import Path
F='custom_components/heatpump_optimizer/coordinator.py'
B=sys.argv[1]
added=subprocess.run(['git','diff','--name-only','--diff-filter=A',B+'...HEAD','--','tests/mutation_ledger'],capture_output=True,text=True).stdout.split()
rows=[(p,json.load(open(p))) for p in added]
sites=collections.defaultdict(list)
for s in m.inventory([Path(F)]): sites[s['anchor']].append(s)
lines=open(F).read().split('\n'); text='\n'.join(lines)
groups=collections.defaultdict(list); n=0
for p,r in rows:
    drv=r.get('killed_by') or 'TRIAGE:'+r['verdict']
    for s in sites.get(r['anchor'],[]):
        if s['old']!=r['old'] and s['old'].strip()!=r['old'].strip(): pass
        i=s['line']-1; L=lines[i]; assert s['old'].strip() in L, (s, L)
        newL=L.replace(s['old'].strip(), s['new'].strip(),1)
        k=i; old=L; new=newL
        while text.count(old)!=1: k-=1; old=lines[k]+'\n'+old; new=lines[k]+'\n'+new
        n+=1
        groups[drv].append(dict(name=f"{s['line']}:{s['kind']}:{r['anchor'].split()[-1]}:{s['new'].strip()[:40]}",file=F,old=old,new=new))
    if r['anchor'] not in sites: print('NO SITE', r['anchor'], file=sys.stderr)
for d,g in groups.items():
    fn=Path(sys.argv[2])/('spec_'+d.replace('/','_').replace(':','_')+'.json'); json.dump(g,open(fn,'w'),indent=1); print(d,len(g),fn)
print('rows',len(rows),'mutants',n)
