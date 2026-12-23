"""Reviewer's mutant driver: run the PR's OWN committed check statements (lifted by AST) against a mutated tree."""
import ast,sys,os,types
root,which=sys.argv[1],sys.argv[2]
os.chdir(root); sys.path.insert(0,root+"/tests"); sys.path.insert(0,root)
res=[]
class R:
    @staticmethod
    def check(name,ok,detail=""): res.append(bool(ok)); print(("ok  " if ok else "FAIL"),name[:90],"" if ok else str(detail)[:900])
if which=="stress":
    import stress
    ns=dict(vars(stress)); ns["R"]=R
    tree=ast.parse(open("tests/stress.py").read())
    main=[n for n in tree.body if isinstance(n,ast.If) and "__main__" in ast.dump(n.test)]
    body=[s for m in main for s in m.body]
    keep=[]
    for s in body:
        names={t.id for t in ast.walk(s) if isinstance(t,ast.Name) and isinstance(t.ctx,ast.Store)} if isinstance(s,ast.Assign) else set()
        src=ast.unparse(s)
        if isinstance(s,ast.FunctionDef) and s.name=="_sb": keep.append(s)
        elif names&{"_SYN","_SYN_LABELS","_low_row","_edge_row","_floor_row","_committed_table"} or any(n.startswith("_sb_") for n in names): keep.append(s)
        elif isinstance(s,ast.Expr) and "R.check" in src and ("P807" in src or "(P845)" in src): keep.append(s)
        elif isinstance(s,ast.If) and "SWEEP_BASE_TARGET" in src[:80]: ns["_blind"]=[]; keep.append(s)
    exec(compile(ast.Module(keep,[]),"checks","exec"),ns)
    if ns.get("_blind"): res.append(False); print("BLIND",ns["_blind"])
    print("statements",len(keep))
else:
    src=open("tests/entities.py").read(); tree=ast.parse(src)
    defs={}
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): defs[n.name]=n
        elif isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: defs.setdefault((a.asname or a.name).split(".")[0],n)
        elif isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name): defs.setdefault(t.id,n)
    want,seen=["_gl_stress_off_pull_requests"],[]
    while want:
        k=want.pop(); n=defs.get(k)
        if n is None or n in seen: continue
        seen.append(n); want+= [x.id for x in ast.walk(n) if isinstance(x,ast.Name)]
    body=[n for n in tree.body if n in seen or (isinstance(n,ast.ImportFrom) and n.module=="__future__")]
    for n in tree.body:
        s=ast.unparse(n)
        if (isinstance(n,ast.Assign) and s.startswith("_gl_off =")) or (isinstance(n,ast.Expr) and "#3885, P807" in s): body.append(n)
    ns={"R":R,"__name__":"x","__file__":root+"/tests/entities.py"}
    exec(compile(ast.Module(body,[]),"checks","exec"),ns)
print("RESULT","GREEN" if res and all(res) else "KILLED" if res else "NOTHING-RAN"); sys.exit(0 if res and all(res) else 1)
