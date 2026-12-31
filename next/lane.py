"""Run a flat test script whole or as a set of its blocks, one top-level statement at a time.

    lane.py whole SCRIPT --rec R.json                     whole run; records links, input digests, check lines and seconds
    lane.py lane  SCRIPT --rec R.json [--rec2 R2.json] (--lane K/N | --blocks NAME#k,...) [--receipt F]
    lane.py whole SCRIPT --rec R.json --cov C.json        also: production line -> blocks that run it; file -> blocks that read it as text
    lane.py whole SCRIPT --rec R.json --watch OLD.json    looks after every statement at the names OLD could not place
    lane.py whole SCRIPT --stop                           the script as it is, up to its first FAIL that a clean run's log (--known LOG) does not print
    lane.py lane ... --stop                               end at the first FAIL (for a mutant)
    lane.py plan  SCRIPT --rec R.json --n N               what each lane would hold, without running

A link is RECORDED, not guessed: before and after each statement the objects behind every name it can reach (its own names and those of
the script's functions it can call) are fingerprinted. Who changed an object is a need of everyone who reads it later. An attribute of a
module or class of this repository, an environment variable or the working directory that was changed and put back ties the two statements
together; changed and not put back, every lane runs the statement.
In a lane every statement of its own blocks must see the inputs it saw in the whole run (digest: kinds and sizes four levels deep, values only
of plain top-level numbers and short strings; no floats). An input that differs is a red lane, even when each check printed ok. --rec2 drops inputs that differ between two whole runs,
--admitted R.json ... those that differed in an admission run (its receipts) whose check lines were all the whole run's.
"""
import __future__
import argparse, ast, builtins, collections, dis, functools, hashlib, heapq, json, os, re, sys, time, types

ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("script"); ap.add_argument("--rec"); ap.add_argument("--rec2")
ap.add_argument("--lane"); ap.add_argument("--blocks"); ap.add_argument("--n", type=int); ap.add_argument("--receipt"); ap.add_argument("--no-verify", action="store_true"); ap.add_argument("--cov"); ap.add_argument("--watch"); ap.add_argument("--stop", action="store_true"); ap.add_argument("--known"); ap.add_argument("--keep-going", action="store_true"); ap.add_argument("--admitted", nargs="*", default=[])
A = ap.parse_args()
ROOT = os.getcwd(); SRC = open(A.script).read(); T = ast.parse(SRC).body
FL = 0
for n in T:
    if isinstance(n, ast.ImportFrom) and n.module == "__future__":
        for a in n.names: FL |= getattr(__future__, a.name).compiler_flag
CODE = [compile(ast.Module([n], []), A.script, "exec", flags=FL, dont_inherit=True) for n in T]
FUN = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)



def title(n):
    c = getattr(n, "value", None)
    if isinstance(n, ast.Expr) and isinstance(c, ast.Call) and getattr(c.func, "attr", "") == "section" and c.args:
        a = c.args[0]
        return a.value if isinstance(a, ast.Constant) else ast.unparse(a)


# the script's results counter: the object whose .section() opens its blocks. Every check raises it, no code under test reads it
COUNTER = {n.value.func.value.id for n in T if title(n) is not None and isinstance(n.value.func.value, ast.Name)} | {"__annotations__"}


SEC, seen, cur = [], collections.Counter(), None
for n in T:
    t = title(n)
    if t is not None: seen[t] += 1; cur = f"{t}#{seen[t]}"
    SEC.append(cur)
BLK = list(dict.fromkeys(s for s in SEC if s))
TAIL = {i for i, n in enumerate(T) if i > len(T) - 6 and "exit" in ast.dump(n)[:400]}


@functools.lru_cache(None)
def code_names(c):
    r = set()
    for i in dis.get_instructions(c):
        if i.opname.startswith(("LOAD_NAME", "LOAD_GLOBAL")): r.add(i.argval)
    for k in c.co_consts:
        if isinstance(k, types.CodeType): r |= code_names(k)
    return frozenset(r)


