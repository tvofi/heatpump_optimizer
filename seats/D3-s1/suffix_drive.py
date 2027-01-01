#!/usr/bin/env python3
"""D3-s1 round 13, step M5: does one whole check script notice each mutant, forked where it is first reached.

METRIC  killed = mutants with which the script's run ends red (exit status not 0) where the unmutated run
        ends green; lives = it still ends green; unreached = no statement of the script runs the line.
KEY     one verdict per (mutant, script): no stop at a kill by another script.
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/suffix_drive.py SCRIPT INV.json OUT.jsonl [--jobs N] [--only IDS]
        --section ID (a part of its title) drives one R.section alone: the sections it needs run first, and a
        fork ends where the section ends. Its rows read SCRIPT::ID and belong in fork_drive.py's file.
        --group N puts up to N mutants, each of another function, in force together: a green fork reads `lives`
        for all of them (rows carry g), a red one is halved until the single mutant that fails is found. One
        mutant can hide another in a group, so a candidate is confirmed on its own (disk_confirm.py).
        --reach FILE (fork_drive.py trace) names what the section reaches: every group forks at its start.
        --each-section (with --group and --reach) walks the whole script, every group forked at a section's start
        and ended at its end (--pairs JSON {section: {ids, until}}: only these, a fork ending green once the
        checks named in `until`, those that went red on disk for the whole group, have all passed); --done FILES: cells and kills other drives already hold are not driven again.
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
        head, _, spans, _t = case_select.split(src, tree); me = [x for x in spans if x.id == section] or [x for x in spans if section in x.id]; assert len(me) == 1, [x.id for x in me]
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


def drain(k, end, ids, sec, a, inv, mu, ns, st, live, rec, until=None):
    """Group testing at one fork point, statements k to end: returns (forks, whether the null control held)."""
    bad = set()
    def where(i):
        s = inv[i]; f, top = mu.file(s["file"]); n = next((n for a_, b_, n in top if a_ <= s["line"] <= b_), None)
        if isinstance(n, ast.ClassDef): n = next((m for m in n.body if m.lineno <= s["line"] <= m.end_lineno), n)
        return s["file"], getattr(n, "lineno", 0)
    def groups(ids):
        gs = []
        for i in ids:
            g = next((g for g in gs if len(g) < a.group and where(i) not in {where(x) for x in g}), None)
            g.append(i) if g else gs.append([i])
        return gs
    def child_group(k, g):
        os.setsid(); signal.signal(signal.SIGTERM, signal.SIG_DFL); quiet(); gc.freeze(); on, left = [], {n[:60] for n in until or ()}
        for i in g:
            s = inv[i if i >= 0 else -i - 1]
            why = mu.apply(s["file"], s["line"], s["new"] if i >= 0 else None, live)
            if why and i >= 0: rec(i=i, v="disk", why=why)
            else: on.append(i)
        if not on: os._exit(4)
        worker_reset([inv[i] for i in on if i >= 0] or None); R = ns["R"]; base = R.check
        def red(by):
            if len(on) == 1: rec(i=on[0], v="killed", by=by[:160], k=k)
            os._exit(3)
        def check(nm, cond, detail="", *x, **y):
            if not cond: red(str(nm))
            if on[0] >= 0 and until:
                left.discard(str(nm)[:60])
                if not left: [rec(i=i, v="lives", k=k, until=True) for i in on]; os._exit(0)
            return base(nm, cond, detail, *x, **y)
        R.check = check
        try:
            for c in st[k:end]: exec(c, ns)
        except BaseException as e: red(f"raise {type(e).__name__}: {e}")
        for i in on: rec(i=i, v="lives", k=k, **({"g": on} if len(on) > 1 else {}))
        os._exit(0)
    todo, act = [[-ids[0] - 1]] + sorted(groups(ids), key=len, reverse=True), {}; n = 0
    while todo or act:
        while todo and len(act) < a.jobs:
            g = todo.pop(0); pid = os.fork()
            if not pid:
                try: child_group(k, g)
                finally: os._exit(9)
            n += 1; act[pid] = (g, time.time() + max(90.0, min(10 * sec, 300 + 4 * sec)))
        big = swarms(act); time.sleep(0.05)
        for pid, (g, dl) in list(act.items()):
            p, x = os.waitpid(pid, os.WNOHANG); rc = os.waitstatus_to_exitcode(x) if p else None
            if not p and (time.time() > dl or pid in big):
                try: os.killpg(pid, signal.SIGKILL)
                except ProcessLookupError: pass
                os.waitpid(pid, 0); rc = "hung"
            if rc is None: continue
            try: os.killpg(pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError): pass
            del act[pid]
            if g[0] < 0:
                if rc != 0: bad.add(k); todo.clear(); rec(i=None, v="nullbad", k=k)
            elif rc in (0, 4): pass
            elif len(g) > 1: h = len(g) // 2; todo[:0] = [g[:h], g[h:]]
            elif rc != 3: rec(i=g[0], v="timeout" if rc == "hung" else "crash", why="processes" if pid in big else str(rc), k=k)
    return n, not bad


def each_section(a, inv, mu):
    import case_select, glob
    path = os.path.abspath(a.script); src = open(path).read(); tree = ast.parse(src); R = {u: (s, set(l)) for u, s, l, *_ in json.load(open(a.reach))["units"]}
    ns, st, _lo, _s = steps(a.script); head, _, spans, _t = case_select.split(src, tree); nodes = {(n.lineno, n.col_offset): k for k, n in enumerate(tree.body)}
    at = {}
    for x in spans: ks = [nodes[n.lineno, n.col_offset] for n in x.stmts]; at[min(ks)] = (x.id, max(ks) + 1)
    out = open(a.out, "a", buffering=1); ofd = out.fileno(); live, n, nb = {}, 0, []
    pairs = json.load(open(a.pairs)) if a.pairs else None
    want = {i for v in pairs.values() for i in v["ids"]} if pairs is not None else {int(x) for x in open(a.only).read().split()}
    need = {i: {f"{inv[i]['file'][len(P):]}:{l}" for l in mu.stmt_lines(inv[i]["file"], inv[i]["line"])} | mu.users(inv[i]["file"], inv[i]["line"]) for i in want}
    def held():
        from fork_drive import killed_in
        fs = [f for g in [*a.done, a.out] for f in glob.glob(g)]; cells, badu = set(), set()
        for f in fs:
            for l in open(f):
                try: q = json.loads(l)
                except ValueError: continue
                if q.get("i") is None: continue
                if q["i"] < 0 and q["v"] != "lives": badu.add(q["u"])
                elif q["i"] >= 0 and q["v"] != "crash": cells.add((q["u"], q["i"]))
        return killed_in(fs), cells, badu
    so = os.dup(1)
    for k, c in enumerate(st):
        if k in at:
            u, end = at[k]; uu = f"{a.script}::{u}"; dead, cells, badu = held()
            ids = sorted(i for i in (want if pairs is None else set(pairs.get(u, {"ids": ()})["ids"])) - dead if (pairs is not None or u in R and need[i] & R[u][1]) and (uu, i) not in cells)
            if ids and uu not in badu:
                def rec(**q): os.write(ofd, (json.dumps(dict(u=uu, **q)) + "\n").encode())
                gc.collect(); live.clear(); live.update(mu.live()); t = time.time()
                f, ok = drain(k, end, ids, R[u][0] if u in R else 60, a, inv, mu, ns, st, live, rec, (pairs or {}).get(u, {}).get("until")); n += f
                if not ok: nb.append(u)
                os.write(so, f"{time.time() - t:.0f} s, {len(ids)} mutants, {f} forks, {u[:70]}\n".encode())
        if pairs is not None and not any(j > k and at[j][0] in pairs for j in at) and k not in at: break
        quiet(a.out + ".parent.log")
        try: exec(c, ns)
        except SystemExit: break
        finally: sys.stdout.flush()
    os.write(so, f"RESULT forks={n} runs\nRESULT null_failures={len(nb)} sections {nb}\n".encode()); os._exit(0)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("inv"); ap.add_argument("out")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--only"); ap.add_argument("--at-import", action="store_true"); ap.add_argument("--section"); ap.add_argument("--group", type=int, default=1); ap.add_argument("--reach"); ap.add_argument("--each-section", action="store_true"); ap.add_argument("--pairs"); ap.add_argument("--done", nargs="*", default=[]); a = ap.parse_args()
    inv = json.load(open(a.inv)); mu = Mutator(); name = os.path.basename(a.script)[:-3]; rf = a.out + (".sec-" + "".join(c for c in a.section if c.isalnum())[:40] if a.section else "") + ".reach.json"
    if a.each_section: return each_section(a, inv, mu)
    if not a.reach and not os.path.exists(rf):
        sys.stdout.flush(); pid = os.fork()
        if not pid:
            os.setsid(); quiet(a.out + ".trace.log"); trace(a.script, rf, a.section)
        os.waitpid(pid, 0)
    if a.reach:
        ns, st, lo, sid = steps(a.script, a.section); _u, sec, ls, *_ = next(u for u in json.load(open(a.reach))["units"] if u[0] == sid)
        rep = {"rc": 0, "steps": [[0.0, []]] * lo + [[sec, ls]] + [[0.0, []]] * (len(st) - lo - 1)}
    else: rep = json.load(open(rf))
    print(f"RESULT baseline_rc_{name}={rep['rc']}", flush=True)
    if rep["rc"] != 0: sys.exit("the script is red unmutated: not driven")
    assert a.group == 1 or a.section; ns, st, lo, sid = (ns, st, lo, sid) if a.reach else steps(a.script, a.section); uu = a.script + (f"::{sid}" if sid else "")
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
            if a.group > 1: n += drain(k, len(st), plan[k], rest[k], a, inv, mu, ns, st, live, rec)[0]
            for i in [-plan[k][0] - 1, *plan[k]] if a.group == 1 else ():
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
