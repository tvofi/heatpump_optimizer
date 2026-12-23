"""Reviewer's check of the stated residue. (1) SYNC functions of Home Assistant core/config_entries/helpers that reach a
spawner through any depth of same-tree calls by name, and that the package calls; (2) every argument the package hands to a
call that names an `async def` of the package (uncalled): the coroutine actions Home Assistant spawns itself.
usage: residue.py <HA source dir> <package>"""
import ast, sys
from pathlib import Path
sys.path.insert(0, "tools/audit/classes"); import n_untracked_task as N
ha, pkg = Path(sys.argv[1])/"homeassistant", Path(sys.argv[2])
T = lambda f: f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
fns = {}
for p in [ha/"core.py", ha/"config_entries.py", *sorted((ha/"helpers").rglob("*.py"))]:
    for n in ast.walk(ast.parse(p.read_text())):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fns.setdefault(n.name, []).append((p.relative_to(ha), n))
reach = {}
for name, ds in fns.items():
    for p, n in ds:
        if {T(c.func) for c in ast.walk(n) if isinstance(c, ast.Call)} & N.SPAWNERS: reach[name] = "direct"
grew = True
while grew:
    grew = False
    for name, ds in fns.items():
        if name in reach or name.startswith("__"): continue
        for p, n in ds:
            via = [x for c in ast.walk(n) if isinstance(c, ast.Call) for x in [T(c.func)] if reach.get(x) and x.lstrip("_").startswith(("async_", "run_", "schedule"))]
            if via: reach[name] = f"via {via[0]}"; grew = True; break
mods = {p: ast.parse(p.read_text()) for p in sorted(pkg.rglob("*.py"))}
sync = {k for k, ds in fns.items() if any(isinstance(n, ast.FunctionDef) for _, n in ds)}
sites = {}
for p, t in mods.items():
    aw = {id(n.value) for n in ast.walk(t) if isinstance(n, ast.Await)}
    for c in ast.walk(t):
        if isinstance(c, ast.Call) and T(c.func) in reach and T(c.func) in sync and id(c) not in aw and T(c.func) not in N.NAMED:
            sites.setdefault(T(c.func), []).append(f"{p.name}:{c.lineno}")
for k, v in sorted(sites.items()): print(f"SYNC {k} [{reach[k]}] {' '.join(v)}")
for p, t in mods.items():
    adefs = {n.name for n in ast.walk(t) if isinstance(n, ast.AsyncFunctionDef)}
    for c in ast.walk(t):
        if isinstance(c, ast.Call):
            for a in [*c.args, *(k.value for k in c.keywords)]:
                if isinstance(a, (ast.Name, ast.Attribute)) and T(a) in adefs and isinstance(a.ctx, ast.Load):
                    print(f"CORO-ACTION {p.name}:{c.lineno} {T(c.func)}({T(a)})")
