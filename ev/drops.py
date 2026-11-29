import sys,ast
from pathlib import Path
sys.path.insert(0,'tests')
import case_select as cs, closure
rel='tests/entities.py'
S=sys.argv[1]
cases=[("Round 9: the judge's batch re-runner",'.claude/rules/gate-scoping.md'),
       ("Round 9: the judge's batch re-runner",'.claude/rules/claim-files.md'),
       ("The replay lane: controls, sanitiser, fixture, wiring",'tests/stress.py'),
       ("The case runner and recorder (R11-CI-CASE-SELECT)",'tests/features.py'),
       ('#558 D6 numeric schedule companion','.claude/workflows/web-stamp.js')]
for tbl in (cs.TABLE, Path(S+'/table_fresh.json')):
  for T,f in cases:
    sc=closure.select([f],closure.base_closures('origin/main'))
    rules={}; drops=[]
    for n in range(1,31):
        p=cs.plan(rel,[f],f"{n}-{n:040x}",table=tbl,scope=sc)
        if p['mode']!='scoped': rules={'FULL':p['reason']}; break
        r=p['rules'].get(T); rules[r]=rules.get(r,0)+1
        if r is None: drops.append(n)
    print(tbl.name,'|',f,'->',T[:40],'| rules',rules,'| dropped',len(drops),'of 30',drops[:5])
