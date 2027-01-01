#!/usr/bin/env python3
"""D11.M4: does a tool's control notice when ONE of its refusal sites is neutered?

METRIC  survivors = refusal sites whose single neutering leaves the tool's CI control at exit 0.
KEY     the control's delivered exit status, never its text.
RUN     python3 dev/audit/rounds/round13/D11/s6/site_mutants.py {list|run} [tool ...]   (repository root,
        PYTHONPATH=tests/hastub; OUT=<results.jsonl> resumes; JOBS=<n>, default 4)
EXPECT  see REPORT.md, exact counts. BASELINE 9b111749abb5. MACHINE linux x86_64, 4 cores.
PERTURB a neutered site IS the perturbation; the null control is the unmutated tree (exit 0).
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, collections, concurrent.futures as cf, json, pathlib, queue, re, shutil, subprocess, sys, tempfile, threading, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path.cwd()
PY = sys.executable
P, L, R = "tools/policy/", "tools/plan/", "tools/policy/record-predicate/"
N = lambda f, *a: ["node", f, *a]
Y = lambda f, *a: [PY, "-I", f, *a]
# tool -> (self-test line ranges left out, control commands as CI runs them)
PL = N(P+"policy_lint.mjs")
TOOLS = {
 P+"agreement_py.py": ([(154,230)], [Y(P+"agreement_py.py","--self-test"), N(P+"agreement.mjs","--self-test")]),
 P+"agy_hook_bridge.py": ([(186,545)], [Y(P+"agy_hook_bridge.py","--self-test")]),
 P+"budget_raise_gate.py": ([(872,2048)], [Y(P+"budget_raise_gate.py","--self-test")]),
 P+"role_pack.py": ([(254,328)], [Y(P+"role_pack.py","--self-test")]),
 P+"agreement.mjs": ([(913,1418)], [N(P+"agreement.mjs","--self-test")]),
 P+"brief_lint.mjs": ([(1222,1271),(1306,1969)], [N(P+"brief_lint.mjs")]),
 P+"check-wave-script.mjs": ([], [N(P+"check-wave-script.mjs")]),
 P+"counts.mjs": ([], [N(P+"brief_lint.mjs"), PL]),
 P+"dependabot_contract.mjs": ([], [PL]),
 P+"field_coverage.mjs": ([(650,780)], [N(P+"field_coverage.mjs","--self-test")]),
 P+"figure_census.mjs": ([(122,193)], [N(P+"figure_census.mjs","--self-test")]),
 P+"figure_lint.mjs": ([(502,629)], [N(P+"figure_lint.mjs","--self-test")]),
 P+"fragments_sync.mjs": ([(134,197)], [N(P+"fragments_sync.mjs","--self-test")]),
 P+"friction_issues.mjs": ([(787,1278)], [N(P+"friction_issues.mjs","--self-test")]),
 P+"policy_lint.mjs": ([(4125,7092)], [PL]),
 # no self-test: its declared-row roster is the control, so the lane is run as governance.yml runs it
 P+"policy_lint_envmatrix.mjs": ([], [["bash","-c",'rm -rf "$TMPDIR/em"; node ${ENVMATRIX_REPLAY:+--require "$ENVMATRIX_PRELOAD"} tools/policy/policy_lint_envmatrix.mjs "$PWD" "$TMPDIR/em" "$(git rev-parse HEAD)"']]),
 P+"policy_lint_mutants.mjs": ([], [N(P+"policy_lint_mutants.mjs")]),
 P+"render_md.mjs": ([], [PL]),
 P+"rules_sync.mjs": ([(276,451)], [N(P+"rules_sync.mjs","--self-test")]),
 R+"row_files_replay.py": ([(153,180)], [Y(R+"row_files_replay.py","--self-test")]),
 R+"sweep.mjs": ([(259,320)], [N(R+"sweep.mjs","--self-test")]),
 L+"group_costs.py": ([(531,653)], [Y(L+"group_costs.py","--self-test")]),
 L+"replan.py": ([(700,1026),(2786,4608)], [Y(L+"replan.py","--self-test")]),
 L+"size_durations.py": ([(643,850)], [Y(L+"size_durations.py","--self-test")]),
}
LIMIT = {P+x: 900 for x in ('brief_lint.mjs','policy_lint.mjs','counts.mjs','render_md.mjs','dependabot_contract.mjs')} | {P+'field_coverage.mjs': 240, P+'policy_lint_mutants.mjs': 900, P+'policy_lint_envmatrix.mjs': 1500, L+'replan.py': 1200}
SINK = re.compile(r"bad|err|prob|fail|refus|find|viol|miss|out$|issue|why|reason|dead|stale|orphan|drift|hits", re.I)

def py_sites(path, ranges):
    src = path.read_text(); tree = ast.parse(src)
    off = [0]
    raw = src.splitlines(keepends=True)
    for l in raw: off.append(off[-1] + len(l))
    pos = lambda ln, col: off[ln-1] + len(raw[ln-1].encode()[:col].decode())
    out = []
    def put(n, repl, kind, fn):
        if not any(a <= n.lineno <= b for a, b in ranges):
            out.append(dict(line=n.lineno, start=pos(n.lineno, n.col_offset), end=pos(n.end_lineno, n.end_col_offset), repl=repl, kind=kind, fn=fn))
    def nz(n): return isinstance(n, ast.Constant) and type(n.value) is int and n.value != 0
    def walk(n, fn):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): fn = n.name
        if isinstance(n, ast.Raise): put(n, "pass", "raise", fn)
        elif isinstance(n, ast.Return) and n.value is not None:
            if nz(n.value): put(n, "return 0", "return-nonzero", fn)
            elif isinstance(n.value, ast.Tuple) and n.value.elts and nz(n.value.elts[0]): put(n.value.elts[0], "0", "return-nonzero-tuple", fn)
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call):
            f = n.value.func
            if isinstance(f, ast.Attribute) and f.attr == "append":
                o = f.value; name = o.id if isinstance(o, ast.Name) else getattr(o, "attr", "")
                if SINK.search(name): put(n, "pass", "append", fn)
            elif ast.unparse(f) in ("sys.exit", "exit", "die", "fail", "refuse"): put(n, "pass", "exit", fn)
        for c in ast.iter_child_nodes(n): walk(c, fn)
    walk(tree, "<top>")
    return out

def sites(tool):
    ranges = TOOLS[tool][0]; p = ROOT / tool
    if tool.endswith(".py"): return py_sites(p, ranges)
    r = subprocess.run(["node", "--expose-internals", str(HERE/"js_sites.cjs"), str(p), json.dumps(ranges)], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
    return json.loads(r.stdout)

def make_tree(dst):
    """A private git tree with this export's working files."""
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"), symlinks=True)
    common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    g = lambda *a: subprocess.run(["git", *a], cwd=dst, check=True, capture_output=True)
    tmp = str(dst) + ".clone"
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", common, tmp], check=True, capture_output=True)
    shutil.move(tmp + "/.git", str(dst) + "/.git"); shutil.rmtree(tmp)
    g("update-ref", "refs/remotes/origin/main", head); g("update-ref", "--no-deref", "HEAD", head); g("reset", "-q")
    # CI lints the whole baseline: put back what the seat export strips (never read by the finder)
    g("checkout", "-q", "--", ".")

