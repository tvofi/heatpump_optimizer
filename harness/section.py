"""Cut the #5184 sections out of a test script with every top-level statement they need, so a mutant takes seconds.

python3 section.py <tests/features_plan.py> <out.py> ; run the output from the tree root."""
import ast
import builtins
import sys

src = open(sys.argv[1]).read()
tree = ast.parse(src)
lines = src.splitlines(keepends=True)


def binds(node):
    out = set()
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {node.name}
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            out.add(n.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name.split(".")[0]) for a in n.names}
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(n.name)
    return out


def uses(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


body = tree.body
inside, on = set(), False
for i, n in enumerate(body):
    text = ast.get_source_segment(src, n) or ""
    if text.startswith("R.section("):
        on = "#5184" in text
    if on and not text.startswith("sys.exit"):
        inside.add(i)
keep, need = set(inside), set()
for i in inside:
    need |= uses(body[i])
have = set()
for i in inside:
    have |= binds(body[i])
need -= set(dir(builtins))
for i in range(min(inside) - 1, -1, -1):
    b = binds(body[i])
    prelude = isinstance(body[i], (ast.Import, ast.ImportFrom)) or "sys.path" in (ast.get_source_segment(src, body[i]) or "")
    if prelude or b & need:
        keep.add(i)
        need |= uses(body[i]) - set(dir(builtins))
out = []
for i in sorted(keep):
    n = body[i]
    start = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])])
    out.append("".join(lines[start - 1:n.end_lineno]))
open(sys.argv[2], "w").write("\n".join(x.rstrip("\n") for x in out) + "\nsys.exit(R.close('SECTION'))\n")
print(len(keep), "of", len(body), "statements")
