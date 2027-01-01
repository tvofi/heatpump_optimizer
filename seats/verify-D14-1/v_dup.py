#!/usr/bin/env python3
"""Finding D14-s1-02. Own measure: AST scan of every module-level ALL_CAPS literal constant.
Metric: constant NAMES assigned an equal str/number literal in >=2 production modules; then, per name, whether changing one copy alone is a behaviour split.
Run (repo root): python3 $HOME/verify-D14-1/v_dup.py   --same-literal: also strings >=8 chars under different names"""
import ast,sys
from pathlib import Path
from collections import defaultdict
B=Path('custom_components/heatpump_optimizer'); d=defaultdict(list); v=defaultdict(list); use=defaultdict(set)
for f in sorted(B.rglob('*.py')):
    t=ast.parse(f.read_text())
    for n in t.body:
        tg=n.targets if isinstance(n,ast.Assign) else [n.target] if isinstance(n,ast.AnnAssign) and n.value else []
        for x in tg:
            if isinstance(x,ast.Name) and x.id.isupper():
                try: val=ast.literal_eval(n.value)
                except Exception: continue
                if isinstance(val,(str,int,float,tuple,frozenset)) and not isinstance(val,bool) and val not in(0,1,'',()):
                    d[x.id,repr(val)].append(f'{f.name}:{n.lineno}'); v[repr(val)].append((x.id,f.name))
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom):
            for a in n.names: use[a.name].add(f'{f.name}<-{n.module}')
r={k:x for k,x in d.items() if len({i.split(":")[0] for i in x})>1}
for (k,val),x in sorted(r.items()): print('DUP',k,val[:50],x,'imported:',sorted(use[k]))
print(f'RESULT dup_names={len(r)} constants'); print(f'RESULT dup_excluding_versions={sum("VERSION" not in k[0] for k in r)} constants')
if '--same-literal' in sys.argv:
    for val,x in v.items():
        if len({a for _,a in x})>1 and len({a for a,_ in x})>1 and len(val)>=10: print('LIT',val[:60],x)
import re
T=''.join(f.read_text() for f in Path('tests').glob('*.py'))
pinned=sorted({k for k,_ in r if re.search(rf'\b{k}\s*==\s*[\w.]*{k}\b',T)})
print(f'RESULT pinned_equal_by_a_test={len(pinned)}',pinned)
