"""Run the blueprint span of tests/entities.py with its needs (reviewer-built).

The table's transitive needs, plus any earlier span that binds a name a chosen span reads unbound."""
import ast,builtins,json,sys
sys.path.insert(0,'tests')
import case_select as c
sp=json.load(open('tests/case_closures.json'))['scripts']['tests/entities.py']['spans']
src=open('tests/entities.py').read(); header,_,spans,tail=c.split(src,ast.parse(src))
def names(st,ctx):
    o=set()
    for t in st:
        for n in ast.walk(t):
            if isinstance(n,ast.Name) and isinstance(n.ctx,ctx): o.add(n.id)
            elif ctx is ast.Store and isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): o.add(n.name)
            elif ctx is ast.Store and isinstance(n,(ast.Import,ast.ImportFrom)): o|={(a.asname or a.name).split('.')[0] for a in n.names}
            elif ctx is ast.Store and isinstance(n,ast.arg): o.add(n.arg)
            elif ctx is ast.Store and isinstance(n,ast.ExceptHandler) and n.name: o.add(n.name)
    return o
S={s.id:names(s.stmts,ast.Store) for s in spans}; R={s.id:names(s.stmts,ast.Load) for s in spans}
order=[s.id for s in spans]; H=names(header,ast.Store)|set(dir(builtins))
want,todo=set(),['Entity organisation and typing hygiene (audit B4)']
while todo:
    while todo:
        x=todo.pop()
        if x not in want: want.add(x); todo+=[n for n in sp.get(x,{}).get('needs',[]) if n in S]
    have=set(H)
    for i in order:
        if i in want:
            have|=S[i]
            for n in R[i]-have:
                b=[j for j in order[:order.index(i)] if n in S[j]]
                if b: todo.append(b[-1])
sys.argv=['tests/entities.py']
sys.exit(c.run('tests/entities.py',want))
