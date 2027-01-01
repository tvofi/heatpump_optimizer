#!/usr/bin/env python3
"""D3-s1 round 13: which checks notice each mutant of the seat's cells.

METRIC  killed = mutants for which a check of the driven script fails that does not fail unmutated;
        lives  = mutants for which every section (unit) of the script that executes the mutated
                 statement was run with the mutant in force and no check failed.
KEY     one verdict per (file, line, replacement text), never per ledger anchor: two mutants of one
        line share an anchor, so an anchor-keyed count cannot see that only one of them is caught.
RUN     from the root of a worktree of the baseline:
        PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/fork_drive.py trace SCRIPT REACH.json
        PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/fork_drive.py drive SCRIPT REACH.json INV.json OUT.jsonl [--jobs N] [--cheapest K] [--skip KILLED.jsonl ...]
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores
HOOKS   the functions of custom_components/heatpump_optimizer/{coordinator,optimizer,...}.py: their
        __code__ is replaced, in a fork taken at the start of a section, by the mutant's code.
PERTURB the mutant itself; the null control forks every driven section with recompiled ORIGINAL code
        and must report no failure (RESULT null_failures=0). A section whose null fails is not used.

A section's solves run in the solve worker, a second interpreter: shim/sitecustomize.py puts the same
mutant in force there, and each section starts a worker of its own. process_worker.py itself is that
interpreter's script, which the shim does not reach: disk_confirm.py.

Kills are sound (state up to the section is the real unmutated script's). "lives" here is a
pre-screen: the caller re-runs it on disk with the unmodified scripts (disk_confirm.py).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, collections, gc, json, signal, sys, time, types, builtins, argparse, traceback

ROOT = os.getcwd()
PKG = os.path.join(ROOT, "custom_components/heatpump_optimizer") + "/"
import __future__
FUT = __future__.annotations.compiler_flag
TOOL = 3


SHIM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shim")


def worker_reset(mut=None, trace=None):
    """The next solve starts a worker of its own, with the mutant (or the line trace) in force there."""
    os.environ["PYTHONPATH"] = os.pathsep.join([SHIM] + [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p and p != SHIM])
    for k, v in (("D3S1_MUT", mut and json.dumps([{"file": os.path.join(ROOT, x["file"]), **{q: x[q] for q in ("line", "old", "new")}} for x in ([mut] if isinstance(mut, dict) else mut)])), ("D3S1_TRACE", trace)):
        if v: os.environ[k] = v
        else: os.environ.pop(k, None)
    for m in list(sys.modules.values()):
        d = getattr(m, "__dict__", None)
        if isinstance(d, dict) and d.get("_PROCESS_WORKER") is not None: d["_PROCESS_WORKER"] = None


_last = [0.0]


def swarms(pids, cap=24):
    """Forks whose session holds more than `cap` processes (a mutant that starts a worker per solve), every 2 s."""
    if time.time() - _last[0] < 2: return []
    _last[0] = time.time(); n = collections.Counter()
    for q in os.listdir("/proc"):
        if q.isdigit():
            try: n[int(open(f"/proc/{q}/stat").read().rsplit(")", 1)[1].split()[3])] += 1
            except (OSError, IndexError): pass
    return [q for q in pids if n[q] > cap]


def units_of(script):
    """(namespace, header thunk, [(unit id, thunk)]) of a section script or tests/guard_pins.py."""
    path = os.path.abspath(script)
    src = open(path).read()
    tree = ast.parse(src)
    sys.path.insert(0, os.path.dirname(path))
    flags = FUT if any(isinstance(n, ast.ImportFrom) and n.module == "__future__" for n in tree.body) else 0
    mod = types.ModuleType("__main__")
    mod.__file__, mod.__builtins__ = path, builtins
    sys.argv[:] = [path]
    ns = mod.__dict__
    code = lambda st: compile(ast.Module(body=st, type_ignores=[]), path, "exec", flags=flags, dont_inherit=True)
    if os.path.basename(script) == "guard_pins.py":
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
        head = [n for n in tree.body if not isinstance(n, ast.If) or "__main__" not in ast.unparse(n.test)]
        body = [n for n in main.body if not isinstance(n, ast.Return)]
        cut = next(i for i, n in enumerate(body) if isinstance(n, ast.Assign)) + 1
        head, stm = head + body[:cut], body[cut:]
        us = [(f"main:{n.lineno}", [n]) for n in stm]
    elif os.path.basename(script) == "golden.py":
        return golden_units(ns)
    else:
        import case_select
        head, _, spans, _tail = case_select.split(src, tree)
        us = [(s.id, s.stmts) for s in spans]
    def header():
        sys.modules["__main__"] = mod
        exec(code(head), ns)
    return ns, header, [(u, (lambda st=st: exec(code(st), ns))) for u, st in us]


class _Failures:
    failures = 0
    def check(self, name, cond, detail=""):
        self.failures += not cond
        if not cond: print("  FAIL", name, detail[:200])
        return cond


def golden_units(ns):
    """`env_drift.py --all`'s comparison, one unit per fixture: this tree's payload against the baseline
    capture that gate cached on this host (HPO_DRIFT_JSON), leaf by leaf, may-drift fixtures judged on
    their judged keys only."""
    R = ns["R"] = _Failures()
    sys.path[:0] = ["tests", "custom_components"]
    def header():
        import golden, env_drift
        raw = json.load(open(os.environ["HPO_DRIFT_JSON"]))
        ns.update(golden=golden, drift=env_drift, base=json.loads(raw["capture_json"]), co=golden.coordinator_scenarios())
    import golden
    def one(name):
        g, d = ns["golden"], ns["drift"]
        p = g.capture(name, g.SCENARIOS[name]) if name in g.SCENARIOS else g.capture_config_flow() if name == "config_flow" else g.capture_coordinator(ns["co"][name])
        out = []; d._diff_leaves(ns["base"][name], json.loads(json.dumps(p)), name, out)
        if name in d.MAY_DRIFT_ALLOWED: out = d.may_drift_judged_diffs(name, out)
        R.check(f"env_drift {name}", not out, "; ".join(out[:2]))
    names = [*golden.SCENARIOS, *golden.coordinator_scenarios(), "config_flow"]
    return ns, header, [(n, (lambda n=n: one(n))) for n in names]


def trace(script, out):
    """Per unit: seconds and the package lines it executed, on the unmutated tree."""
    ns, header, us = units_of(script)
    mon, hit = sys.monitoring, set()
    mon.use_tool_id(TOOL, "d3s1")
    def on_line(code, line):
        f = code.co_filename
        if f.startswith(PKG):
            hit.add(f[len(PKG):] + f":{line}")
        return mon.DISABLE
    mon.register_callback(TOOL, mon.events.LINE, on_line)
    mon.set_events(TOOL, mon.events.LINE)
    rep = []
    header()
    rep.append(["<header>", 0.0, sorted(hit)])
    for u, run in us:
        wf = f"{out}.worker"; open(wf, "w").close(); worker_reset(trace=wf)
        hit.clear(); mon.restart_events(); t = time.perf_counter()
        run()
        sec = time.perf_counter() - t; w = {l.strip() for l in open(wf) if l.count(":") == 1}
        rep.append([u, sec, sorted(hit | w), len(w - hit)])
    json.dump({"script": script, "units": rep, "failures": getattr(ns.get("R"), "failures", None)}, open(out, "w"))
    print(f"RESULT traced_units={len(us)} units"); print(f"RESULT baseline_failures={getattr(ns.get('R'),'failures',None)} checks")
    sys.stdout.flush(); os._exit(0)


class Mutator:
    """Builds, for one mutant, the changed function code objects."""
    def __init__(self):
        self.src, self.top = {}, {}
    def file(self, f):
        if f not in self.src:
            s = open(os.path.join(ROOT, f)).read()
            self.src[f] = s.splitlines(keepends=True)
            self.top[f] = [(min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])]), n.end_lineno, n)
                           for n in ast.parse(s).body]
        return self.src[f], self.top[f]
    def stmt_lines(self, f, line):
        """Lines whose execution shows the mutated statement ran: the innermost statement's own lines
        (a compound statement's header only)."""
        _, top = self.file(f)
        best = None
        for a, b, n in top:
            if a <= line <= b:
                for x in ast.walk(n):
                    if isinstance(x, (ast.stmt, ast.ExceptHandler, ast.match_case)) and hasattr(x, "lineno") and x.lineno <= line <= x.end_lineno:
                        if best is None or (x.end_lineno - x.lineno) <= (best.end_lineno - best.lineno):
                            best = x
        if best is None:
            return {line}
        end = best.end_lineno
        if getattr(best, "body", None) and isinstance(best.body, list) and line < best.body[0].lineno:
            end = max(best.lineno, best.body[0].lineno - 1)
        return set(range(best.lineno, end + 1)) or {line}
    def codes(self, f, line, new):
        lines, top = self.file(f)
        hit = [(a, b) for a, b, n in top if a <= line <= b and isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        if not hit:
            return None, None
        a, b = hit[0]
        cls = next(n for x, y, n in top if x == a)
        keep = None
        if isinstance(cls, ast.ClassDef):
            for n in cls.body:  # only the method holding the line, under its class header: same code, less to compile
                lo = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])])
                if lo <= line <= n.end_lineno and isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    keep = (cls.lineno, lo, n.end_lineno, cls.name)
            if keep is None:
                return None, None
        def comp(ls):
            if keep:
                h, a, b, nm = keep
                text = "\n" * (h - 1) + f"class {nm}:\n" + "\n" * (a - h - 1) + "".join(ls[a - 1:b])
            else:
                a, b = hit[0]
                text = "\n" * (a - 1) + "".join(ls[a - 1:b])
            c = compile(text, os.path.join(ROOT, f), "exec", flags=FUT, dont_inherit=True)
            d, st = collections.defaultdict(list), [c]
            while st:
                k = st.pop()
                d[(k.co_qualname, k.co_firstlineno)].append(k)
                st.extend(x for x in k.co_consts if isinstance(x, types.CodeType))
            return d
        m = list(lines)
        if new is not None:
            m[line - 1] = new + ("\n" if lines[line - 1].endswith("\n") else "")
        return comp(lines), comp(m)
    def const(self, f, line):
        """The name a one-line module-level assignment at `line` binds, else None."""
        for a, b, n in self.file(f)[1]:
            if a <= line <= b and a == b and isinstance(n, (ast.Assign, ast.AnnAssign)):
                t = n.targets[0] if isinstance(n, ast.Assign) else n.target
                return t.id if isinstance(t, ast.Name) else None
    def users(self, f, line):
        """Package lines that read the constant: a section running one of them may notice it."""
        import re
        nm = self.const(f, line); out = set()
        if nm:
            for q in os.listdir(PKG):
                if q.endswith(".py"):
                    out |= {f"{q}:{k}" for k, t in enumerate(open(PKG + q), 1) if re.search(rf"\b{nm}\b", t)}
        return out
    def rebind(self, f, line, new):
        """A module-level constant: its new value, in every module that imported the name. A value
        derived from it at import keeps the old one, so such a survivor is re-run on disk."""
        nm = self.const(f, line)
        if not nm:
            return "module-level"
        mod = next(m for m in list(sys.modules.values()) if getattr(m, "__file__", None) == os.path.join(ROOT, f) or (getattr(m, "__file__", None) and os.path.realpath(m.__file__) == os.path.join(ROOT, f)))
        if new is None:
            return None
        g = dict(vars(mod)); exec(compile(new.strip(), f, "exec", flags=FUT, dont_inherit=True), g)
        old = vars(mod)[nm]; n = 0
        for m in list(sys.modules.values()):
            d = getattr(m, "__dict__", None)
            if isinstance(d, dict) and nm in d and (d[nm] is old or type(d[nm]) is type(old) and isinstance(old, (int, float, str, tuple)) and d[nm] == old):
                d[nm] = g[nm]; n += 1
        return None if n else "module-level"
    def live(self):
        """{(file, qualname, first line): functions} of the package, scanned once per section."""
        d = collections.defaultdict(list)
        for g in gc.get_objects():
            if type(g) is types.FunctionType and g.__code__.co_filename.startswith(PKG):
                c = g.__code__; d[(c.co_filename, c.co_qualname, c.co_firstlineno)].append(g)
        return d
    def apply(self, f, line, new, live):
        """Swap live functions; returns a reason when the mutant cannot be put in force in memory."""
        o, m = self.codes(f, line, new)
        if o is None:
            return self.rebind(f, line, new)
        full, ch = os.path.join(ROOT, f), {}
        for k in o:
            if len(o[k]) != len(m.get(k, [])):
                if (full, *k) in live: return "shape"
                continue  # a nested function that goes with its deleted statement
            if new is None or any(x != y for x, y in zip(o[k], m[k])):
                if len(o[k]) > 1:
                    if new is None: continue
                    return "ambiguous"
                ch[k] = m[k][0]
        n = 0
        for g, c in [(g, c) for k, c in ch.items() for g in live.get((full, *k), ())]:
            if c.co_freevars != g.__code__.co_freevars:
                if len(c.co_freevars) != len(g.__code__.co_freevars) or new is not None:
                    return "freevars"
            g.__code__ = c; n += 1
        return None if n else "no-live-function"


