"""Drive many mutants through one flat test script, forking at each section boundary.

metric: per mutant, the first section of SCRIPT in which a check fails (or an exception escapes) that is green at the baseline
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/forkdrive.py reach SCRIPT OUT.json [fine]
     PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/forkdrive.py drive SCRIPT REACH.json ANCHORS.txt OUT.jsonl
expected: one JSON line per mutant: killed (span, line), survived, timeout, noswap (needs an on-disk run) or same-bytecode
env: MINSPAN < section seconds <= MAXSPAN picks the sections of this tier; "othertier" means none of the reaching ones is in it
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
A child starts from the baseline state of the earlier sections, so a survivor here is a candidate only: diskdrive.py confirms it.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, fcntl, gc, json, marshal, re, signal, sys, time, types
ROOT = os.getcwd()
PKG = "custom_components/heatpump_optimizer/"
SLOTS = os.path.expanduser("~/s4work/slots")
NSLOTS = int(os.environ.get("DRIVE_SLOTS", "4"))
FAIL = re.compile(r"^\s*(?:FAIL\b|\[?FAIL)")

class _Ret(ast.NodeTransformer):
    """A main() lifted to module level: its own `return x` ends the script with x."""
    def visit_FunctionDef(self, n): return n
    visit_AsyncFunctionDef = visit_Lambda = visit_ClassDef = visit_FunctionDef
    def visit_Return(self, n):
        return ast.fix_missing_locations(ast.copy_location(ast.Raise(ast.Call(ast.Name("SystemExit", ast.Load()), [n.value] if n.value else [], []), None), n))

def lifted(tree):
    """main()'s statements, one group each; a `for section in sections` loop gives one group per section."""
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"); out = []
    for n in _Ret().visit(ast.Module(main.body, [])).body:
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Name) and n.iter.id == "sections":
            count = next(len(m.value.elts) for m in main.body if isinstance(m, ast.Assign) and isinstance(m.value, ast.List) and m.targets[0].id == "sections")
            for i in range(count):
                sel = ast.fix_missing_locations(ast.copy_location(ast.parse(f"section = sections[{i}]").body[0], n)); out.append([sel, *n.body])
        else: out.append([n])
    return out

def spans(path, cuts=None):
    """The script's sections; with ``cuts`` (statement indexes, or "all") the finer pieces `reach fine` measured."""
    tree = ast.parse(open(path).read(), path)
    if cuts is not None:
        cuts = list(range(len(tree.body))) if cuts == "all" else cuts
        out = [tree.body[a:b] for a, b in zip(cuts, [*cuts[1:], len(tree.body)])]
        return [compile(ast.Module(body=b, type_ignores=[]), path, "exec", dont_inherit=True) for b in out], [b[0].lineno for b in out]
    if os.path.basename(path) in ("guard_pins.py", "setup_check.py"):
        out = [tree.body[:-1], *lifted(tree)]
        return [compile(ast.Module(body=b, type_ignores=[]), path, "exec", dont_inherit=True) for b in out], [b[0].lineno for b in out]
    out, cur = [], []
    for n in tree.body:
        sec = isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute) and n.value.func.attr == "section"
        main = isinstance(n, ast.If) and "__name__" in ast.dump(n.test)
        if (sec or main) and cur:
            out.append(cur); cur = []
        cur.append(n)
    out.append(cur)
    return [compile(ast.Module(body=b, type_ignores=[]), path, "exec", dont_inherit=True) for b in out], [b[0].lineno for b in out]

def sections(path, cuts):
    """For each chunk, the index one past the last chunk a child must run so that what it computed is also checked."""
    body = ast.parse(open(path).read(), path).body; ends = [*cuts[1:], len(body)]
    opens = [any(isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, "attr", "") == "section" for n in body[a:b]) for a, b in zip(cuts, ends)]
    return [next((j + 1 for j in range(i + 1, len(cuts)) if opens[j]), len(cuts)) for i in range(len(cuts))]

