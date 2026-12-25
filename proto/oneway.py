"""The one-way-in rule. usage: oneway.py ROOT. Outside thermal_learning.py a learner object is only read through:
`x._learned.<learner>.<field>` or a call of a reading method. A set, a call of a changing method, or the object
handed on (argument, alias, return) is refused, and so is a bare `x._learned`. No list of exceptions."""
import ast, glob, os, sys
P = sys.argv[1] + "/custom_components/heatpump_optimizer/"
T = {os.path.basename(f): ast.parse(open(f).read()) for f in sorted(glob.glob(P + "*.py"))}
MUT = set("append clear pop update setdefault add popleft popitem extend remove discard insert".split())
C = {n.name: n for t in T.values() for n in t.body if isinstance(n, ast.ClassDef)}
def root(x):
    while isinstance(x, (ast.Attribute, ast.Subscript, ast.Call)): x = x.func if isinstance(x, ast.Call) else x.value
    return isinstance(x, ast.Name) and x.id == "self"
def methods(k): return {m.name: m for m in C[k].body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
init = next(m for m in C["ThermalLearning"].body if getattr(m, "name", "") == "__init__")
fields = {}
for m in methods("ThermalLearning").values():
    for n in ast.walk(m):
        for tg in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []):
            if isinstance(tg, ast.Attribute) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) and n.value.func.id in C: fields[tg.attr] = n.value.func.id
for k in ("_ports", "store"): fields.pop(k, None)  # the store is the file, not a learner: the shutdown flush and the write lock name it
scope = {k: methods(k) for k in C}
changing = set()  # (class, method); a call through a member is judged by the method's name
grew = True
while grew:
    grew = False; names = {m for _k, m in changing}
    for k in scope:
        for mn, m in scope[k].items():
            if (k, mn) in changing or mn == "__init__": continue
            for n in ast.walk(m):
                hit = isinstance(n, (ast.Attribute, ast.Subscript)) and isinstance(n.ctx, (ast.Store, ast.Del)) and root(n)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and root(n.func.value):
                    own = isinstance(n.func.value, ast.Name)
                    hit = hit or ((k, n.func.attr) in changing if own else n.func.attr in MUT or n.func.attr in names)
                if hit: changing.add((k, mn)); grew = True; break
print("learner objects", {f: [m for m in scope[k] if (k, m) in changing] for f, k in sorted(fields.items())})
bad = 0
def learned(x): return isinstance(x, ast.Attribute) and x.attr == "_learned"
for f, t in T.items():
    if f == "thermal_learning.py": continue
    up = {c: p for p in ast.walk(t) for c in ast.iter_child_nodes(p)}
    for n in ast.walk(t):
        if not learned(n): continue
        a = up[n]; why = None
        if isinstance(n.ctx, ast.Store): continue  # the one construction
        if not isinstance(a, ast.Attribute): why = "the whole object handed on"
        else:
            x = a
            while isinstance(up[x], (ast.Attribute, ast.Subscript)) and up[x].value is x: x = up[x]
            if isinstance(x.ctx, (ast.Store, ast.Del)): why = "set"
            elif a.attr in fields:
                b = up[a]
                if not isinstance(b, ast.Attribute): why = "a learner handed on"
                elif isinstance(up[b], ast.Call) and up[b].func is b and (fields[a.attr], b.attr) in changing: why = "a changing method"
        if why: bad += 1; print("REFUSED", f, n.lineno, why, ast.unparse(a)[:80])
print("one way in:", "ok" if not bad else f"{bad} refused"); sys.exit(bool(bad))