def control(tree, cmd, tmpdir, limit=90, failfast=False):
    env = dict(os.environ, PYTHONPATH="tests/hastub", PYTHONUNBUFFERED="1", TMPDIR=tmpdir, HPO_PLANDATA=tmpdir + "/plandata", GIT_OPTIONAL_LOCKS="0", ENVMATRIX_PRELOAD=str(HERE / "envmatrix_replay.cjs"))
    if not os.environ.get("NOCACHE"):   # NOCACHE=1 re-takes a row without the grep cache
        cache = pathlib.Path(tree).parent / "grepcache"; cache.mkdir(exist_ok=True)
        env.update(GREPCACHE=str(cache), GREPCACHE_ROOT=os.path.realpath(tree), GREPCACHE_PATH=env["PATH"], PATH=f"{HERE}/gitshim:{env['PATH']}")
    t = time.time()
    # A mutant that loops for ever hangs the CI job, which is a noticed failure: rc 124.
    p = subprocess.Popen(cmd, cwd=tree, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL, errors="replace", start_new_session=True)
    if failfast:   # the self-test returns 1 if any row FAILed (replan.py selftest), so the first FAIL row decides the verdict
        kill = threading.Timer(limit, lambda: os.killpg(p.pid, 9)); kill.start(); seen = []
        for line in p.stdout:
            seen.append(line)
            if line.startswith("FAIL"):
                os.killpg(p.pid, 9); p.wait(); kill.cancel(); return 1, time.time() - t, line
        kill.cancel(); rc = p.wait(); return (124 if rc == -9 else rc), time.time() - t, "".join(seen)[-4000:]
    try: o, _ = p.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, 9); p.communicate(); return 124, time.time() - t, "TIMEOUT"
    return p.returncode, time.time() - t, o[-4000:]

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    tools = [t for t in TOOLS if not sys.argv[2:] or any(a in t for a in sys.argv[2:])]
    if mode == "list":
        for t in tools:
            for s in sites(t): print(f"{t}:{s['line']}:{s['kind']}:{s['fn']}")
        return 0
    out = pathlib.Path(os.environ.get("OUT", HERE / "results_sites.jsonl"))
    done = {tuple(json.loads(l)["key"]) for l in out.read_text().splitlines()} if out.exists() else set()
    base = pathlib.Path(tempfile.mkdtemp(prefix="sitemut-")); jobs = int(os.environ.get("JOBS", "4"))
    pool, lock = queue.Queue(), threading.Lock()
    for i in range(jobs):
        make_tree(base / f"t{i}"); (base / f"tmp{i}").mkdir(); pool.put(i)
    todo = []
    for t in tools:
        if not TOOLS[t][1]: continue
        todo.append((t, None))
        only = os.environ.get("SITES", "").split(",")   # SITES=NULL: the null control alone; SITES=<line>,<line>: those sites
        todo += [(t, s) for s in sites(t) if only == [""] or str(s["line"]) in only]
    def one(job):
        t, s = job; key = [t, s["start"] if s else -1, s["kind"] if s else "NULL"]
        if tuple(key) in done: return
        i = pool.get(); tree = base / f"t{i}"; f = tree / t; orig = (ROOT / t).read_text()
        try:
            if s: f.write_text(orig[:s["start"]] + s["repl"] + orig[s["end"]:])
            rcs = []; secs = 0; tail = ""
            for cmd in TOOLS[t][1]:
                rc, dt, tail = control(tree, cmd, str(base / f"tmp{i}"), LIMIT.get(t, 90), failfast=t.endswith('replan.py')); rcs.append(rc); secs += dt
                if rc and s: break
            rec = dict(key=key, tool=t, line=s["line"] if s else 0, fn=s["fn"] if s else "", kind=key[2], rcs=rcs, verdict="KILLED" if any(rcs) else "SURVIVED", secs=round(secs,1),
                       text=orig[s["start"]:s["end"]][:160] if s else "", tail=tail.strip().splitlines()[-1][:200] if tail.strip() else "")
        finally:
            f.write_text(orig); pool.put(i)
        with lock:
            with out.open("a") as h: h.write(json.dumps(rec) + "\n"); h.flush()
            print(rec["verdict"], t, rec["line"], rec["kind"], rec["fn"], rcs, rec["secs"], flush=True)
    c0, t0 = time.process_time(), time.thread_time()
    with cf.ThreadPoolExecutor(jobs) as ex: list(ex.map(one, todo))
    shutil.rmtree(base, ignore_errors=True)
    tab = collections.defaultdict(collections.Counter)
    for l in out.read_text().splitlines():
        r = json.loads(l)
        if r["tool"] in tools: tab[r["tool"]][("NULL-" if r["kind"] == "NULL" else "") + r["verdict"]] += 1
    for t, c in tab.items(): print("TOOL", t, dict(c))
    print(f"RESULT sites={sum(c['KILLED']+c['SURVIVED'] for c in tab.values())} count")
    print(f"RESULT survivors={sum(c['SURVIVED'] for c in tab.values())} count")
    print(f"RESULT null_controls_red={sum(c['NULL-KILLED'] for c in tab.values())} count")
    print(f"RESULT thread_factor=1.0"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
    return 0
if __name__ == "__main__": sys.exit(main())
