"""Every name the change removed or whose arguments it changed, and who still uses it.

    python3 p11_names.py <base tree> <head tree>        Group: r13-one-engine-end."""
import ast
import re
import sys
from pathlib import Path


def defined(tree):
    found = {}
    for path in sorted(Path(tree, "custom_components/heatpump_optimizer").glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                args = ast.unparse(node.args) if not isinstance(node, ast.ClassDef) else " ".join(
                    ast.unparse(n.target) for n in node.body if isinstance(n, ast.AnnAssign))
                found.setdefault(node.name, set()).add((path.name, args))
            elif isinstance(node, ast.Assign) and node.col_offset == 0:
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        found.setdefault(target.id, set()).add((path.name, "value"))
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                found.setdefault(node.target.id, set()).add((path.name, "value"))
    return found


base, head = defined(sys.argv[1]), defined(sys.argv[2])
gone = sorted(set(base) - set(head))
print("removed:", len(gone), gone)
changed = sorted(n for n in set(base) & set(head) if {a for _, a in base[n]} != {a for _, a in head[n]})
print("other arguments or fields:", changed)
moved = sorted(n for n in set(base) & set(head) if {f for f, _ in base[n]} - {f for f, _ in head[n]})
print("gone from one file, kept in another:", [(n, sorted({f for f, _ in base[n]} - {f for f, _ in head[n]})) for n in moved])
words = re.compile(r"\b(" + "|".join(map(re.escape, gone)) + r")\b") if gone else None
for folder in ("custom_components", "tests", "tools", "dev/audit/harnesses", "docs", ".github"):
    for path in sorted(Path(sys.argv[2], folder).rglob("*")):
        if path.suffix in (".py", ".md", ".js", ".mjs", ".json", ".yml", ".yaml", ".sh", ".txt") and path.is_file():
            hits = {}
            for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                for word in words.findall(line) if words else ():
                    hits.setdefault(word, []).append(n)
            if hits:
                print(path.relative_to(sys.argv[2]), {w: v[:4] for w, v in hits.items()})
# An attribute read on a module of the package that the module does not have.
owner = {path.stem: path for path in Path(sys.argv[2], "custom_components/heatpump_optimizer").glob("*.py")}
have = {}
for stem, path in owner.items():
    tree = ast.parse(path.read_text(encoding="utf-8"))
    have[stem] = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))} | {
        t.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) for t in (n,)} | {
        (a.asname or a.name).split(".")[0] for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
missing = []
for folder in ("custom_components/heatpump_optimizer", "tests", "dev/audit/harnesses", "tools"):
    for path in sorted(p for p in Path(sys.argv[2], folder).rglob("*.py") if p.is_file()):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError as err:
            print("does not parse:", path, err)
            continue
        alias = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                module = (node.module or "").split(".")[-1]
                for a in node.names:
                    if a.name in owner and (node.module in (None, "heatpump_optimizer", "custom_components.heatpump_optimizer")):
                        alias[a.asname or a.name] = a.name
                    elif module in owner and a.name != "*" and a.name not in have[module] and a.name not in owner:
                        missing.append((str(path.relative_to(sys.argv[2])), node.lineno, f"from {module} import {a.name}"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in alias and isinstance(node.ctx, ast.Load):
                if node.attr not in have[alias[node.value.id]] and not node.attr.startswith("__"):
                    missing.append((str(path.relative_to(sys.argv[2])), node.lineno, f"{alias[node.value.id]}.{node.attr}"))
print("names read that their module does not have:", len(missing))
for row in missing[:40]:
    print("  ", *row)
