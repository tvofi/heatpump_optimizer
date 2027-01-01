#!/usr/bin/env python3
"""Drive mutants against one test script by forking at the script's own top-level statements.

Metric: a mutant is KILLED when, with the production function's code object
replaced by the mutant's, the script's own failure count rises (or a statement
raises) in a fork taken just before a statement that executes the mutated line,
while the same fork carrying the UNMUTATED recompiled code (null control) stays
green. Everything else is UNDECIDED here and owes a real whole-script run.

Command (export root):
  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D3/s3/forkmut.py record <script> <out.json>
  ... forkmut.py drive <script> <cover.json> <mutants.json> <out.jsonl> [--jobs 4] [--units 80; the first pass ran at 12]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, 4 cores, Python 3.14.
Hooks: the production function holding each site (its __code__). Perturbation: the null
control -- the unmutated text through the same swap must be green, and is.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, asyncio, builtins, collections, gc, json, signal, sys, tempfile, time, traceback, types
import __future__

ROOT = os.getcwd()
PKG = "custom_components/heatpump_optimizer/"
AWAIT = ast.PyCF_ALLOW_TOP_LEVEL_AWAIT
FN = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)


class Ret(ast.NodeTransformer):
    def visit_FunctionDef(self, n): return n
    visit_AsyncFunctionDef = visit_Lambda = visit_ClassDef = visit_FunctionDef

    def visit_Return(self, n):
        call = ast.Call(ast.Name("SystemExit", ast.Load()), [n.value] if n.value else [], [])
        return ast.fix_missing_locations(ast.copy_location(ast.Raise(call, None), n))


def units(script):
    src = open(script).read()
    body = ast.parse(src).body
    defs = {n.name: n for n in body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    last = body[-1]
    name = next((n for n in ("main", "_main") if n in defs), None)
    if name and any(isinstance(c, ast.Call) and getattr(c.func, "id", "") == name for c in ast.walk(last)):
        inner = defs[name].body
        if script.endswith("manual_plan.py"):
            inner = inner[:1] + defs["_run"].body
        body = body[:-1] + [Ret().visit(s) for s in inner]
    return body


def step(stmt, path, flags, ns):
    code = compile(ast.Module([stmt], []), path, "exec", flags=flags | AWAIT, dont_inherit=True)
    r = eval(code, ns)
    if asyncio.iscoroutine(r):
        asyncio.run(r)


def fails(ns):
    r = ns.get("R")
    return (getattr(r, "failures", 0) or 0) + (ns.get("FAILS") if isinstance(ns.get("FAILS"), int) else 0)


def setup(script):
    path = os.path.abspath(script)
    m = types.ModuleType("__main__")
    m.__file__, m.__builtins__ = path, builtins
    sys.modules["__main__"] = m
    sys.argv = [script]
    sys.path[0] = os.path.dirname(path)
    body = units(script)
    flags = 0
    for n in body:
        if isinstance(n, ast.ImportFrom) and n.module == "__future__":
            for a in n.names:
                flags |= getattr(__future__, a.name).compiler_flag
    return path, body, flags, m.__dict__


def record(script, out):
    path, body, flags, ns = setup(script)
    mon, tid = sys.monitoring, 3
    pre = os.path.join(ROOT, PKG)
    now = collections.defaultdict(set)
    mon.use_tool_id(tid, "forkmut")

    def line(code, ln):
        f = code.co_filename
        if f.startswith(pre):
            now[f[len(pre):]].add(ln)
        elif PKG in f:
            now[f.split(PKG, 1)[1]].add(ln)
        return mon.DISABLE
    mon.register_callback(tid, mon.events.LINE, line)
    mon.set_events(tid, mon.events.LINE)
    cover, secs, rc = {}, [], 0
    try:
        for i, s in enumerate(body):
            now.clear()
            mon.restart_events()
            t = time.time()
            try:
                step(s, path, flags, ns)
            finally:
                secs.append(round(time.time() - t, 4))
                for f, ls in now.items():
                    for ln in ls:
                        cover.setdefault(f, {}).setdefault(ln, []).append(i)
    except SystemExit as e:
        rc = e.code
    except BaseException:
        traceback.print_exc()
        rc = "raised"
    mon.set_events(tid, 0)
    json.dump({"script": script, "rc": rc, "units": len(body), "ran": len(secs), "lines": [s.lineno for s in body],
               "secs": secs, "checks": getattr(ns.get("R"), "checks", None), "fails": fails(ns), "cover": cover}, open(out, "w"))
    sys.stdout.flush()
    print(f"RESULT record {script} rc={rc} units={len(body)} ran={len(secs)} secs={sum(secs):.1f}", file=sys.stderr)
    os._exit(0)


def codes(co, out):
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            out.setdefault((c.co_qualname, c.co_firstlineno), []).append(c)
            codes(c, out)
    return out


INDEX = collections.defaultdict(list)  # production file -> its live function objects


def index_and_freeze():
    """Index every production function made since the last freeze (get_objects omits frozen ones)."""
    for f in gc.get_objects():
        if type(f) is types.FunctionType and PKG in f.__code__.co_filename:
            INDEX[PKG + f.__code__.co_filename.split(PKG, 1)[1]].append(f)
    gc.freeze()


OLD, NEW = {}, {}
FOLLOW, CAP = 12, 1.5  # statements and seconds a fork runs past the covering one


def prepare(mut, null=False):
    """The code objects to install, compiled once in the parent: only those the mutant changes (null: the same ones, unmutated)."""
    key = (mut["id"], null)
    if key in NEW or not mut["fn"]:
        return
    full = os.path.join(ROOT, mut["file"])
    if mut["file"] not in OLD:
        src = open(full).read()
        OLD[mut["file"]] = (src, codes(compile(src, full, "exec", dont_inherit=True), {}))
    src, old = OLD[mut["file"]]
    L = src.splitlines()
    assert L[mut["line"] - 1] == mut["old"], mut
    L[mut["line"] - 1] = mut["new"]
    new = codes(compile("\n".join(L) + "\n", full, "exec", dont_inherit=True), {})
    sig = lambda cs: [(c.co_code, c.co_consts, c.co_names, c.co_varnames) for c in cs]  # noqa: E731
    want = [k for k, v in new.items() if sig(v) != sig(old.get(k, []))]
    NEW[key] = {k: (old if null else new)[k] for k in want if k in old}


def const_name(mut):
    return mut["old"].split("=", 1)[0].split(":", 1)[0].strip()


def const_swap(mut, null):
    """Rebind a module-level constant to the mutant's value in every loaded module holding it under its name."""
    name = const_name(mut)
    home = next((m for m in list(sys.modules.values()) if str(getattr(m, "__file__", None) or "").endswith(mut["file"])), None)
    if home is None or name not in home.__dict__:
        return 0
    was, n = home.__dict__[name], 0
    scratch = dict(home.__dict__)
    exec(mut["new"], scratch)
    for m in list(sys.modules.values()):
        d = getattr(m, "__dict__", None) or {}
        if type(d.get(name)) is type(was) and d.get(name) == was:
            d[name] = was if null else scratch[name]
            n += 1
    return n


