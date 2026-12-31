# reviewer's own: compile both trees, compare every function's bytecode with imports' line numbers ignored
import ast, sys, types, pathlib, marshal
a, b = (pathlib.Path(p) / "custom_components/heatpump_optimizer" for p in sys.argv[1:3])
def flat(src, noimp=False):
    t = ast.parse(src)
    if noimp: t.body = [n for n in t.body if not isinstance(n, (ast.Import, ast.ImportFrom)) and not (isinstance(n, ast.If) and ast.unparse(n.test) == "TYPE_CHECKING")]
    for n in ast.walk(t):
        if isinstance(n, ast.arguments):
            for x in n.posonlyargs + n.args + n.kwonlyargs + [z for z in (n.vararg, n.kwarg) if z]: x.annotation = None
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): n.returns = None
        for k in ("lineno", "end_lineno"):
            if hasattr(n, k): setattr(n, k, 1)
        for k in ("col_offset", "end_col_offset"):
            if hasattr(n, k): setattr(n, k, 0)
    return t
def walk(c, q=""):
    out = {}
    for k in c.co_consts:
        if isinstance(k, types.CodeType) and k.co_name != "__annotate__":
            n = f"{q}.{k.co_name}"; i = 2
            while n in out: n = f"{q}.{k.co_name}#{i}"; i += 1
            out[n] = (k.co_code, k.co_names, k.co_varnames, k.co_freevars, k.co_cellvars, k.co_flags,
                      tuple((type(x).__name__, repr(x)) for x in k.co_consts if not isinstance(x, types.CodeType)))
            out.update(walk(k, n))
    return out
fa = {p.relative_to(a) for p in a.rglob("*.py")}; fb = {p.relative_to(b) for p in b.rglob("*.py")}
print("files", len(fa), len(fb), "only one side", sorted(map(str, fa ^ fb)))
tot = 0
for f in sorted(fa & fb):
    x, y = (walk(compile(flat((r / f).read_text()), str(f), "exec")) for r in (a, b)); tot += len(x)
    d = sorted(k for k in x.keys() | y.keys() if x.get(k) != y.get(k))
    if d: print(f, d)
print("functions compared", tot)
for f in sorted(fa & fb):
    x, y = (ast.unparse(flat((r / f).read_text(), True)).splitlines() for r in (a, b))
    if x != y:
        import difflib
        print("text without imports/annotations:", f, [l for l in difflib.unified_diff(x, y, lineterm="", n=0) if l[:2] not in ("++", "--", "@@")])
