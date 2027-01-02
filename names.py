# names.py <file.py>...: a rough reading of each module: names imported at module level and never read, and names read that
# nothing in the module binds (no import, def, class, assignment, argument, loop or with target) and that are no builtin.
# It is what shows a joined import line that lost a name the other side still uses, or kept one nobody uses.
import ast, builtins, sys
for path in sys.argv[1:]:
    try: tree = ast.parse(open(path, encoding="utf-8").read())
    except SyntaxError as e: print(f"{path}: SYNTAX {e}"); continue
    imported, bound, read = {}, set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__package__", "__spec__"}, set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                n = (a.asname or a.name).split(".")[0]; bound.add(n)
                if node.col_offset < 1 and n not in ("annotations", "*"): imported[n] = node.lineno
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): bound.add(node.name)
        elif isinstance(node, ast.arg): bound.add(node.arg)
        elif isinstance(node, ast.Name):
            (read if isinstance(node.ctx, ast.Load) else bound).add(node.id)
        elif isinstance(node, ast.ExceptHandler) and node.name: bound.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)): bound.update(node.names)
        elif isinstance(node, ast.MatchAs) and node.name: bound.add(node.name)
        elif isinstance(node, ast.alias): pass
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.isidentifier(): read.add(node.value)
    text = open(path, encoding="utf-8").read()
    allnames = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ("__all__",) for t in node.targets):
            allnames = {e.value for e in getattr(node.value, "elts", []) if isinstance(e, ast.Constant)}
    unused = sorted(n for n in imported if n not in read and n not in allnames and text.count(n) < 2)
    undefined = sorted(read - bound - {n for n in read if not n.isidentifier()})
    ids = {x.id for x in ast.walk(tree) if isinstance(x, ast.Name)}
    undefined = [n for n in undefined if n in ids]
    if unused or undefined: print(f"{path}: UNUSED {unused} UNDEFINED {undefined}")