def readers(name):
    """(file, body line) of every production function that loads the global `name`."""
    out = []
    for f in sorted(os.listdir(PKG)):
        if f.endswith(".py"):
            if PKG + f not in OLD:
                src = open(os.path.join(ROOT, PKG, f)).read()
                OLD[PKG + f] = (src, codes(compile(src, os.path.join(ROOT, PKG, f), "exec", dont_inherit=True), {}))
            for cs in OLD[PKG + f][1].values():
                for c in cs:
                    if name in c.co_names:
                        out += [(f, str(l)) for _, _, l in c.co_lines() if l]
    return out


def whole(script, mut):
    """One mutant, module-level sites included: the mutated source is what the import system compiles."""
    import importlib.machinery as im
    full, plain = os.path.join(ROOT, mut["file"]), im.SourceFileLoader.get_code

    def get_code(self, name):
        if os.path.realpath(self.path) != os.path.realpath(full):
            return plain(self, name)
        L = open(full).read().splitlines()
        assert L[mut["line"] - 1] == mut["old"]
        L[mut["line"] - 1] = mut["new"]
        return compile("\n".join(L) + "\n", full, "exec", dont_inherit=True)
    im.SourceFileLoader.get_code = get_code
    path, body, flags, ns = setup(script)
    try:
        for i, s in enumerate(body):
            step(s, path, flags, ns)
            if fails(ns):
                print(f"WHOLE KILLED unit {i} line {s.lineno}")
                sys.stdout.flush(); os._exit(3)
    except SystemExit as e:
        sys.stdout.flush(); os._exit(3 if e.code not in (0, None) else 0)
    except BaseException:
        traceback.print_exc()
        os._exit(4)
    os._exit(0)


