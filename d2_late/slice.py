"""slice.py SCRIPT TEXT... [--show]: run only the checks of tests/SCRIPT whose source holds TEXT, with every top-level statement
they need (backwards closure over names read and written). Run from the tree's root."""
import ast, sys, time, warnings
warnings.filterwarnings("ignore")
script, texts = sys.argv[1], [a for a in sys.argv[2:] if a != "--show"]
src = open(f"tests/{script}").read(); body = ast.parse(src).body
LN = src.split("\n")
seg = lambda s: "\n".join(LN[s.lineno - 1:s.end_lineno])

def names(s):
    r, w = set(), set()
    for x in ast.walk(s):
        if isinstance(x, ast.Name): (w if isinstance(x.ctx, ast.Store) else r).add(x.id)
        elif isinstance(x, (ast.FunctionDef, ast.ClassDef)): w.add(x.name)
        elif isinstance(x, (ast.Import, ast.ImportFrom)): w |= {(a.asname or a.name).split(".")[0] for a in x.names}
        elif isinstance(x, (ast.Attribute, ast.Subscript)) and isinstance(x.ctx, ast.Store):
            y = x.value
            while isinstance(y, (ast.Attribute, ast.Subscript)): y = y.value
            if isinstance(y, ast.Name) and y.id not in MODS: w.add(y.id); r.add(y.id)
    if isinstance(s, (ast.Import, ast.ImportFrom)): return r, w
    ok = lambda x: x[0] in '_' or not x.islower() or x in FNS
    return {x for x in r if ok(x)}, w

FNS = {s.name for s in body if isinstance(s, (ast.FunctionDef, ast.ClassDef))}
MODS = {(a.asname or a.name).split('.')[0] for s in body if isinstance(s, (ast.Import, ast.ImportFrom)) for a in s.names}
def plain(s):
    if isinstance(s, (ast.FunctionDef, ast.ClassDef)): return {s.name}
    if isinstance(s, (ast.Assign, ast.AnnAssign)): return {x.id for x in ast.walk(s) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
    return set()
PLAIN = [plain(s) for s in body]
info = [names(s) for s in body]
is_check = lambda s: isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and ("R.check" in seg(s)[:12] or "_table" in seg(s)[:24])
keep = {i for i, s in enumerate(body) if any(t in seg(s) for t in texts)}
assert keep, "no such check"
import os
for back in filter(None, [int(os.environ.get("BACK", 0))]):  # also every statement in the BACK lines before each check
    keep |= {j for i in list(keep) for j, s in enumerate(body) if body[i].lineno - back <= s.lineno <= body[i].lineno}
want = set(keep); last = max(keep)
defs = {}
for i, (r, w) in enumerate(info):
    for n in w: defs.setdefault(n, []).append(i)
while want:
    i = want.pop()
    for n in info[i][0]:
        js = [j for j in defs.get(n, []) if j < last and j != i and not is_check(body[j])]
        full = lambda j: n in PLAIN[j]
        before = [j for j in js if j < i]
        firm = [j for j in before if full(j)]
        take = [j for j in before if j >= firm[-1]] if firm else before + js[:1]
        for j in take:
            if j not in keep: keep.add(j); want.add(j)
for i, s in enumerate(body):  # path set-up and the like
    if i < last and i not in keep and isinstance(s, ast.Expr) and "sys.path" in seg(s) and s.lineno < 200: keep.add(i)
    if i < last and isinstance(s, (ast.Import, ast.ImportFrom)): keep.add(i)
order = sorted(keep)
print(f"{len(order)} of {len(body)} statements, {sum(seg(body[i]).count(chr(10)) + 1 for i in order)} lines", flush=True)
if "--show" in sys.argv:
    for i in order: print(body[i].lineno, seg(body[i])[:90].replace("\n", " "))
    raise SystemExit
sys.argv = [f"tests/{script}"]
g = {"__name__": "__slice__", "__file__": f"tests/{script}"}
t0 = time.time()
for i in order:
    s = body[i]; t = time.time()
    if "_bp_solve(" in seg(s) and "def _bp_solve" not in seg(s): continue
    if is_check(s) or seg(s).startswith(("_cbs_big","_cbs_tail")): continue
    try: exec(compile(ast.Module([s], []), f"tests/{script}", "exec"), g)
    except ImportError as e: print("   no import:", e)
    if time.time() - t > 3: print(f"   [{time.time() - t:.1f} s, line {s.lineno}]", flush=True)
print(f"done {time.time() - t0:.0f} s")

if os.environ.get("AFTER"): exec(open(os.environ["AFTER"]).read(), g)
