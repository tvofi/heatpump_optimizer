#!/usr/bin/env python3
"""R12 D7 M1 supporting census (m1_untyped_only_members), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.

Run: PYTHONPATH=tests/hastub python3 harnesses/m1_untyped_only_members.py   (from the repository root; read-only)
"""
import os
for _p in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_p, "1")
import sys, ast, inspect, textwrap, collections, json
sys.path.insert(0, 'tests')
import structure as s
src = inspect.getsource(s.dead_members)
src = src.replace("edges.append((unit, set(by_name[name]), False))",
                  "edges.append((unit, set(by_name[name]), False)); UNTYPED.append((unit, name, ast.unparse(recv) if recv is not None else None, mod, getattr(child,'lineno',0)))")
src = src.replace("    return dead, name_kept", "    return dead, name_kept, edges, live, members, is_root_member")
g = dict(vars(s)); g['UNTYPED'] = []
exec(src, g)
trees = s.module_trees(); pkg = s.Package(trees)
dead, nk, edges, live, members, isroot = g['dead_members'](pkg, s.ReceiverTypes(pkg))
nkset = {(m.split('/')[-1], c, n) for m, c, n in nk}
U = g['UNTYPED']
res = {}
for k in members:
    if k not in live or isroot(k): continue
    typed = any(t and (src is None or src in live) and k in r for src, r, t in edges)
    if typed: continue
    # untyped-only
    loads = [(u[3], u[4], u[2]) for u in U if u[1] == k[2] and (u[0] is None or u[0] in live)]
    res[k] = loads
print('live non-root members', sum(1 for k in members if k in live and not isroot(k)))
print('RESULT untyped_only_live_members=', len(res), 'of_which_name_kept=', sum(1 for k in res if (k[0]+'.py', k[1], k[2]) in nkset))
out = {f"{k[0]}:{k[1]}.{k[2]}": loads for k, loads in sorted(res.items()) if (k[0]+'.py', k[1], k[2]) not in nkset}
[print('   ', k, len(v), sorted({r for _, _, r in v})[:4]) for k, v in out.items()]
print(f'RESULT untyped_only_live_members_outside_name_kept={len(out)}')
