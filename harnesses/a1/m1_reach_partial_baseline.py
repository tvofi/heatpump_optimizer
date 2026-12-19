#!/usr/bin/env python3
"""R12 D7 M1 supporting census (m1_reach_partial_baseline), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.

Run: PYTHONPATH=tests/hastub python3 harnesses/m1_reach_partial_baseline.py   (from the repository root; read-only)
"""
import os
for _p in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_p, "1")
import sys, ast, time
sys.path.insert(0, 'tests')
import structure as s
trees = s.module_trees(); pkg = s.Package(trees)
t=time.time(); roles = s.CoordinatorRoles(pkg); base = s.private_reach_sites(roles); print('RESULT private_reach_sites_baseline=', len(base))
# fix: partial(f, coord, ...) treated as call f(coord, ...)
orig_callee = s.Package.callee
def callee(self, mod, cls, sn, call):
    f = call.func
    fname = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
    if fname == 'partial' and call.args:
        inner = ast.Call(func=call.args[0], args=call.args[1:], keywords=call.keywords)
        return orig_callee(self, mod, cls, sn, inner)
    return orig_callee(self, mod, cls, sn, call)
s.Package.callee = callee
# _propagate iterates node.args of the Call; for partial the args are shifted, so patch: rewrite partial calls in trees
class Rw(ast.NodeTransformer):
    def visit_Call(self, node):
        self.generic_visit(node)
        f=node.func; fname = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
        if fname=='partial' and node.args:
            return ast.copy_location(ast.Call(func=node.args[0], args=node.args[1:], keywords=node.keywords), node)
        return node
s.Package.callee = orig_callee
trees2=[(p, ast.fix_missing_locations(Rw().visit(t))) for p,t in s.module_trees()]
pkg2=s.Package(trees2); roles2=s.CoordinatorRoles(pkg2); fixed=s.private_reach_sites(roles2)
print('RESULT private_reach_sites_partial_as_call=', len(fixed))
for x in sorted(set(fixed)-set(base)): print('  NEW', x)
