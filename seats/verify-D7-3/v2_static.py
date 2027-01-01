"""V2 (own) static census for D7-s3-07, 08, 11, 72, 73, 74, 75, 76, 81.
Run from the tree root: python3 $HOME/verify-D7-3/v2_static.py
Metrics are defined beside each print. Names are counted as AST identifiers
(Name/Attribute/keyword/arg/string constants), never by grep."""
import ast, collections, pathlib, re, symtable
P = pathlib.Path("custom_components/heatpump_optimizer")
T = {p: ast.parse(p.read_text()) for p in sorted(P.rglob("*.py")) if not p.name.startswith("._")}
tests = {p: p.read_text(errors="replace") for p in pathlib.Path("tests").rglob("*") if p.is_file() and p.suffix in (".py", ".mjs", ".sh") and not p.name.startswith("._")}
alltest = "\n".join(tests.values())
_C = {}
def tok(n, s=alltest):
    """identifier-token count; each text is tokenised once"""
    if id(s) not in _C: _C[id(s)] = (s, collections.Counter(re.findall(r"\w+", s)))
    return _C[id(s)][1][n]
loads, stores, strs = collections.Counter(), collections.defaultdict(list), collections.Counter()
for p, t in T.items():
    for n in ast.walk(t):
        if isinstance(n, ast.Attribute):
            if isinstance(n.ctx, ast.Load): loads[n.attr] += 1
            elif isinstance(n.ctx, ast.Store): stores[n.attr].append((p.name, n.lineno, isinstance(n.value, ast.Name) and n.value.id == "self"))
        elif isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Attribute): pass
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.isidentifier(): strs[n.value] += 1
print("== 07/74 write-only attributes: stored on self, never loaded as an attribute, never named by a string, in the package")
wo = [a for a, s in stores.items() if any(x[2] for x in s) and not loads[a] and not strs[a] and not a.startswith("_attr_")]
for a in sorted(wo): print("  ", a, stores[a], "test_tokens", tok(a))
print("RESULT write_only_attrs=%d of_which_untested=%d" % (len(wo), sum(not tok(a) for a in wo)))
print("== 11 module-level functions with no resolving load")
idx = {}
for q, u in T.items():  # one walk per file
    names, frm, alias, attrs = set(), set(), {}, set()
    for n in ast.walk(u):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load): names.add(n.id)
        elif isinstance(n, ast.ImportFrom):
            for a in n.names:
                frm.add(((n.module or "").split(".")[-1], a.name)); alias[a.asname or a.name] = a.name
        elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name): attrs.add((n.value.id, n.attr))
    idx[q] = names, frm, {(alias[v], at) for v, at in attrs if v in alias}
lazy = {n.attr for u in T.values() for n in ast.walk(u) if isinstance(n, ast.Attribute) and '_async_lazy' in ast.dump(n.value)}
orph = []
for p, t in T.items():
    for f in t.body:  # lazily loaded modules (`(await _async_lazy(hass, 'm')).f`) count as a load of f
        if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) or f.name.startswith("async_") or f.name == "__getattr__" or f.name in lazy: continue
        if f.name in idx[p][0] or any((p.stem, f.name) in i[1] or (p.stem, f.name) in i[2] for q, i in idx.items() if q != p): continue
        orph.append((p.name, f.lineno, f.name, "strings", strs[f.name], "test_tokens", tok(f.name)))
for o in orph: print("  ", o)
print("RESULT orphan_functions=%d" % len(orph))
print("== 73 annotated dataclass fields named nowhere else (attribute, keyword, string, tests)")
kw = collections.Counter(k.arg for t in T.values() for n in ast.walk(t) if isinstance(n, ast.Call) for k in n.keywords)
card = "".join(p.read_text(errors="replace") for p in (P / "www").rglob("*.js"))
df = []
for p, t in T.items():
    for c in ast.walk(t):
        if isinstance(c, ast.ClassDef) and any("dataclass" in ast.dump(d) for d in c.decorator_list):
            for n in c.body:
                if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                    a = n.target.id
                    if not (loads[a] or stores[a] or kw[a] or strs[a] or tok(a) or tok(a, card)): df.append((p.name, n.lineno, c.name, a))
for x in df: print("  ", x)
print("RESULT unreferenced_fields=%d" % len(df))
print("== 75 locals stored, never loaded anywhere in the function's subtree (so closures count as use), not nonlocal/global/underscore/AugAssign")
print("== 08 parameters never loaded in the subtree; stub bodies, abstract methods, lambdas and _-names out")
dl, up = [], []
for p, t in T.items():
    par = {c: n for n in ast.walk(t) for c in ast.iter_child_nodes(n)}
    for f in ast.walk(t):
        if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
        sub = list(ast.walk(f))
        ld = {n.id for n in sub if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Load, ast.Del))}
        gl = {x for n in sub if isinstance(n, (ast.Global, ast.Nonlocal)) for x in n.names}
        own = [n for n in sub if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]
        inner = {id(x) for g in sub if g is not f and isinstance(g, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)) for x in ast.walk(g)}
        args = f.args.posonlyargs + f.args.args + f.args.kwonlyargs
        for n in own:
            if id(n) not in inner and n.id not in ld | gl and not n.id.startswith("_"): dl.append((p.name, n.lineno, f.name, n.id))
        body = [x for x in f.body if not (isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant))]
        if not body or isinstance(body[0], (ast.Pass, ast.Raise)): continue
        for g in args:
            if g.arg not in ld and not g.arg.startswith("_") and g.arg not in ("self", "cls"): up.append((p.name, f.lineno, type(par[f]).__name__ == "ClassDef" and par[f].name, f.name, g.arg))
for x in dl: print("  ", x)
print("RESULT dead_locals=%d" % len(dl))
for x in up: print("  ", x)
print("RESULT unread_parameters=%d" % len(up))
print("== 76 module-level absolute imports never loaded in their module")
ui = []
for p, t in T.items():
    src = p.read_text(); al = {e.value for n in t.body if isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id == "__all__" for x in n.targets) for e in ast.walk(n.value) if isinstance(e, ast.Constant)}
    used = {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
    qs = " ".join(n.value for n in ast.walk(t) if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) < 200)
    for n in t.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)) and not getattr(n, "level", 0) and getattr(n, "module", "") != "__future__":
            for a in n.names:
                nm = a.asname or a.name.split(".")[0]
                if nm not in used and nm not in al: ui.append((p.name, n.lineno, nm, "in_short_string", tok(nm, qs) > 0))
for x in ui: print("  ", x)
print("RESULT unused_imports=%d" % len(ui))
print("== 72 modules no test imports or names; schema_lib's users")
unref = [p.name for p in T if p.name != "__init__.py" and not tok(p.stem)]
print("   no token in tests:", unref)
users = [p.name for p, t in T.items() for n in ast.walk(t) if isinstance(n, ast.ImportFrom) and (n.module == "schema_lib" or any(a.name == "schema_lib" for a in n.names))]
print("   schema_lib importers:", users); print((P / "schema_lib.py").read_text())
print("== 81 hasattr/getattr on HA names")
for p, t in T.items():
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("hasattr", "getattr") and len(n.args) > 1 and isinstance(n.args[1], ast.Constant) and n.args[1].value in ("async_start_reauth", "last_reported", "runtime_data"):
            print("  ", p.name, n.lineno, n.func.id, n.args[1].value)
print("   hacs", pathlib.Path("hacs.json").read_text().strip())