def readers(mut):
    """Lines of the package, inside functions, that read the constant ``mut`` rewrites: {file: {line}}."""
    name = re.match(r"\s*(\w+)", mut["old"]).group(1); out = {}
    for base, _, fs in os.walk(os.path.join(ROOT, PKG)):
        for f in fs:
            if f.endswith(".py") and name in (src := open(os.path.join(base, f)).read()):
                for fn in ast.walk(ast.parse(src)):
                    if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        for n in ast.walk(fn):
                            if isinstance(n, ast.stmt) and not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and any(getattr(x, "id", getattr(x, "attr", None)) == name for x in ast.walk(n) if isinstance(x, (ast.Name, ast.Attribute))):
                                out.setdefault(os.path.relpath(os.path.join(base, f), os.path.join(ROOT, PKG)), set()).update(range(n.lineno, n.end_lineno + 1))
    return out

def namespace(path):
    m = types.ModuleType("__main__"); m.__file__ = path; sys.modules["__main__"] = m
    sys.path[0] = os.path.dirname(os.path.abspath(path)); sys.argv = [path]
    return m.__dict__

def reach(path, out, fine=False):
    mon, hits = sys.monitoring, set()
    def line(code, no):
        if PKG in code.co_filename: hits.add((code.co_filename.split(PKG)[1], no))
        return mon.DISABLE
    mon.use_tool_id(mon.COVERAGE_ID, "reach"); mon.register_callback(mon.COVERAGE_ID, mon.events.LINE, line)
    mon.set_events(mon.COVERAGE_ID, mon.events.LINE)
    codes, linenos = spans(path, "all" if fine else None); ns = namespace(path); rows = []; rc = None
    for c, ln in zip(codes, linenos):
        hits.clear(); mon.restart_events(); t = time.time()
        try: exec(c, ns)
        except SystemExit as e: rc = e.code
        d = {}
        for f, n in hits: d.setdefault(f, []).append(n)
        rows.append({"line": ln, "s": round(time.time() - t, 3), "hits": d})
        if rc is not None: break
    doc = {"rc": rc, "spans": rows}
    if fine:  # merge neighbours up to 3 s, so a child costs seconds and a fork is worth it
        cuts, merged = [], []
        for i, r in enumerate(rows):
            if merged and merged[-1]["s"] + r["s"] <= 3.0:
                merged[-1]["s"] = round(merged[-1]["s"] + r["s"], 3)
                for f, ns_ in r["hits"].items(): merged[-1]["hits"][f] = sorted({*merged[-1]["hits"].get(f, []), *ns_})
            else: cuts.append(i); merged.append({"line": r["line"], "s": r["s"], "hits": dict(r["hits"])})
        doc = {"rc": rc, "spans": merged, "cuts": cuts}
    json.dump(doc, open(out, "w"))
    print("REACH", path, "rc", rc, "spans", len(rows)); sys.stdout.flush(); os._exit(0 if not rc else 1)

def tree_of(code, pre=""):
    out = {(code.co_qualname, code.co_firstlineno): code}
    for k in code.co_consts:
        if isinstance(k, types.CodeType): out.update(tree_of(k))
    return out

def own(code):  # a code object's identity without its nested code
    return (code.co_code, tuple(c if not isinstance(c, types.CodeType) else (c.co_qualname, c.co_firstlineno) for c in code.co_consts).__repr__(),
            code.co_names, code.co_varnames, code.co_freevars, code.co_cellvars, code.co_exceptiontable)

def swap_plan(mut):
    """'same' | None (module or class level: needs disk) | {key: new code} for every function to swap."""
    p = os.path.join(ROOT, mut["file"]); src = open(p).read(); ls = src.splitlines(True)
    ls[mut["line"] - 1] = mut["new"] + "\n"
    a = tree_of(compile(src, p, "exec", dont_inherit=True)); b = tree_of(compile("".join(ls), p, "exec", dont_inherit=True))
    diff = [k for k in a if k not in b or own(a[k]) != own(b[k])]  # a guard switched off may take a generator expression with it
    if not diff: return "same"
    OPT = 0x02
    if any(not a[k].co_flags & OPT for k in diff if k in b): return None
    keys = set(diff)
    for k in a:  # enclosing functions carry the new nested code in their constants
        if a[k].co_flags & OPT and any(isinstance(c, types.CodeType) and (keys & tree_of(c).keys()) for c in a[k].co_consts): keys.add(k)
    return {k: b[k] for k in keys if k in b and a[k].co_freevars == b[k].co_freevars} or None

