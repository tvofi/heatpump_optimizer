"""attrs.py <tree>...: private attributes the package reads and nothing in it sets or defines (a crude AST count)."""
import ast, glob, sys
for tree in sys.argv[1:]:
    made, read = set(), {}
    for p in sorted(glob.glob(tree + "/custom_components/heatpump_optimizer/*.py")):
        for n in ast.walk(ast.parse(open(p).read())):
            if isinstance(n, ast.Attribute):
                if isinstance(n.ctx, ast.Load): read.setdefault(n.attr, f"{p.split('/')[-1]}:{n.lineno}")
                else: made.add(n.attr)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): made.add(n.name)
            elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name): made.add(n.target.id)
            elif isinstance(n, ast.Assign): made.update(t.id for t in n.targets if isinstance(t, ast.Name))
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.isidentifier(): made.add(n.value)
            elif isinstance(n, ast.keyword) and n.arg: made.add(n.arg)
    out = sorted((a, w) for a, w in read.items() if a.startswith("_") and not a.startswith("__") and a not in made)
    print(tree.split("/")[-1], len(out), out)