@functools.lru_cache(None)
def fed(i):
    """Names statement i reads: those a path of its bytecode loads (or deletes) before storing them, and all its inner code loads. The value a loop
    variable had before `for _c in ...: use(_c)` is no input; counting it linked every block that uses a common scratch name to every earlier one."""
    c = CODE[i]; ins = [x for x in dis.get_instructions(c)]; at = {x.offset: k for k, x in enumerate(ins)}
    names = frozenset(x.argval for x in ins if x.opname in ("STORE_NAME", "STORE_GLOBAL"))
    if not names: return code_names(c)
    hand = [(e.start, e.end, at[e.target]) for e in dis._parse_exception_table(c)]
    IN = {0: frozenset()}; todo, out = [0], set()
    while todo:
        k = todo.pop(); x = ins[k]; have = IN[k]
        if x.opname in ("STORE_NAME", "STORE_GLOBAL"): new = have | {x.argval}
        elif x.opname == "DELETE_NAME": new = have - {x.argval}
        else: new = have
        go = [(t, have) for a, b, t in hand if a <= x.offset < b]
        if x.opcode in dis.hasjump: go.append((at[x.argval], new))
        if k + 1 < len(ins) and not x.opname.startswith(("RETURN", "RAISE", "RERAISE", "JUMP_FORWARD", "JUMP_BACKWARD")): go.append((k + 1, new))
        for t, h in go:
            n = IN[t] & h if t in IN else h
            if t not in IN or n != IN[t]: IN[t] = n; todo.append(t)
    for k, have in IN.items():
        if ins[k].opname in ("LOAD_NAME", "LOAD_GLOBAL", "DELETE_NAME", "DELETE_GLOBAL") and ins[k].argval not in have: out.add(ins[k].argval)
    for k in c.co_consts:
        if isinstance(k, types.CodeType): out |= code_names(k)
    return frozenset(out)


@functools.lru_cache(None)
def binds(i):
    w = {x.argval for x in dis.get_instructions(CODE[i]) if x.opname in ("STORE_NAME", "DELETE_NAME", "STORE_GLOBAL")}
    def walk(c):
        for k in c.co_consts:
            if isinstance(k, types.CodeType): w.update(x.argval for x in dis.get_instructions(k) if x.opname == "STORE_GLOBAL"); walk(k)
    walk(CODE[i]); return frozenset(w)


_SELF = sys.modules["__main__"]              # kept alive; the script gets a namespace of its own
sys.modules["__main__"] = types.ModuleType("__main__"); G = sys.modules["__main__"].__dict__
G["__builtins__"] = builtins


def reach(i):
    """Names statement i can read, through the script's own functions and classes as they are bound now."""
    out, st = set(), list(fed(i))
    while st:
        x = st.pop()
        if x in out or x not in G: continue
        out.add(x); v = G[x]
        if isinstance(v, types.FunctionType) and v.__globals__ is G: st += code_names(v.__code__)
        elif isinstance(v, type) and v.__module__ == "__main__":
            for m in vars(v).values():
                m = getattr(m, "__func__", getattr(m, "fget", m))
                if isinstance(m, types.FunctionType): st += code_names(m.__code__)
    return out


SCAL = (type(None), bool, int, float, complex, str, bytes)


def fp(o, inproc, d=4, cap=None):
    cap = cap if cap is not None else [2500]
    cap[0] -= 1
    if cap[0] < 0: return "+"
    if not inproc and d < 4 and isinstance(o, (int, float, str, bytes)) and not isinstance(o, bool): return type(o).__name__   # below the top: kind and size only
    if isinstance(o, SCAL):
        if isinstance(o, float): return repr(o) if inproc else "f"
        if isinstance(o, (str, bytes)): return hash(o) if inproc else (o if len(o) < 60 and not re.search(r"/|0x|\d{4}-\d\d", str(o)) else "s")
        return o if inproc or not isinstance(o, int) or abs(o) < 10**6 else "i"
    if isinstance(o, types.ModuleType): return "m:" + o.__name__
    if isinstance(o, (types.FunctionType, types.BuiltinFunctionType, types.MethodType, type)): return id(o) if inproc else "q:" + getattr(o, "__qualname__", "?")
    if type(o).__name__ in ("Logger", "RootLogger") and not inproc: return "logger"
    t = type(o); tag = id(t) if inproc else t.__name__
    if t.__module__ == "numpy" and hasattr(o, "shape"): return (tag, o.shape, hash(o.tobytes()) if inproc and o.dtype != object else 0)
    if d == 0: return (tag, id(o) if inproc else 0)
    try:
        if isinstance(o, dict): return (tag, len(o), tuple((fp(k, inproc, 1, cap), fp(v, inproc, d - 1, cap)) for k, v in list(o.items())[:400]))
        if isinstance(o, (list, tuple, collections.deque)): return (tag, len(o), tuple(fp(v, inproc, d - 1, cap) for v in list(o)[:400]))
        if isinstance(o, (set, frozenset)): return (tag, len(o))
        v = getattr(o, "__dict__", None)
        if isinstance(v, dict): return (tag, len(v), tuple((k, fp(x, inproc, d - 1, cap)) for k, x in list(v.items())[:200]))
    except Exception: pass
    return (tag, id(o) if inproc else 0)


