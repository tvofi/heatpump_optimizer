#!/usr/bin/env python3
"""D3 twin runner (round 13): drives every `enumerate.py d3-sites` mutant against gate scripts.

Metric: per (site, script), killed = the script's run on the mutant names a failing check
  (`FAIL <name>`, traceback, or tests/mutation_table.py:killed) that its clean run does not.
  A time limit is never a kill.
Instrumented symbols: each mutant's production line under custom_components/heatpump_optimizer/,
  found by tests/mutation_table.py:inventory and judged by its killed/failing_count.
Methods: `disk` = the mutant written into a private checkout, the script run as the gate runs it,
  stopped at the first new FAIL line. `fork` = the script imported once with every mutant of a
  chunk compiled in behind a switch; at the first execution of a mutated node the process forks
  and the child continues with that mutant alone (later top-level statements that never
  executed that node and took over 0.5 s in the clean trace run are skipped).
Perturbation: `one --null` (comment appended to the line instead of the mutation) must survive.
Command (worktree root, marker commit on the baseline; DIR holds seatmap.json):
  PYTHONPATH=tests/hastub <python> dev/audit/rounds/round13/D3/<seat>/d3_runner.py one \
    --site 'SITE' --script tests/X.py --work DIR
  the whole pass: ... d3_runner.py sched --work DIR   (process count re-read from DIR/procs)
Expected: RESULT killed=1 for a site whose row reads killed, 0 for one that reads survived.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: rented 16-core box, shared.
All seconds and load numbers are provisional: true.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, ast, asyncio, builtins, collections, json, re, signal, subprocess, sys
import tempfile, threading, time, traceback, types
from pathlib import Path

B = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
NAME = re.compile(r"^\s*FAIL\s+(.+?)(?:  \[.*)?\s*$")


# taken at import: scripts under test replace time.monotonic and time.sleep
MONO, SLEEP = time.monotonic, time.sleep


def load1():
    return float(open("/proc/loadavg").read().split()[0])


def append(path, row):
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    os.write(fd, (json.dumps(row) + "\n").encode())
    os.close(fd)


def rows_of(path):
    out = []
    if os.path.exists(path):
        for l in open(path):
            try:
                out.append(json.loads(l))
            except ValueError:
                pass
    return out


def sites(work):
    """Every mutant, id = anchor or anchor~k (two bound mutants share an anchor)."""
    p = Path(work) / "sites.json"
    if p.exists():
        return json.loads(p.read_text())
    sys.path.insert(0, "tests")
    import mutation_table as mt
    seen, out = collections.Counter(), []
    b = mt.load_budgets()
    seat = json.load(open(Path(work) / "seatmap.json"))
    for m in mt.inventory():
        seen[m["anchor"]] += 1
        k = seen[m["anchor"]]
        e, t = b["killed_by"].get(m["anchor"]), b.get("survivor_triage", {}).get(m["anchor"])
        out.append(dict(id=m["anchor"] + (f"~{k}" if k > 1 else ""), anchor=m["anchor"],
                        file=m["file"], line=m["line"], kind=m["kind"], new=m["new"], old=m["old"],
                        seat=seat.get(m["file"]),
                        kb=e["killed_by"] if mt.disposition_matches(e, m) else None,
                        triage=t["verdict"] if mt.disposition_matches(t, m) else None))
    p.write_text(json.dumps(out))
    return out


def closures():
    d = json.load(open("tests/closures.json"))
    return d.get("closures", d)


# ------------------------------------------------------------------ disk runs

def disk_run(script, timeout, base_fails, early_ok=True):
    sys.path.insert(0, "tests")
    import mutation_table as mt
    args, env = mt.drive_spec(script, B)
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONUNBUFFERED": "1", **env}
    if script == "tests/typing_ruler.py":
        env["HPO_TYPING_PYTHON"] = "@ROOT@/venv-typing/bin/python3"
    t0 = MONO()
    err = tempfile.TemporaryFile("w+")
    p = subprocess.Popen([sys.executable, script, *args], env=env, stdout=subprocess.PIPE,
                         stderr=err, text=True, start_new_session=True, errors="replace")
    fired = []

    def kill():
        fired.append(1)
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    timer = threading.Timer(timeout, kill)
    timer.start()
    out, first = [], None
    for line in p.stdout:
        out.append(line)
        m = early_ok and NAME.match(line)
        if m and m.group(1) not in base_fails:
            first = m.group(1)
            os.killpg(p.pid, signal.SIGKILL)
            break
    p.wait()
    timer.cancel()
    secs = MONO() - t0
    err.seek(0)
    e = err.read()[-20000:]
    o = "".join(out)
    fails = sorted({m.group(1) for m in map(NAME.match, o.splitlines()) if m})
    r = mt.ScriptRun(p.returncode, 0, secs, o, e)
    return dict(rc=p.returncode, first=first, timeout=bool(fired) and not first, secs=round(secs, 1),
                failed=mt.failing_count(r), fails=fails,
                tail=(e.strip().splitlines() or [""])[-1][:200])


def verdict(d, base):
    if d["first"]:
        return "killed", d["first"]
    if d["timeout"]:
        return "timeout", ""
    new = [f for f in d["fails"] if f not in base["fails"]]
    if d["rc"] != 0 and d["failed"] > base["failed"]:
        return "killed", (new[0] if new else d["tail"])
    return "survived", ""


def job_base(work, script):
    d = disk_run(script, 30000, set(), early_ok=False)
    d["script"] = script
    append(f"{work}/base.jsonl", d)


def swapped(site, null=False):
    p = Path(site["file"])
    orig = p.read_text()
    lines = orig.splitlines(True)
    assert lines[site["line"] - 1].rstrip("\n") == site["old"]
    lines[site["line"] - 1] = (site["old"] + "  # null" if null else site["new"]) + "\n"

    def put(t):
        p.write_text(t)
        for c in (p.parent / "__pycache__").glob(p.stem + ".*.pyc"):
            c.unlink(missing_ok=True)
    put("".join(lines))
    return lambda: put(orig)


def job_disk(work, ids, script, out, null=False):
    S = {s["id"]: s for s in sites(work)}
    base = [r for r in rows_of(f"{work}/base.jsonl") if r["script"] == script][-1]
    for i in ids:
        restore = swapped(S[i], null)
        try:
            d = disk_run(script, 20 * base["secs"] + 900, set(base["fails"]))
        finally:
            restore()
        st, check = verdict(d, base)
        append(f"{work}/{out}", dict(site=i, script=script, status=st, check=check[:200],
                                     method="disk-null" if null else "disk",
                                     secs=d["secs"], load=load1()))


# ------------------------------------------------------------------ schemata

def wrappable(n, parent):
    if isinstance(n, ast.stmt):
        return not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    return (isinstance(n, ast.expr) and not isinstance(n, (ast.Slice, ast.Starred))
            and isinstance(getattr(n, "ctx", ast.Load()), ast.Load)
            and not isinstance(parent, (ast.JoinedStr, ast.MatchValue)))


def locate(a, b, path=(), parent=None):
    """(path, mutated node) of the deepest wrappable node holding the whole difference."""
    diffs, scalar = [], False
    for f in a._fields:
        x, y = getattr(a, f, None), getattr(b, f, None)
        if isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                scalar = True
                continue
            for i, (u, v) in enumerate(zip(x, y)):
                if isinstance(u, ast.AST) and isinstance(v, ast.AST):
                    if ast.dump(u) != ast.dump(v):
                        diffs.append(((f, i), u, v))
                elif u != v:
                    scalar = True
        elif isinstance(x, ast.AST) and isinstance(y, ast.AST):
            if ast.dump(x) != ast.dump(y):
                diffs.append(((f, None), x, y))
        elif x != y or type(x) is not type(y):
            scalar = True
    if not scalar and len(diffs) == 1:
        step, u, v = diffs[0]
        if type(u) is type(v):
            r = locate(u, v, path + (step,), a)
            if r:
                return r
        elif wrappable(u, a) and (isinstance(u, ast.stmt) == isinstance(v, ast.stmt)):
            return path + (step,), v
    return (path, b) if wrappable(a, parent) else None


def build(file, mutants):
    """mutants: [(num, site)] of one file -> (code object, unforkable nums)."""
    src = Path(file).read_text()
    lines = src.splitlines(True)
    tree = ast.parse(src)
    plan, bad = [], []
    units = []  # (start, end, node, path): every def, and every top-level statement

    def walk(n, path):
        for f in n._fields:
            v = getattr(n, f, None)
            for i, c in (enumerate(v) if isinstance(v, list) else [(None, v)]):
                if not isinstance(c, ast.AST):
                    continue
                here = path + ((f, i),)
                if (n is tree and isinstance(c, ast.stmt)) or isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    first = min([c.lineno] + [d.lineno for d in getattr(c, "decorator_list", [])])
                    units.append((first, c.end_lineno, c, here))
                walk(c, here)
    walk(tree, ())
    for num, s in mutants:
        ln = s["line"]
        try:
            first, end, node, path = min((u for u in units if u[0] <= ln <= u[1]), key=lambda u: u[1] - u[0])
            seg = lines[first - 1:end]
            seg[ln - first] = s["new"] + "\n"
            indented = seg[0][:1] in (" ", "\t")
            mod = ast.parse(("if 1:\n" if indented else "") + "".join(seg))
            body = mod.body[0].body if indented else mod.body
            if len(body) != 1 or type(body[0]) is not type(node):
                raise ValueError
            ast.increment_lineno(mod, first - 1 - (1 if indented else 0))
            r = locate(node, body[0])
            if not r or not (path + r[0]):
                raise ValueError
            plan.append((path + r[0], num, r[1]))
        except (SyntaxError, ValueError):
            bad.append(num)
    plan.sort(key=lambda t: (-len(t[0]), t[1]))

    def apply(items):
        t = ast.parse(src)
        for path, num, new in items:
            par = t
            for f, i in path[:-1]:
                par = getattr(par, f) if i is None else getattr(par, f)[i]
            f, i = path[-1]
            cur = getattr(par, f) if i is None else getattr(par, f)[i]
            call = ast.Call(ast.Name("d3sw", ast.Load()), [ast.Constant(num)], [])
            ast.copy_location(call, cur)
            w = ast.If(call, [new], [cur]) if isinstance(cur, ast.stmt) else ast.IfExp(call, new, cur)
            ast.copy_location(w, cur)
            if i is None:
                setattr(par, f, w)
            else:
                getattr(par, f)[i] = w
        ast.fix_missing_locations(t)
        return compile(t, os.path.abspath(file), "exec", dont_inherit=True)
    try:
        return apply(plan), bad
    except (SyntaxError, ValueError, TypeError):
        good = []
        for it in plan:
            try:
                apply(good + [it])
                good.append(it)
            except (SyntaxError, ValueError, TypeError):
                bad.append(it[1])
        return apply(good), bad


class Out:
    encoding = "utf-8"
    errors = "replace"

    def __init__(self):
        self.parts, self.buf, self.hook = [], "", None

    def write(self, s):
        if not isinstance(s, str):
            return 0
        self.parts.append(s)
        if "\n" in s:
            *full, self.buf = (self.buf + s).split("\n")
            if self.hook:
                for l in full:
                    m = NAME.match(l)
                    if m:
                        self.hook(m.group(1))
        else:
            self.buf += s
        return len(s)

    def flush(self):
        pass

    def isatty(self):
        return False

    def fileno(self):
        return 2

    def writelines(self, ls):
        for l in ls:
            self.write(l)

    def reconfigure(self, **kw):
        pass


def install(nums):
    """Compile the schemata for `nums` (dict num->site) and make imports use them."""
    byfile = collections.defaultdict(list)
    for n, s in nums.items():
        byfile[os.path.abspath(s["file"])].append((n, s))
    codes, bad = {}, []
    for f, ms in byfile.items():
        codes[f], b = build(f, ms)
        bad += b
    import importlib.machinery as im
    real = im.SourceFileLoader.get_code

    def get_code(self, name):
        p = os.path.abspath(self.get_filename(name))
        return codes[p] if p in codes else real(self, name)
    im.SourceFileLoader.get_code = get_code
    sys.dont_write_bytecode = True
    return bad


def prepare_script(script):
    sys.path.insert(0, os.path.abspath("tests/hastub"))
    sys.path.insert(0, os.path.abspath("tests"))
    os.environ["PYTHONPATH"] = "tests/hastub"
    src = Path(script).read_text()
    tree = ast.parse(src)
    flags = 0
    for n in tree.body:
        if isinstance(n, ast.ImportFrom) and n.module == "__future__":
            for a in n.names:
                flags |= getattr(__import__("__future__"), a.name).compiler_flag
    codes = [compile(ast.Module(body=[st], type_ignores=[]), os.path.abspath(script), "exec",
                     flags=flags, dont_inherit=True) for st in tree.body]
    main = types.ModuleType("__main__")
    main.__file__ = os.path.abspath(script)
    main.__doc__ = ast.get_docstring(tree)
    sys.modules["__main__"] = main
    sys.argv = [script]
    return codes, main.__dict__


def job_trace(work, script):
    S = sites(work)
    clo = set(closures()[script])
    nums = {n: s for n, s in enumerate(S) if s["file"] in clo}
    reach = collections.defaultdict(list)
    cur = [set()]

    def sw(n):
        cur[0].add(n)
        return False
    builtins.d3sw = sw
    bad = install(nums)
    codes, g = prepare_script(script)
    out = Out()
    real = sys.stdout
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 2)
    sys.stdout = out
    times, rc = [], 0
    prog = Path(work) / "trace" / (Path(script).stem + ".progress")
    prog.parent.mkdir(exist_ok=True)
    try:
        for u, c in enumerate(codes):
            cur[0] = set()
            t = MONO()
            try:
                exec(c, g)
            finally:
                times.append(round(MONO() - t, 3))
                if u % 10 == 0 or times[-1] > 30:
                    prog.write_text(f"{u + 1} {len(codes)} {round(sum(times))}\n")
                for n in cur[0]:
                    reach[n].append(u)
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else int(e.code is not None)
    except BaseException:
        rc = 1
        traceback.print_exc()
    sys.stdout = real
    o = "".join(out.parts)
    fails = sorted({m.group(1) for m in map(NAME.match, o.splitlines()) if m})
    sys.path.insert(0, "tests")
    import mutation_table as mt
    tmp = dict(script=script, rc=rc, fails=fails, times=times,
               failed=mt.failing_count(mt.ScriptRun(rc, 0, 0, o, "")),
               reach={S[n]["id"]: us for n, us in reach.items()},
               bad=[S[n]["id"] for n in bad], nsites=len(nums))
    p = Path(work) / "trace" / (Path(script).stem + ".json")
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(tmp))
    os._exit(0)


def job_fork(work, script, ids, out, skip=False):
    # Nothing is skipped: leaving a statement out cannot be proven harmless (it broke names later ones
    # read, and a check that fails for a missing statement reads as a kill). The trace only says what
    # is reached and how long a run may take.
    skip = False
    S = sites(work)
    idx = {s["id"]: n for n, s in enumerate(S)}
    tp = Path(work) / "trace" / (Path(script).stem + ".json")
    if tp.exists():
        tr = json.loads(tp.read_text())
    else:
        b = [r for r in rows_of(f"{work}/base.jsonl") if r["script"] == script]
        tr = dict(times=None, reach={}, fails=b[-1]["fails"] if b else [],
                  failed=b[-1]["failed"] if b else 0, secs=b[-1]["secs"] if b else 3600)
        skip = False
    times = tr["times"]
    reach = {idx[i]: set(us) for i, us in tr["reach"].items()}
    base_fails = set(tr["fails"])
    pending = {idx[i] for i in ids}
    nums = {n: S[n] for n in pending}
    state = dict(active=None, unit=0, skipped=0)
    mainthread = threading.get_ident()
    res = f"{tempfile.gettempdir()}/child-{os.getpid()}.json"

    def row(n, status, check="", **kw):
        append(f"{work}/{out}", dict(site=S[n]["id"], script=script, status=status, check=check[:200],
                                     method="fork", load=load1(), **kw))

    def finish(status, check=""):
        with open(res, "w") as f:
            json.dump(dict(status=status, check=check[:200], skipped=state["skipped"]), f)
        os._exit(0)

    def sw(n):
        if state["active"] is not None:
            return n == state["active"]
        if n not in pending:
            return False
        pending.discard(n)
        if threading.get_ident() != mainthread:
            row(n, "needs_disk", "first executed off the main thread")
            return False
        if os.path.exists(res):
            os.unlink(res)
        t = MONO()
        limit = 10 * tr["secs"] + 600 if times is None else 5 * sum(
            x for u, x in enumerate(times[state["unit"]:], state["unit"])
            if not skip or x <= 0.5 or u in reach.get(n, ())) + 600
        loop = asyncio.events._get_running_loop()
        pid = os.fork()
        if pid == 0:
            os.setpgid(0, 0)
            # fork clears the running loop in the child; a fork inside a coroutine needs it back
            asyncio.events._set_running_loop(loop)
            state["active"] = n
            sys.stdout.hook = lambda name: name in base_fails or finish("killed", name)
            return True
        while True:
            w, st = os.waitpid(pid, os.WNOHANG)
            if w:
                break
            if MONO() - t > limit:
                try:
                    os.killpg(pid, signal.SIGKILL)
                except ProcessLookupError:
                    os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
                row(n, "timeout", secs=round(MONO() - t, 1))
                return False
            SLEEP(0.02)
        secs = round(MONO() - t, 2)
        if os.path.exists(res):
            d = json.load(open(res))
            row(n, d["status"], d["check"], secs=secs, skipped=d["skipped"])
        else:
            row(n, "error", f"child ended with status {st}", secs=secs)
        return False
    builtins.d3sw = sw
    bad = install(nums)
    for n in bad:
        pending.discard(n)
        row(n, "needs_disk", "not compilable behind a switch")
    codes, g = prepare_script(script)
    sys.stdout = Out()
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    os.dup2(null, 2)
    first = {n: min(reach[n]) for n in pending if n in reach}
    for n in list(pending):
        if times is not None and n not in first:
            pending.discard(n)
            row(n, "unreached")
    rc, exc = 0, None
    sys.path.insert(0, "tests")
    import mutation_table as mt
    try:
        for u, c in enumerate(codes):
            state["unit"] = u
            a = state["active"]
            if a is None:
                if not pending:
                    os._exit(0)
                if skip and times[u] > 5 and not any(first.get(n) == u for n in pending):
                    continue
            elif skip and times[u] > 0.5 and u not in reach.get(a, ()):
                state["skipped"] += 1
                continue
            exec(c, g)
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else int(e.code is not None)
    except BaseException as e:
        rc, exc = 1, e
    if state["active"] is None:
        for n in pending:
            row(n, "error" if exc else "unreached", repr(exc)[:200] if exc else "")
        os._exit(0)
    if exc is not None:
        if state["skipped"]:
            finish("skip_error", repr(exc))
        finish("killed", "traceback: " + repr(exc))
    o = "".join(sys.stdout.parts)
    failed = mt.failing_count(mt.ScriptRun(rc, 0, 0, o, ""))
    finish("killed" if rc != 0 and failed > tr["failed"] else "survived", f"rc={rc}" if rc else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--work", required=True)
    ap.add_argument("--script")
    ap.add_argument("--ids")
    ap.add_argument("--site")
    ap.add_argument("--out", default="rows.jsonl")
    ap.add_argument("--noskip", action="store_true")
    ap.add_argument("--null", action="store_true")
    a = ap.parse_args()
    work = os.path.abspath(a.work)
    ids = json.load(open(a.ids)) if a.ids else None
    if a.job == "base":
        job_base(work, a.script)
    elif a.job == "disk":
        job_disk(work, ids, a.script, a.out, a.null)
    elif a.job == "trace":
        job_trace(work, a.script)
    elif a.job == "fork":
        job_fork(work, a.script, ids, a.out, not a.noskip)
    elif a.job == "sites":
        print(len(sites(work)))
    elif a.job == "one":
        sites(work)
        if not [r for r in rows_of(f"{work}/base.jsonl") if r["script"] == a.script]:
            job_base(work, a.script)
        job_disk(work, [a.site], a.script, "one.jsonl", a.null)
        r = rows_of(f"{work}/one.jsonl")[-1]
        print(f"RESULT killed={int(r['status'] == 'killed')} site status={r['status']} check={r['check']}")
        print(f"RESULT thread_factor=1.00 provisional\nRESULT load1={load1()}")
        print("RESULT swapins=" + open("/proc/vmstat").read().split("pswpin ")[1].split()[0])
    elif a.job == "sched":
        sys.path.insert(0, str(Path(__file__).parent))
        import d3_sched
        d3_sched.run(work, os.path.abspath(__file__))


if __name__ == "__main__":
    main()
