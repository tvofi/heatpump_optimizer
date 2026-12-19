"""For each translation key, the guard of every production raise/return site using it: the nearest enclosing
`if` test or `except` type and the function name, unparsed from the AST (comments and docstrings excluded)."""
import ast, glob, sys
_TREES = None
def _trees():
    global _TREES
    if _TREES is None:
        _TREES = []
        for f in sorted(glob.glob("custom_components/heatpump_optimizer/*.py")):
            tree = ast.parse(open(f, encoding="utf-8").read())
            parents = {}
            nodes = list(ast.walk(tree))
            for n in nodes:
                for c in ast.iter_child_nodes(n):
                    parents[c] = n
            _TREES.append((f, nodes, parents))
    return _TREES
def sites(key):
    out = []
    for f, nodes, parents in _trees():
        for n in nodes:
            hit = False
            if isinstance(n, ast.keyword) and n.arg == "translation_key":
                v = n.value
                if isinstance(v, ast.Constant) and v.value == key: hit = True
                if isinstance(v, ast.JoinedStr) and v.values and isinstance(v.values[0], ast.Constant) and key.startswith(v.values[0].value) and len(v.values[0].value) > 3: hit = True
            if isinstance(n, ast.Constant) and n.value == key and not isinstance(parents.get(n), ast.keyword): hit = True
            if not hit: continue
            p, guard, fn = n, None, None
            while p in parents:
                p = parents[p]
                if guard is None and isinstance(p, ast.If): guard = "if " + ast.unparse(p.test)
                if guard is None and isinstance(p, ast.ExceptHandler): guard = "except " + (ast.unparse(p.type) if p.type else "")
                if guard is None and isinstance(p, ast.IfExp): guard = "ifexp " + ast.unparse(p.test)
                if isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef)): fn = p.name; break
            out.append((f.rsplit("/", 1)[1], fn, (guard or "-")[:220]))
    return out
if __name__ == "__main__":
    for k in sys.argv[1:]:
        for s in sites(k): print(k, "|", *s)
