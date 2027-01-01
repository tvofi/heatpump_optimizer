"""Cut the #5064 section out of tests/features_actuation.py with every top-level statement its names need. usage: slice.py <tree>; writes tests/_slice.py there."""
import ast,sys; from pathlib import Path
p=Path(sys.argv[1])/"tests/features_actuation.py"; src=p.read_text(); b=ast.parse(src).body; L=src.splitlines()
def seg(n): return "\n".join(L[min([n.lineno]+[d.lineno for d in getattr(n,"decorator_list",[])])-1:n.end_lineno])
secs=[i for i,n in enumerate(b) if seg(n).startswith("R.section(")]
i=next(i for i in secs if "R13-HOTFIX-LIVE-1" in seg(b[i])); j=min([k for k in secs if k>i],default=len(b))
names=lambda n:{x.id for x in ast.walk(n) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load)}
def binds(n):
    if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)): return {n.name}
    if isinstance(n,(ast.Import,ast.ImportFrom)): return {(a.asname or a.name).split(".")[0] for a in n.names}
    if isinstance(n,ast.Expr): return set()
    roots=n.targets if isinstance(n,ast.Assign) else [n.target] if isinstance(n,(ast.AnnAssign,ast.AugAssign)) else [n]
    return {x.id for r in roots for x in ast.walk(r) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store)}
B=[binds(n) for n in b]; keep=set(range(i,j)); need=set().union(*(names(b[k]) for k in keep)); ch=True
keep|={k for k in range(i) if isinstance(b[k],ast.ImportFrom) and b[k].module=="__future__" or not B[k] and "sys.path" in seg(b[k])}
for k in list(keep): need|=names(b[k])
while ch:
    ch=False
    for k in range(i):
        if k not in keep and B[k]&need: keep.add(k); need|=names(b[k]); ch=True
tail=[k for k in range(j,len(b)) if any(w in seg(b[k]) for w in ("R.close","R.finish","sys.exit","R.done"))]
p.with_name("_slice.py").write_text("\n".join(seg(b[k]) for k in sorted(keep)+tail)+"\n"); print("kept",len(keep),"of",len(b),"section",j-i,"tail",[seg(b[k])[:60] for k in tail])
