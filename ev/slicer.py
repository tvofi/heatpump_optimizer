"""Run chosen pieces of one test script: the names asked for and what they need."""
import ast
import pathlib


def load(testfile, names):
    tree = ast.parse(pathlib.Path(testfile).read_text())
    defs = {}
    for i, n in enumerate(tree.body):
        out = set()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out = {n.name}
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            out = {(a.asname or a.name.split(".")[0]) for a in n.names}
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
                out |= {x.id for x in ast.walk(t) if isinstance(x, ast.Name)}
        for o in out:
            defs.setdefault(o, []).append(i)
    want, seen, keep = list(names), set(), set()
    while want:
        nm = want.pop()
        if nm in seen or nm not in defs:
            continue
        seen.add(nm)
        for i in defs[nm]:
            keep.add(i)
            want += [x.id for x in ast.walk(tree.body[i]) if isinstance(x, ast.Name)]
    for i, n in enumerate(tree.body):
        if isinstance(n, ast.ImportFrom) and n.module == "__future__":
            keep.add(i)
    g = {"__name__": "sliced", "__file__": str(testfile)}
    exec(compile(ast.Module([tree.body[i] for i in sorted(keep)], []), str(testfile), "exec"), g)
    return g