def glob_state(hold):
    """Rebindable state outside the script: attributes of this repository's modules and their classes, a few of the standard library's, environment, cwd."""
    s = {}
    for mn, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None) or ""
        if m is sys.modules["__main__"] or not (f.startswith(ROOT) or mn in ("time", "random", "subprocess", "json", "asyncio", "datetime")): continue
        for k, v in list(vars(m).items()):
            if k.startswith("__") or isinstance(v, types.ModuleType): continue
            s[mn, k] = id(v); hold.append(v)
            if isinstance(v, type) and v.__module__ == mn:
                for a, x in list(vars(v).items()):
                    if not a.startswith("__") and not a.startswith("_abc"): s[mn, k, a] = id(x); hold.append(x)
    for k, v in os.environ.items(): s["env", k] = v
    s["cwd",] = os.getcwd(); s["path",] = tuple(sys.path)
    return s


# output: count check lines per block as they pass
class Out:
    def __init__(self, f): self.f, self.buf = f, ""
    def write(self, s):
        self.f.write(s); self.buf += s
        *ls, self.buf = self.buf.split("\n")
        for l in ls:
            m = re.match(r"\s+(ok|FAIL|SKIP)\s", l)
            if m:
                CHK[NOW[0]][m[1]] += 1; LINES[NOW[0]].append(l.strip())
                if m[1] == "FAIL" and A.stop and l.split("[")[0].strip() not in KNOWN: self.f.flush(); print(f"FIRST-FAIL after {time.monotonic()-t0:.1f}s", file=self.f, flush=True); os._exit(1)
        return len(s)
    def __getattr__(self, a): return getattr(self.f, a)


# FAIL lines a script prints in a clean run: planted faults of its own (entities.py has 73). They are no kill
KNOWN = {l.split("[")[0].strip() for l in open(A.known, errors="replace") if re.match(r"\s+FAIL\s", l)} if A.known else set()
CHK, LINES, NOW, SECS = collections.defaultdict(collections.Counter), collections.defaultdict(list), ["<header>"], collections.Counter()


def closure(ix, rec):
    keep, st = set(ix), list(ix)
    while st:
        for d in rec["dep"][st.pop()]:
            if d not in keep: keep.add(d); st.append(d)
    return keep


def everywhere(rec):
    """Statements whose change outside the script was never put back. One that only left sys.path longer behind it, without naming sys.path itself,
    is not among them: a missing path entry stops an import, loudly."""
    g = rec.get("gkeys")
    if g is None: return rec["all"]
    other = {j for k, js in g.items() if k != "path" for j in js}
    return [j for j in rec["all"] if j in other or "sys" in rec["reads_path"].get(str(j), "sys")]


def leftover(rec, own):
    """Changes outside the script that a call made and a later statement undid (dt.freeze(t) ... dt.freeze(None)): their text does not say what they change.
    A block that ran while one stood gets the statement that set it last. -> the statements the given blocks need for that"""
    need, last = set(), {}
    for k, d in enumerate(rec.get("back", ())):
        for r in [r for r in last if r <= k]: del last[r]
        if SEC[k] in own: need |= set(last.values())
        if d: last[d] = k
    return need


def base(rec): return {i for i, s in enumerate(SEC) if s is None} | TAIL | set(rec["all"])


def lanes(rec, n):
    """Longest block first to the lane it adds least to, brought-in statements counted once per lane."""
    by = {b: [i for i, s in enumerate(SEC) if s == b and i not in TAIL] for b in BLK}; w = rec["stmt_s"]
    b0 = closure(base(rec), rec); L = [[set(b0), []] for _ in range(n)]
    cost = lambda s: sum(w[i] for i in s)
    C = {b: closure(ix, rec) for b, ix in by.items()}
    for b in sorted(BLK, key=lambda b: (-cost(C[b] - b0), b)):
        l = min(L, key=lambda l: (cost(l[0] | C[b]), len(l[1]))); l[0] |= C[b]; l[1].append(b)
    for l in L: l[0] |= closure(leftover(rec, set(l[1])), rec)
    return L


