"""For each seam that leaves: its calls the bare name joined to a function reaching a write, and what the head resolves them to. Reviewer-built. argv: classes dir, package, names..."""
import sys,ast
sys.path.insert(0,sys.argv[1]); import n_stale_step_actuation as M
t=M.Tree(sys.argv[2]); keep=M.Tree; M.Tree=lambda r:t; M.scan(sys.argv[2])
recs=t.recs; reach={id(r) for r in recs if r["writes"]}; ch=True
bare={id(r):{id(x) for s in ast.walk(r["node"]) if isinstance(s,ast.Call) for x in t.by_name.get(M._name(s.func),())} for r in recs}
while ch:
    ch=False
    for r in recs:
        if id(r) not in reach and bare[id(r)]&reach: reach.add(id(r)); ch=True
for r in recs:
    if r["name"] not in sys.argv[3:]: continue
    seen=set()
    for s in ast.walk(r["node"]):
        if isinstance(s,ast.Call):
            n=M._name(s.func); 
            if any(id(x) in reach for x in t.by_name.get(n,())):
                h=t.targets(s,r); u=ast.unparse(s.func)
                if u in seen: continue
                seen.add(u); print(r["name"],"|",u,"->","UNDECIDED" if h is None else sorted({f'{x["mod"]}.{(x["cls"] or ("",""))[1]}.{x["name"]}' for x in h}) or "outside the package")
