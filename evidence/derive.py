import sys, os
sys.path[:0]=['tests','tests/hastub','.']
sys.argv=['replay.py']
import importlib.util
spec=importlib.util.spec_from_file_location('replay','tests/replay.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
base_cuts=tuple(c for c in m.COST_CUTS if 'loop-span calls' not in c.get('evidence',''))
print("cuts total",len(m.COST_CUTS),"without loop creep",len(base_cuts))
for name in ("synthetic-dhw-only.json","install-away.json"):
    w=m.derive_cost_classes(m.cost_draws(),name)[2]
    wo=m.derive_cost_classes(m.cost_draws(cuts=base_cuts),name)[2]
    print(name,"with cuts:",w,"| without loop cuts:",wo,"| committed:",m.COST_BUDGETS[name])
for f,t in m.LOOP_CREEP_TOTAL.items():
    import math
    p=1
    for c,_,a,b in m.LOOP_CREEP_STEPS: p*=m.loop_cut_factor(t,a,b)
    print(f,"product",round(p,4),"total",t)
