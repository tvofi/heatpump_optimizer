"""Enumerate the instances behind six archscore coupling metrics, with file:line.
Run from the tree root:  python3 harnesses/m7_coupling_enum.py [ROOT]"""
import ast, sys, tempfile
from pathlib import Path
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(root))
from tools.audit.archscore import counters as K
from tools.audit.archscore.metrics import layering, footprint, shared_inplace_writes, common as C

with tempfile.TemporaryDirectory() as tmp:
    flat = Path(tmp)
    K.flatten(root, flat, inline=True)
    lay = layering.measure(flat)
    print("layer_violations", lay["layer_violations"])
    for v in lay["details"]["violations"]: print("  ", v)
    print("private_cross_module", lay["private_cross_module"])
    for v in lay["details"]["crossings"]: print("  ", v)
    C.reset_caches()
    pkg = C.load(str(flat))
    trees = {m.name: m.tree for m in pkg.mods.values() if "." not in m.name}
    sites = footprint.params_over_10_sites(trees)
    print("params_over_10", len(sites))
    for s in sites: print("  ", s)
    C.reset_caches()
    sw = shared_inplace_writes.measure(flat)
    print("shared_inplace_writes", sw["value"])
    for s in sw["details"]["sites"] + sw["details"]["borrow_restore"]: print("  ", s)
    C.reset_caches()

# tripwires on the real tree (line numbers are the source's)
ts = K.trees(root)
for name, fn in (("reflective_writes", K.reflective_writes), ("computed_attr_access", K.computed_attr_access)):
    tot = fn(ts)
    print(name, tot)
    for mod, t in ts.items():
        for x in K._outside_dunders(t):
            if not isinstance(x, (ast.Call, ast.Assign, ast.Delete, ast.AugAssign, ast.AnnAssign)):
                continue
            wrapped = ast.Module(body=[ast.Expr(x)] if isinstance(x, ast.expr) else [x], type_ignores=[])
            # count this node alone (children excluded) by comparing with a stripped copy
            if isinstance(x, ast.Call):
                one = fn({"_": ast.Module(body=[ast.Expr(ast.Call(func=x.func, args=x.args, keywords=[]))], type_ignores=[])})
                inner = sum(fn({"_": ast.Module(body=[ast.Expr(a)], type_ignores=[])}) for a in [x.func, *x.args])
                if one - inner > 0:
                    print(f"   {mod}.py:{x.lineno}: {ast.unparse(x)[:110]}")
            elif name == "reflective_writes":
                tg = x.targets if isinstance(x, (ast.Assign, ast.Delete)) else [x.target]
                for s in tg:
                    if isinstance(s, ast.Subscript) and ((isinstance(s.value, ast.Call) and isinstance(s.value.func, ast.Name) and s.value.func.id == "vars") or (isinstance(s.value, ast.Attribute) and s.value.attr == "__dict__")):
                        print(f"   {mod}.py:{x.lineno}: {ast.unparse(x)[:110]}")
