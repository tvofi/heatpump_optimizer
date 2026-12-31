"""Run only the HA typing-lock section of <tree>/tests/entities.py, with the earlier top-level definitions it needs."""
import ast, sys
from pathlib import Path
f = Path(sys.argv[1]).resolve() / "tests/entities.py"
src = f.read_text(); tree = ast.parse(src)
ln = next(i for i, l in enumerate(src.splitlines(), 1) if l.startswith('R.section("HA typing-lock bumper'))
start = next(i for i, n in enumerate(tree.body) if n.lineno >= ln)
pre, sec = tree.body[:start], tree.body[start:]
def binds(n):
    if isinstance(n, (ast.Import, ast.ImportFrom)): return {(a.asname or a.name).split(".")[0] for a in n.names}
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)): return {n.name}
    if isinstance(n, (ast.Assign, ast.AnnAssign)): return {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
    return set()
def uses(ns):
    ids = lambda c: {x.id for n in ns for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, c)}
    args = {x.arg for n in ns for x in ast.walk(n) if isinstance(x, ast.arg)}
    return ids(ast.Load) - ids(ast.Store) - args - {b for n in ns for x in ast.walk(n) for b in binds(x)}
last = {}
for i, n in enumerate(pre):
    for b in binds(n): last[b] = i
keep = {i for i, n in enumerate(pre) if isinstance(n, ast.ImportFrom) and n.module == "__future__"}; todo = uses(sec)
while todo:
    b = todo.pop(); i = last.get(b)
    if i is not None and i not in keep: keep.add(i); todo |= uses([pre[i]])
sys.path.insert(0, str(f.parent)); sys.argv = [str(f)]
imps = [x for n in pre for x in ast.walk(n) if isinstance(x, (ast.Import, ast.ImportFrom)) and getattr(x, "module", "") != "__future__"]
ns = {"__name__": "__main__", "__file__": str(f)}
for x in imps:
    if all((a.asname or a.name).startswith("_") for a in x.names):
        try: exec(compile(ast.Module([x], []), str(f), "exec"), ns)
        except Exception: pass
print("kept:", sorted(b for i in keep for b in binds(pre[i]))[:80], file=sys.stderr)
exec(compile(ast.Module([pre[i] for i in sorted(keep)] + sec, []), str(f), "exec"), ns)