def swap(mut, null=False):
    """Swap every live function whose bytecode the mutant changes; count them."""
    if not mut["fn"]:
        return const_swap(mut, null)
    codes_, n = NEW[(mut["id"], null)], 0
    for f in INDEX.get(mut["file"], ()):
        c = f.__code__
        cand = codes_.get((c.co_qualname, c.co_firstlineno))
        if cand and len(cand) == 1 and cand[0].co_freevars == c.co_freevars:
            f.__code__ = cand[0]
            n += 1
    return n


def child(mut, null, i, body, path, flags, ns, log, follow, cap, secs):
    os.setsid()
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    os.dup2(fd, 1); os.dup2(fd, 2)
    sys.stdout = sys.stderr = open(1, "w", buffering=1, closefd=False)
    try:
        if not swap(mut, null):
            os._exit(5)
        base, t0, res = fails(ns), time.time(), ns.get("R")
        if hasattr(res, "check"):  # leave at the first failed check of the script's own results object
            plain = type(res).check

            def check(self, name, condition, *a, **k):
                r = plain(self, name, condition, *a, **k)
                if self is res and self.failures > base:
                    os._exit(3)
                return r
            type(res).check = check
        for j in range(i, len(body)):
            if j > i and (j >= len(secs) or secs[j] > 0.3):
                break  # a heavy follow-on unit is driven at its own fork when it reaches the line
            step(body[j], path, flags, ns)
            if fails(ns) > base:
                os._exit(3)
            if j - i >= follow or time.time() - t0 > cap:
                break
    except SystemExit as e:
        os._exit(3 if e.code not in (0, None) else 0)
    except BaseException:
        traceback.print_exc()
        os._exit(4)
    os._exit(0)


