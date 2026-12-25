"""Census by syntax tree: python3 census.py <old> <new> <file...> (run in the repository) -> TSV on stdout.
Kinds: def, class, const (module), field (class body), param (added to an existing def), cond (test of if/elif/while/
ternary/comprehension filter/assert, multiset difference per enclosing def)."""
import ast, collections, re, subprocess, sys
def src(ref, f):
    r = subprocess.run(["git", "show", f"{ref}:{f}"], capture_output=True, text=True); return r.stdout if r.returncode == 0 else ""
def walk(text):
    items, conds, params = {}, collections.defaultdict(list), {}
    def body(node, q, cls):
        for ch in ast.iter_child_nodes(node): visit(ch, q, cls)
    def visit(n, q, cls):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = f"{q}.{n.name}" if q else n.name
            k = "class" if isinstance(n, ast.ClassDef) else "def"
            items.setdefault((k, name), n.lineno)
            if k == "def":
                a = n.args; params.setdefault(name, {x.arg: n.lineno for x in a.posonlyargs + a.args + a.kwonlyargs})
            return body(n, name, k == "class")
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and (not q or cls):
            for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
              for t in t.elts if isinstance(t, ast.Tuple) else [t]:
                if isinstance(t, ast.Name): items.setdefault(("field" if q else "const", f"{q}.{t.id}" if q else t.id), n.lineno)
        for t in ([n.test] if isinstance(n, (ast.If, ast.IfExp, ast.While, ast.Assert)) else n.ifs if isinstance(n, ast.comprehension) else []):
            conds[q].append((ast.unparse(t), t.lineno))
        body(n, q, cls)
    body(ast.parse(text), "", False)
    return items, conds, params
AX = [("layout/zone", r"zone|upper|lower_floor|area_ratio|valve|two_tank|buffer|slab"), ("tank/dhw", r"dhw|tank|legionella|beside"),
      ("mode/kind", r"\bkind\b|mode|phase|KIND_|PHASE_|enabled|clamped"), ("learned state", r"learn|sample|measured|metered|drift|held|probe|ceiling|floor|rows|issued|quiet|stored|raw\b"),
      ("sign/price", r"price|export|surplus|cost")]
def axis(t): return ",".join(a for a, r in AX if re.search(r, t)) or "other"
old, new, files = sys.argv[1], sys.argv[2], sys.argv[3:]; tot = collections.Counter(); n = 0
print("id\tfile\tline\tkind\tscope\titem\taxis")
for f in files:
    a, b = walk(src(old, f)), walk(src(new, f)); short = f.rsplit("/", 1)[1]; out = []
    for (k, name), ln in b[0].items():
        if (k, name) not in a[0]: out.append((ln, k, name.rpartition(".")[0], name, axis(name)))
    for fn, ps in b[2].items():
        if fn in a[2]: out += [(ln, "param", fn, p, axis(p)) for p, ln in ps.items() if p not in a[2][fn]]
    for q, cs in b[1].items():
        left = collections.Counter(t for t, _ in a[1].get(q, []))
        for t, ln in cs:
            if left[t]: left[t] -= 1
            else: out.append((ln, "cond", q, t, axis(t)))
    for ln, k, q, name, ax in sorted(out):
        n += 1; tot[short, k] += 1; tot["ALL", k] += 1; print(f"{n}\t{short}\t{ln}\t{k}\t{q}\t{' '.join(name.split())}\t{ax}")
print(f"RESULT census total={n}", *(f"{a}:{k}={v}" for (a, k), v in sorted(tot.items())), file=sys.stderr)