def run(keep, mine, rec, expect):
    sys.argv = [A.script]; sys.path.insert(0, os.path.dirname(os.path.abspath(A.script)))
    G.update({"__name__": "__main__", "__file__": os.path.abspath(A.script)})
    out = Out(sys.stdout); sys.stdout = out
    N = len(T); dep = [set() for _ in T]; binder, writers, last = {}, collections.defaultdict(list), {}
    pair, stmt_s, digest, always, unplaced = collections.defaultdict(set), [0.0] * N, {}, set(), 0; wrote = collections.defaultdict(set)
    hold = []; gs = glob_state(hold) if rec is None else None; gw = {}   # gw: key -> [(statement, value before)]
    ended, bad, rc, exc = set(), [], 0, None;  order = sorted(keep); lastof = {}
    for i in order: lastof[SEC[i]] = i
    try:
        for i in order:
            if NOW[0] != (SEC[i] or "<header>"):
                NOW[0] = SEC[i] or "<header>"
                if A.cov: COV.switch_context(NOW[0])
            R = {x for x in reach(i)} if (rec is None or i in mine) else ()
            if rec is None:
                pre = {}
                for x in R:
                    if x in binder: dep[i].add(binder[x])
                    v = G[x]
                    if isinstance(v, SCAL + (types.ModuleType, types.FunctionType, type)): continue
                    pre[x] = fp(v, True)
                    if x in last and last[x][1] != pre[x]:     # changed since it was last looked at, by a statement that did not name it
                        unplaced += 1; [wrote[j].add(x) for j in range(last[x][0] + 1, i) if not isinstance(T[j], FUN + (ast.Import, ast.ImportFrom))]; writers[x] += [(j, None) for j in range(last[x][0] + 1, i) if not isinstance(T[j], FUN + (ast.Import, ast.ImportFrom))]
                    dep[i] |= {j for j, _ in writers[x]}
            if R and not isinstance(T[i], FUN):
                dg = {x: hashlib.md5(repr(fp(G[x], False)).encode()).hexdigest()[:10] for x in sorted(R) if not isinstance(G[x], (types.ModuleType, types.FunctionType, type))}
                if rec is None: digest[i] = dg
                elif expect:
                    e = {x: h for x, h in expect.get(str(i), {}).items() if x not in COUNTER and (x in dg or x in fed(i) or x not in code_names(CODE[i]))}; df = [x for x in e if x in dg and dg[x] != e[x]] + [x for x in e if x not in dg]
                    if df: bad.append((i, df)); print(f"  LANE-INPUT line {T[i].lineno} of {NOW[0][:60]!r}: {', '.join(df[:6])} differ from the whole run")
            t0 = time.perf_counter()
            try: exec(CODE[i], G)
            except Exception as e:
                if not A.keep_going: raise
                rc = 1; tb = e.__traceback__      # --keep-going: name every raising statement in one run instead of the first; the lane stays red
                while tb.tb_next: tb = tb.tb_next
                print(f"  LANE-RAISED line {T[i].lineno} of {(SEC[i] or '<header>')[:60]!r}: {type(e).__name__}: {str(e)[:200]} (at {os.path.basename(tb.tb_frame.f_code.co_filename)}:{tb.tb_lineno})")
            stmt_s[i] = time.perf_counter() - t0; SECS[NOW[0]] += stmt_s[i]
            if rec is None:
                for x in binds(i): binder[x] = i; writers[x] = []; last.pop(x, None)
                for x, a in pre.items():
                    if x not in G or x in binds(i): continue
                    b = fp(G[x], True); last[x] = (i, b)
                    if a != b:
                        for y, v in list(G.items()):
                            if v is G[x]: writers[y].append((i, a)); last[y] = (i, b); wrote[i].add(y)
                if not isinstance(T[i], FUN):
                    for x in R:
                        if x in G and x not in last and not isinstance(G[x], SCAL + (types.ModuleType, types.FunctionType, type)): last[x] = (i, fp(G[x], True))
                if WATCH and not isinstance(T[i], FUN + (ast.Import, ast.ImportFrom)):
                    for x in WATCH - R - binds(i):
                        if x in last and x in G:
                            b = fp(G[x], True)
                            if b != last[x][1]: writers[x].append((i, None)); wrote[i].add(x)
                            last[x] = (i, b)
                if any(isinstance(z, (ast.Call, ast.Attribute, ast.With, ast.Subscript)) for z in ast.walk(T[i])) and not isinstance(T[i], FUN):
                    g2 = glob_state(hold)
                    if g2 != gs:
                        for k in gs.keys() | g2.keys():
                            a, b = gs.get(k), g2.get(k)
                            if a == b or (a is None and len(k) > 1 and k[0] != "env" and not gw.get(k)): continue     # a new attribute shadows nothing; one deleted before is put back
                            h = gw.setdefault(k, [])
                            hit = next((q for q, (_, was) in enumerate(h) if was == b), None)
                            if hit is None: h.append((i, a))
                            else:
                                g = [j for j, _ in h[hit:]] + [i]
                                for j in g: pair[j] |= set(g) - {j}
                                del h[hit:]
                        gs = g2
            if lastof[SEC[i]] == i and SEC[i]: ended.add(SEC[i])
    except SystemExit as e:
        rc = rc or (e.code if isinstance(e.code, int) else (0 if e.code is None else 1))
        if i in TAIL and SEC[i]: ended.add(SEC[i])
    except BaseException:
        import traceback; traceback.print_exc(); rc = 1
    sys.stdout = out.f
    if rec is None:
        always = {j for h in gw.values() for j, _ in h}
        for j, s in pair.items(): dep[j] |= s
    return dict(dep=[sorted(d) for d in dep], stmt_s=stmt_s, digest=digest, all=sorted(always), unplaced=unplaced, wrote={str(i): sorted(w) for i, w in wrote.items()}, text=[hashlib.md5(ast.dump(n).encode()).hexdigest()[:12] for n in T], sec=SEC, gkeys={"|".join(map(str, k)): [j for j, _ in h] for k, h in gw.items() if h}), ended, bad, rc


