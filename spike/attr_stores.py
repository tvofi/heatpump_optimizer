"""Top-level attribute stores on a module alias in tests/features.py (the monkeypatch sites).

A statement `alias.attr = v` (or alias.a.b = v) at module level, where alias is bound by an
import of a module. features_block._binders and case_select read each as a binding of alias.
usage: python3 attr_stores.py REPO [FIRST LAST]
"""
import ast, sys
src = open(sys.argv[1] + "/tests/features.py").read()
lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 10**9)
mods = set()
for n in ast.parse(src).body:
    if isinstance(n, ast.Import):
        mods |= {(a.asname or a.name).split(".")[0] for a in n.names}
    elif isinstance(n, ast.ImportFrom):
        mods |= {a.asname or a.name for a in n.names}  # may be a module or a symbol
def root(t):
    while isinstance(t, ast.Attribute):
        t = t.value
    return t.id if isinstance(t, ast.Name) else None
hits = []
def scan(body, top):
    for n in body:
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            ts = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in ts:
                if isinstance(t, ast.Attribute) and root(t) in mods:
                    hits.append((n.lineno, top, ast.unparse(t)))
        if isinstance(n, (ast.Try, ast.If, ast.With, ast.For)):
            for f in ("body", "orelse", "finalbody"):
                scan(getattr(n, f, []), False)
            for h in getattr(n, "handlers", []):
                scan(h.body, False)
scan(ast.parse(src).body, True)
sel = [h for h in hits if lo <= h[0] <= hi]
print(f"attribute stores on an imported name: {len(sel)} ({sum(h[1] for h in sel)} bare top-level, rest inside try/if/with)")
roots = {}
for h in sel:
    roots[h[2].split(".")[0]] = roots.get(h[2].split(".")[0], 0) + 1
print("by alias (top 15):", sorted(roots.items(), key=lambda x: -x[1])[:15])
for h in sel:
    if h[2].startswith("_pa."):
        print("  ", h)
