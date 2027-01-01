"""cut.py <tree>: writes tests/_cut_fa.py, the checks of features_actuation.py on the floors and every top-level statement they need, unedited."""
import ast, pathlib, sys
tree = pathlib.Path(sys.argv[1]); src = (tree / "tests/features_actuation.py").read_text(); body = ast.parse(src).body
WANT = ("D17-s3-02", "_zr_rails", "_zr_formed", "_zr_solved", "_zr_floors", "_zr_figures", "_zr_roomed", "hold-off", "held off", "no indoor")
def names(n, ctx): return {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ctx)}
def binds(n):
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): return {n.name}
    if isinstance(n, (ast.Import, ast.ImportFrom)): return {(a.asname or a.name).split(".")[0] for a in n.names}
    return names(n, (ast.Store,))
is_check = lambda n: isinstance(n, ast.Expr) and ast.unparse(n).startswith("R.check(")
keep = {i for i, n in enumerate(body) if isinstance(n, (ast.Import, ast.ImportFrom)) or (i < 60 and not is_check(n)) or (is_check(n) and any(w in ast.get_source_segment(src, n) for w in WANT))}
while True:
    need = set().union(*(names(body[i], (ast.Load,)) for i in keep)); more = set()
    for i, n in enumerate(body):
        if i in keep or is_check(n): continue
        touched = {x.value.id for x in ast.walk(n) if isinstance(x, (ast.Attribute, ast.Subscript)) and isinstance(x.ctx, ast.Store) and isinstance(x.value, ast.Name)} if not isinstance(n, (ast.FunctionDef, ast.ClassDef)) else set()
        call = ast.unparse(n) if isinstance(n, ast.Expr) else ''
        if call.startswith(('_zr', '_ca_dt')) or binds(n) & need or any(t.startswith("_zr") for t in touched & need): more.add(i)
    if not more: break
    keep |= more
tail = ast.get_source_segment(src, body[-1])
if len(body) - 1 not in keep: keep.add(len(body) - 1)
def seg(n):
    a = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])]); return "\n".join(src.splitlines()[a - 1:n.end_lineno])
(tree / "tests/_cut_fa.py").write_text("\n".join(seg(body[i]) for i in sorted(keep)) + "\n")
print(len(keep), "of", len(body), "statements;", sum(is_check(body[i]) for i in keep), "checks; last:", tail[:80])
