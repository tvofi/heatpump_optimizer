"""Conversions with no handler of their own, off a name that holds a stored or outside record, in one tree.

    python3 wider.py TREE
"""
import ast
import collections
import glob
import sys

HOLDERS = ("raw", "stored", "saved", "data", "entry", "payload", "record", "row", "doc", "value", "item")
found = collections.defaultdict(list)
for path in sorted(glob.glob(sys.argv[1] + "/custom_components/heatpump_optimizer/*.py")):
    text = open(path).read()
    tree = ast.parse(text)
    where = {}

    def walk(node, name):
        for c in ast.iter_child_nodes(node):
            inner = f"{name}.{c.name}".lstrip(".") if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else name
            where[id(c)] = inner
            walk(c, inner)
    walk(tree, "")
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Call) and n.args):
            continue
        f = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
        if f not in ("float", "int", "array", "asarray", "float64"):
            continue
        arg = n.args[0].values[0] if isinstance(n.args[0], ast.BoolOp) else n.args[0]
        kind = "bare"
        if isinstance(arg, ast.Call) and isinstance(arg.func, ast.Attribute) and arg.func.attr == "get":
            arg, kind = arg.func.value, "get"
        elif isinstance(arg, ast.Subscript):
            arg, kind = arg.value, "item"
        if isinstance(arg, ast.Name) and arg.id in HOLDERS:
            found[f"{f}/{kind}/{arg.id}"].append(f"{path.rsplit('/', 1)[1]}:{n.lineno} {where.get(id(n))}: {ast.unparse(n)[:110]}")
for key, sites in sorted(found.items()):
    print(key, len(sites))
    for s in sites:
        print("    ", s)
