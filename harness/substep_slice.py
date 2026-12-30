"""slice.py <mutant|none> <check text>...: run only the statements of tests/features.py those checks need, with one behaviour broken."""
import ast, sys, os, types, time, __future__
path = os.path.abspath(os.environ.get("SLICE_FILE", "tests/features.py")); mut, *want = sys.argv[1:]; sys.path.insert(0, os.path.dirname(path))
src = open(path).read(); body = ast.parse(src, path).body; lines = src.splitlines()
import dis
def codes(c):
    yield c
    for k in c.co_consts:
        if isinstance(k, types.CodeType): yield from codes(k)
def names(s):
    """(plainly bound, used by the statement, used inside its functions, changed in place)"""
    top = compile(ast.Module([s], []), path, "exec", __future__.annotations.compiler_flag); b, u, late, mu = set(), set(), set(), set()
    for c in codes(top):
        for i in dis.get_instructions(c):
            if c is top and i.opname == "STORE_NAME": b.add(i.argval)
            elif i.opname in ("LOAD_NAME", "LOAD_GLOBAL"): (u if c is top else late).add(i.argval)
            elif i.opname == "STORE_GLOBAL": mu.add(i.argval)
    for n in ast.walk(s):
        t = n.func if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("append", "extend", "update", "add", "insert", "set", "arm") else n if isinstance(n, (ast.Attribute, ast.Subscript)) and isinstance(n.ctx, ast.Store) else None
        while isinstance(t, (ast.Attribute, ast.Subscript)): t = t.value
        if isinstance(t, ast.Name): mu.add(t.id)
    return b, u, late, mu
info = [names(s) for s in body]
at, chg = {}, {}
for i, (b_, _, _, m_) in enumerate(info):
    for n in b_: at.setdefault(n, []).append(i)
    for n in m_: chg.setdefault(n, []).append(i)
MODS = {n for i, s in enumerate(body) if isinstance(s, (ast.Import, ast.ImportFrom)) for n in info[i][0]}
txt = ["".join(c.value for c in ast.walk(s) if isinstance(c, ast.Constant) and isinstance(c.value, str)) for s in body]
hit = [i for i, t in enumerate(txt) if any(w in t for w in want) and ("R" in info[i][1] or "_br_table" in info[i][1])]
hit += [at[w[1:]][-1] for w in want if w[0] == '@']
assert hit, want
keep, done, todo = set(), set(), []
def take(i, pos):
    keep.add(i)
    todo.extend((n, i) for n in info[i][1]); todo.extend((n, pos) for n in info[i][2]); todo.extend((n, i) for n in info[i][3])
for i in hit: take(i, i)
while todo:
    n, pos = todo.pop()
    if (n, pos) in done: continue
    done.add((n, pos)); prior = [j for j in at.get(n, ()) if j < pos]
    if not prior: continue
    j = prior[-1]; take(j, pos)
    if n not in MODS and n != "R":
        for k in chg.get(n, ()):
            if j < k < pos and k not in keep: take(k, pos)
m = types.ModuleType("__main__"); m.__file__ = path; sys.modules["__main__"] = m; sys.argv = [path]; g = m.__dict__; g["__builtins__"] = __builtins__
import harness  # puts the package on the path
if mut != "none": exec(open(os.path.join(os.path.dirname(__file__) if "__file__" in globals() else ".", "mutants", mut + ".py")).read(), {})
class Tee:
    def write(self, s):
        for l in s.splitlines(True):
            if any(w in l for w in want) or "[" == l[:1] and 0: sys.__stdout__.write(l[:420] + ("" if l.endswith("\n") and len(l) <= 420 else "\n"))
    def flush(self): pass
t = time.time(); sys.stdout = Tee()
for i in sorted(keep):
    try: exec(compile(ast.Module([body[i]], []), path, "exec", __future__.annotations.compiler_flag), g)
    except BaseException as e: sys.__stdout__.write(f"[{type(e).__name__} at line {body[i].lineno}: {str(e)[:200]}]\n")
if os.environ.get("CALL"): sys.__stdout__.write("".join(f"{k}: {v}\n" for k, v in g[os.environ["CALL"]]().items() if "nzone_substeps" in k))
[sys.__stdout__.write(f"SHOW {n} {g.get(n)!r}\n") for n in os.environ.get("SHOW","").split()]
sys.__stdout__.write(f"-- {mut}: {len(keep)} of {len(body)} statements, {time.time()-t:.0f} s\n")