def serve_mutant(mut):
    """Modules imported after the fork load the mutated source (the swap covers those already loaded)."""
    import importlib.machinery as im
    p = os.path.join(ROOT, mut["file"]); ls = open(p).read().splitlines(True); ls[mut["line"] - 1] = mut["new"] + "\n"; new = "".join(ls)
    real = im.SourceFileLoader.get_code
    def get_code(self, name):
        if os.path.abspath(self.path).endswith(mut["file"]): return compile(new, self.path, "exec", dont_inherit=True)
        return real(self, name)
    im.SourceFileLoader.get_code = get_code

DATA = (int, float, str, bytes, tuple, list, dict, set, frozenset, type(None))
def rebind(mut):
    """Module-level mutant: run the mutated module afresh and carry every changed value, default and function body over. -> changes made."""
    n = 0
    for old in [m for m in list(sys.modules.values()) if (getattr(m, "__file__", None) or "").endswith(mut["file"])]:
        new = types.ModuleType(old.__name__); new.__dict__.update({k: old.__dict__[k] for k in ("__name__", "__file__", "__package__", "__spec__", "__loader__") if k in old.__dict__})
        ls = open(old.__file__).read().splitlines(True); ls[mut["line"] - 1] = mut["new"] + "\n"
        sys.modules[old.__name__] = new
        try: exec(compile("".join(ls), old.__file__, "exec", dont_inherit=True), new.__dict__)
        finally: sys.modules[old.__name__] = old
        def carry(get, put, a, b, depth):
            c = 0
            if isinstance(a, types.FunctionType) and isinstance(b, types.FunctionType):
                if a.__code__.co_filename == b.__code__.co_filename and a.__code__.co_freevars == b.__code__.co_freevars:
                    if own(a.__code__) != own(b.__code__): a.__code__ = b.__code__; c += 1
                    if repr(a.__defaults__) != repr(b.__defaults__) or repr(a.__kwdefaults__) != repr(b.__kwdefaults__): a.__defaults__, a.__kwdefaults__ = b.__defaults__, b.__kwdefaults__; c += 1
            elif isinstance(a, (staticmethod, classmethod)) and type(a) is type(b): c += carry(None, None, a.__func__, b.__func__, depth)
            elif isinstance(a, property) and isinstance(b, property) and a.fget and b.fget: c += carry(None, None, a.fget, b.fget, depth)
            elif isinstance(a, type) and isinstance(b, type) and a.__module__ == old.__name__ and depth < 3:
                for k in list(b.__dict__):
                    if k in ("__dict__", "__weakref__", "__doc__", "__module__", "__firstlineno__", "__static_attributes__"): continue
                    if k not in a.__dict__: setattr(a, k, b.__dict__[k]); c += 1; continue
                    c += carry(None, lambda v, a=a, k=k: setattr(a, k, v), a.__dict__[k], b.__dict__[k], depth + 1)
                for k in [k for k in a.__dict__ if k not in b.__dict__ and not k.startswith("__")]: delattr(a, k); c += 1
            elif put and isinstance(b, DATA) and type(a) is type(b) and repr(a) != repr(b) and " at 0x" not in repr(b): put(b); c += 1
            elif put and isinstance(b, DATA) and type(a) is not type(b): put(b); c += 1
            return c
        for k, b in list(new.__dict__.items()):
            if k.startswith("__"): continue
            if k not in old.__dict__: setattr(old, k, b); n += 1; continue
            a = old.__dict__[k]
            def put(v, a=a):
                for m in list(sys.modules.values()):
                    d = getattr(m, "__dict__", None)
                    if d and (PKG in (getattr(m, "__file__", None) or "") or m is sys.modules["__main__"]):
                        for kk in [kk for kk, vv in list(d.items()) if vv is a and kk == k]: d[kk] = v
            n += carry(None, put, a, b, 0)
        for k in [k for k in old.__dict__ if k not in new.__dict__ and getattr(old.__dict__[k], "__module__", None) == old.__name__]: delattr(old, k); n += 1
    return n

