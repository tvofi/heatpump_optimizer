"""D7-s1-04. Metric: loads x._m outside the module owning _m, where _m is a private method/property of exactly the classes a runtime walk of the imported package finds, x not self/cls/super; by pair and by site.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/v_foreign.py
Perturbation: the coordinator's own members (coordinator_private_reach's ground) counted the same way. Leave-one-owner-out printed."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import vlib as V
import ast, collections, importlib
own=collections.defaultdict(set)
for p in V.files():
    if p.stem=="__init__": continue
    m=importlib.import_module("heatpump_optimizer."+".".join(p.relative_to(V.P).with_suffix("").parts))
    for c in vars(m).values():
        if isinstance(c,type) and c.__module__==m.__name__:
            for n,v in vars(c).items():
                if n.startswith("_") and not n.startswith("__") and (callable(v) or isinstance(v,(property,classmethod,staticmethod)) or type(v).__name__=="cached_property"): own[n].add((p.stem,c.__name__))
T={p:ast.parse(s) for p,s in V.src().items()}
stored={n.attr for t in T.values() for n in ast.walk(t) if isinstance(n,ast.Attribute) and isinstance(n.ctx,ast.Store)}
sites=[]
for p,t in T.items():
    for n in ast.walk(t):
        if isinstance(n,ast.Attribute) and isinstance(n.ctx,ast.Load) and n.attr in own and p.stem not in {m for m,_ in own[n.attr]}:
            r=ast.unparse(n.value)
            if r not in("self","cls") and not r.startswith("super("): sites.append((p.stem,n.lineno,r,n.attr,tuple(sorted(own[n.attr]))))
cl=[s for s in sites if s[3] not in stored]
for s in cl: print("  ",*s[:4],s[4])
print("  left out, name also stored somewhere:",[s[:4] for s in sites if s[3] in stored])
V.R("foreign_private_sites",len(cl)); V.R("distinct_module_member_pairs",len({(s[0],s[3]) for s in cl})); V.R("modules",len({s[0] for s in cl}))
V.R("of_the_coordinator",sum(any(c=="HeatPumpOptimizerCoordinator" for _,c in s[4]) for s in cl))
by=collections.Counter(s[4][0][1] for s in cl)
for k,v in by.items(): V.R(f"without_{k}",len(cl)-v)
V.tail()
