#!/usr/bin/env python3
"""R12 D7 M1 supporting census (m1_cycle_extra_edges), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.

Run: PYTHONPATH=tests/hastub python3 harnesses/m1_cycle_extra_edges.py   (from the repository root; read-only)
"""
import os
for _p in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_p, "1")
import sys, ast
sys.path.insert(0, 'tests')
import structure as s
trees = s.module_trees()
mods = {p.relative_to(s.PACKAGE_DIR).as_posix()[:-3].replace("/", "."): t for p, t in trees}
init_names = s.top_level_names(mods['__init__']) | {n.asname or n.name for n in ast.walk(mods['__init__']) if isinstance(n, ast.alias)}
extra = []
for mod, tree in mods.items():
    skip = s.type_checking_ids(tree)
    for n in ast.walk(tree):
        if id(n) in skip: continue
        if isinstance(n, ast.ImportFrom) and n.level == 1 and n.module is None:
            for a in n.names:
                if a.name not in mods:
                    extra.append((mod, '__init__', f'from . import {a.name} line {n.lineno}'))
        if isinstance(n, ast.ImportFrom) and n.level == 0 and n.module and 'heatpump_optimizer' in n.module:
            extra.append((mod, n.module, f'absolute line {n.lineno}'))
        if isinstance(n, ast.Call):
            f = n.func; fname = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            if fname in ('_async_lazy', '_lazy', 'import_module'):
                for a in n.args:
                    if isinstance(a, ast.Constant) and isinstance(a.value, str):
                        m = a.value.lstrip('.')
                        if m in mods: extra.append((mod, m, f'{fname} line {n.lineno}'))
for e in extra: print(e)
# recompute cycles with extra edges
orig = s.import_cycle_modules(trees)
print('RESULT baseline_cycles=', orig)
import collections
# build the same graph then add edges
graph = collections.defaultdict(set)
for mod, tree in mods.items():
    skip = s.type_checking_ids(tree); package = mod.split(".")[:-1]
    for n in ast.walk(tree):
        if id(n) in skip or not isinstance(n, ast.ImportFrom) or n.level == 0: continue
        base = package[:len(package) - n.level + 1]
        if n.module:
            src = ".".join(base + [n.module]); graph[mod].add(src if src in mods else src.rsplit(".", 1)[0])
        else:
            graph[mod] |= {".".join(base + [a.name]) for a in n.names}
for a, b, _ in extra: graph[a].add(b)
sys.setrecursionlimit(10000)
idx, low, st, on, out = {}, {}, [], set(), []
def con(v):
    idx[v] = low[v] = len(idx); st.append(v); on.add(v)
    for w in sorted(graph[v]):
        if w not in mods or w == v: continue
        if w not in idx: con(w); low[v] = min(low[v], low[w])
        elif w in on: low[v] = min(low[v], idx[w])
    if low[v] == idx[v]:
        g = []
        while True:
            w = st.pop(); on.discard(w); g.append(w)
            if w == v: break
        if len(g) > 1: out.append(sorted(g))
for v in sorted(mods):
    if v not in idx: con(v)
print('RESULT cycle_modules_with_extra_edges=', sum(len(g) for g in out), out[:3])
