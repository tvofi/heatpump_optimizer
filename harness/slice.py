"""Are a flat script's sections really bound together? Dependencies between top-level STATEMENTS, not whole sections.

    python3 slice.py REPO SCRIPT LOG    LOG: the stamped run (seconds per printed check line)

A statement depends on the last earlier statement that binds a module-level name it reads (function bodies included, followed through
the functions it names). Time of a statement: the gaps before the check lines printed under its section, shared by statement size when
the log cannot say more. Static only: a value changed in place, an environment or a random draw is not seen (case_select's dynamic needs are).
"""
import ast, sys, re, collections
R, S, LOG = sys.argv[1:4]
src = open(f"{R}/{S}").read(); T = ast.parse(src).body
import dis, types
def names(n):
    """Module names a statement reads before it binds them itself, and binds: from its bytecode, so a parameter or local is neither."""
    r, w = set(), set()
    co = compile(ast.Module([n], []), "s", "exec")
    def walk(c, top):
        for i in dis.get_instructions(c):
            if i.opname in ("STORE_NAME", "DELETE_NAME") and top: w.add(i.argval)
            elif i.opname == "STORE_GLOBAL": w.add(i.argval)
            elif i.opname.startswith(("LOAD_NAME", "LOAD_GLOBAL")) and i.argval not in w: r.add(i.argval)
        for k in c.co_consts:
            if isinstance(k, types.CodeType): walk(k, False)
    walk(co, True)
    return r, w
def title(n):
    c = getattr(n, "value", None)
    if isinstance(n, ast.Expr) and isinstance(c, ast.Call) and getattr(c.func, "attr", "") == "section" and c.args and isinstance(c.args[0], ast.Constant): return c.args[0].value
sec, cur, first = [], None, None
for i, n in enumerate(T):
    t = title(n)
    if t is not None: cur = t; first = first or i
    sec.append(cur)
RW = [names(n) for n in T]
last, dep = {}, [set() for _ in T]
for i, n in enumerate(T):
    r, w = RW[i]
    # names a function body binds locally are written nowhere else: treat only top-level binding forms as writes
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): w = {n.name}
    dep[i] = {last[x] for x in r if x in last}
    if isinstance(n, ast.AugAssign) or not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): dep[i] |= {last[x] for x in w if x in last and isinstance(n, ast.AugAssign)}
    for x in w: last[x] = i
cheap = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)
L = [l.split("\t", 1) for l in open(LOG).read().split("\n") if "\t" in l]
sect, tc = collections.Counter(), None; pt = 0.0
for t, b in L:
    t = float(t)
    if tc is not None: sect[tc] += t - pt
    pt = t
    if b.startswith("-- "): tc = b[3:].strip()
size = [n.end_lineno - n.lineno + 1 for n in T]
heavy = [not isinstance(n, cheap) and any(isinstance(x, ast.Call) for x in ast.walk(n)) for n in T]
per = collections.Counter()
for i in range(len(T)):
    if heavy[i] and sec[i]: per[sec[i]] += size[i]
def tm(i): return sect.get((sec[i] or "").strip(), 0) * size[i] / per[sec[i]] if heavy[i] and sec[i] and per[sec[i]] else 0.0
W = [tm(i) for i in range(len(T))]
def clo(ix):
    s, st = set(ix), list(ix)
    while st:
        for d in dep[st.pop()]:
            if d not in s: s.add(d); st.append(d)
    return s
by = collections.defaultdict(list)
for i, t in enumerate(sec):
    if t: by[t].append(i)
tot = sum(W); ex = []
for t, ix in by.items():
    c = clo(ix) - set(ix); ex.append((sum(W[j] for j in c), t[:50], len(c)))
ex.sort(reverse=True)
print(S, "statements", len(T), "sections", len(by), "timed %.0f s" % tot, "| seconds a section needs from others: p50 %.1f p80 %.1f max %.0f" % (ex[len(ex)//2][0], ex[len(ex)//5][0], ex[0][0]), ex[:3])
def pack(units, k):
    L = [set() for _ in range(k)]; w = lambda s: sum(W[j] for j in s)
    for u in sorted(units, key=lambda u: -w(u)):
        if any(u <= l for l in L): continue
        b = min(L, key=lambda l: w(l | u)); b |= u
    return max(map(w, L)), sum(map(w, L))
U = [clo(ix) for ix in by.values()]
print("   whole sections:   ", [(k, "%.0f / %.0f" % pack(U, k)) for k in (1, 2, 4, 8)])
# sections longer than 120 s cut at their own statements: one unit per timed statement run of about 60 s
V = []
for t, ix in by.items():
    w = sum(W[j] for j in ix)
    if w <= 120: V.append(clo(ix)); continue
    run, acc = [], 0
    for j in ix:
        run.append(j); acc += W[j]
        if acc >= 60: V.append(clo(run)); run, acc = [], 0
    if run: V.append(clo(run))
print("   long ones cut too:", [(k, "%.0f / %.0f" % pack(V, k)) for k in (1, 2, 4, 8)], "(longest lane s / summed s)")
