"""Reviewer's fast harness (built by the reviewer): the jinja2 block of <tree>/tests/entities.py, unedited,
with only the top-level statements it reads (a backward slice by name), then render_probe's recording.
usage: PYTHONPATH=<tree>/tests/hastub:<jinja2 3.1.6> slice_probe.py <tree> <out.json>
"""
import ast, os, re, runpy, symtable, sys, tempfile

tree, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
body = ast.parse(open(os.path.join(tree, "tests/entities.py"), encoding="utf-8").read()).body


def scope(stmt):
    """(module names the statement binds, module names it reads), by the compiler's own symbol table."""
    top = symtable.symtable(ast.unparse(stmt), "s", "exec")
    binds = {y.get_name() for y in top.get_symbols() if y.is_assigned() or y.is_imported() or y.is_namespace()}
    reads, todo = {y.get_name() for y in top.get_symbols() if y.is_referenced()}, list(top.get_children())
    while todo:
        t = todo.pop()
        reads |= {y.get_name() for y in t.get_symbols() if y.is_global()}
        todo += t.get_children()
    # a comprehension's own targets are not module names (3.12+ inlines them into the enclosing table)
    comp = {n.id for c in ast.walk(stmt) if isinstance(c, ast.comprehension) for n in ast.walk(c.target) if isinstance(n, ast.Name)}
    return binds - comp, reads - comp


last = next(i for i, s in enumerate(body) if isinstance(s, ast.If) and ast.unparse(s.test) == "_BpEnv is not None")
keep, need = {last}, scope(body[last])[1]
for i in range(last - 1, -1, -1):
    s = body[i]
    binds, reads = scope(s)
    f = s.value.func if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) else None
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in need and f.attr.startswith("add_"):
        binds = {f.value.id}  # `Loader.add_constructor(...)` configures a name the block reads
    if binds & need or isinstance(s, ast.ImportFrom) and s.module == "__future__":
        keep.add(i)
        if isinstance(s, (ast.Assign, ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)):
            need -= binds  # the nearest unconditional binding is the one the block reads
        need |= reads
src = ast.unparse(ast.Module([body[i] for i in sorted(keep)], []))
print(f"slice: {len(keep)} of {len(body)} top-level statements")
probe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render_probe.py")
code = open(probe, encoding="utf-8").read()
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "entities_slice.py")
    open(path, "w", encoding="utf-8").write(re.sub(r"(?<![.\w])__file__", lambda m: repr(os.path.join(tree, "tests/entities.py")), src))
    sys.argv = ["render_probe.py", tree, out]
    exec(compile(code.replace('runpy.run_path("tests/entities.py"', f"runpy.run_path({path!r}"), probe, "exec"), {"__name__": "__main__"})
