"""Load named definitions (and what they reference) from a tests/features*.py without running its checks."""
import ast, sys, asyncio
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]

def load(path, targets, extra=()):
    tree = ast.parse(open(path).read())
    binds, always = {}, []
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            always.append(n); continue
        names = []
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names = [n.name]
        elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                names += [x.id for x in ast.walk(t) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)]
        for name in names:
            binds.setdefault(name, []).append(n)
    need, todo, seen = [], list(targets) + list(extra), set()
    while todo:
        name = todo.pop()
        if name in seen: continue
        seen.add(name)
        for n in binds.get(name, []):
            if n not in need:
                need.append(n)
                todo += [x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)]
    need.sort(key=lambda n: n.lineno)
    ns = {"__name__": "extracted", "__file__": path}
    for n in always:
        try: exec(compile(ast.Module([n], []), path, "exec"), ns)
        except Exception as e: print("import skipped", n.lineno, e)
    for n in need:
        exec(compile(ast.Module([n], []), path, "exec"), ns)
    return ns
