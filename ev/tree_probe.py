"""Shapes in the shipped tree the resolver decides without looking at: class-body attributes also set via self,
class-body aliases of methods, duplicate top-level classes, dynamic setattr. Reviewer-built. argv: classes dir, package."""
import sys,ast,collections
sys.path.insert(0,sys.argv[1]); import n_stale_step_actuation as M
t=M.Tree(sys.argv[2])
top=collections.Counter()
for m,(p,tr,_) in t.mods.items():
    for n in tr.body:
        if isinstance(n,ast.ClassDef): top[m,n.name]+=1
print("duplicate top-level classes",[k for k,v in top.items() if v>1])
al=amb=0
for k,c in t.classes.items():
    body=set()
    for n in c["node"].body:
        for x in (n.targets if isinstance(n,ast.Assign) else [n.target] if isinstance(n,ast.AnnAssign) else []):
            if isinstance(x,ast.Name): body.add(x.id)
    for a in body:
        if any(a in t.classes[f]["methods"] for f in {g for h in (k,*t.heirs(k)) for g in t.family(h)}): print("alias of a method",k,a); al+=1
        kinds=t.attr_classes(k,a)
        if kinds: print("class-body attr with decided type",k,a,kinds); amb+=1
print("aliases",al,"class-body decided",amb)
# resolution stats
st=collections.Counter()
for r in t.recs:
    for s in ast.walk(r["node"]):
        if isinstance(s,ast.Call) and M._name(s.func) in t.by_name:
            h=t.targets(s,r); st["undecided" if h is None else "external" if not h else "decided"]+=1
print(dict(st))