def receipt(names, ended, rc, bad):
    return dict(script=A.script, sha=hashlib.sha256(SRC.encode()).hexdigest()[:16], rc=rc, inputs_differ=len(bad), inputs=bad,
                blocks=[dict(name=f"{A.script}::{b}", checks=sum(CHK[b].values()), fail=CHK[b]["FAIL"], end=b in ended or b == "<header>", s=round(SECS[b], 1), lines=LINES[b]) for b in names + ["<header>"] if b != "<header>" or CHK[b]])


t0 = time.monotonic(); WATCH = set()
if A.watch:  # names an earlier recording could not place: long unbroken runs of statements blamed for one change
    q = json.load(open(A.watch)); W = collections.defaultdict(list)
    for j in range(len(q["dep"])):
        for x in q["wrote"].get(str(j), ()): W[x].append(j)
    WATCH = {x for x, js in W.items() if x not in COUNTER and len(js) > 12}; print("WATCH", len(WATCH), sorted(WATCH)[:12], flush=True)
if A.cov:   # which blocks execute each production line, and which read a production file as text
    import coverage
    PKG = os.path.join(ROOT, "custom_components", "heatpump_optimizer"); TEXT = collections.defaultdict(set)
    COV = coverage.Coverage(data_file=None, source=[PKG], config_file=False); COV.start()
    def hook(ev, a):
        if ev != "open" or not isinstance(a[0], str) or not a[0].endswith(".py") or PKG not in os.path.abspath(a[0]): return
        f = sys._getframe(1)
        while f:
            if "importlib" in f.f_code.co_filename or "linecache" in f.f_code.co_filename or "coverage" in f.f_code.co_filename: return
            f = f.f_back
        TEXT[os.path.relpath(a[0], PKG)].add(NOW[0])
    sys.addaudithook(hook)
if A.mode == "whole":
    if A.stop:   # the script as it is, up to its first FAIL: nothing recorded
        r, ended, bad, rc = run(set(range(len(T))), set(), {"dep": []}, None); print(f"NO-FAIL rc={rc} after {time.monotonic()-t0:.1f}s", flush=True); os._exit(rc)
    r, ended, bad, rc = run(set(range(len(T))), set(), None, None)
    r.update(receipt(BLK, ended, rc, bad)); json.dump(r, open(A.rec, "w"))
    noend = [b for b in BLK if b not in ended]
    if A.cov:
        COV.stop(); d = COV.get_data(); rel = lambda f: os.path.relpath(f, PKG)
        json.dump(dict(lines={rel(f): {str(l): sorted(c or "<header>" for c in cs) for l, cs in d.contexts_by_lineno(f).items()} for f in d.measured_files()}, text={k: sorted(v) for k, v in TEXT.items()}), open(A.cov, "w"))
    print(f"WHOLE rc={rc} blocks={len(BLK)} checks={sum(b['checks'] for b in r['blocks'])} no-end={len(noend)} always={len(r['all'])} of {len(T)} unplaced={r['unplaced']} stmts={sum(r['stmt_s']):.0f}s wall={time.monotonic()-t0:.0f}s", flush=True)
    os._exit(rc or (3 if noend else 0))
rec = json.load(open(A.rec))
if "gkeys" in rec and "text" in rec:
    at = {}   # position by text, so that an edited script finds them too
    for i, n in enumerate(T): at.setdefault(hashlib.md5(ast.dump(n).encode()).hexdigest()[:12], i)
    rec["reads_path"] = {str(j): "sys" if rec["text"][j] not in at or "sys.path" in ast.unparse(T[at[rec["text"][j]]]) else "" for j in rec["all"]}
    rec["all"] = everywhere(rec)
