import sys,ast;sys.path.insert(0,'tests')
import case_select as C
from closure import unit_of
t=C.load()
for s in C.SCRIPTS:
    e=C.entry(t,s); src=open(s).read(); tree=ast.parse(src)
    header,hh,spans,_=C.split(src,tree); al=C._aliases(tree); ids={x.id for x in spans}
    needs=C.static_needs(spans,header,al)
    for x in spans: needs[x.id]|=set(e['spans'].get(x.id,{}).get('needs',()))&ids
    users={}
    for a,ns in needs.items():
        for n in ns: users.setdefault(n,set()).add(a)
    cc=sorted({f for v in e['spans'].values() for f in v['files'] if f.startswith('custom_components/')})
    # spans with a subprocess child of a python test script
    subs=[x.id for x in spans if 'subprocess' in "\n".join(ast.unparse(y) for y in x.stmts)]
    worst=None
    for f in cc:
        u={unit_of(f)}
        direct={k for k,v in e['spans'].items() if k in ids and u&set(v['files'])}
        sel=direct|C._closure(direct,users); sel|=C._closure(sel,needs)
        out=[x for x in subs if x not in sel]
        if out and (worst is None or len(out)>len(worst[1])): worst=(f,out,len(sel))
    print(s,'cc files',len(cc),'subprocess spans',len(subs),'worst lone-file diff leaving a subprocess span out:',worst and (worst[0],worst[2],[w[:45] for w in worst[1]]))
