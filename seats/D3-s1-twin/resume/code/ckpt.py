#!/usr/bin/env python3
"""D3 mutation pass from a running script's own state (audit round 13, D3 twin).

Metric: as plain.py: `killed` when the script prints a FAIL line its clean run does not, or ends red with
  more failures than it; `survived` when it runs to the end without one.
Method: the script runs clean, one top-level statement at a time, in one process. Before the first statement
  that executes a mutant's line (`trace`: every line of the package, subprocesses included, first statement
  each), the process forks. The child gets the mutated file over the real one (a private overlay of the tree
  and of TMPDIR, so imports, readers and subprocesses see it), the functions already built from the file get
  the mutated code, and every remaining statement runs. No statement is left out; the part before the fork
  never executed the line. What the fork cannot do (code that does not map, a time limit) gives no verdict.
  With D3MEMO set, two expensive deterministic calls answer from a clean run's record (d3memo.py says when).
Commands: ckpt.py trace SCRIPT; ckpt.py run SCRIPT IDS.json OUT.jsonl (ids "null:<unit>" fork unmutated);
  ckpt.py whole SCRIPT OUTDIR (one clean run to the end, its output kept: recording, and the check on it).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import ast, bisect, collections, concurrent.futures, ctypes, fcntl, gc, json, linecache, os, re, select, shutil
import signal, subprocess, sys, threading, time, traceback, types
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get("D3_WORK", "@ROOT@/work").rstrip("/") + "/"
B = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
KEY = "custom_components/heatpump_optimizer/"
NAME = re.compile(r"^\s*FAIL\s+(.+?)(?:  \[.*)?\s*$")
# taken at import: scripts under test replace these
MONO = time.monotonic
fork, waitpid, read, write, select_ = os.fork, os.waitpid, os.read, os.write, select.select
killpg, _exit, pipe, close, dup2, setsid = os.killpg, os._exit, os.pipe, os.close, os.dup2, os.setsid
unlink, makedirs, rmtree, walk, chmod = os.unlink, os.makedirs, shutil.rmtree, os.walk, os.chmod


def append(path, row):
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    write(fd, (json.dumps(row) + "\n").encode())
    close(fd)


def units(script):
    """The script's top-level statements, each compiled as the file compiles it."""
    src = Path(script).read_text()
    tree, flags = ast.parse(src), 0
    for n in tree.body:
        if isinstance(n, ast.ImportFrom) and n.module == "__future__":
            for a in n.names:
                flags |= getattr(__import__("__future__"), a.name).compiler_flag
    units.imports = {k for k, st in enumerate(tree.body) if isinstance(st, (ast.Import, ast.ImportFrom))}
    codes = [compile(ast.Module(body=[st], type_ignores=[]), os.path.abspath(script), "exec",
                     flags=flags, dont_inherit=True) for st in tree.body]
    main = types.ModuleType("__main__")
    main.__file__, main.__doc__ = os.path.abspath(script), ast.get_docstring(tree)
    return codes, main


def enter(script, args):
    """What `python script args` sets up, with this file's own directory gone from the path."""
    sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") not in (HERE, os.path.abspath("tests"))]
    sys.path.insert(0, os.path.abspath("tests"))
    codes, main = units(script)
    sys.modules["__main__"] = main
    sys.argv = [script, *args]
    return codes, main.__dict__


def table():
    sys.path.insert(0, "tests")
    import mutation_table as mt
    return mt


# ---------------------------------------------------------------- trace

def trace_inner(script, out, args):
    codes, g = enter(script, args)
    low = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    log = fcntl.fcntl(low, fcntl.F_DUPFD_CLOEXEC, 901)
    close(low)
    rc = 0
    try:
        for c in codes:
            write(log, f"{MONO()}\n".encode())
            exec(c, g)
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else int(e.code is not None)
    except BaseException:
        traceback.print_exc()
        rc = 1
    write(log, f"{MONO()}\nend {rc} {len(codes)}\n".encode())
    sys.stdout.flush()
    _exit(rc & 255)