# receipts of an admission run at the recorded tree, in which every check line was the whole run's: the inputs that differed there (state a repository
# module keeps for the whole process, such as its table of store reads) are known. Any other input that differs is red
for f in A.admitted:
    q = json.load(open(f))
    if q["sha"] != rec["sha"]: print(f"REFUSED: {f} admits another script"); sys.exit(4)
    for i, xs in q["inputs"]:
        for x in xs: rec["digest"].get(str(i), {}).pop(x, None)
TOUCHED = set()


OWN = {n.name for n in T if isinstance(n, FUN)}
MUT = {"append", "add", "update", "extend", "insert", "pop", "clear", "remove", "setdefault", "discard", "sort", "popitem"}
IMPORTED = {x for i, n in enumerate(T) if isinstance(n, (ast.Import, ast.ImportFrom)) for x in binds(i)}


def into(n):
    """By the text (the first version's rule): names whose object a statement stores into, or hands to a call made only for its effect. That sees what
    no fingerprint shows: a file written through a path, a module filled by exec_module(m)."""
    if isinstance(n, FUN): return set()
    def root(x):
        while isinstance(x, (ast.Attribute, ast.Subscript)): x = x.value
        return x.id if isinstance(x, ast.Name) else None
    out = set()
    for x in ast.walk(n):
        if isinstance(x, (ast.Attribute, ast.Subscript)) and isinstance(x.ctx, (ast.Store, ast.Del)): out.add(root(x))
        if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr in MUT: out.add(root(x.func))
        if isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and root(x.value.func) not in COUNTER:
            out |= {a.id for a in x.value.args if isinstance(a, ast.Name)} | ({root(x.value.func)} if isinstance(x.value.func, ast.Attribute) else set())
            out |= {a.id for a in ast.walk(x.value) if isinstance(a, ast.Name)} - OWN if x is n else set()     # (Path(tmp) / "m.py").write_text(...), copy(src, tmp / "x"): tmp's files
        if isinstance(x, ast.Call) and getattr(x.func, "id", getattr(x.func, "attr", "")) == "open" and any(isinstance(a, ast.Constant) and isinstance(a.value, str) and re.fullmatch("[rbt]*[wax+][rwbtax+]*", a.value) for a in [*x.args, *(k.value for k in x.keywords)]):
            out |= {a.id for a in ast.walk(x) if isinstance(a, ast.Name)}
    return out - {None} - COUNTER - IMPORTED - set(dir(builtins))


def stored(i):
    """Writes the recorder's fingerprints do not see. A statement that calls a method of, or sets an attribute on, a class or function of the script
    (Loader.add_constructor(...), f.calls = 0) writes that name. sys.modules[k] = m registers m: a write to m, since importing or executing m later counts on its being there."""
    n = T[i]; reg = lambda x: isinstance(x, ast.Attribute) and x.attr == "modules" and getattr(x.value, "id", "").endswith("sys")
    if isinstance(n, FUN): return set()
    out = into(n) | {x.value.id for x in ast.walk(n) if isinstance(x, ast.Assign) and isinstance(x.value, ast.Name) and any(isinstance(t, ast.Subscript) and reg(t.value) for t in x.targets)}
    out |= {x.value.id for x in ast.walk(n) if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id in OWN and (isinstance(x.ctx, ast.Store) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and n.value.func is x)}
    return out | {y.id for x in ast.walk(n) if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and reg(x.func.value) for y in x.args if isinstance(y, ast.Name)}


def patches(i):
    """Attribute names and constant keys statement i writes into other objects, outside what it only defines; None when the name is not in the text."""
    out, st = set(), [] if isinstance(T[i], FUN) else [T[i]]
    while st:
        x = st.pop()
        if isinstance(x, FUN + (ast.Lambda,)): continue
        st += ast.iter_child_nodes(x)
        if isinstance(x, ast.Attribute) and isinstance(x.ctx, (ast.Store, ast.Del)): out.add(x.attr)
        if isinstance(x, ast.Subscript) and isinstance(x.ctx, (ast.Store, ast.Del)) and isinstance(x.value, ast.Attribute): out.add(x.slice.value if isinstance(x.slice, ast.Constant) else None)
        if isinstance(x, ast.Call) and getattr(x.func, "id", "") in ("setattr", "delattr") and len(x.args) > 1: out.add(x.args[1].value if isinstance(x.args[1], ast.Constant) else None)
    return out


