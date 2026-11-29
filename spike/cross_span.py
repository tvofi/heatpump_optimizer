"""Which extracted names any span other than their own reads, and which moving assignments run code.

For each moved statement (extraction JSON `stmts`): the spans holding a Load of a
name it binds, outside its own span (an AST Name scan, so it over-counts where a
local shadows the name: an upper bound on sharing). And for an assignment, the
calls its value makes at import time that are not plain-value constructors.
--seeds OUT writes the names read by another span (whitespace-separated), the input of
plant_closure.py --only.
usage: PYTHONPATH=tests/hastub python3 cross_span.py REPO EXTRACTION.json [--seeds OUT]
"""
import ast
import json
import sys
from pathlib import Path

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo / "tests"))
import case_select as cs  # noqa: E402

ext = json.loads(Path(sys.argv[2]).read_text())
src = (repo / "tests/features.py").read_text()
tree = ast.parse(src)
header, _, spans, tail = cs.split(src, tree)
span_of = {}
for s in spans:
    for st in s.stmts:
        span_of[st.lineno] = s.id
loads = {}
for s in spans:
    for st in s.stmts:
        for n in ast.walk(st):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                loads.setdefault(n.id, set()).add(s.id)
PLAIN = {"datetime", "timedelta", "dict", "list", "tuple", "frozenset", "set", "int", "float", "round", "range",
         "getattr", "__import__", "np.full", "np.arange", "np.sin", "np.zeros", "np.where", "np.linspace",
         "np.array"}
by_first = {}
for st in tree.body:
    by_first[min([st.lineno] + [d.lineno for d in getattr(st, "decorator_list", [])])] = st
own_only, shared, runs = [], [], []
for a, b in ext["stmts"]:
    st = by_first[a]
    if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        names = {st.name}
    else:
        ts = st.targets if isinstance(st, ast.Assign) else [st.target]
        names = {x.id for t in ts for x in ast.walk(t) if isinstance(x, ast.Name)}
    home = span_of.get(st.lineno, "(header)")
    others = set().union(*(loads.get(n, set()) for n in names)) - {home}
    (shared if others else own_only).extend((a, n, home[:40], len(others)) for n in sorted(names))
    if isinstance(st, (ast.Assign, ast.AnnAssign)):
        calls = {ast.unparse(c.func) for c in ast.walk(st.value) if isinstance(c, ast.Call)}
        odd = sorted(c for c in calls if c not in PLAIN and not c.endswith(("timestamp", "total_seconds", "count"))
                     and not c.split(".")[-1][:1].isupper())
        ctor = sorted(c for c in calls if c.split(".")[-1][:1].isupper() and c not in PLAIN)
        if odd or ctor:
            runs.append((a, sorted(names)[0], odd + ctor))
print(f"moving statements={len(ext['stmts'])}; their names read by another span={len(shared)}, read only in their own span={len(own_only)}")
print("own-span only:", " ".join(n for _, n, _, _ in own_only))
print(f"assignments whose value calls more than a plain-value constructor at import: {len(runs)}")
for r in runs:
    print("  ", r)
if "--seeds" in sys.argv:
    Path(sys.argv[sys.argv.index("--seeds") + 1]).write_text(" ".join(n for _, n, _, _ in shared) + "\n")