def drive(script, cover, muts, out, jobs, cap_units, maxsec):
    C = json.load(open(cover))
    M = json.load(open(muts))
    seen = set()
    if os.path.exists(out):
        seen = {json.loads(l)["id"] for l in open(out)}
    path, body, flags, ns = setup(script)
    at = collections.defaultdict(list)
    left = {}
    for m in M:
        if m["id"] in seen:
            continue
        us = C["cover"].get(m["file"][len(PKG):], {}).get(str(m["probe"]), [])
        if not m["fn"]:
            us = sorted({u for f, l in readers(const_name(m)) for u in C["cover"].get(f, {}).get(l, [])})
        us = [u for u in us if C["secs"][u] < maxsec]
        if len(us) > cap_units:  # cheapest first half, then an even spread
            cheap = sorted(us, key=lambda u: C["secs"][u])[:cap_units // 2]
            us = sorted(set(cheap) | {us[k * (len(us) - 1) // (cap_units // 2 - 1)] for k in range(cap_units // 2)})
        for u in us:
            at[u].append(m)
        left[m["id"]] = [m, len(us), 0, collections.Counter()]
    fo = open(out, "a")
    tmp = tempfile.mkdtemp(prefix="forkmut-")
    nulls = {}

    def batch(i, todo):
        """todo: [(mut, null)] -> {k: (exit, tail)}, `jobs` at a time."""
        for t in todo:
            prepare(*t)
        res, live, k, cap = {}, {}, 0, max(4.0, 3 * C["secs"][i])
        while k < len(todo) or live:
            while k < len(todo) and len(live) < jobs:
                log = f"{tmp}/{k}"
                pid = os.fork()
                if pid == 0:
                    child(*todo[k], i, body, path, flags, ns, log, FOLLOW, max(CAP, C["secs"][i]), C["secs"])
                live[pid] = (k, log, time.time())
                k += 1
            pid, st = os.waitpid(-1, os.WNOHANG)
            if pid in live:
                kk, log, _ = live.pop(pid)
                txt = open(log, errors="replace").read() if os.path.exists(log) else ""
                hit = [x.strip() for x in txt.splitlines() if x.lstrip().startswith("FAIL")] or txt.strip().splitlines()[-1:]
                res[kk] = (os.waitstatus_to_exitcode(st), (hit or [""])[0][:200])
                continue
            for p, (kk, log, t) in list(live.items()):
                if time.time() - t > 20 + 6 * max(cap, CAP):
                    try:
                        os.killpg(p, signal.SIGKILL)
                    except ProcessLookupError:
                        os.kill(p, signal.SIGKILL)
                    os.waitpid(p, 0)
                    live.pop(p)
                    res[kk] = (124, "timeout")
            time.sleep(0.003)
        return res

    gc.collect(); index_and_freeze()
    for i, s in enumerate(body):
        todo = [m for m in at.get(i, []) if m["id"] in left]
        if todo:
            sys.stdout.flush(); sys.stderr.flush()
            index_and_freeze()
            res = batch(i, [(m, False) for m in todo])
            hits = [(m, res[k]) for k, m in enumerate(todo) if res[k][0] in (3, 4)]
            for k, m in enumerate(todo):
                left[m["id"]][2] += 1
                left[m["id"]][3][res[k][0]] += 1
            for f in {m["file"] for m, _ in hits}:
                nulls[(i, f)] = batch(i, [([m for m, _ in hits if m["file"] == f][0], True)] * 2)
            for m, r in hits:
                nr = nulls[(i, m["file"])]
                if all(v[0] == 0 for v in nr.values()):
                    del left[m["id"]]
                    print(json.dumps({"id": m["id"], "v": "KILLED", "script": script, "unit": i, "line": s.lineno, "exit": r[0], "check": r[1]}), file=fo, flush=True)
                else:
                    left[m["id"]][3]["null-red"] += 1
        if not any(m["id"] in left for u in at if u > i for m in at[u]):
            break
        try:
            step(s, path, flags, ns)
        except SystemExit:
            break
    for i, (m, n, tried, ex) in left.items():
        print(json.dumps({"id": i, "v": "UNDECIDED", "script": script, "covering": n, "tried": tried, "exits": {str(k): v for k, v in ex.items()}}), file=fo, flush=True)
    print(f"RESULT drive {script} mutants={len(M) - len(seen)} undecided={len(left)} bad_nulls={sum(any(v[0] for v in r.values()) for r in nulls.values())}/{len(nulls)}", file=sys.stderr)
    os._exit(0)


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d  # noqa: E731
    if a[0] == "record":
        record(a[1], os.path.abspath(a[2]))
    elif a[0] == "whole":
        whole(a[1], json.load(open(a[2])))
    else:
        FOLLOW, CAP = opt("--follow", 12), opt("--cap", 1) + 0.5
        J, U = opt("--jobs", 4), opt("--units", 80)
        drive(a[1], *map(os.path.abspath, a[2:5]), J, U, opt("--maxsec", 120))
