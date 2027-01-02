"""One section of a test script run alone: its statements and every earlier top-level statement they need, in order.

usage: section.py <tree> <script> <text in the section's title> [<production tree>]
What a statement needs is the module's names it reads and does not bind itself; they are followed through the statements that bind them or
set an attribute or an item of them. Prints the checks that ran and the ones that failed. With a second tree its custom_components are used.
"""
import ast, os, symtable, sys, time
tree, script, title = sys.argv[1:4]
production = sys.argv[4] if len(sys.argv) > 4 else tree
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[n] = "1"
os.chdir(tree)
path = os.path.join(tree, "tests", script + ".py")
source = open(path).read()
body = ast.parse(source).body


def section(node):
    """The title, where the statement opens a section."""
    call = node.value if isinstance(node, ast.Expr) else None
    if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "section":
        return ast.unparse(call.args[0])
    return None


def names(node):
    """(needed, bound) names of the module in one statement."""
    top = symtable.symtable(ast.unparse(node), "x", "exec")
    bound = {s.get_name() for s in top.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    read, stack = {s.get_name() for s in top.get_symbols() if s.is_referenced()}, list(top.get_children())
    inner = set()
    while stack:
        t = stack.pop()
        stack += t.get_children()
        inner |= {s.get_name() for s in t.get_symbols() if s.is_global() and s.is_referenced()}
        bound |= {s.get_name() for s in t.get_symbols() if s.is_declared_global() and s.is_assigned()}
    again = {x.target.id for x in ast.walk(node) if isinstance(x, ast.AugAssign) and isinstance(x.target, ast.Name)}
    return ((read | inner) - bound) | again, bound


def touched(node):
    """Names whose object a top-level statement changes without binding them."""
    out = set()
    for x in ast.walk(node):
        if isinstance(x, (ast.Attribute, ast.Subscript)) and isinstance(x.ctx, (ast.Store, ast.Del)):
            base = x.value
            while isinstance(base, (ast.Attribute, ast.Subscript)):
                base = base.value
            if isinstance(base, ast.Name):
                out.add(base.id)
    return out


def is_check(node):
    call = node.value if isinstance(node, ast.Expr) else None
    return isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr in ("check", "section")


starts = [i for i, node in enumerate(body) if section(node)]
first = next(i for i in starts if title in section(body[i]))
after = next((i for i in starts if i > first), len(body))
info = [names(node) for node in body]
modules = {a.asname or a.name.split(".")[0] for node in body if isinstance(node, (ast.Import, ast.ImportFrom)) for a in node.names}
keep, wanted = set(range(first, after)), set()
for i in range(first, after):
    wanted |= info[i][0]
grew = True
while grew:
    grew = False
    for i in range(first - 1, -1, -1):
        node = body[i]
        if i in keep or is_check(node):
            continue
        plain = isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef, ast.Assign, ast.AnnAssign))
        hit = info[i][1] & wanted if plain else (info[i][1] | (touched(node) - modules)) & wanted
        always = isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and "sys.path" in ast.unparse(node)
        if hit or always or (isinstance(node, ast.ImportFrom) and node.module == "__future__"):
            keep.add(i)
            wanted |= info[i][0]
            grew = True
if os.environ.get("LIST"):
    for i in sorted(keep):
        print(body[i].lineno, ast.unparse(body[i]).split("\n")[0][:150])
    raise SystemExit
for p in ("tests/hastub", "tests"):
    sys.path.insert(0, os.path.join(tree, p))
if production != tree:
    sys.path.insert(0, os.path.join(production, "custom_components"))
chosen = ast.Module([body[i] for i in sorted(keep)], [])
began = time.process_time()
scope = {"__name__": "__section__", "__file__": path}
sys.argv = [path]
exec(compile(chosen, path, "exec"), scope)
R = scope["R"]
print(f"SECTION {script} '{title}': statements {len(keep)} of {len(body)}, checks {R.checks}, failed {R.failures}, cpu {time.process_time() - began:.1f}", flush=True)
