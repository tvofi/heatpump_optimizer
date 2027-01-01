import sys,ast,re
from pathlib import Path
P=Path('$PINS/u2'); sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'c3/tools/audit'))
from archscore import vector, counters as K
for tree in ('tpin','c_a1_G2_dedupe'):
    root=(P/tree).resolve(); S=vector.load_structure(root)
    t=ast.parse((root/'custom_components/heatpump_optimizer/coordinator.py').read_text())
    got={}
    for fn in S.all_functions(t):
        if fn.name not in ('_async_learn_house_heat_loss','_async_learn_lower_floor_loss'): continue
        local=S._local_names(fn); mod=S._module_aliases(t); d={}
        for node in [fn]+[n for n in ast.walk(fn) if n is not fn]:
            for f in ('body','orelse','finalbody'):
                bl=getattr(node,f,None)
                if not (isinstance(bl,list) and bl and isinstance(bl[0],ast.stmt)): continue
                bl=[s for s in bl if not S._is_docstring(s) and not isinstance(s,(ast.FunctionDef,ast.ClassDef))]
                for i in range(len(bl)):
                    for j in range(i+1,len(bl)):
                        if sum(1 for _ in ast.walk(bl[i]))+sum(1 for _ in ast.walk(bl[j]))<S.DUP_MIN_NODES: continue
                        names={}
                        key=K._LOCAL.sub(lambda m:names.setdefault(m.group(1),f'v{len(names)}'),K._statement_form(S,bl[i],local,mod)+K._statement_form(S,bl[j],local,mod))
                        d[key]=(j==i+1, ast.unparse(bl[i]).split('\n')[0][:60], ast.unparse(bl[j]).split('\n')[0][:60])
        got[fn.name]=d
    a,b=got.values()
    sh=set(a)&set(b)
    print(tree,'shared pairs',len(sh),'adjacent',sum(a[k][0] for k in sh))
    print([ (a[k][1],a[k][2]) for k in sh if a[k][0]])
    st=set()
    for k in sh: st|={a[k][1],a[k][2]}
    print(sorted(st))