def held():
    """name -> names read by the functions, classes and lambdas its statement holds: they run later, and may name what is bound later."""
    out = collections.defaultdict(set)
    for i, n in enumerate(T):
        inner = [k for k in CODE[i].co_consts if isinstance(k, types.CodeType)]
        if inner:
            for x in binds(i): out[x] |= set().union(*map(code_names, inner))
    return out


FROM = collections.defaultdict(set)
for i, n in enumerate(T):
    if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Call, ast.Attribute, ast.Subscript)):
        for t in n.targets:
            if isinstance(t, ast.Name): FROM[t.id] |= {y.id for y in ast.walk(n.value) if isinstance(y, ast.Name)} - COUNTER - IMPORTED - OWN - {t.id}


def writes(i, seen):
    """Names statement i writes: what the recording saw, what the text shows, and what those names' objects were obtained from (h = held_for(x): clearing
    h changes x's state)."""
    w = into(T[i]) | stored(i)
    return set(seen) | w | {y for x in w for y in FROM.get(x, ())}


def path_links(dep, writers):
    """An import needs the statements of its own block that changed sys.path before it."""
    for i, n in enumerate(T):
        if any(isinstance(x, (ast.Import, ast.ImportFrom)) for x in ast.walk(n)) and not isinstance(n, FUN): dep[i] |= {j for j in writers if j < i and SEC[j] == SEC[i]}


def windows(dep):
    """Between a statement that patches an attribute outside the script and the one that puts it back (the only links that point forward), every statement
    ran under the patch, whichever block it is in and whether or not it names it: it needs both."""
    for a, r in [(i, j) for i, d in enumerate(dep) for j in d if j > i + 1 and (patches(i) - {None}) & patches(j)]:
        for k in range(a + 1, r): dep[k] |= {a, r}


def put_back(dep, always):
    """A statement every lane runs because its change outside the script never came back brings the later statements of its block that write the same
    attribute: `del m.X` and the try/finally that sets it again, or a restore with an equal but new object, which the recorder does not recognise."""
    for i in always:
        P = patches(i) - {None}
        for j in range(i + 1, len(T)) if P and SEC[i] else ():
            if SEC[j] == SEC[i] and P & patches(j): dep[i].add(j); dep[j].add(i)


def relink(rec):
    """Links from the recorded reads and writes, leaving out the script's results counter: every check raises it, no code under test reads it."""
    old, dep, wr, binder = rec["dep"], [set() for _ in T], collections.defaultdict(set), {}
    fdef = held(); back = [max((j for j in d if j > i + 1), default=0) for i, d in enumerate(old)]
    for i, n in enumerate(T):
        st, R = list(fed(i)), set()
        while st:
            x = st.pop()
            if x not in R: R.add(x); st += fdef.get(x, ())
        dep[i] = {binder[x] for x in R if x in binder} | {j for x in R - COUNTER for j in wr[x]}
        fw = {j for j in old[i] if j > i}                       # only a change put back later points forward
        dep[i] |= fw
        for x in binds(i): binder[x] = i; wr[x] = set()
        for x in writes(i, rec["wrote"].get(str(i), ())): wr[x].add(i)
    windows(dep)
    for i, d in enumerate(dep):
        for j in [j for j in d if j > i]: dep[j].add(i)
    path_links(dep, [j for j in rec.get("gkeys", {}).get("path", ())])
    put_back(dep, rec["all"])
    return dict(rec, back=back, dep=[sorted(d) for d in dep])


