"""D11-s4-05, D11-s5-01, D11-s5-02, own harness. Run from the s5 worktree root: PYTHONPATH=tests/hastub python3 ~/verify-D11-2/v_mut.py OUT.jsonl
Own enumerator (Python ast only, no shell), own sample (seed 1313), live mutants; never reads the finders' tables.
Metric: share of sampled sites whose neutering leaves `<tool> --self-test` at exit 0.
 ALL  (s4-05): `raise` and `return <nonzero>` outside self-test functions in tools/audit/seat/[a-o]*.py
 EXIT (s5-01): nonzero or conditional-nonzero `return` in main/run of [p-z]*.py
 READ (s5-02): `raise` inside an except handler or under an `if` whose test names returncode/rc, [p-z]*.py
Universe limit: tools whose unedited self-test is green within 15 s. Null: the same tool with one comment line added must stay green."""
import ast, json, os, pathlib, queue, random, re, sys, tempfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
N = dict(ALL=40, EXIT=30, READ=30); TEST = re.compile(r"self_?test|^_?t_|^test|^case\d|^check_|^_case|^_st_|^chk|fixture", re.I); JOBS = 3
def nz(n): return isinstance(n, ast.Constant) and type(n.value) is int and n.value != 0 or isinstance(n, ast.IfExp) and (nz(n.body) or nz(n.orelse))
def enum(f):
    out = []
    def go(node, fn, rd):
        for c in ast.iter_child_nodes(node):
            F, R = fn, rd
            if isinstance(c, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                if TEST.search(c.name): continue
                F, R = c.name, False
            if isinstance(c, ast.ExceptHandler): R = True
            if isinstance(c, ast.If) and re.search(r"returncode|\brc\b", ast.unparse(c.test)): R = True
            if isinstance(c, ast.Raise) and c.exc is not None: out.append((c, "raise", F, R))
            if isinstance(c, ast.Return) and c.value is not None and nz(c.value): out.append((c, "return", F, R))
            go(c, F, R)
    go(ast.parse((ROOT / f).read_text()), "", False); return [(f, c.lineno, c.col_offset, c.end_lineno, c.end_col_offset, k, F, R) for c, k, F, R in out]
def mutate(src, s):
    L = src.encode().split(b"\n"); _, a, b, c, d, k, *_ = s; new = b"pass" if k == "raise" else b"return 0"
    return b"\n".join(L[:a-1] + [L[a-1][:b] + new + L[c-1][d:]] + [b""] * (c - a) + L[c:]).decode()
fs = [f for f in git(ROOT, "ls-files", SEAT).split("\n") if re.fullmatch(SEAT + r"/[a-z]\w*\.py", f) and "selftest" not in f and "--self-test" in (ROOT / f).read_text()]
out = open(sys.argv[1], "w"); lock = threading.Lock(); tmp = tempfile.mkdtemp(prefix="vmut-"); C = [clone(f"{tmp}/c{i}") for i in range(JOBS)]
def pool(items, fn):
    q = queue.Queue(); [q.put(x) for x in items]; res = []
    def w(c):
        while True:
            try: x = q.get_nowait()
            except queue.Empty: return
            r = fn(c, x)
            with lock: res.append(r); out.write(json.dumps(r) + "\n"); out.flush()
    T = [threading.Thread(target=w, args=(c,)) for c in C]; [t.start() for t in T]; [t.join() for t in T]; return res
def drive(c, f, s, lim):
    p = c / f; src = p.read_text()
    try: p.write_text(s); return run([PY, f, "--self-test"], c, lim)
    finally: p.write_text(src); git(c, "reset", "-q", "--hard", SHA)
def null(c, f):
    t = time.time(); rc, o = drive(c, f, (ROOT / f).read_text() + "\n# null edit\n", 15); return dict(k="null", f=f, rc=rc, s=round(time.time() - t, 1), tail="" if rc == 0 else o[-150:])
nl = pool(fs, null); ok = {r["f"]: r["s"] for r in nl if r["rc"] == 0}
E = [s for f in ok for s in enum(f)]; b = lambda s: pathlib.Path(s[0]).name[0]
U = dict(ALL=[s for s in E if b(s) <= "o"], EXIT=[s for s in E if b(s) >= "p" and s[5] == "return" and s[6] in ("main", "run")], READ=[s for s in E if b(s) >= "p" and s[5] == "raise" and s[7]])
rnd = random.Random(1313); jobs = [(g, s) for g in U for s in rnd.sample(sorted(U[g]), min(N[g], len(U[g])))]; rnd.shuffle(jobs)
def mut(c, x):
    g, s = x; rc, o = drive(c, s[0], mutate((ROOT / s[0]).read_text(), s), 4 * ok[s[0]] + 15)
    return dict(k=g, f=s[0], line=s[1], fn=s[6], rc=rc, text=(ROOT / s[0]).read_text().split("\n")[s[1]-1].strip()[:110])
R = pool(jobs, mut); ts = {p.name: p.read_text() for p in (ROOT / "tests").glob("*.py")}
print("self-testing py tools", len(fs), "null green within 15 s", len(ok), "| left out:", [(pathlib.Path(r["f"]).name, r["rc"]) for r in nl if r["rc"] != 0])
for g in U:
    r = [x for x in R if x["k"] == g]; v = [x for x in r if x["rc"] == 0]; by = {}
    for x in v: by[x["f"]] = by.get(x["f"], 0) + 1
    tst = sum(any(re.search(rf"\b{pathlib.Path(x['f']).stem}\b", t) for n, t in ts.items() if n != "closure.py") for x in v)
    wf = max(by, key=by.get) if by else ""; r2 = [x for x in r if x["f"] != wf]
    print(f"RESULT {g}_survived={len(v)} of {len(r)} (universe {len(U[g])} in {len({s[0] for s in U[g]})} tools; worst tool dropped {sum(x['rc'] == 0 for x in r2)} of {len(r2)}; timeouts {sum(x['rc'] == 'TIMEOUT' for x in r)}; survivors whose tool any tests/*.py names {tst})")
    for x in v: print("  SURVIVES", g, pathlib.Path(x["f"]).name, x["line"], x["fn"], "|", x["text"])
tail()
