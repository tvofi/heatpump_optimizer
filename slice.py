"""The R13-MESSAGE-PATH section of tests/features_surface.py with just the top-level names it needs."""
import ast, builtins, sys
src = open("tests/features_surface.py").read(); tree = ast.parse(src); lines = src.splitlines()
at = next(i for i, l in enumerate(lines, 1) if l.startswith("# -- R13-MESSAGE-PATH"))
sec = [n for n in tree.body if n.lineno >= at]; before = [n for n in tree.body if n.lineno < at]
COMP=(ast.ListComp,ast.SetComp,ast.DictComp,ast.GeneratorExp)
def own(n):
    yield n
    for c in ast.iter_child_nodes(n):
        if not isinstance(c,(*COMP,ast.Lambda,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): yield from own(c)
import symtable
def loads(n):
    out=set()
    def walk(t):
        for y in t.get_symbols():
            if y.is_referenced() and (t.get_type()=="module" or str(t.get_type()).endswith("MODULE") or y.is_global() or y.is_free()): out.add(y.get_name())
        for c in t.get_children(): walk(c)
    walk(symtable.symtable(ast.unparse(n),"x","exec")); return out
def binds(n):
    if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): return {n.name}
    if isinstance(n,(ast.Import,ast.ImportFrom)): return {(a.asname or a.name).split(".")[0] for a in n.names}
    return {x.id for x in own(n) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store)}|{x.name for x in ast.iter_child_nodes(n) if isinstance(x,ast.FunctionDef)}
keep = {id(n) for n in before if n.lineno < 40 or isinstance(n, ast.Expr) and "sys.path" in (ast.get_source_segment(src, n) or "")}
need = set().union(*(loads(n) for n in sec)); done = set()
while need - done:
    name = (need - done).pop(); done.add(name)
    c = [n for n in before if name in binds(n) and not (isinstance(n, ast.Expr))]
    for n in (c if c and name in loads(c[-1]) else c[-1:]):
        if id(n) not in keep: keep.add(id(n)); need |= loads(n)
out = [ast.get_source_segment(src, n) for n in before if id(n) in keep] + ["\n".join(lines[at - 1:])]
open("tests/_slice_mp.py", "w").write("\n".join(out))
