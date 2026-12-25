"""Census of batch D: every def, class, module constant and condition that HEAD has and BASE has not.
usage: python3 -I census.py <base tree> <head tree> <merge-base tree> > census.tsv
BASE (batch d1) and HEAD (batch D) are siblings, so an item the merge base holds is inherited, not added: it is
counted on stderr and left out of the table (d1 removed it; D never touched it).
Names are matched per module and qualified name; a condition by its unparsed text, counted per function
(one that moved with its text is not an addition: `moved` marks a text the base holds anywhere)."""
import ast, collections, pathlib, re, sys
P = "custom_components/heatpump_optimizer"
SUBJ = [("tank/layout", r"combi|two_tank|has_tank|has_dhw|dhw|buffer|valve|coil|layout|store|hydronic"),
        ("zones", r"zone|group|floor|n_z|two_|upper|lower|_tz\b"),
        ("mode", r"mode|on_off|mixed|cycle|legion|away|season|serving|quieten|disinf"),
        ("learned", r"learn|fit|scale|hist|sampl|n_obs"), ("language", r"lang|locale|transl")]

def scan(root):
    out = {}
    for f in sorted(pathlib.Path(root, P).rglob("*.py")):
        rel = str(f.relative_to(pathlib.Path(root, P)))
        t = ast.parse(f.read_text()); rows = []; inside = set()  # a BoolOp inside a counted test is that test's
        for n in ast.walk(t):
            tests = [n.test] if isinstance(n, (ast.If, ast.IfExp, ast.While, ast.Assert)) else n.ifs if isinstance(n, ast.comprehension) else [n] if isinstance(n, ast.BoolOp) else []
            inside |= {id(x) for y in tests for x in ast.walk(y) if x is not n}
        def cond(n):
            if isinstance(n, (ast.If, ast.IfExp, ast.While)): yield n.test, type(n).__name__
            elif isinstance(n, ast.comprehension):
                for i in n.ifs: yield i, "filter"
            elif isinstance(n, ast.Assert): yield n.test, "Assert"
            elif isinstance(n, ast.match_case): yield n.pattern, "case"
            elif isinstance(n, ast.ExceptHandler): yield n, "except"
            elif isinstance(n, ast.BoolOp) and id(n) not in inside: yield n, "bool"
            elif isinstance(n, ast.Call) and ast.unparse(n.func).endswith(("np.where", "np.select")) and n.args: yield n.args[0], "where"
        def walk(n, q):
            for c in ast.iter_child_nodes(n):
                if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    q2 = q + [c.name]
                    kind = "class" if isinstance(c, ast.ClassDef) else "def"
                    rows.append((kind, ".".join(q2), "", c.lineno, (c.end_lineno or c.lineno) - c.lineno + 1))
                    if kind == "def":
                        for a in c.args.posonlyargs + c.args.args + c.args.kwonlyargs: rows.append(("param", ".".join(q2) + "/" + a.arg, "", c.lineno, 1))
                    walk(c, q2); continue
                if not q and isinstance(c, (ast.Assign, ast.AnnAssign)):
                    for tg in (c.targets if isinstance(c, ast.Assign) else [c.target]):
                        if isinstance(tg, ast.Name): rows.append(("const", tg.id, ast.unparse(c.value)[:80] if c.value else "", c.lineno, 1))
                for test, k in cond(c):
                    txt = ("except " + (ast.unparse(test.type) if test.type else "")) if k == "except" else ast.unparse(test)
                    rows.append(("cond:" + k, ".".join(q) or "<module>", txt, test.lineno, 1))
                walk(c, q)
        walk(t, []); out[rel] = rows
    return out

b, h, m0 = scan(sys.argv[1]), scan(sys.argv[2]), scan(sys.argv[3])
inherited = collections.Counter((f, r[0], r[1], r[2]) for f, v in m0.items() for r in v)
bnames = collections.Counter((r[0], r[1].split(".")[-1]) for v in b.values() for r in v if not r[0].startswith("cond"))
btext = collections.Counter(r[2] for v in b.values() for r in v if r[0].startswith("cond"))
out = []; dropped = 0
for m, rows in h.items():
    old = b.get(m, [])
    names = {(r[0], r[1]) for r in old}; vals = {(r[1], r[2]) for r in old if r[0] == "const"}
    left = collections.Counter((r[1], r[2]) for r in old if r[0].startswith("cond"))
    for k, q, t, l, n in rows:
        was = inherited[(m, k, q, t)] > 0; size = len(out)
        if k.startswith("cond"):
            if left[(q, t)]: left[(q, t)] -= 1; continue
            s = ",".join(a for a, rx in SUBJ if re.search(rx, t + " " + (q if len(t) < 25 else ""), re.I)) or "-"
            out.append((k, m, l, q, t.replace("\n", " ").replace("\t", " ")[:200], s, "moved" if btext[t] else "new", n))
        elif k == "param" and (("def", q.split("/")[0]) not in names or (k, q) in names): continue  # a new def's parameters are the def's
        elif (k, q) not in names:
            out.append((k, m, l, q, t.replace("\n", " "), "-", "moved" if bnames[(k, q.split(".")[-1])] else "new", n))
        elif k == "const" and (q, t) not in vals: out.append((k, m, l, q, t.replace("\n", " "), "-", "value", n))
        if was and len(out) > size: out.pop(); dropped += 1
print("kind\tfile\tline\twhere\ttext\tsubject\tstate\tlines")
for r in out: print("\t".join(map(str, r)))
c = collections.Counter((r[0].split(":")[0], r[6]) for r in out)
print("INHERITED from the merge base, left out:", dropped, file=sys.stderr)
print("CENSUS", len(out), dict((f"{a}/{s}", n) for (a, s), n in sorted(c.items())), "on a subject:", sum(r[0].startswith("cond") and r[5] != "-" for r in out), file=sys.stderr)
