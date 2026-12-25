"""census.py <repo> <A> <B>: syntax-tree census of what part A2 added or widened between A and B.
An item is new when its dump (docstrings and positions dropped) is not in ANY product file at A, counted as a multiset, so a moved
def, constant or condition is not an addition. kinds: class, def (new name), def~ (name was there, body changed; listed with NC
new-condition count, not an item by itself), const, param (a new parameter with a default), cond (every new test: if, while, ternary, comprehension if,
and each operand of a new and/or used as a value), except (new handler)."""
import ast, collections, subprocess, sys
repo, A, B = sys.argv[1:4]
P = "custom_components/heatpump_optimizer/"
FILES = "thermal_model valve_store zone_physics zone_groups zone_learning heat_energy heat_curve topology process_plant wood_fuel away".split()
def sh(*a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout
def strip(t):
    for n in ast.walk(t):
        b = getattr(n, "body", None)
        if isinstance(b, list) and b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
            n.body = b[1:] or [ast.Pass()]
    return t
def items(src):
    out = []
    def visit(n, q):
        for c in ast.iter_child_nodes(n):
            qq = q
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                qq = q + [c.name]
                kind = "class" if isinstance(c, ast.ClassDef) else "def"
                out.append((kind, ".".join(qq), c.name, ast.unparse(c), c))
                if kind == "def":
                    a = c.args; pos = a.posonlyargs + a.args
                    dd = list(zip(pos[len(pos)-len(a.defaults):], a.defaults)) + [(k, d) for k, d in zip(a.kwonlyargs, a.kw_defaults) if d]
                    for k, d in dd: out.append(("param", ".".join(qq), f"{c.name}({k.arg})", f"{c.name}({k.arg}={ast.unparse(d)})", k))
            tests = []
            if isinstance(c, (ast.If, ast.While, ast.IfExp)): tests = [c.test]
            elif isinstance(c, ast.comprehension): tests = c.ifs
            elif isinstance(c, ast.BoolOp) and not isinstance(n, (ast.If, ast.While, ast.IfExp, ast.comprehension, ast.BoolOp, ast.UnaryOp)): tests = [c]
            elif isinstance(c, ast.ExceptHandler): out.append(("except", ".".join(q), "", "except " + (ast.unparse(c.type) if c.type else ""), c))
            for t in tests: out.append(("cond", ".".join(q), ast.unparse(t), ast.unparse(t), t))
            if not q and isinstance(c, (ast.Assign, ast.AnnAssign)):
                ts = c.targets if isinstance(c, ast.Assign) else [c.target]
                out.append(("const", "", ",".join(ast.unparse(t) for t in ts), ast.unparse(c), c))
            visit(c, qq)
    visit(strip(ast.parse(src)), [])
    return out
old = collections.Counter(); names = set(); oldconst = set()
for f in sh("ls-tree", "-r", "--name-only", A, P).split():
    if f.endswith(".py"):
        for k, q, n, d, _ in items(sh("show", f"{A}:{f}")):
            old[(k, d)] += 1
            if k in ("def", "class"): names.add((k, f, q))
            if k == "const": oldconst.add((f, n))
rows = []; tot = collections.Counter()
for m in FILES:
    f = P + m + ".py"
    for k, q, n, d, node in items(sh("show", f"{B}:{f}")):
        if old[(k, d)] > 0: old[(k, d)] -= 1; continue
        kk = k
        if k in ("def", "class") and (k, f, q) in names: kk = k + "~"
        if k == "const" and (f, n) in oldconst: kk = "const~"
        size = (node.end_lineno - node.lineno + 1) if hasattr(node, "end_lineno") else 1
        rows.append((m, node.lineno, kk, q, n if k in ("cond", "param", "const") else "", size, d if k in ("const", "except") else "")); tot[(m, kk)] += 1
for r in rows: print("\t".join(str(x).replace("\t", " ").replace("\n", " ")[:260] for x in r))
kinds = sorted({k for _, k in tot})
print("#", "file", *kinds, sep="\t", file=sys.stderr)
for m in FILES + ["ALL"]: print("#", m, *[sum(v for (a, k), v in tot.items() if k == kk and m in (a, "ALL")) for kk in kinds], sep="\t", file=sys.stderr)
print("CENSUS items", sum(v for (a, k), v in tot.items() if not k.startswith(("def~", "class~"))), "changed bodies", sum(v for (a, k), v in tot.items() if k in ("def~", "class~")), file=sys.stderr)
