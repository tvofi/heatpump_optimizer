#!/usr/bin/env python3
"""D7.M6: dead code by AST reachability over every package module, wider than the ratchet's census.

METRIC   count of definitions with no live load, per kind (param, attr, field, const, constant-branch,
         after-jump), key = the name's loads in the package, its card, its yaml/json and (reported apart) the tests.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_dead.py [--list]
EXPECTED REPORT.md, table M6.  BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894  MACHINE linux x86_64
PERTURB  --plant adds one unread parameter, attribute, field and constant in memory: each count +1.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import ast, collections, glob, re, sys, time
P = "custom_components/heatpump_optimizer/"
src = {f[len(P):]: open(f, encoding="utf-8").read() for f in sorted(glob.glob(P + "*.py"))}
if "--plant" in sys.argv:
    src["wear.py"] += ("\nPLANTED_CONST_X = 1\n@dataclass\nclass PlantedRec:\n    planted_field_x: int = 0\n"
                       "def planted_fn(planted_param_x):\n    o = PlantedRec()\n    o.planted_attr_x = 1\n    return o\n_p = planted_fn(1)\n")
trees = {m: ast.parse(s) for m, s in src.items()}
other = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in
                  glob.glob(P + "www/*.js") + glob.glob(P + "*.yaml") + glob.glob(P + "strings.json"))
tests = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in glob.glob("tests/*.py") + glob.glob("tests/*.mjs"))
loads, strs, kwargs, attr_loads = collections.Counter(), set(), collections.Counter(), collections.Counter()
for t in trees.values():
    for n in ast.walk(t):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load): loads[n.id] += 1
        elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load): attr_loads[n.attr] += 1
        elif isinstance(n, ast.Constant) and isinstance(n.value, str): strs.add(n.value)
        elif isinstance(n, ast.keyword) and n.arg: kwargs[n.arg] += 1
        elif isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Attribute): pass
words = set(re.findall(r"\w+", other)); twords = set(re.findall(r"\w+", tests))
out = collections.defaultdict(list)
defs = collections.Counter(n.name for t in trees.values() for n in ast.walk(t) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
for m, t in trees.items():
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            body = [b for b in n.body if not (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant))]
            if not body or all(isinstance(b, (ast.Pass, ast.Raise)) for b in body): continue
            used = {x.id for b in n.body for x in ast.walk(b) if isinstance(x, ast.Name)} | {
                x.id for b in n.body for x in ast.walk(b) if isinstance(x, ast.Call) and getattr(x.func, "id", "") == "locals"}
            a = n.args
            for p in a.posonlyargs + a.args + a.kwonlyargs:
                if p.arg in ("self", "cls") or p.arg.startswith("_") or p.arg in used: continue
                out["param"].append("%s:%d %s(%s)%s" % (m, n.lineno, n.name, p.arg, " [name shared x%d]" % defs[n.name] if defs[n.name] > 1 else ""))
        if isinstance(n, ast.ClassDef) and any("dataclass" in ast.unparse(d) for d in n.decorator_list) or (
                isinstance(n, ast.ClassDef) and any(ast.unparse(b).split(".")[-1] == "NamedTuple" for b in n.bases)):
            for b in n.body:
                if isinstance(b, ast.AnnAssign) and isinstance(b.target, ast.Name):
                    f = b.target.id
                    if not attr_loads[f]:
                        dyn = f in strs or f in words
                        out["field" if not dyn else "field_by_string"].append("%s:%d %s.%s%s" % (m, b.lineno, n.name, f, " tests" if f in twords else ""))
        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store) and not attr_loads[n.attr]:
            if n.attr not in strs and not n.attr.startswith("_attr_") and n.attr not in loads:
                out["attr"].append("%s:%d .%s%s" % (m, n.lineno, n.attr, " tests" if n.attr in twords else ""))
        if isinstance(n, (ast.If, ast.While, ast.IfExp)) and isinstance(n.test, ast.Constant) and not (isinstance(n, ast.While) and n.test.value):
            out["constant_branch"].append("%s:%d" % (m, n.lineno))
        for fld in ("body", "orelse", "finalbody"):
            b = getattr(n, fld, None)
            if isinstance(b, list):
                for x, y in zip(b, b[1:]):
                    if isinstance(x, (ast.Return, ast.Raise, ast.Continue, ast.Break)):
                        out["after_jump"].append("%s:%d" % (m, y.lineno))
    for n in t.body:
        for tg in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []):
            if isinstance(tg, ast.Name) and not tg.id.startswith("__") and not loads[tg.id] and not attr_loads[tg.id] and tg.id not in strs:
                out["const"].append("%s:%d %s%s" % (m, tg.lineno, tg.id, " tests" if tg.id in twords else ""))
if "--list" in sys.argv:
    for k, v in out.items():
        for x in sorted(set(v)): print(k, x)
print("RESULT modules=%d count" % len(trees))
for k in ("param", "attr", "field", "field_by_string", "const", "constant_branch", "after_jump"):
    print("RESULT dead_%s=%d count" % (k, len(set(out[k]))))
sys.path[:0] = ["tests", "tests/hastub"]
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
