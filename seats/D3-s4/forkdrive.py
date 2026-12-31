"""Drive many mutants through one flat test script, forking at each section boundary.

metric: per mutant, the first section of SCRIPT in which a check fails (or an exception escapes) that is green at the baseline
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/forkdrive.py reach SCRIPT OUT.json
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

def spans(path):
    tree = ast.parse(open(path).read(), path)
    out, cur = [], []
    for n in tree.body:
        sec = isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute) and n.value.func.attr == "section"
        main = isinstance(n, ast.If) and "__name__" in ast.dump(n.test)
        if (sec or main) and cur:
            out.append(cur); cur = []
        cur.append(n)
    out.append(cur)
    return [compile(ast.Module(body=b, type_ignores=[]), path, "exec", dont_inherit=True) for b in out], [b[0].lineno for b in out]

def namespace(path):
    m = types.ModuleType("__main__"); m.__file__ = path; sys.modules["__main__"] = m
    sys.path[0] = os.path.dirname(os.path.abspath(path)); sys.argv = [path]
    return m.__dict__

def reach(path, out):
    mon, hits = sys.monitoring, set()
    def line(code, no):
        if PKG in code.co_filename: hits.add((code.co_filename.split(PKG)[1], no))
        return mon.DISABLE
    mon.use_tool_id(mon.COVERAGE_ID, "reach"); mon.register_callback(mon.COVERAGE_ID, mon.events.LINE, line)
    mon.set_events(mon.COVERAGE_ID, mon.events.LINE)
    codes, linenos = spans(path); ns = namespace(path); rows = []; rc = None
    for c, ln in zip(codes, linenos):
        hits.clear(); mon.restart_events(); t = time.time()
        try: exec(c, ns)
        except SystemExit as e: rc = e.code
        d = {}
        for f, n in hits: d.setdefault(f, []).append(n)
        rows.append({"line": ln, "s": round(time.time() - t, 3), "hits": d})
        if rc is not None: break
    json.dump({"rc": rc, "spans": rows}, open(out, "w"))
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
    if a.keys() != b.keys(): return None
    diff = [k for k in a if own(a[k]) != own(b[k])]
    if not diff: return "same"
    OPT = 0x02
    if any(not a[k].co_flags & OPT for k in diff): return None
    keys = set(diff)
    for k in a:  # enclosing functions carry the new nested code in their constants
        if a[k].co_flags & OPT and any(isinstance(c, types.CodeType) and (keys & tree_of(c).keys()) for c in a[k].co_consts): keys.add(k)
    if any(a[k].co_freevars != b[k].co_freevars for k in keys): return None
    return {k: b[k] for k in keys}

def serve_mutant(mut):
    """Modules imported after the fork load the mutated source (the swap covers those already loaded)."""
    import importlib.machinery as im
    p = os.path.join(ROOT, mut["file"]); ls = open(p).read().splitlines(True); ls[mut["line"] - 1] = mut["new"] + "\n"; new = "".join(ls)
    real = im.SourceFileLoader.get_code
    def get_code(self, name):
        if os.path.abspath(self.path).endswith(mut["file"]): return compile(new, self.path, "exec", dont_inherit=True)
        return real(self, name)
    im.SourceFileLoader.get_code = get_code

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
        if plan is None: rec(m, "noswap"); continue
        f = m["file"].split(PKG)[1]
        sp = [i for i, r in enumerate(R["spans"]) if m["line"] in r["hits"].get(f, ())]
        # a multi-line statement reports its first line: widen to the enclosing function's span
        if not sp:
            ks = [k for k in plan]; ends = {}
            for k in ks:
                ns_ = [x[2] for x in plan[k].co_lines() if x[2]]; ends[k] = (min(ns_), max(ns_))
            lo, hi = min(e[0] for e in ends.values()), max(e[1] for e in ends.values())
            sp = [i for i, r in enumerate(R["spans"]) if any(lo < x <= hi for x in r["hits"].get(f, ()))]
            if not sp: rec(m, "unreached"); continue
        lo_s, hi_s = float(os.environ.get("MINSPAN", "-1")), float(os.environ.get("MAXSPAN", "1e9"))
        sp = [i for i in sp if lo_s < R["spans"][i]["s"] <= hi_s]
        if not sp: rec(m, "othertier"); continue
        live[m["key"]] = {"m": m, "plan": plan, "sp": set(sp), "last": max(sp), "to": 0, "ran": 0}
    if not live: return
    codes, _ = spans(path); ns = namespace(path); lastspan = max(v["last"] for v in live.values())
    # the parent's own check output is not wanted
    devnull = open(os.devnull, "w"); real = sys.stdout; sys.stdout = devnull
    for i, c in enumerate(codes):
        if i > lastspan or not live: break
        todo = [v for v in live.values() if i in v["sp"]]
        if todo:
            idx = {}
            for o in gc.get_objects():
                if type(o) is types.FunctionType and PKG in o.__code__.co_filename:
                    idx.setdefault((o.__code__.co_filename.split(PKG)[1], o.__code__.co_qualname, o.__code__.co_firstlineno), []).append(o)
            running = {}; limit = 3 * R["spans"][i]["s"] + 20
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
                        for (q, ln), new in v["plan"].items():
                            for fn in idx.get((v["m"]["file"].split(PKG)[1], q, ln), ()): fn.__code__ = new
                        serve_mutant(v["m"])
                        sys.stdout = Out(w, known); sys.stderr = devnull; gc.enable()
                        try: exec(c, ns)
                        except SystemExit as e: os.write(w, (f"Kexit {e.code}" if e.code else "S").encode()); os._exit(0)
                        except BaseException as e: os.write(w, f"Kraised {type(e).__name__}: {e}"[:300].encode()); os._exit(0)
                        os.write(w, b"S")
                    finally: os._exit(0)
                os.close(w); running[pid] = (v, r, time.time(), s)
            reap(True)
        for k in [k for k, v in live.items() if v["last"] <= i]:
            v = live.pop(k); rec(v["m"], "timeout" if v["to"] else "odd" if v.get("odd") else "survived", ran=v["ran"])
        t = time.time()
        try: exec(c, ns)
        except SystemExit: break
        print(f"span {i}/{lastspan} todo {len(todo)} live {len(live)} parent {time.time()-t:.1f}s", file=sys.stderr, flush=True)
    for v in live.values(): rec(v["m"], "survived", ran=v["ran"], note="script ended")
    fh.flush(); os._exit(0)

if __name__ == "__main__":
    reach(*sys.argv[2:4]) if sys.argv[1] == "reach" else drive(*sys.argv[2:6])