def trace(script):
    mt = table()
    args, env = mt.drive_spec(script, B)
    stem = Path(script).stem
    d = W + "ctrace/" + stem + ".d"
    rmtree(d, ignore_errors=True)
    makedirs(d)
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONUNBUFFERED": "1", **env, "D3TRACE": d}
    with open(d + "/out", "w") as o, open(d + "/err", "w") as e:
        subprocess.run([os.environ["D3_TRPY"], os.path.abspath(__file__), "trace-inner", script, d + "/units", *args],
                       env=env, stdout=o, stderr=e, stdin=subprocess.DEVNULL, start_new_session=True)
    u = open(d + "/units").read().split("\n")
    end = next((x for x in u if x.startswith("end")), "end -1 0").split()
    starts = [float(x) for x in u if x and not x.startswith("end")]
    first = collections.defaultdict(dict)
    for f in Path(d).glob("[0-9]*.txt"):
        for l in open(f):
            p = l.split()
            if len(p) != 3:
                continue
            k = max(0, bisect.bisect_right(starts, float(p[0])) - 1)
            if k < first[p[1]].get(int(p[2]), 1 << 30):
                first[p[1]][int(p[2])] = k
    out = open(d + "/out").read()
    fails = sorted({m.group(1) for m in map(NAME.match, out.splitlines()) if m})
    failed = mt.failing_count(mt.ScriptRun(int(end[1]), 0, 0, out, open(d + "/err").read()[-20000:]))
    Path(W + "ctrace/" + stem + ".json").write_text(json.dumps(dict(
        script=script, rc=int(end[1]), nunits=int(end[2]), fails=fails, failed=failed,
        secs=round(starts[-1] - starts[0], 1), starts=[round(s - starts[0], 3) for s in starts], first=first)))
    print(script, "rc", end[1], "units", end[2], "fails", len(fails), "secs", round(starts[-1] - starts[0]))


def region(nodes, line):
    """The lines whose execution is the execution of `line`: its innermost simple statement or header."""
    best, size = (line, line), 1 << 30
    for n in nodes:
        a = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])])
        body = getattr(n, "body", None)
        if body:
            b0 = body[0]
            b = max(n.lineno, min([b0.lineno] + [d.lineno for d in getattr(b0, "decorator_list", [])]) - 1)
        else:
            b = n.end_lineno
        if a <= line <= b and b - a < size:
            best, size = (a, b), b - a
    return best


def inside(nodes, line):
    """Whether `line` sits in a function's body, where no import runs it."""
    return any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.body[0].lineno <= line <= n.end_lineno
               for n in nodes) and not any(isinstance(n, ast.ClassDef) and n.lineno <= line <= n.end_lineno and any(
                   isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.lineno < n.lineno <= f.end_lineno
                   for f in nodes) for n in nodes)


def plan(script, ids):
    """{unit: [site]} of the first statement that executes each mutant, and the sites without one."""
    S = {s["id"]: s for s in json.load(open(W + "sites.json"))}
    tr = json.load(open(W + "ctrace/" + Path(script).stem + ".json"))
    nodes, at, never = {}, collections.defaultdict(list), []
    for i in ids:
        if i.startswith("null:"):
            at[int(i[5:])].append(dict(id=i))
            continue
        s = S[i]
        f = s["file"]
        if f not in nodes:
            nodes[f] = [n for n in ast.walk(ast.parse(Path(f).read_text()))
                        if isinstance(n, (ast.stmt, ast.ExceptHandler))]
        a, b = region(nodes[f], s["line"])
        hit = [tr["first"].get(f, {}).get(str(n)) for n in range(a, b + 1)]
        hit = [h for h in hit if h is not None]
        if hit:
            at[min(hit)].append(dict(s, region=(a, b), inside=inside(nodes[f], s["line"])))
        else:
            never.append(i)
    return tr, at, never


# ---------------------------------------------------------------- the child

LIBC = ctypes.CDLL(None, use_errno=True)
KEEP = []


def mount(target, upper):
    opts = f"lowerdir={target},upperdir={upper}/u,workdir={upper}/w,userxattr"
    makedirs(upper + "/u")
    makedirs(upper + "/w")
    if LIBC.mount(b"overlay", target.encode(), b"overlay", 0, opts.encode()):
        raise OSError(ctypes.get_errno(), "mount " + target)


def private(tree, tmp, scratch):
    """This process's own copy-on-write view of the worktree and of TMPDIR, at the same paths."""
    uid, gid = os.getuid(), os.getgid()
    if LIBC.unshare(0x10000000 | 0x00020000):
        raise OSError(ctypes.get_errno(), "unshare")
    for name, text in (("setgroups", "deny"), ("uid_map", f"{uid} {uid} 1"), ("gid_map", f"{gid} {gid} 1")):
        with open("/proc/self/" + name, "w") as f:
            f.write(text)
    mount(tree, scratch + "/tree")
    mount(tmp, scratch + "/tmp")
    os.chdir(tree)


def codes_of(code, out):
    out.append(code)
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            codes_of(c, out)
    return out


