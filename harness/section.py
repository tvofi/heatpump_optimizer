"""Cut the #5184 sections out of a test script with every top-level statement they need, so a mutant takes seconds.

python3 section.py tests/features_plan.py, from the tree root."""
import ast
import builtins
import symtable
import sys

src = open(sys.argv[1]).read()
tree = ast.parse(src)
lines = src.splitlines(keepends=True)
BUILTIN = set(dir(builtins))


def seg(n):
    return "".join(lines[n.lineno - 1:n.end_lineno])


def binds(node):
    """The module-level names ``node`` assigns; a comprehension's own are not."""
    table = symtable.symtable(seg(node), "s", "exec")
    return {x.get_name() for x in table.get_symbols() if x.is_assigned() or x.is_imported() or x.is_namespace()}


def uses(node):
    """The module-level names ``node`` reads, its functions' own locals left out."""
    out = set()

    def walk(table):
        for sym in table.get_symbols():
            if sym.is_referenced() and (table.get_type() == "module" or sym.is_global()):
                out.add(sym.get_name())
        for child in table.get_children():
            walk(child)
    walk(symtable.symtable(seg(node), "s", "exec"))
    return out - BUILTIN


def settles(node):
    """The names a plain definition binds for good: nothing earlier is needed for them."""
    if isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) for t in node.targets):
        return {t.id for t in node.targets}
    plain = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)
    return binds(node) if isinstance(node, plain) else set()


body = tree.body
inside, on = set(), False
for i, n in enumerate(body):
    text = seg(n)
    if text.startswith("R.section("):
        on = "#5184" in text
    if on and not text.startswith("sys.exit"):
        inside.add(i)
keep, need = set(inside), set()
for i in range(max(inside), -1, -1):
    prelude = "sys.path" in seg(body[i])
    if i in inside or prelude or (settles(body[i]) or (binds(body[i]) if isinstance(body[i], ast.Try) else set())) & need:
        keep.add(i)
        need = (need - settles(body[i])) | uses(body[i])
print(len(keep), "of", len(body), "statements")
space = {"__name__": "__main__", "__file__": sys.argv[1]}
for i in sorted(keep):
    code = compile(ast.Module([body[i]], []), sys.argv[1], "exec")
    if i in inside:
        exec(code, space)
    else:
        try:  # a statement taken along for its name alone may miss a name of its own
            exec(code, space)
        except Exception as err:  # noqa: BLE001
            print("left out:", body[i].lineno, repr(err)[:90])
sys.exit(space["R"].close("SECTION"))
