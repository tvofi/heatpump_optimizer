#!/usr/bin/env python3
"""A04 / D5 C2: store.py's module docstring names code that no longer exists.

Run from the tree root: python3 <this> --root .
Key of the count: each double-backticked bare identifier (or ``Class.method``) in store.py's
module docstring that no function, class or assignment in custom_components/ defines, by an
AST walk of every production module.
Second number (stated vs measured): the docstring's "~N independent ``Store`` reads", against
the QuarantiningStore/LedgerStore constructions an AST walk finds in production.
Null control: the same check over _poisoned's docstring in the same file (reads 0 unresolved).
"""
import argparse, ast, builtins, glob, os, re

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
a = ap.parse_args()
pkg = os.path.join(a.root, "custom_components/heatpump_optimizer")
defined, constructions = set(), 0
for f in glob.glob(os.path.join(pkg, "*.py")):
    t = ast.parse(open(f, encoding="utf-8").read())
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined.add(n.name)
        elif isinstance(n, ast.Assign):
            defined.update(x.id for x in n.targets if isinstance(x, ast.Name))
        elif isinstance(n, ast.Call) and getattr(n.func, "id", None) in ("QuarantiningStore", "LedgerStore"):
            constructions += 1
store = ast.parse(open(os.path.join(pkg, "store.py"), encoding="utf-8").read())


def unresolved(doc: str) -> list[str]:
    out = []
    for name in re.findall(r"``([A-Za-z_][\w.]*)(?:\([^`]*\))?``", doc):
        last = name.split(".")[-1]
        if name in ("Store",) or hasattr(builtins, name) or last.startswith("__"):
            continue
        if last not in defined:
            out.append(name)
    return out


doc = ast.get_docstring(store) or ""
bad = unresolved(doc)
m = re.search(r"~(\d+) independent ``Store`` reads", doc)
print(f"# unresolved in module docstring: {bad}")
print(f"RESULT unresolved_identifiers={len(bad)}")
print(f"RESULT stated_store_reads={m.group(1) if m else 'absent'} measured_constructions={constructions}")
poisoned = next(n for n in store.body if isinstance(n, ast.FunctionDef) and n.name == "_poisoned")
print(f"RESULT null_unresolved={len(unresolved(ast.get_docstring(poisoned) or ''))}")
