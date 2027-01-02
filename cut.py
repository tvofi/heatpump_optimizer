"""cut.py: the #5209 checks of features_actuation.py with only the statements they reach, by the globals their code loads."""
import ast, dis, types
src=open("tests/features_actuation.py").read(); body=ast.parse(src).body
def codes(c):
    yield c
    for k in c.co_consts:
        if isinstance(k,types.CodeType): yield from codes(k)
def io(n):
    L,S=set(),set(); top=compile(ast.Module([n],[]),"x","exec")
    for c in codes(top):
        for i in dis.get_instructions(c):
            if i.opname in("LOAD_GLOBAL","LOAD_NAME"): L.add(i.argval)
            if i.opname=="STORE_GLOBAL" or (i.opname=="STORE_NAME" and c is top): S.add(i.argval)
    return L,S
IO=[io(n) for n in body]
def want(i):
    n=body[i]; L,S=IO[i]
    return any(s.startswith("_fk_") for s in S) or (isinstance(n,ast.Expr) and (any(x.startswith(("_fk_","_al_turns")) for x in L)))
at={}
for i,(L,S) in enumerate(IO):
    for b in S: at.setdefault(b,[]).append(i)
keep={i for i in range(len(body)) if want(i) or isinstance(body[i],(ast.Import,ast.ImportFrom))}
keep|={i for i in range(40) if isinstance(body[i],ast.Expr)}
todo=list(keep)
while todo:
    i=todo.pop()
    for x in IO[i][0]:
        js=at.get(x,[]); prev=[j for j in js if j<i]
        for j in ([max(prev)] if prev else js[:1]):
            if j not in keep: keep.add(j); todo.append(j)
last=max(i for i in keep if want(i))
out=[ast.unparse(body[i]) for i in sorted(keep) if i<=last]+["sys.exit(R.close('CUT'))"]
open("tests/_cut.py","w").write("\n".join(out)); print(len(out),"of",len(body))
