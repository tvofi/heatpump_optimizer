#!/usr/bin/env python3
"""Who outside custom_components still asks for a name one tree has and the other has not.

  python3 says_gone.py BASE HEAD    each the root of a tree; the HEAD's files are read, by imports and by `alias.name`
"""
import ast
import subprocess
import sys
from pathlib import Path

PKG = "heatpump_optimizer"


def top_names(root):
    """module -> the names its top level binds, and class.member."""
    out = {}
    for path in sorted((Path(root) / "custom_components" / PKG).glob("*.py")):
        names = set()
        for node in ast.parse(path.read_text()).body:
            stack = [node]
            while stack:
                n = stack.pop()
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    names.add(n.name)
                    if isinstance(n, ast.ClassDef):
                        for m in n.body:
                            if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                                names.add(f"{n.name}.{m.name}")
                            for t in ([m.target] if isinstance(m, ast.AnnAssign) else m.targets if isinstance(m, ast.Assign) else []):
                                if isinstance(t, ast.Name):
                                    names.add(f"{n.name}.{t.id}")
                elif isinstance(n, (ast.Import, ast.ImportFrom)):
                    names |= {(a.asname or a.name).split(".")[0] for a in n.names}
                elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                    for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                        names |= {x.id for x in ast.walk(t) if isinstance(x, ast.Name)}
                elif isinstance(n, (ast.If, ast.Try, ast.With, ast.For)):
                    stack += list(ast.iter_child_nodes(n))
        out[path.stem] = names
    return out


def main():
    base, head = top_names(sys.argv[1]), top_names(sys.argv[2])
    gone = {m: names - head.get(m, set()) for m, names in base.items()}
    members = {(m, n.split(".")[1]) for m, names in gone.items() for n in names if "." in n}
    still = {n.split(".")[-1] for names in head.values() for n in names}
    files = subprocess.run(["git", "-C", sys.argv[2], "ls-files", "*.py"], capture_output=True, text=True, check=True).stdout.split()
    hits = []
    for rel in files:
        if rel.startswith(("custom_components/", "dev/archive/", "dev/audit/rounds/")):
            continue
        try:
            tree = ast.parse((Path(sys.argv[2]) / rel).read_text())
        except (SyntaxError, UnicodeDecodeError):
            continue
        alias = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and n.module and PKG in n.module:
                mod = n.module.split(PKG)[-1].strip(".")
                for a in n.names:
                    if not mod:
                        alias.setdefault(a.asname or a.name, a.name)
                    elif a.name in gone.get(mod, ()):
                        hits.append((rel, n.lineno, f"from {mod} import {a.name}"))
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if PKG in a.name and a.asname:
                        alias[a.asname] = a.name.split(".")[-1]
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias and n.attr in gone.get(alias[n.value.id], ()):
                hits.append((rel, n.lineno, f"{n.value.id}.{n.attr} ({alias[n.value.id]})"))
            elif isinstance(n, ast.Attribute) and n.attr.startswith("_") and n.attr not in still and any(n.attr == m for _, m in members):
                hits.append((rel, n.lineno, f"<object>.{n.attr}"))
            elif isinstance(n, ast.Call) and len(n.args) >= 2 and isinstance(n.args[1], ast.Constant) and isinstance(n.args[1].value, str):
                target, name = n.args[0], n.args[1].value
                if isinstance(target, ast.Name) and target.id in alias and name in gone.get(alias[target.id], ()):
                    hits.append((rel, n.lineno, f"patch of {alias[target.id]}.{name}"))
    print(f"names of the top level and of classes gone: {sum(len(v) for v in gone.values())}")
    for m, names in sorted(gone.items()):
        if names:
            print(f"  {m}: {', '.join(sorted(names))}")
    print(f"RESULT asked for and gone: {len(hits)}")
    for h in sorted(hits):
        print("  ", *h)


main()