def remap(site):
    """Write the mutant; give the functions already built from the file the mutated code."""
    p = Path(os.path.abspath(site["file"]))
    path, text = str(p), p.read_text()
    lines = text.splitlines(True)
    assert lines[site["line"] - 1].rstrip("\n") == site["old"]
    lines[site["line"] - 1] = site["new"] + "\n"
    new = "".join(lines)
    for c in (p.parent / "__pycache__").glob(p.stem + ".*.pyc"):
        c.unlink(missing_ok=True)
    p.write_text(new)
    linecache.clearcache()
    if not any(getattr(m, "__file__", None) == path for m in list(sys.modules.values())):
        return None
    a = codes_of(compile(text, path, "exec", dont_inherit=True), [])
    b = codes_of(compile(new, path, "exec", dont_inherit=True), [])
    key = lambda c: (c.co_qualname, c.co_firstlineno)
    if [key(c) for c in a] == [key(c) for c in b]:
        pairs = list(zip(a, b))
    else:
        # a lambda or comprehension added or dropped on the line: the functions around it still map
        da, db = collections.Counter(map(key, a)), {key(c): c for c in b}
        nb = collections.Counter(map(key, b))
        pairs = [(x, db[key(x)]) for x in a if da[key(x)] == 1 and nb[key(x)] == 1]
    m = {}
    for x, y in pairs:
        if x in m and m[x] != y:
            return "two functions share one code"
        m[x] = y
    m = {x: y for x, y in m.items() if x != y}
    for f in gc.get_objects():
        if type(f) is types.FunctionType:
            if f.__code__ in m:
                f.__code__ = m[f.__code__]
        elif type(f) is types.GeneratorType and f.gi_code in m or type(f) is types.CoroutineType and f.cr_code in m:
            return "a running generator of the function is open"
    return None


def settle():
    """Drop what a fork does not carry: the parent's solve worker, executor threads."""
    for m in list(sys.modules.values()):
        if KEY in (getattr(m, "__file__", None) or "") and m.__dict__.get("_PROCESS_WORKER") is not None:
            KEEP.append(m._PROCESS_WORKER)
            m._PROCESS_WORKER = None
    for x in gc.get_objects():
        if isinstance(x, concurrent.futures.ThreadPoolExecutor):
            x._threads = set()
            x._idle_semaphore = threading.Semaphore(0)