class Out:
    encoding = "utf-8"; errors = "strict"
    def __init__(self, fd, known): self.fd, self.known, self.buf = fd, known, ""
    def write(self, s):
        self.buf += s
        while "\n" in self.buf:
            l, self.buf = self.buf.split("\n", 1)
            if FAIL.match(l) and l.split("  [")[0].strip() not in self.known:
                os.write(self.fd, ("K" + l.strip()[:300]).encode()); os._exit(0)
        return len(s)
    def flush(self): pass
    def isatty(self): return False
    def writable(self): return True

def drive(path, reachf, anchors, out):
    os.makedirs(SLOTS, exist_ok=True)
    want = set(open(anchors).read().split("\n")) - {""}; W = os.path.expanduser("~/s4work/")
    muts = [m for m in json.load(open(W + "inv.json")) if m["key"] in want]; plans = marshal.load(open(W + "plans.bin", "rb"))
    done = set()
    if os.path.exists(out): done = {json.loads(l)["key"] for l in open(out)}
    fh = open(out, "a", buffering=1); R = json.load(open(reachf)); live = {}
    base_out = reachf.replace(".json", ".out"); known = {l.split("  [")[0].strip() for l in open(base_out)} if os.path.exists(base_out) else set()
    def rec(m, res, **k): fh.write(json.dumps({"key": m["key"], "script": path, "res": res, **k}) + "\n")
    for m in muts:
        if m["key"] in done: continue
        plan = marshal.loads(plans[m["key"]])
        if isinstance(plan, list): plan = dict(plan)
        if plan == "same": rec(m, "same-bytecode"); continue
        f = m["file"].split(PKG)[1]
        if plan is None and "REBIND" not in os.environ: rec(m, "noswap"); continue
        sp = [i for i, r in enumerate(R["spans"]) if m["line"] in r["hits"].get(f, ())]
        if plan is None:
            use = readers(m) if m["kind"] == "CONST" else {}
            sp = [i for i, r in enumerate(R["spans"]) if any(use[q] & set(r["hits"].get(q, ())) for q in use)] or [i for i, r in enumerate(R["spans"]) if f in r["hits"]]; plan = {}
        if not plan and not sp: rec(m, "unreached"); continue
        # a multi-line statement reports its first line: widen to the enclosing function's span
        if not sp:
            ks = [k for k in plan]; ends = {}
            for k in ks:
                ns_ = [x[2] for x in plan[k].co_lines() if x[2]]; ends[k] = (min(ns_), max(ns_))
            lo, hi = min(e[0] for e in ends.values()), max(e[1] for e in ends.values())
            sp = [i for i, r in enumerate(R["spans"]) if any(lo < x <= hi for x in r["hits"].get(f, ()))]
            if not sp: rec(m, "unreached"); continue
        if R.get("cuts"):  # one child per section, from the first chunk that reaches the mutant to the section's end
            if "upto" not in R: R["upto"] = sections(path, R["cuts"])
            first, end = [], -1
            for i in sp:
                if i >= end - 1: first.append(i); end = R["upto"][i]
            sp = first
        lo_s, hi_s = float(os.environ.get("MINSPAN", "-1")), float(os.environ.get("MAXSPAN", "1e9"))
        sp = [i for i in sp if lo_s < R["spans"][i]["s"] <= hi_s]
        if not sp: rec(m, "othertier"); continue
        live[m["key"]] = {"m": m, "plan": plan, "sp": set(sp), "last": max(sp), "to": 0, "ran": 0}
    if not live: return
    prog = out + ".prog"; upto = int(open(prog).read()) if os.path.exists(prog) else -1  # sections an interrupted run finished
    codes, _ = spans(path, R.get("cuts")); ns = namespace(path); lastspan = max(v["last"] for v in live.values())
    # the parent's own check output is not wanted
    devnull = open(os.devnull, "w"); real = sys.stdout; sys.stdout = devnull
    for i, c in enumerate(codes):
        if i > lastspan or not live: break
        todo = [v for v in live.values() if i in v["sp"] and i > upto]
        if todo:
            idx = {}
            for o in gc.get_objects():
                if type(o) is types.FunctionType and PKG in o.__code__.co_filename:
                    idx.setdefault((o.__code__.co_filename.split(PKG)[1], o.__code__.co_qualname, o.__code__.co_firstlineno), []).append(o)
            running = {}; stop = R["upto"][i] if R.get("cuts") else i + 1; limit = 3 * sum(r["s"] for r in R["spans"][i:stop]) + 20
            def reap(block):
                while running:
                    for pid, (v, rfd, t0, sfd) in list(running.items()):
                        p, _st = os.waitpid(pid, os.WNOHANG)
                        if not p and time.time() - t0 > limit:
                            os.kill(pid, signal.SIGKILL); os.waitpid(pid, 0); p = pid; v["to"] += 1
                        if p:
                            msg = os.read(rfd, 4096).decode(errors="replace"); os.close(rfd); os.close(sfd); del running[pid]
                            v["ran"] += 1
                            if msg.startswith("K"):
                                rec(v["m"], "killed", span=i, why=msg[1:]); live.pop(v["m"]["key"], None)
                            elif not msg.startswith("S"): v["odd"] = v.get("odd", 0) + 1
                    if not block: return
                    if running: time.sleep(0.01)
            for v in todo:
                while len(running) >= NSLOTS: reap(False); time.sleep(0.005)
                reap(False)
                s = None
                while s is None:
                    for n in range(NSLOTS):
                        fd = os.open(f"{SLOTS}/{n}", os.O_CREAT | os.O_RDWR)
                        try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB); s = fd; break
                        except OSError: os.close(fd)
                    if s is None: reap(False); time.sleep(0.01)
                r, w = os.pipe(); pid = os.fork()
                if pid == 0:
                    try:
                        os.close(r); os.setpgid(0, 0); gc.disable()
                        if not v["plan"]:
                            try: changed = rebind(v["m"])
                            except Exception as e: os.write(w, f"Kimport raised {type(e).__name__}: {e}"[:300].encode()); os._exit(0)
                            loaded = any((getattr(m_, "__file__", None) or "").endswith(v["m"]["file"]) for m_ in list(sys.modules.values()))
                            if loaded and not changed: os.write(w, b"Nochange"); os._exit(0)
                        for (q, ln), new in v["plan"].items():
                            for fn in idx.get((v["m"]["file"].split(PKG)[1], q, ln), ()): fn.__code__ = new
                        serve_mutant(v["m"])
                        sys.stdout = Out(w, known); sys.stderr = devnull; gc.enable()
                        try:
                            for c_ in codes[i:stop]: exec(c_, ns)
                        except SystemExit as e: os.write(w, (f"Kexit {e.code}" if e.code else "S").encode()); os._exit(0)
                        except BaseException as e: os.write(w, f"Kraised {type(e).__name__}: {e}"[:300].encode()); os._exit(0)
                        os.write(w, b"S")
                    finally: os._exit(0)
                os.close(w); running[pid] = (v, r, time.time(), s)
            reap(True)
        for k in [k for k, v in live.items() if v["last"] <= i]:
            v = live.pop(k); rec(v["m"], "timeout" if v["to"] else "odd" if v.get("odd") else "survived", ran=v["ran"])
        if i > upto: open(prog, "w").write(str(i))
        t = time.time()
        try: exec(c, ns)
        except SystemExit: break
        print(f"span {i}/{lastspan} todo {len(todo)} live {len(live)} parent {time.time()-t:.1f}s", file=sys.stderr, flush=True)
    for v in live.values(): rec(v["m"], "survived", ran=v["ran"], note="script ended")
    fh.flush(); os._exit(0)

if __name__ == "__main__":
    reach(*sys.argv[2:4], fine="fine" in sys.argv) if sys.argv[1] == "reach" else drive(*sys.argv[2:6])
