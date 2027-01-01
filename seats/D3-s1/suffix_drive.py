#!/usr/bin/env python3
"""D3-s1 round 13, step M5: does one whole check script notice each mutant, forked where it is first reached.

METRIC  killed = mutants with which the script's run ends red (exit status not 0) where the unmutated run
        ends green; lives = it still ends green; unreached = no statement of the script runs the line.
KEY     one verdict per (mutant, script): no stop at a kill by another script.
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/suffix_drive.py SCRIPT INV.json OUT.jsonl [--jobs N] [--only IDS]
        --section ID (a part of its title) drives one R.section alone: the sections it needs run first, and a
        fork ends where the section ends. Its rows read SCRIPT::ID and belong in fork_drive.py's file.
        a second start skips the mutants OUT.jsonl already holds.
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores
HOOKS   the functions of custom_components/heatpump_optimizer/*.py (fork_drive.py:Mutator), in this process and,
        through shim/sitecustomize.py, in the solve worker.
PERTURB the mutant. Null control: at every fork point one child runs the rest with recompiled original code
        (RESULT null_failures=0); mutants forked at a point whose null fails are recorded `nullbad`.

The script's top-level statements are run one by one; a `main()` called from the last one is laid open, its
`return` made the exit it is. A mutant that cannot be put in force in memory reads `disk`.
A check that reads the source as text sees the unmutated file.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, ast, builtins, collections, gc, json, signal, sys, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.abspath("tests")]
from fork_drive import FUT, PKG, ROOT, SHIM, Mutator, swarms, worker_reset
P = "custom_components/heatpump_optimizer/"


class _Exit(ast.NodeTransformer):
    def visit_Return(self, n):
        e = ast.Call(func=ast.Name("SystemExit", ast.Load()), args=[n.value or ast.Constant(0)], keywords=[])
        return ast.fix_missing_locations(ast.copy_location(ast.Raise(exc=e, cause=None), n))
    def visit_FunctionDef(self, n): return n
    visit_AsyncFunctionDef = visit_Lambda = visit_ClassDef = visit_FunctionDef


def steps(script, section=None):
    """(namespace, [code], index of the first driven one, section id)."""
    path = os.path.abspath(script); src = open(path).read(); tree = ast.parse(src)
    flags = FUT if any(isinstance(n, ast.ImportFrom) and n.module == "__future__" for n in tree.body) else 0
    body = list(tree.body); last = body[-1]; lo, sid = 0, None
    if section:
        import case_select
        head, _, spans, _t = case_select.split(src, tree); me = [x for x in spans if section in x.id]; assert len(me) == 1, [x.id for x in me]
        tab = json.load(open("tests/case_closures.json"))["scripts"][script]["spans"]; sid = me[0].id; keep, todo = set(), [sid]
        while todo:
            u = todo.pop()
            if u not in keep: keep.add(u); todo += tab[u].get("needs", [])
        k = [x.id for x in spans].index(sid); body = list(head) + [n for x in spans[:k] if x.id in keep for n in x.stmts]
        lo = len(body); body += me[0].stmts
    m = next((n for n in body if isinstance(n, ast.FunctionDef) and n.name == "main"), None)
    plain = m and not (m.args.args or m.args.posonlyargs or m.args.vararg or m.args.kwonlyargs) and not m.decorator_list
    calls = [c for c in ast.walk(last) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "main"]
    if not section and plain and isinstance(last, ast.If) and len(last.body) == 1 and calls and not calls[0].args:
        body = body[:-1] + [_Exit().visit(n) for n in m.body if not isinstance(n, (ast.Global,))]
    mod = types.ModuleType("__main__"); mod.__file__, mod.__builtins__ = path, builtins
    sys.argv[:] = [path]; sys.path[0] = os.path.dirname(path); sys.modules["__main__"] = mod
    return mod.__dict__, [compile(ast.fix_missing_locations(ast.Module([n], [])), path, "exec", flags=flags, dont_inherit=True) for n in body], lo, sid


def code_of(e):
    return e.code if isinstance(e.code, int) else 0 if e.code is None else 1


def quiet(log=os.devnull):
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC); os.dup2(fd, 1); os.dup2(fd, 2)


def trace(script, out, section):
    """In a child: per statement its seconds and package lines; the run's own exit status last."""
    wf = out + ".worker"; open(wf, "w").close(); worker_reset(trace=wf)
    ns, st, lo, _sid = steps(script, section); mon, hit, rep, rc = sys.monitoring, set(), [], 0
    mon.use_tool_id(3, "d3s1")
    def on(code, line):
        f = os.path.realpath(code.co_filename)
        if f.startswith(PKG): hit.add(f"{f[len(PKG):]}:{line}")
        return mon.DISABLE
    mon.register_callback(3, mon.events.LINE, on); mon.set_events(3, mon.events.LINE)
    pos = 0
    for k, c in enumerate(st):
        if k and k == lo: mon.restart_events(); worker_reset(trace=wf)  # a line the prelude ran counts again
        hit.clear(); t = time.perf_counter(); stop = False
        try: exec(c, ns)
        except SystemExit as e: rc, stop = code_of(e), True
        except BaseException as e: rc, stop = f"{type(e).__name__}: {e}"[:200], True
        sec = time.perf_counter() - t
        with open(wf) as f: f.seek(pos); w = {l.strip() for l in f if l.count(":") == 1}; pos = f.tell()
        rep.append([sec, sorted(hit | w)])
        if stop: break
    json.dump({"rc": rc, "steps": rep}, open(out, "w")); os._exit(0)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("inv"); ap.add_argument("out")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--only"); ap.add_argument("--at-import", action="store_true"); ap.add_argument("--section"); a = ap.parse_args()
    inv = json.load(open(a.inv)); mu = Mutator(); name = os.path.basename(a.script)[:-3]; rf = a.out + (".sec-" + "".join(c for c in a.section if c.isalnum())[:40] if a.section else "") + ".reach.json"
    if not os.path.exists(rf):
        sys.stdout.flush(); pid = os.fork()
        if not pid:
            os.setsid(); quiet(a.out + ".trace.log"); trace(a.script, rf, a.section)
        os.waitpid(pid, 0)
    rep = json.load(open(rf)); print(f"RESULT baseline_rc_{name}={rep['rc']}", flush=True)
    if rep["rc"] != 0: sys.exit("the script is red unmutated: not driven")
    ns, st, lo, sid = steps(a.script, a.section); uu = a.script + (f"::{sid}" if sid else "")
    first = {}
    for k, (_s, ls) in enumerate(rep["steps"]):
        for l in ls if k >= lo else (): first.setdefault(l, k)
    out = open(a.out, "a", buffering=1); ofd = out.fileno()
    did = {q["i"] for q in map(json.loads, open(a.out)) if q["i"] is not None and q["u"] == uu and not (q["v"] == "crash" or a.at_import and q["v"] == "disk")}
    want = None if not a.only else {int(x) for x in open(a.only).read().replace(",", " ").split()}
    plan = collections.defaultdict(list); rest = [0.0]
    for s, _l in reversed(rep["steps"]): rest.append(rest[-1] + s)
    rest.reverse()
    def rec(**k): os.write(ofd, (json.dumps(dict(u=uu, **k)) + "\n").encode())
    early = set()
    for i, s in enumerate(inv):
        if i in did or (want is not None and i not in want): continue
        b = s["file"][len(P):]
        if not sid and a.at_import or not sid and mu.codes(s["file"], s["line"], s["new"])[0] is None:  # module-level: force it as the module loads
            ks = [k for l, k in first.items() if l.startswith(b + ":")]
            if ks: plan[min(ks)].append(i); early.add(i)
            elif not sid: rec(i=i, v="unreached")
            continue
        ks = [first[l] for l in {f"{b}:{x}" for x in mu.stmt_lines(s["file"], s["line"])} | mu.users(s["file"], s["line"]) if l in first]
        if ks: plan[min(ks)].append(i)
        elif not sid: rec(i=i, v="unreached")
    run, bad, n = {}, set(), 0; live = {}
    def child(k, i):
        os.setsid(); signal.signal(signal.SIGTERM, signal.SIG_DFL); quiet(); gc.freeze()
        s = inv[i] if i >= 0 else inv[-i - 1]
        worker_reset(s if i >= 0 else None); full = os.path.join(ROOT, s["file"]); why = None
        if (i if i >= 0 else -i - 1) in early:
            if any(os.path.realpath(getattr(m, "__file__", None) or "/") == full for m in list(sys.modules.values())): why = "loaded"
            elif i >= 0: exec(open(os.path.join(SHIM, "sitecustomize.py")).read(), {})
        else: why = mu.apply(s["file"], s["line"], s["new"] if i >= 0 else None, live)
        if why and i >= 0: rec(i=i, v="disk", why=why); os._exit(4)
        R = ns.get("R"); by = [None]; rc = 0
        if R is not None and hasattr(R, "check"):
            base = R.check
            def check(nm, cond, detail="", *x, **y):
                if not cond: rec(i=i, v="killed", by=str(nm)[:160], k=k); os._exit(3)
                return base(nm, cond, detail, *x, **y)
            R.check = check
        try:
            for c in st[k:]: exec(c, ns)
        except SystemExit as e: rc = code_of(e)
        except BaseException as e: rc = 1; by = [f"raise {type(e).__name__}: {e}"[:160]]
        rec(i=i, v="killed" if rc else "lives", by=by[0] or (f"exit {rc}" if rc else None), k=k); os._exit(3 if rc else 0)
    def reap(block):
        while run:
            done = False; big = swarms(run)
            for pid in list(run):
                k, i, dl = run[pid]; p, x = os.waitpid(pid, os.WNOHANG)
                if p:
                    try: os.killpg(pid, signal.SIGKILL)  # what the fork started and left
                    except (ProcessLookupError, PermissionError): pass
                    done = True; del run[pid]; rc = os.waitstatus_to_exitcode(x)
                    if i < 0 and rc != 0: bad.add(k); rec(i=None, v="nullbad", k=k)
                    elif rc not in (0, 3, 4): rec(i=i, v="crash", why=str(rc), k=k)
                elif time.time() > dl or pid in big:
                    try: os.killpg(pid, signal.SIGKILL)
                    except ProcessLookupError: pass
                    os.waitpid(pid, 0); del run[pid]; done = True; rec(i=i if i >= 0 else None, v="timeout" if i >= 0 else "nullbad", why="processes" if pid in big else "time", k=k)
                    if i < 0: bad.add(k)
            if done or not block: return
            time.sleep(0.003)
    for k, c in enumerate(st):
        if plan.get(k):
            sys.stdout.flush(); sys.stderr.flush(); gc.collect(); live.clear(); live.update(mu.live())
            for i in [-plan[k][0] - 1, *plan[k]]:
                while len(run) >= a.jobs: reap(True)
                pid = os.fork()
                if not pid:
                    try: child(k, i)
                    finally: os._exit(9)
                n += 1; run[pid] = (k, i, time.time() + max(90.0, 10 * rest[k]))
        if k >= max(plan, default=-1): break
        so = os.dup(1); quiet(a.out + ".parent.log")
        try: exec(c, ns)
        finally: sys.stdout.flush(); os.dup2(so, 1); os.close(so)
    while run: reap(True)
    print(f"RESULT forks_{name}={n} runs"); print(f"RESULT null_failures_{name}={len(bad)} fork points {sorted(bad)}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}", flush=True)
    os._exit(0)


if __name__ == "__main__":
    main()
