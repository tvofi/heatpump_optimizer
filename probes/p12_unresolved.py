"""Names read from a module of the integration that the module does not have, in code, tests, tools and harnesses: what a tree has more than its base.

    python3 p12_unresolved.py <base tree> <head tree>
Group: r13-one-engine-end."""
import ast
import pathlib
import sys
from collections import Counter

PACKAGE = "custom_components/heatpump_optimizer"


def unresolved(tree):
    root = pathlib.Path(tree)
    modules = {f.stem: ast.parse(f.read_text(encoding="utf-8")) for f in (root / PACKAGE).glob("*.py") if f.is_file()}
    have, fields = {}, {}
    for stem, parsed in modules.items():
        got = {"__name__", "__doc__", "__file__", "__dict__"}
        for node in ast.walk(parsed):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                got.add(node.name)
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                got.add(node.id)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                got.update((a.asname or a.name).split(".")[0] for a in node.names)
            if isinstance(node, ast.ClassDef):
                fields[node.name] = {n.target.id for n in node.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)} | {
                    n.name for n in node.body if isinstance(n, ast.FunctionDef)}
        have[stem] = got
    found, files = Counter(), 0
    for part in (PACKAGE, "tests", "tools", "dev/audit/harnesses"):
        for f in (root / part).rglob("*.py"):
            if not f.is_file():
                continue
            try:
                parsed = ast.parse(f.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            files += 1
            alias = {}
            for node in ast.walk(parsed):
                if not isinstance(node, ast.ImportFrom):
                    continue
                if node.module in (None, "heatpump_optimizer", "custom_components.heatpump_optimizer"):
                    alias.update({a.asname or a.name: a.name for a in node.names if a.name in have})
                elif (stem := node.module.split(".")[-1]) in have and (node.level or "heatpump_optimizer" in node.module):
                    for a in node.names:
                        if a.name != "*" and a.name not in have[stem]:
                            found["import", str(f.relative_to(root)), stem, a.name] += 1
            for node in ast.walk(parsed):
                if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in alias and node.attr not in have[alias[node.value.id]]:
                    found["read", str(f.relative_to(root)), alias[node.value.id], node.attr] += 1
    return found, files, fields


(old, n_old, had), (new, n_new, has) = unresolved(sys.argv[1]), unresolved(sys.argv[2])
print("files", n_old, n_new, "| unresolved", sum(old.values()), sum(new.values()))
for key in sorted(set(new) - set(old)):
    print("NEW ", *key, new[key])
for key in sorted(set(old) - set(new)):
    print("gone", *key, old[key])
for name in sorted(set(had) & set(has)):
    if had[name] - has[name]:
        print("class", name, "lost", sorted(had[name] - has[name]), "| gained", sorted(has[name] - had[name]))
for name in sorted(set(had) - set(has)):
    print("class gone", name)
