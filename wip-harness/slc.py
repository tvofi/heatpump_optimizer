"""write the #5064 section of <tree>/tests/features_actuation.py with every earlier top-level statement it needs to <tree>/tests/_sp_slice.py"""
import ast,sys; T=sys.argv[1]; src=open(T+"/tests/features_actuation.py").read(); B=ast.parse(src).body
k=next(i for i,n in enumerate(B) if "R13-HOTFIX-LIVE-1" in (ast.get_source_segment(src,n) or "") and isinstance(n,ast.Expr))
def names(n): return {x.id for x in ast.walk(n) if isinstance(x,ast.Name)}
def binds(n):
    if hasattr(n,"name"): return {n.name}
    if isinstance(n,(ast.Import,ast.ImportFrom)): return {(a.asname or a.name).split(".")[0] for a in n.names}
    if isinstance(n,ast.Expr): return set()
    o=set(); st=[n]
    while st:
        x=st.pop()
        if isinstance(x,(ast.ListComp,ast.SetComp,ast.DictComp,ast.GeneratorExp,ast.Lambda,ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)):
            if hasattr(x,"name"): o.add(x.name)
            continue
        if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store): o.add(x.id)
        if isinstance(x,(ast.Import,ast.ImportFrom)): o|={(a.asname or a.name).split(".")[0] for a in x.names}
        st+=ast.iter_child_nodes(x)
    return o
need=set().union(*(names(n) for n in B[k:])); keep=[]
for n in reversed(B[:k]):
    if isinstance(n,ast.Expr) and not isinstance(n.value,ast.Call): continue
    if isinstance(n,(ast.Import,ast.ImportFrom)) and getattr(n,"module","")=="__future__": keep.append(n); continue
    if binds(n)&need: keep.append(n); need|=names(n)
open(T+"/tests/_sp_slice.py","w").write("\n".join(ast.get_source_segment(src,n) for n in keep[::-1]+B[k:])+"\n")
