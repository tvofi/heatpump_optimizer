"""Run lane K of N of a flat script: the header, the lane's sections and exactly the earlier statements they need.

    python3 slicerun.py SCRIPT K N [LOG]     (cwd: a checkout with PYTHONPATH as run.sh sets it; LOG gives section seconds)
    python3 slicerun.py --compare WHOLE.log LANE.log...   every check line of the whole run in some lane, with the same outcome

Needs are by statement: the last statement that bound a name read, plus every earlier statement of any section that writes INTO an object
the lane reads (attribute, item, or a mutating method on a module name). Anything it cannot place in a section is run by every lane.
"""
import ast, collections, dis, re, sys, types, heapq
WIDE, OBJ = "--wide" in sys.argv, set()
if WIDE: sys.argv.remove("--wide")
MUT = {"append", "add", "update", "extend", "insert", "pop", "clear", "remove", "setdefault", "discard", "sort", "popitem"}


def names(n):
    r, w = set(), set()
    def walk(c, top):
        for i in dis.get_instructions(c):
            if i.opname in ("STORE_NAME", "DELETE_NAME") and top: w.add(i.argval)
            elif i.opname == "STORE_GLOBAL": w.add(i.argval)
            elif i.opname.startswith(("LOAD_NAME", "LOAD_GLOBAL")) and i.argval not in w: r.add(i.argval)
        for k in c.co_consts:
            if isinstance(k, types.CodeType): walk(k, False)
    walk(compile(ast.Module([n], []), "s", "exec"), True)
    return r, w


def root(x):
    while isinstance(x, (ast.Attribute, ast.Subscript)): x = x.value
    return x.id if isinstance(x, ast.Name) else None


def into(n):
    """Module names whose object a statement changes in place at its top level (not inside a function it only defines)."""
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): return set()
    out = set()
    for x in ast.walk(n):
        if isinstance(x, (ast.Attribute, ast.Subscript)) and isinstance(x.ctx, (ast.Store, ast.Del)): out.add(root(x))
        if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr in MUT: out.add(root(x.func))
        # a call made for its effect may fill any object it is handed: spec.loader.exec_module(mod), shutil.copy(...), patch(mod)
        if isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and root(x.value.func) != "R":
            out |= {a.id for a in x.value.args if isinstance(a, ast.Name)}
        # and so may a call whose value is kept, when it is handed an object the script made (not a function, class, module or constant)
        if WIDE and isinstance(x, ast.Call) and root(x.func) != "R":
            out |= {a.id for a in x.args if isinstance(a, ast.Name) and a.id in OBJ}
    return out - {None}


def title(n):
    c = getattr(n, "value", None)
    if isinstance(n, ast.Expr) and isinstance(c, ast.Call) and getattr(c.func, "attr", "") == "section" and c.args and isinstance(c.args[0], ast.Constant): return c.args[0].value


def plan(path):
    T = ast.parse(open(path).read()).body
    for n in T:  # names bound to the result of a call at module level: objects somebody may fill
        if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Call, ast.Await)):
            OBJ.update(x.id for x in n.targets if isinstance(x, ast.Name))
    sec, cur = [], None
    for i, n in enumerate(T):
        t = title(n)
        if t is not None: cur = (i, t)
        sec.append(cur)
    tail = {i for i, n in enumerate(T) if "exit" in ast.dump(n)[:400] and i > len(T) - 6}
    dep, last, muts = [set() for _ in T], {}, collections.defaultdict(set)
    for i, n in enumerate(T):
        r, w = names(n); m = into(n)
        for x in r | m:
            if x in last: dep[i].add(last[x])
            dep[i] |= {j for j in muts[x] if j > last.get(x, -1)}
        for x in w: last[x] = i; muts[x] = set()
        for x in m: muts[x].add(i)
    if WIDE:  # a patch brings the statements of its section that write the same attribute later: the restore, whatever name it goes by
        attrs = lambda n: {x.attr for x in ast.walk(n) if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Store)} if not isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) else set()
        W = [attrs(n) for n in T]; by = collections.defaultdict(list)
        for i, s in enumerate(sec): by[s].append(i)
        for ix in by.values():
            for a, i in enumerate(ix):
                if W[i]: dep[i] |= {j for j in ix[a + 1:] if W[i] & W[j]}
    return T, sec, dep, tail


if sys.argv[1] == "--compare":
    rx = re.compile(r"^(?:[\d.]+\t)?\s+(ok|FAIL|SKIP)\s+(.*)$")
    def lines(f): return [m.groups() for m in map(rx.match, open(f, errors="replace")) if m]
    norm = lambda s: re.sub(r"\[.*", "", re.sub(r"[-\d.]+", "#", s)).strip()[:90]
    a = collections.Counter((o, norm(t)) for o, t in lines(sys.argv[2])); b = collections.Counter()
    for f in sys.argv[3:]:
        for k, v in collections.Counter((o, norm(t)) for o, t in lines(f)).items(): b[k] = max(b[k], v)
    miss = {k: v for k, v in (a - b).items()}; bad = [k for k in b if k[0] == "FAIL" and k not in a]
    print(f"whole {sum(a.values())} checks; missing in the lanes {sum(miss.values())}; failing only in a lane {len(bad)}")
    for k in list(miss)[:8]: print("   missing", k)
    for k in bad[:8]: print("   red in a lane", k)
    sys.exit(0)

S, K, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
T, sec, dep, tail = plan(S)
W = {}
if len(sys.argv) > 4:
    pt, tc = 0.0, None
    for l in open(sys.argv[4], errors="replace"):
        t, _, b = l.partition("\t")
        try: t = float(t)
        except ValueError: continue
        if tc: W[tc] = W.get(tc, 0) + t - pt
        pt = t
        if b.startswith("-- "): tc = b[3:].strip()
by = collections.defaultdict(list)
for i, s in enumerate(sec):
    if s and i not in tail: by[s].append(i)
lanes = [(0.0, k, []) for k in range(1, N + 1)]; heapq.heapify(lanes)
for s in sorted(by, key=lambda s: (-W.get(s[1].strip(), 1.0), s[0])):
    w, k, l = heapq.heappop(lanes); l.append(s); heapq.heappush(lanes, (w + W.get(s[1].strip(), 1.0), k, l))
mine = next(l for w, k, l in lanes if k == K)
keep = {i for i, s in enumerate(sec) if s is None} | tail
st = [i for s in mine for i in by[s]]; keep |= set(st)
while st:
    for d in dep[st.pop()]:
        if d not in keep: keep.add(d); st.append(d)
print(f"SLICE {S} {K}/{N}: {len(mine)} of {len(by)} sections, {len(keep)} of {len(T)} statements, {len(keep - {i for s in mine for i in by[s]} - {i for i, s in enumerate(sec) if s is None} - tail)} brought in", flush=True)
sys.argv = [S]; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(S)))
g = {"__name__": "__main__", "__file__": __import__("os").path.abspath(S), "__builtins__": __builtins__}
sys.modules["__main__"].__dict__.update(g)
exec(compile(ast.Module([T[i] for i in sorted(keep)], []), S, "exec"), sys.modules["__main__"].__dict__)
