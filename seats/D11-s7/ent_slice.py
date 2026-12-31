#!/usr/bin/env python3
"""Run only the checks of tests/entities.py that mention a word, with the top-level statements they depend on.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s7/ent_slice.py <first> <last>   (line range of
         tests/entities.py at the baseline), or --grep WORD (every top-level statement holding WORD), or --taint WORD
         (those from line MIN on, and every statement reached from what they bind). KNOWN=<file> holds the
         rows red on the unedited tree (written there when the file is absent); only a row outside it is red
A control for mutate.py / jobs_empty.py where the only test of a tool is a block of that 55 000-line script. Exit 0 when no
R.check of the slice fails. The statements themselves are the suite's own, unedited.
"""
import ast, os, re, sys
src = open("tests/entities.py", encoding="utf-8").read(); body = ast.parse(src).body; L = src.splitlines()
text = lambda n: "\n".join(L[n.lineno-1:n.end_lineno])
if sys.argv[1] in ("--grep", "--taint"):
    lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    want = {i for i, n in enumerate(body) if n.lineno >= lo and re.search(sys.argv[2], text(n)) and not isinstance(n, (ast.Import, ast.ImportFrom))}
else:
    a, b = int(sys.argv[1]), int(sys.argv[2]); want = {i for i, n in enumerate(body) if a <= n.lineno <= b}


def binds(n):
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)): return {n.name}
    out = set()
    for x in ast.walk(n):
        if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store): out.add(x.id)
        elif isinstance(x, (ast.FunctionDef, ast.ClassDef)): out.add(x.name)
        elif isinstance(x, ast.alias): out.add((x.asname or x.name).split(".")[0])
    return out


def uses(n):
    """The names a statement needs from before it: its loads, less what it binds itself."""
    local = {x.arg for x in ast.walk(n) if isinstance(x, ast.arg)}
    for x in ast.walk(n):
        if isinstance(x, ast.comprehension):
            local |= {y.id for y in ast.walk(x.target) if isinstance(y, ast.Name)}
    if not isinstance(n, (ast.Assign, ast.AugAssign, ast.Expr)):
        local |= {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
    return {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)} - local


B, U = [binds(n) for n in body], [uses(n) for n in body]
if sys.argv[1] == "--taint":
    hot = {x for i in want for x in B[i] if x.startswith("_") and len(x) > 3}
    for i, n in enumerate(body):
        if i not in want and n.lineno >= lo and U[i] & hot:
            want.add(i); hot |= {x for x in B[i] if x.startswith("_") and len(x) > 3}
head = {i for i, n in enumerate(body) if isinstance(n, (ast.Import, ast.ImportFrom)) and n.lineno < 400 or
        (n.lineno < 400 and re.search(r"sys\.path|^R\b|os\.environ", text(n)))}
keep, todo = set(want) | head, list(want | head)
while todo:
    i = todo.pop()
    for name in U[i]:
        for j in range(i - 1, -1, -1):              # the last earlier binding of it
            if name in B[j]:
                if j not in keep: keep.add(j); todo.append(j)
                if not isinstance(body[j], ast.AugAssign): break
        for j, n in enumerate(body[:i]):            # a module spec's exec_module binds nothing, and fills the module
            if j not in keep and isinstance(n, ast.Expr) and re.search(rf"exec_module\({re.escape(name)}\)", text(n)):
                keep.add(j); todo.append(j)
        if not any(name in B[j] for j in range(i)):  # a function's global bound later
            for j in range(i + 1, len(body)):
                if name in B[j] and isinstance(body[i], ast.FunctionDef):
                    if j not in keep: keep.add(j); todo.append(j)
                    break
keep = {i for i in keep if not re.search(r"sys\.exit\(R\.close", text(body[i]))}
m = ast.Module([body[i] for i in sorted(keep)], [])
g = {"__name__": "__main__", "__file__": os.path.abspath("tests/entities.py")}
sys.argv = ["tests/entities.py"]; sys.path.insert(0, "tests")
print("statements", len(keep), "first", min(body[i].lineno for i in keep), flush=True)
import contextlib, io, traceback
red, buf = [], io.StringIO()
for n in m.body:
    try:
        with contextlib.redirect_stdout(buf): exec(compile(ast.Module([n], []), "tests/entities.py", "exec"), g)
    except (Exception, SystemExit) as e:
        red.append(f"ERR line {n.lineno}: {type(e).__name__}")
out = buf.getvalue(); print(out[-20000:])
red += [x.strip()[:100] for x in out.splitlines() if x.startswith("  FAIL ")]
k = os.environ.get("KNOWN")
if k and not os.path.exists(k): open(k, "w").write("\n".join(red))
known = set(open(k).read().splitlines()) if k else set()
new = [x for x in red if x not in known]
print(f"slice: {len(keep)} statements, {out.count(chr(10) + '  ok ')} ok, {len(red)} red, {len(new)} new")
for x in new: print("FAIL", x)
sys.exit(bool(new))
