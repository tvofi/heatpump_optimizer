"""Spike of the guard (design note section 5): a seam script's top-level statement that is a
same-text copy of a top-level binding of tests/features.py or tests/plants.py, under R7's
resolution rule. Red at base on tests/features_plan.py's six copies, green after extract.py.

A statement S of tests/features_<seam>.py binding names N is a candidate when a top-level
statement of features.py or plants.py binding a name of N has the same ast.dump (text up to
comments and layout). R7, to a fixpoint: a candidate stays a copy only if every global it
reads that the seam script binds at top level resolves to a same-text binding there: an
import line also present in features.py/plants.py, or another surviving candidate.
usage: python3 copy_guard.py TESTS_DIR   (exit 1 naming each copy)
"""
import ast, sys
from pathlib import Path

d = Path(sys.argv[1])

def binds(n):
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {n.name}
    if isinstance(n, (ast.Assign, ast.AnnAssign)):
        ts = n.targets if isinstance(n, ast.Assign) else [n.target]
        return {x.id for t in ts if isinstance(t, (ast.Name, ast.Tuple, ast.List)) for x in ast.walk(t) if isinstance(x, ast.Name)}
    if isinstance(n, (ast.Import, ast.ImportFrom)):
        return {(a.asname or a.name).split(".")[0] for a in n.names}
    return set()

def reads(st):
    loc = set()
    for n in ast.walk(st):
        if isinstance(n, ast.arg): loc.add(n.arg)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n is not st: loc.add(n.name)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n not in getattr(st, 'targets', []): loc.add(n.id)
    return {n.id for n in ast.walk(st) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} - loc

def origin(n, g):
    """(module, attribute) an import line binds `g` to."""
    for a in n.names:
        if (a.asname or a.name).split(".")[0] == g:
            return (n.module, n.level, a.name) if isinstance(n, ast.ImportFrom) else (a.name if a.asname else a.name.split(".")[0],)

ref, refimp = {}, {}
for p in (d / "features.py", d / "plants.py"):
    if p.exists():
        for n in ast.parse(p.read_text()).body:
            for b in binds(n):
                ref.setdefault(b, set()).add(ast.dump(n))
                if isinstance(n, (ast.Import, ast.ImportFrom)):
                    refimp.setdefault(b, set()).add(origin(n, b))
bad = []
for f in sorted(d.glob("features_*.py")):
    body = ast.parse(f.read_text()).body
    top = {}
    for n in body:
        for b in binds(n): top.setdefault(b, []).append(n)
    imp = lambda n: isinstance(n, (ast.Import, ast.ImportFrom))
    cand = {id(n): n for n in body if not imp(n) and binds(n)
            and any(ast.dump(n) in ref.get(b, ()) for b in binds(n))}
    changed = True
    while changed:
        changed = False
        for k, n in list(cand.items()):
            for g in reads(n) - binds(n):
                for m in top.get(g, []):
                    ok = (origin(m, g) in refimp.get(g, ())) if imp(m) else id(m) in cand
                    if not ok:
                        del cand[k]; changed = True; break
                if k not in cand: break
    for n in cand.values():
        bad.append(f"copy: {f.relative_to(d.parent)}:{n.lineno} binds {','.join(sorted(binds(n)))}, a same-text copy of tests/features.py or tests/plants.py")
    held = [n for n in body if not imp(n) and binds(n) and id(n) not in cand and any(ast.dump(n) in ref.get(b, ()) for b in binds(n))]
    for n in held:
        print(f"held by R7: {f.name}:{n.lineno} {','.join(sorted(binds(n)))}")
print("\n".join(bad)); print(f"COPY GUARD: {'REFUSED' if bad else 'HOLDS'} ({len(bad)})")
sys.exit(1 if bad else 0)
