"""D7-s1-75. Metric: coordinator attributes (self.X in the class's own methods only) with two or more methods that (A) rebind self.X, (B) also assign self.X[k], (C) also assign self.X.y; each in-place site listed.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/v_writers.py   Null: dead pass (A) twice gives one number."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import vlib as V
import ast, collections
K=next(c for c in ast.parse(V.src()[V.P/"coordinator.py"]).body if isinstance(c,ast.ClassDef) and c.name=="HeatPumpOptimizerCoordinator")
w={x:collections.defaultdict(set) for x in"ABC"}; site=[]
me=lambda n:isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=="self"
for f in K.body:
    if not isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)): continue
    for n in ast.walk(f):
        if not isinstance(getattr(n,"ctx",None),(ast.Store,ast.Del)): continue
        if me(n):
            for x in"ABC": w[x][n.attr].add(f.name)
        elif isinstance(n,ast.Subscript) and me(n.value):
            for x in"BC": w[x][n.value.attr].add(f.name)
            site.append((f.name,n.lineno,ast.unparse(n)))
        elif isinstance(n,ast.Attribute) and me(n.value): w["C"][n.value.attr].add(f.name); site.append((f.name,n.lineno,ast.unparse(n)))
m={x:{k for k,v in w[x].items() if len(v)>1} for x in w}
for s in site: print("  ",*s)
V.R("rebound_by_two",len(m["A"])); V.R("plus_subscript",len(m["B"])); V.R("plus_component_field",len(m["C"])); print("   subscript adds",sorted(m["B"]-m["A"]),"field adds",sorted(m["C"]-m["B"])); V.tail()