def carry(old):
    """main's recording for a script this head edits. An unedited statement keeps its recorded links. A TOUCHED one (its text, or a function it can
    reach, is new or changed) is linked to every writer of what it reads, and every later reader of any object it can reach is linked to it;
    a touched statement that patches something brings what puts it back."""
    import difflib
    new = [hashlib.md5(ast.dump(n).encode()).hexdigest()[:12] for n in T]; m = {}
    for a, b, n in difflib.SequenceMatcher(None, old["text"], new, autojunk=False).get_matching_blocks():
        for k in range(n): m[a + k] = b + k
    back = {b: a for a, b in m.items()}
    fdef = held()
    def static(i):
        out, st = set(), list(fed(i))
        while st:
            x = st.pop()
            if x in out: continue
            out.add(x); st += fdef.get(x, ())
        return out
    inert = {x for i, n in enumerate(T) if isinstance(n, FUN + (ast.Import, ast.ImportFrom)) for x in binds(i)} | set(dir(builtins))
    newfun = {n.name for i, n in enumerate(T) if isinstance(n, FUN) and i not in back}
    dep, binder, wr = [set() for _ in T], {}, collections.defaultdict(set); R = [static(i) for i in range(len(T))]
    for i, n in enumerate(T):
        t = i not in back or bool(R[i] & newfun)
        if t: TOUCHED.add(i)
        dep[i] |= {binder[x] for x in R[i] if x in binder} | {j for x in R[i] for j in wr[x] if x not in COUNTER}
        if i in back: fwd = {m[o] for o in old["dep"][back[i]] if o in m and m[o] > i}; dep[i] |= fwd
        for x in binds(i): binder[x] = i; wr[x] = set()
        if i in back:
            for x in writes(i, old["wrote"].get(str(back[i]), ())): wr[x].add(i)
        if t and not isinstance(n, FUN):
            for x in R[i] - inert - COUNTER: wr[x].add(i)
    windows(dep)
    for i, d in enumerate(dep):
        for j in [j for j in d if j > i]: dep[j].add(i)
    path_links(dep, [m[o] for o in old.get("gkeys", {}).get("path", ()) if o in m])
    put_back(dep, [m[o] for o in old["all"] if o in m])
    # a touched statement that patches something brings what puts it back: later statements of its block that write the same attribute or key;
    # one that patches under a name only known when it runs brings its whole block
    P = {i: patches(i) for i in range(len(T))}
    for i in TOUCHED:
        if SEC[i] and P[i]: dep[i] |= {j for j in range(i + 1, len(T)) if SEC[j] == SEC[i] and (None in P[i] or P[i] & P[j])}
    st = old["stmt_s"]; med = sorted(st)[int(.9 * len(st))]
    tb = {SEC[i] for i in TOUCHED}
    print(f"CARRIED: {len(T) - len(back)} statements new or changed, {len(TOUCHED)} touched, in {len(tb)} of {len(BLK)} blocks")
    fwd = {i: max((m[o] for o in old["dep"][a] if o in m and m[o] > i + 1), default=0) for i, a in back.items()}
    return dict(old, back=[fwd.get(i, 0) for i in range(len(T))], dep=[sorted(d) for d in dep], stmt_s=[st[back[i]] if i in back else med for i in range(len(T))], all=[m[i] for i in old["all"] if i in m],
                digest={str(i): old["digest"].get(str(a), {}) for i, a in back.items() if i not in TOUCHED}, blocks=[b for b in old["blocks"] if b["name"].split("::", 1)[1] not in tb])


if rec["sha"] != hashlib.sha256(SRC.encode()).hexdigest()[:16]:
    if "text" not in rec: print("REFUSED: the script was edited since it was recorded; it runs whole"); sys.exit(4)
    rec = carry(rec)
elif "wrote" in rec: rec = relink(rec)
if A.mode == "plan":
    b0 = closure(base(rec), rec); print(f"  every lane runs {len(b0)} statements, {sum(rec['stmt_s'][i] for i in b0):.0f} s")
    L = lanes(rec, A.n); w = rec["stmt_s"]; tot = sum(w); c = [sum(w[i] for i in l[0]) for l in L]
    print(f"PLAN {A.script} {A.n} lanes: longest {max(c):.0f} s of {tot:.0f} s; shares {[round(x / tot, 3) for x in sorted(c, reverse=True)]}; blocks {[len(l[1]) for l in L]}; {len(TOUCHED)} statements touched"); sys.exit(0)
if A.lane:
    k, n = map(int, A.lane.split("/")); keep, names = lanes(rec, n)[k - 1]
else:
    names = [b for b in BLK if b in set(A.blocks.split("\x1f"))]
    keep = closure({i for i, s in enumerate(SEC) if s in set(names)} | leftover(rec, set(names)) | base(rec), rec)
exp = rec["digest"]
if A.rec2:
    d2 = json.load(open(A.rec2))["digest"]; exp = {i: {x: h for x, h in d.items() if d2.get(i, {}).get(x) == h} for i, d in exp.items()}
mine = {i for i, s in enumerate(SEC) if s in set(names)} - TAIL
r, ended, bad, rc = run(keep, mine, rec, None if A.no_verify else exp)
R = receipt(names, ended, rc, bad); lo = {b["name"]: b["checks"] for b in rec["blocks"]}
low = [b for b in R["blocks"] if not b["end"] or b["checks"] < lo.get(b["name"], 0)]
if A.receipt: json.dump(R, open(A.receipt, "w"))
print(f"LANE {A.lane or ''} rc={rc} blocks={len(names)} statements={len(keep)} of {len(T)} checks={sum(b['checks'] for b in R['blocks'])} short-or-no-end={len(low)} inputs-differ={len(bad)} wall={time.monotonic()-t0:.0f}s", flush=True)
os._exit(rc or (3 if low else 0) or (5 if bad else 0))
