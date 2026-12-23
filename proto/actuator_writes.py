"""List every service call the package can make, and whether an in-flight block holds it.

    python3 actuator_writes.py [ROOT] [DEPTH]

A SEND is any reference to `services.async_call`, called or handed on as a value, and any call of
a name such a value is kept under (`_service`). Its callers follow, by name, up to DEPTH levels; a
climb stops at a block (HELD). Names are not resolved, so a common name lists callers too many.
"""
import ast
import pathlib
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "custom_components/heatpump_optimizer"
trees = {p.name: ast.parse(p.read_text()) for p in sorted(root.glob("*.py"))}


def parents(tree):
    return {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}


def is_send(n):
    return isinstance(n, ast.Attribute) and (
        n.attr == "async_call" and "services" in ast.unparse(n.value)
        or n.attr == "_service" and isinstance(n.ctx, ast.Load))


def name(n):
    return n.attr if isinstance(n, ast.Attribute) else getattr(n, "id", "")


def owner(n, up):
    out = []
    while n in up:
        n = up[n]
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.append(n.name)
    return ".".join(reversed(out)) or "<module>"


def held(n, up):
    """The in-flight block an expression sits in, inside its own function."""
    while n in up and not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
        n = up[n]
        if isinstance(n, ast.Call) and name(n.func) in ("in_flight", "guarded", "_guard"):
            return True
        if isinstance(n, ast.AsyncWith) and any(name(getattr(i.context_expr, "func", n)) == "writing" for i in n.items):
            return True
    return False


DEPTH = int(sys.argv[2]) if len(sys.argv) > 2 else 7
calls = {}  # function name -> [(module, line, owner, held)] of every reference to it
sends = []
for mod, tree in trees.items():
    up = parents(tree)
    for n in ast.walk(tree):
        if is_send(n):
            call = up.get(n)
            verb = ast.unparse(call.args[1])[:40] if isinstance(call, ast.Call) and call.func is n and len(call.args) > 1 else "handed on"
            sends.append((mod, n.lineno, owner(n, up), verb, held(n, up)))
        elif isinstance(n, (ast.Name, ast.Attribute)) and isinstance(n.ctx, ast.Load):
            calls.setdefault(name(n), []).append((mod, n.lineno, owner(n, up), held(n, up)))
defs = {f.name for t in trees.values() for f in ast.walk(t) if isinstance(f, ast.AsyncFunctionDef)}


def climb(fn, depth, seen):
    for mod, line, own, h in sorted(set(calls.get(fn, []))):
        print(f"{'  ' * depth}<- {mod}:{line} {own}{'  HELD' if h else ''}")
        up_fn = own.split(".")[-1]
        if not h and up_fn in defs and up_fn not in seen and depth < DEPTH:
            climb(up_fn, depth + 1, seen | {up_fn})


for mod, line, own, verb, h in sends:
    print(f"SEND {mod}:{line} {own} [{verb}]{'  HELD' if h else ''}")
    if not h:
        climb(own.split(".")[-1], 1, {own.split(".")[-1]})
print(f"RESULT sends={len(sends)}")
