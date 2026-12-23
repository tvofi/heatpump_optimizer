"""How often the package holds a shape the resolver misses (run from a checkout)."""
import ast, pathlib
c = dict(star=0, match=0, nested_global=0, class_body_handler=0)
for p in pathlib.Path("custom_components/heatpump_optimizer").rglob("*.py"):
    t = ast.parse(p.read_text()); top = set(map(id, t.body))
    def w(n, depth, cls):
        for k in ast.iter_child_nodes(n):
            f = isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))
            c["star"] += isinstance(k, ast.ImportFrom) and any(a.name == "*" for a in k.names)
            c["match"] += isinstance(k, ast.Match)
            if isinstance(k, ast.Global) and depth > 1: c["nested_global"] += 1; print(p.name, k.lineno, k.names)
            c["class_body_handler"] += isinstance(k, ast.ExceptHandler) and cls
            w(k, depth + (f or isinstance(k, ast.ClassDef)), isinstance(k, ast.ClassDef) or (cls and not f))
    w(t, 0, False)
print("RESULT", *(f"{k}={v}" for k, v in c.items()))
