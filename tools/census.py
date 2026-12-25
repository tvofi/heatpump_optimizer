#!/usr/bin/env python3
"""census.py <old tree> <new tree> <range label>: every def, class, module constant and condition ADDED under custom_components.

By syntax tree. Item = added when its normalised form (ast.dump without positions; a def's own name) occurs more often in the new
tree than in the old, counted over the WHOLE package, so moved code is no item. Kinds:
 def / class   a qualified leaf name not in the old package, or present more often than before
 const         a module or class level assignment whose target name is new
 value         a module constant whose name is old and whose value differs (WIDENED)
 cond          the test of if/elif/while/ternary/comprehension-if/assert/match-case, whose dump is new
 bool          a value-position `and`/`or` (a condition returned or assigned), new, not inside a counted cond
"""
import ast, collections, pathlib, sys
old, new, label = sys.argv[1:4]
PKG = "custom_components/heatpump_optimizer"

def scan(root):
    out = collections.defaultdict(list); vals = {}
    for p in sorted(pathlib.Path(root, PKG).rglob("*.py")):
        rel = str(p.relative_to(pathlib.Path(root, PKG))); src = p.read_text(); tree = ast.parse(src)
        def seg(n): return " ".join((ast.get_source_segment(src, n) or "").split())
        def walk(n, qual, incond):
            for c in ast.iter_child_nodes(n):
                q, ic = qual, incond
                if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    k = "class" if isinstance(c, ast.ClassDef) else "def"
                    q = qual + [c.name]; out[(k, c.name)].append((rel, c.lineno, c.end_lineno, ".".join(q), c.name)); ic = False
                tests = []
                if isinstance(c, (ast.If, ast.While, ast.IfExp, ast.Assert)): tests = [c.test]
                elif isinstance(c, ast.comprehension): tests = c.ifs
                elif isinstance(c, ast.match_case): tests = [c.pattern]
                for t in tests:
                    out[("cond", ast.dump(t))].append((rel, t.lineno, t.end_lineno, ".".join(q), seg(t)))
                    t._in = True
                if getattr(c, "_in", False): ic = True
                if isinstance(c, ast.BoolOp) and not ic:
                    out[("bool", ast.dump(c))].append((rel, c.lineno, c.end_lineno, ".".join(q), seg(c))); ic = True
                if isinstance(c, (ast.Assign, ast.AnnAssign)) and isinstance(n, (ast.Module, ast.ClassDef)):
                    for t in (c.targets if isinstance(c, ast.Assign) else [c.target]):
                        if isinstance(t, ast.Name):
                            out[("const", t.id)].append((rel, c.lineno, c.end_lineno, ".".join(qual + [t.id]), seg(c)[:160]))
                            if isinstance(n, ast.Module): vals.setdefault(t.id, set()).add(ast.dump(c.value) if c.value else "")
                walk(c, q, ic)
        walk(tree, [], False)
    return out, vals

o, ov = scan(old); n, nv = scan(new); rows = []
for key, sites in n.items():
    extra = len(sites) - len(o.get(key, []))
    if extra <= 0: continue
    before = collections.Counter((s[0], s[3]) for s in o.get(key, []))
    fresh = []
    for s in sites:
        if before[(s[0], s[3])] > 0: before[(s[0], s[3])] -= 1
        else: fresh.append(s)
    rows += [(key[0],) + s for s in (fresh or sites)[:extra]]
for name, v in nv.items():
    if name in ov and v != ov[name] and len(v) == 1 and len(ov[name]) == 1:
        s = n[("const", name)][0]; rows.append(("value",) + s)
rows.sort(key=lambda r: (r[1], r[2], r[0]))
for i, (k, f, a, b, q, t) in enumerate(rows, 1): print(f"{label}-{i:03d}", k, f, f"{a}-{b}", q or "<module>", t[:300], sep="\t")
print("RESULT", label, dict(collections.Counter(r[0] for r in rows)), "total", len(rows), file=sys.stderr)