def child(site, codes, g, u, fdout, scratch, tree, tmp):
    setsid()
    dup2(fdout, 1)
    close(fdout)
    e = os.open(scratch + "/err", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    dup2(e, 2)
    close(e)
    rc = 0
    try:
        private(tree, tmp, scratch)
        loaded = "file" in site and any(getattr(m, "__file__", None) == os.path.abspath(site["file"])
                                        for m in list(sys.modules.values()))
        why = remap(site) if "file" in site else None
        if "file" in site and "d3memo" in sys.modules:
            sys.modules["d3memo"].set_mutant(site["file"], *site["region"],
                                             site["inside"] and loaded and u not in units.imports)
        settle()
    except BaseException as x:
        why = repr(x)
    if why:
        fd = os.open(scratch + "/no", os.O_WRONLY | os.O_CREAT, 0o644)
        write(fd, why.encode())
        _exit(99)
    try:
        for c in codes[u:]:
            exec(c, g)
    except SystemExit as x:
        rc = x.code if isinstance(x.code, int) else int(x.code is not None)
        if x.code is not None and not isinstance(x.code, int):
            print(x.code, file=sys.stderr)
    except BaseException:
        traceback.print_exc()
        rc = 1
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    finally:
        _exit(rc & 255)


# ---------------------------------------------------------------- the parent

def watch(pid, fd, base_fails, limit):
    """Read the child's output to its end, its first new FAIL line, or the limit."""
    buf, out, t0 = b"", [], MONO()
    rc = first = None
    while True:
        r, _, _ = select_([fd], [], [], 0.1 if rc is None else 0)
        data = read(fd, 1 << 16) if r else b""
        if data:
            buf += data
            *full, buf = buf.split(b"\n")
            for l in full:
                l = l.decode("utf-8", "replace")
                out.append(l)
                m = NAME.match(l)
                if m and m.group(1) not in base_fails:
                    first = m.group(1)
                    break
        elif rc is None and r:
            select_([], [], [], 0.05)          # end of file before the exit
        ended = rc is not None and not data
        if first is None and rc is None:
            p, st = waitpid(pid, os.WNOHANG)
            if p:
                rc = os.waitstatus_to_exitcode(st)
        late = rc is None and first is None and MONO() - t0 > limit
        if first is not None or late or ended:
            try:
                killpg(pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            if rc is None:
                waitpid(pid, 0)
            out.append(buf.decode("utf-8", "replace"))
            return rc, first, late, "\n".join(out), round(MONO() - t0, 1)


def clear(path):
    """The overlay's work directory is left without permissions: open it before removing."""
    for d, ds, _ in walk(path):
        for x in ds:
            try:
                chmod(os.path.join(d, x), 0o700)
            except OSError:
                pass
    rmtree(path, ignore_errors=True)


def run_inner(script, ids, outp, args):
    mt = table()
    Run, count = mt.ScriptRun, mt.failing_count
    tree, tmp, scr = os.getcwd(), os.environ["TMPDIR"], os.environ["D3_SCRATCH"]
    tr, at, never = plan(script, json.load(open(ids)))
    for i in never:
        append(outp, dict(site=i, script=script, status="unreached", method="ckpt"))
    last, nfail, n = max(at, default=-1), set(tr["fails"]), 0
    for k in [k for k in sys.modules if k == "mutation_table"]:
        del sys.modules[k]
    codes, g = enter(script, args)
    assert len(codes) == tr["nunits"], (len(codes), tr["nunits"])
    for u, c in enumerate(codes):
        if u > last:
            break
        for s in at.get(u, ()):
            sys.stdout.flush()
            sys.stderr.flush()
            n += 1
            scratch = f"{scr}/c{os.getpid()}-{n}"
            makedirs(scratch)
            r, w = pipe()
            pid = fork()
            if pid == 0:
                close(r)
                child(s, codes, g, u, w, scratch, tree, tmp)
            close(w)
            rc, first, late, out, secs = watch(pid, r, nfail, 3 * (tr["secs"] - tr["starts"][u]) + 900)
            close(r)
            err = ""
            if os.path.exists(scratch + "/err"):
                with open(scratch + "/err", errors="replace") as f:
                    err = f.read()[-20000:]
            if os.path.exists(scratch + "/no"):
                with open(scratch + "/no") as f:
                    st, check = "nofork", f.read()
            elif first:
                st, check = "killed", first
            elif late:
                st, check = "late", ""
            elif rc < 0:
                st, check = "error", f"signal {-rc}"
            else:
                with open(os.environ["D3_OUT"], errors="replace") as f:
                    out = f.read() + out
                new = sorted({m.group(1) for m in map(NAME.match, out.splitlines()) if m} - nfail)
                bad = rc != 0 and count(Run(rc, 0, secs, out, err)) > tr["failed"]
                st = "killed" if bad else "survived"
                check = (new or [(err.strip().splitlines() or [""])[-1]])[0] if bad else ""
            append(outp, dict(site=s["id"], script=script, status=st, check=check[:200], secs=secs, unit=u,
                              load=float(open("/proc/loadavg").read().split()[0]), method="ckpt"))
            clear(scratch)
        exec(c, g)
    _exit(0)


def whole_inner(script, outdir, args):
    memo = sys.modules.get("d3memo")
    codes, g = enter(script, args)
    rc, t = 0, MONO()
    try:
        for c in codes:
            exec(c, g)
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else int(e.code is not None)
    except BaseException:
        traceback.print_exc()
        rc = 1
    sys.stdout.flush()
    append(outdir + "/whole.jsonl", dict(script=script, rc=rc, secs=round(MONO() - t, 1), mode=os.environ.get(
        "D3MEMO_MODE", "") if memo else "", stats=memo.STATS if memo else {}))
    _exit(rc & 255)


def whole(script, outdir):
    """One clean run to the end: its output in OUTDIR/<script>.out, its time and d3memo's counts in whole.jsonl."""
    args, env = table().drive_spec(script, B)
    makedirs(outdir, exist_ok=True)
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONUNBUFFERED": "1", **env}
    with open(f"{outdir}/{Path(script).stem}.out", "w") as o, open(f"{outdir}/{Path(script).stem}.err", "w") as e:
        subprocess.run([sys.executable, os.path.abspath(__file__), "whole-inner", script, outdir, *args], env=env,
                       stdout=o, stderr=e, stdin=subprocess.DEVNULL, start_new_session=True)


def run(script, ids, outp):
    """One clean run of `script` in the current worktree that forks a child per site of `ids`."""
    args, env = table().drive_spec(script, B)
    scr = os.environ["D3_SCRATCH"]
    makedirs(scr, exist_ok=True)
    tag = f"{scr}/{Path(script).stem}-{os.getpid()}"
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONUNBUFFERED": "1", **env, "D3_OUT": tag + ".out"}
    with open(tag + ".out", "w") as o, open(tag + ".err", "w") as e:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "run-inner", script, ids, outp, *args], env=env,
                           stdout=o, stderr=e, stdin=subprocess.DEVNULL, start_new_session=True)
    if p.returncode:
        print(script, "rc", p.returncode, open(tag + ".err").read()[-1500:])
    for x in (".out", ".err"):
        unlink(tag + x)
    return p.returncode


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "trace":
        trace(a[2])
    elif a[1] == "trace-inner":
        trace_inner(a[2], a[3], a[4:])
    elif a[1] == "whole":
        whole(a[2], os.path.abspath(a[3]))
    elif a[1] == "whole-inner":
        whole_inner(a[2], a[3], a[4:])
    elif a[1] == "run":
        sys.exit(run(a[2], a[3], a[4]))
    elif a[1] == "run-inner":
        run_inner(a[2], a[3], a[4], a[5:])
