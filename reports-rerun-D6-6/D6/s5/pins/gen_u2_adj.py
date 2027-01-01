import sys,ast
from pathlib import Path
P=Path('$PINS/u2'); sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'c3/tools/audit'))
from archscore import vector
for tree in ('tpin','c_a1_G2_dedupe'):
    root=(P/tree).resolve(); S=vector.load_structure(root)
    t=ast.parse((root/'custom_components/heatpump_optimizer/coordinator.py').read_text())
    d={}
    for fn in S.all_functions(t):
        if fn.name not in ('_async_learn_house_heat_loss','_async_learn_lower_floor_loss'): continue
        local=S._local_names(fn); mod=S._module_aliases(t); m={}
        for node in ast.walk(fn):
            bls=[getattr(node,f,None) for f in ('body','orelse','finalbody')]+[h.body for h in getattr(node,'handlers',[]) or []]
            for bl in bls:
                if not (isinstance(bl,list) and bl and isinstance(bl[0],ast.stmt)): continue
                bl=[s for s in bl if not S._is_docstring(s)]
                for i in range(len(bl)-S.DUP_WINDOW_STATEMENTS+1):
                    st=bl[i:i+S.DUP_WINDOW_STATEMENTS]
                    if sum(1 for s in st for _ in ast.walk(s))>=S.DUP_MIN_NODES:
                        m[S.normalized_window(st,local,mod)]=[ast.unparse(s).split('\n')[0][:50] for s in st]
        d[fn.name]=m
    a,b=d.values()
    print(tree,'window',S.DUP_WINDOW_STATEMENTS,'adjacent shared windows',len(set(a)&set(b)),[a[k] for k in set(a)&set(b)])