def killed_in(paths):
    """Mutants killed in earlier outputs, less kills in a section whose null control failed."""
    import glob
    rs = []
    for p in paths or []:
        for q in glob.glob(p):
            for l in open(q):
                try: rs.append(json.loads(l))
                except ValueError: pass
    bad = {r["u"] for r in rs if r["i"] is not None and r["i"] < 0 and r["v"] in ("killed", "crash", "timeout")}
    return {r["i"] for r in rs if r["v"] == "killed" and r["i"] >= 0 and r["u"] not in bad}


def drive(a):
    reach = json.load(open(a.reach)); inv = json.load(open(a.inv)); mu = Mutator()
    secs = {u: s for u, s, *_ in reach["units"]}
    lines = [(u, set(l)) for u, _s, l, *_ in reach["units"] if u != "<header>"]
    dead = killed_in([*(a.skip or []), a.out])
    plan, need, ran = collections.defaultdict(list), {}, set()
    for l in open(a.out) if os.path.exists(a.out) else ():
        q = json.loads(l)
        if q["i"] is not None and q["v"] in ("lives", "disk", "timeout"): ran.add((q["i"], q["u"].split("::", 1)[1]))
    byl = collections.defaultdict(set)
    for u, ls in lines:
        for l in ls: byl[l].add(u)
    P = "custom_components/heatpump_optimizer/"
    want = None if not a.only else {int(x) for x in open(a.only).read().split()}
    for i, s in enumerate(inv):
        if i in dead or (want is not None and i not in want): continue
        b = s["file"][len(P):]
        us = set().union(*(byl.get(f"{b}:{l}", set()) for l in mu.stmt_lines(s["file"], s["line"])),
                         *(byl.get(l, set()) for l in mu.users(s["file"], s["line"])))
        us = sorted((u for u in us if (i, u) not in ran and a.min_unit <= secs[u] < a.max_unit), key=lambda u: secs[u])
        if a.cheapest: us = us[:a.cheapest]
        elif a.after: us = us[a.after:]
        need[i] = len(us)
        for u in us: plan[u].append(i)
    out = open(a.out, "a", buffering=1)
    ofd = out.fileno()
    ns, header, units = units_of(a.script)
    header()
    import logging
    gc.collect(); live = {}
    # D3.M5: solves (optimizer.HeatPumpOptimizer.optimize entries) and checks per section, in the unmutated parent
    solves, stat = [0], []
    opt = sys.modules.get("heatpump_optimizer.optimizer")
    if opt:
        m = sys.monitoring; m.use_tool_id(4, "d3s1-m5")
        def on_start(code, off): solves[0] += 1
        m.register_callback(4, m.events.PY_START, on_start)
        m.set_local_events(4, opt.HeatPumpOptimizer.optimize.__code__, m.events.PY_START)
    by_unit = collections.defaultdict(set)  # a section whose null fails gives its mutants back
    run, null_bad, t0, forks = {}, set(), time.time(), 0
    def rec(**k): os.write(ofd, (json.dumps(k) + "\n").encode())
    def child(u, thunk, i):
        os.setsid(); signal.signal(signal.SIGTERM, signal.SIG_DFL)
        dn = os.open(os.devnull, os.O_WRONLY); os.dup2(dn, 1); os.dup2(dn, 2)
        gc.freeze()
        s = inv[i] if i >= 0 else inv[-i - 1]
        why = mu.apply(s["file"], s["line"], s["new"] if i >= 0 else None, live)
        if why and i >= 0:
            rec(i=i, u=a.script + "::" + u, v="disk", why=why); os._exit(4)
        worker_reset(s if i >= 0 else None)
        R = ns["R"]; base = R.check
        def check(name, cond, detail="", *x, **y):
            r = base(name, cond, detail, *x, **y)
            if not cond:
                rec(i=i, u=a.script + "::" + u, v="killed", by=str(name)[:160]); os._exit(3)
            return r
        R.check = check
        try:
            thunk()
        except BaseException as e:
            rec(i=i, u=a.script + "::" + u, v="killed", by="raise " + type(e).__name__ + ": " + str(e)[:120]); os._exit(3)
        rec(i=i, u=a.script + "::" + u, v="lives"); os._exit(0)
    def reap(block):
        while run:
            done = False; big = swarms(run)
            for pid in list(run):
                u, i, dl = run[pid]
                p, st = os.waitpid(pid, os.WNOHANG)
                if p:
                    done = True; del run[pid]
                    try: os.killpg(pid, signal.SIGKILL)  # what the fork started and left
                    except (ProcessLookupError, PermissionError): pass
                    rc = os.waitstatus_to_exitcode(st)
                    if rc == 3:
                        if i < 0: null_bad.add(u); dead.difference_update(by_unit.pop(u, ()))
                        elif u not in null_bad: dead.add(i); by_unit[u].add(i)
                    elif rc not in (0, 4):
                        rec(i=i, u=a.script + "::" + u, v="crash", why=str(rc))
                elif time.time() > dl or pid in big:
                    try: os.killpg(pid, signal.SIGKILL)
                    except ProcessLookupError: pass
                    os.waitpid(pid, 0); del run[pid]; done = True
                    rec(i=i, u=a.script + "::" + u, v="timeout", why="processes" if pid in big else "time")
            if done or not block: return
            time.sleep(0.003)
    def fork(u, th, i):
        nonlocal forks
        while len(run) >= a.jobs: reap(True)
        reap(False)
        if i in dead: return
        sys.stdout.flush(); sys.stderr.flush()
        pid = os.fork()
        if not pid:
            try: child(u, th, i)
            finally: os._exit(9)
        forks += 1; run[pid] = (u, i, time.time() + max(90.0, 10 * secs.get(u, 1.0)))
    last = max((k for k, (u, _t) in enumerate(units) if plan.get(u)), default=-1)
    # The parent leaves out a section no driven one needs (tests/case_closures.json); the null control of
    # every driven section shows it if that ever were wrong.
    tab = json.load(open("tests/case_closures.json"))["scripts"].get(a.script, {}).get("spans", {})
    keep, todo = set(), [u for u in plan if plan[u]]
    while todo:
        u = todo.pop()
        if u not in keep:
            keep.add(u); todo += tab.get(u, {}).get("needs", [])
    if a.full_parent or not tab or any(u not in tab for u in plan): keep = {u for u, _t in units}
    for k, (u, th) in enumerate(units[:last + 1]):
        if u not in keep: continue
        if plan.get(u):
            dead |= killed_in([*(a.skip or []), a.out])
            live.clear(); live.update(mu.live())
            fork(u, th, -plan[u][0] - 1)
            for i in plan[u]: fork(u, th, i)
        c0, k0, w0 = solves[0], getattr(ns["R"], "checks", 0), time.process_time()
        th()
        stat.append([u, solves[0] - c0, getattr(ns["R"], "checks", 0) - k0, round(time.process_time() - w0, 3)])
    while run: reap(True)
    json.dump(stat, open(a.out + ".m5.json", "w"))
    rec(i=None, v="end", null_bad=sorted(null_bad), forks=forks, wall=round(time.time() - t0, 1))
    print(f"RESULT forks={forks} runs"); print(f"RESULT null_failures={len(null_bad)} sections"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    sys.stdout.flush(); os._exit(0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode"); ap.add_argument("script"); ap.add_argument("reach"); ap.add_argument("inv", nargs="?"); ap.add_argument("out", nargs="?")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--cheapest", type=int); ap.add_argument("--after", type=int)
    ap.add_argument("--skip", nargs="*"); ap.add_argument("--only"); ap.add_argument("--full-parent", action="store_true")
    ap.add_argument("--max-unit", type=float, default=1e9); ap.add_argument("--min-unit", type=float, default=0.0)
    a = ap.parse_args()
    trace(a.script, a.reach) if a.mode == "trace" else drive(a)
