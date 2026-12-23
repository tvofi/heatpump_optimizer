"""Reviewer's slicer: run only the named R.check calls of tests/entities.py with their backward top-level dependencies.
usage: slice.py <tree> [--mut <old> <new> [file]] -- <check substring>..."""
import ast, sys, os, builtins
tree_dir = sys.argv[1]; os.chdir(tree_dir); sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
muts = eval(os.environ.get("MUTS", "[]")); subs = sys.argv[2:]
src = open("tests/entities.py").read()
for old, new in muts:
    assert src.count(old) == 1, ("mutant anchor count", src.count(old), old[:60]); src = src.replace(old, new)
body = ast.parse(src).body
def binds(s):
    out = set()
    if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): return {s.name}
    if isinstance(s, (ast.Import, ast.ImportFrom)): return {(a.asname or a.name).split(".")[0] for a in s.names}
    for n in ast.walk(s):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)): out.add(n.id)
        if isinstance(n, (ast.Subscript, ast.Attribute)) and isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name): out.add(n.value.id)
        if isinstance(n, (ast.Import, ast.ImportFrom)): out |= {(a.asname or a.name).split(".")[0] for a in n.names}
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.attr in ("append","update","add","extend","setdefault"): out.add(n.func.value.id)
    return out
loads = lambda s: {n.id for n in ast.walk(s) if isinstance(n, ast.Name)}
def is_check(s): return isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and ast.unparse(s.value.func).startswith("R.")
keep, need = [], {"R"}
targets = [i for i, s in enumerate(body) if is_check(s) and ast.unparse(s.value.func) == "R.check" and any(t in " ".join(c.value for c in ast.walk(s.value.args[0]) if isinstance(c, ast.Constant) and isinstance(c.value, str)) for t in subs)]
assert len(targets) >= len(subs), ("targets", len(targets))
LO = int(os.environ.get("LO", "0"))
simple = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)
B = {i: (set() if is_check(s) or (s.lineno < LO and not isinstance(s, simple) and not (isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name) and s.targets[0].id.isupper() or "sys.path" in ast.unparse(s)[:200] or isinstance(s, ast.Assign) and "FFZ_ROOT" in ast.unparse(s))) else binds(s)) for i, s in enumerate(body[:max(targets)+1])}
L = {i: loads(body[i]) for i in B}
kept = set(targets)
for i in targets: need |= L[i]
while True:
    new = {i for i in B if i not in kept and not is_check(body[i]) and (B[i] & need or "sys.path" in ast.unparse(body[i])[:200] or getattr(body[i], "module", "") == "__future__")}
    if not new: break
    kept |= new
    for i in new: need |= L[i]
keep = [body[i] for i in sorted(kept)]
g = {"__name__": "ent_slice", "__file__": os.path.abspath("tests/entities.py")}
print(f"slice: {len(keep)} of {len(body)} statements, {len(targets)} target checks")
for s_ in keep:
    try: exec(compile(ast.Module([s_], []), "tests/entities.py", "exec"), g)
    except Exception as e:
        if s_.lineno in {body[i].lineno for i in targets}: raise
print("SLICE", "FAILED" if getattr(g["R"], "failed", None) or getattr(g["R"], "failures", None) else "passed")

if os.environ.get("POST"): exec(open(os.environ["POST"]).read(), g)

if os.environ.get("BATCH"):
    tail = [i for i in sorted(kept) if body[i].lineno >= LO]
    base_tl = [body[i].lineno for i in targets]
    for name, edits in eval(open(os.environ["BATCH"]).read()):
        m = src
        for o, n in edits:
            assert m.count(o) == 1, (name, m.count(o)); m = m.replace(o, n)
        mb = ast.parse(m).body; assert len(mb) == len(body)
        h = dict(g); h["R"] = type(g["R"])("mutant"); err = None
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for i in tail:
                try: exec(compile(ast.Module([mb[i]], []), "e", "exec"), h)
                except Exception as e:
                    if i in targets: err = repr(e)
        print("MUTANT", name, "->", "KILLED" if h["R"].failures or err else "SURVIVED", err or "")
