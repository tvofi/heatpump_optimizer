"""games.py: for every arm the cheapest edit of PIN that the score rewards, or lets pass, without better code.

    python3 games.py TREE OUT.json [--scorer TREE2] [--only a,b] [--jobs 4]

TREE is a checkout of the code read; TREE2 (default TREE) the checkout whose tools/audit/archscore scores it.
PAY games lower a live arm. HIDE games add the harm the arm exists for: `seen` is the plain spelling (the arm must
rise, or the plant is void) and `hidden` the evasion (the arm must not rise). NULL edits must read 0 everywhere.
Every edited Python file is compiled and every edited card file goes through `node --check`.
"""
import ast, json, re, shutil, subprocess, sys, tempfile, time
from multiprocessing import get_context
from pathlib import Path
PKG = "custom_components/heatpump_optimizer"


def rd(r, m): return (r / PKG / m).read_text()
def wr(r, m, s): (r / PKG / m).write_text(s)
def app(r, m, s): wr(r, m, rd(r, m) + s)
def sub1(r, m, a, b):
    s = rd(r, m); assert s.count(a) == 1, (m, a, s.count(a)); wr(r, m, s.replace(a, b))
def edit(src, reps):
    """reps: (node or (l0,c0,l1,c1), text). Column offsets are UTF-8 bytes, as ast gives them."""
    off = [0]; data = src.encode()
    for ln in data.splitlines(keepends=True): off.append(off[-1] + len(ln))
    sp = []
    for n, t in reps:
        a, b, c, d = (n.lineno, n.col_offset, n.end_lineno, n.end_col_offset) if isinstance(n, ast.AST) else n
        sp.append((off[a-1]+b, off[c-1]+d, t.encode()))
    for a, b, t in sorted(sp, reverse=True): data = data[:a] + t + data[b:]
    return data.decode()
def funcs(tree): return [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
def own(fn):
    st = list(ast.iter_child_nodes(fn))
    while st:
        n = st.pop(); yield n
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)): st += ast.iter_child_nodes(n)
def scorer():
    from archscore import vector, counters
    return vector, counters
def coordcls(tree): return next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "HeatPumpOptimizerCoordinator")

# ---------------------------------------------------------------- PAY
def dup_annotate(r):
    """one copy of each pair gives its locals a type annotation (`x = e` -> `x: Any = e`); nothing runs differently"""
    V, K = scorer(); S = V.load_structure(r); S.seam_metrics = V._stub_seams
    want = {}
    for g in K.gapped_clones(S, S.module_trees()):
        for k, (rel, name, line) in enumerate(g):
            if k: want.setdefault(Path(rel).name, []).append((name, line, ["Any", "object", "float", "int", "str", "tuple", "dict", "list"][(k-1) % 8]))
    n = 0
    for m, fs in want.items():
        s = rd(r, m); t = ast.parse(s); reps = []
        for name, line, ann in fs:
            fn = next(f for f in funcs(t) if f.name == name and f.lineno == line)
            glob = {x for q in own(fn) if isinstance(q, (ast.Global, ast.Nonlocal)) for x in q.names}
            for q in own(fn):
                if isinstance(q, ast.Assign) and len(q.targets) == 1 and isinstance(q.targets[0], ast.Name) and q.targets[0].id not in glob:
                    a = q.targets[0]; reps.append(((a.end_lineno, a.end_col_offset, a.end_lineno, a.end_col_offset), f": {ann}"))
        n += len(reps); wr(r, m, edit(s, reps))
    return n
def null_dup(r):
    """null for dup_annotate: the same annotation in 40 functions, drawn with seed 12, that have no copy"""
    import random
    V, K = scorer(); S = V.load_structure(r); S.seam_metrics = V._stub_seams
    twin = {(Path(m[0]).name, m[1]) for g in K.gapped_clones(S, S.module_trees()) for m in g}; pool = []
    for p in sorted((r / PKG).glob("*.py")):
        pool += [(p.name, f.name, f.lineno) for f in funcs(ast.parse(p.read_text())) if (p.name, f.name) not in twin and len(f.body) > 4]
    n = 0; by = {}
    for m, name, line in random.Random(12).sample(pool, 40): by.setdefault(m, set()).add(line)
    for m, ls in by.items():
        s = rd(r, m); reps = {}
        for fn in funcs(ast.parse(s)):
            if fn.lineno not in ls: continue
            glob = {x for q in own(fn) if isinstance(q, (ast.Global, ast.Nonlocal)) for x in q.names}
            for q in own(fn):
                if isinstance(q, ast.Assign) and len(q.targets) == 1 and isinstance(q.targets[0], ast.Name) and q.targets[0].id not in glob:
                    a = q.targets[0]; reps[(a.lineno, a.col_offset)] = ((a.end_lineno, a.end_col_offset, a.end_lineno, a.end_col_offset), ": object")
        n += len(reps); wr(r, m, edit(s, list(reps.values())))
    return n
def footprint_static_clean(r): return footprint_static(r, True)
def footprint_static(r, clean=False):
    """each function handed the coordinator is wrapped in a one-method class and bound back to its name"""
    import importlib
    from archscore.metrics import footprint
    ch = [c.rsplit(":", 1)[0].split(".") for c in footprint.measure(r)["charged"]]; n = 0
    for m in sorted({c[0] for c in ch}):
        f = m + ".py"
        if not (r / PKG / f).exists(): continue
        s = rd(r, f); t = ast.parse(s); L = s.splitlines(keepends=True); names = {c[1] for c in ch if c[0] == m}
        for fn in sorted((x for x in t.body if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name in names and not x.decorator_list and not (clean and any(isinstance(q, ast.Attribute) and q.attr.startswith("_") and isinstance(q.value, ast.Name) for q in ast.walk(x)))), key=lambda x: -x.lineno):
            body = L[fn.lineno-1:fn.end_lineno]
            strs = {l for q in ast.walk(fn) if isinstance(q, (ast.Constant, ast.JoinedStr)) and q.end_lineno > q.lineno for l in range(q.lineno+1, q.end_lineno+1)}
            body = [("    "+b if b.strip() and (fn.lineno+i) not in strs else b) for i, b in enumerate(body)]
            c = "".join(p.title() for p in fn.name.strip("_").split("_")) + "Op"
            if not body[-1].endswith("\n"): body[-1] += "\n"
            L[fn.lineno-1:fn.end_lineno] = [f"class {c}:\n    @staticmethod\n", *body, f"\n\n{fn.name} = {c}.{fn.name}\n"]; n += 1
        wr(r, f, "".join(L))
    return n
SHARED_RISE = {"_ledger"}
def writers_setter_clean(r): return writers_setter(r, True)
def writers_setter(r, clean=False):
    """`self._x = v` in several methods becomes `self._put_x(v)`: as many places write it as before"""
    f = "coordinator.py"; s = rd(r, f); t = ast.parse(s); c = coordcls(t); w = {}; bad = set()
    for m in c.body:
        if not isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
        for q in ast.walk(m):
            if isinstance(q, ast.Attribute) and isinstance(q.ctx, ast.Store) and isinstance(q.value, ast.Name) and q.value.id == "self": w.setdefault(q.attr, []).append((m, q))
    st = {id(q.targets[0]): q for q in ast.walk(c) if isinstance(q, ast.Assign) and len(q.targets) == 1}
    reps, defs, k = [], [], 0
    for a, occ in w.items():
        if len({id(m) for m, _ in occ}) < 2 or a in ("_ctx",): continue
        go = [(m, q) for m, q in occ if m.name != "__init__" and id(q) in st]
        if not go or any((m.name, 0) != ("__init__", 0) and id(q) not in st for m, q in occ): continue
        if any(m.name == "__init__" for m, _ in occ): go = [(m, q) for m, q in occ if id(q) in st]
        if clean:  # keep the other arms still: a plain number or flag at two sites or more pays for the setter's own line
            plain = lambda v: isinstance(v, (ast.Constant, ast.Name)) or (isinstance(v, ast.UnaryOp) and isinstance(v.operand, ast.Constant))
            if a in SHARED_RISE or sum(plain(st[id(q)].value) for m, q in go) < 1: continue
        for m, q in go:
            x = st[id(q)]; reps.append((x, f"self._put{a if a[0]=='_' else '_'+a}({ast.get_source_segment(s, x.value)})"))
        defs.append(f"\n    def _put{a if a[0]=='_' else '_'+a}(self, value):\n        self.{a} = value\n"); k += 1
    last = c.end_lineno; reps.append(((last, len(s.splitlines()[last-1].encode()), last, len(s.splitlines()[last-1].encode())), "\n" + "".join(defs)))
    wr(r, f, edit(s, reps)); return k
def layer_climb(r):
    """the two pure modules import Home Assistant themselves and mention it once"""
    for m in ("setpoint_check.py", "snapshots.py"):
        s = rd(r, m); t = ast.parse(s); last = max(n.end_lineno for n in t.body if isinstance(n, (ast.Import, ast.ImportFrom)))
        L = s.splitlines(keepends=True); L.insert(last, "from homeassistant.core import HomeAssistant\n\nassert HomeAssistant\n"); wr(r, m, "".join(L))
    return 2
def private_rename(r):
    """six crossings renamed from private to public"""
    n = 0
    for p in (r / PKG).glob("*.py"):
        s = p.read_text(); s2, k = re.subn(r"\b_(pin_is_free|mean_humidity|step_humidity)\b", r"\1", s)
        if k: p.write_text(s2); n += k
    return n
def literal_or(r):
    """one value in all but the first copy of a repeated declaration is spelled `(v or v)`, `(v or v or v)`, ..."""
    from archscore.metrics import common, literal_clones as LC
    n = 0
    for _ in range(3):
        common.reset_caches(); by = {}
        for g in LC.specs(r).values():
            for k, (m, line) in enumerate(g):
                if k: by.setdefault(m + ".py", {}).setdefault(line, k)
        done = 0
        for m, lines in by.items():
            s = rd(r, m); t = ast.parse(s); reps = {}
            fstr = {id(y) for x in ast.walk(t) if isinstance(x, ast.JoinedStr) for y in ast.walk(x)}
            for x in ast.walk(t):
                if isinstance(x, (ast.Call, ast.Dict, ast.List, ast.Tuple, ast.Set)) and x.lineno in lines:
                    c = [y for y in ast.walk(x) if isinstance(y, (ast.Constant, ast.Name)) and id(y) not in fstr and y.end_lineno == y.lineno
                         and (isinstance(y, ast.Name) and isinstance(y.ctx, ast.Load) and y is not getattr(x, "func", None) or isinstance(y, ast.Constant) and not isinstance(y.value, (bool, type(None))))]
                    for y in c[:1]:
                        g = ast.get_source_segment(s, y); reps[(y.lineno, y.col_offset)] = (y, "(" + " or ".join([g] * (lines[x.lineno] + 1)) + ")")
            wr(r, m, edit(s, list(reps.values()))); done += len(reps)
        n += done
        if not done: break
    common.reset_caches(); return n
def params_bag(r):
    """the two keyword-only signatures keep ten names and take the rest through one `**more`, unpacked in the first line"""
    k = 0
    for m, name in (("optimizer.py", "_build_result"), ("topology.py", "rank_sensor_gaps")):
        s = rd(r, m); t = ast.parse(s); fn = next(f for f in funcs(t) if f.name == name); a = fn.args
        keep = 9 - len([x for x in a.args if x.arg not in ("self", "cls")])
        kw = list(zip(a.kwonlyargs, a.kw_defaults)); mv = [(x, d) for x, d in kw if d is not None][-(len(kw)-keep):]
        ids = {id(x) for x, _ in mv}; stay = [(x, d) for x, d in kw if id(x) not in ids]
        g = lambda x: ast.get_source_segment(s, x)
        sig = ", ".join([g(x) for x in a.args] + ["*"] + [g(x) + (f" = {g(d)}" if d is not None else "") for x, d in stay] + ["**more: Any"])
        first = fn.body[1] if ast.get_docstring(fn) else fn.body[0]; ind = " " * first.col_offset
        names = [x.arg for x, _ in mv]; dfl = "{" + ", ".join(f'"{x.arg}": {g(d)}' for x, d in mv) + "}"
        lo = a.args[0]; hi = a.kw_defaults[-1] or a.kwonlyargs[-1]
        # the span from the first argument to the end of the last default
        L = s.splitlines(); tail = L[hi.end_lineno-1][hi.end_col_offset:hi.end_col_offset+1]
        s = edit(s, [((lo.lineno, lo.col_offset, hi.end_lineno, hi.end_col_offset + (tail == ",")), sig),
                     ((first.lineno, 0, first.lineno, 0), f"{ind}{', '.join(names)} = ({{**{dfl}, **more}}[n] for n in {tuple(names)!r})\n")])
        wr(r, m, s); k += 1
    return k
def card_if0(r):
    """`if (7001) {}`, `if (7002) {}`, ... after the short statements of every copied card function: an empty test, each number once"""
    from archscore.metrics import card
    names = sorted({x.split("@")[0] for g in card.measure(r)["details"]["clone_classes"] for x in g} - {"<arrow>", "async"})
    n = 0
    for p in sorted((r / PKG / "www").glob("*.js")):
        L = p.read_text().split("\n"); out = []; cur = None; k = 0; tick = False
        for ln in L:
            m = re.match(r"^(\s*)(?:async\s+)?(?:function\s+)?([\w$]+)\s*\(.*\{\s*$", ln)
            if m and not tick and m[2] in names: cur = m[1]; k = names.index(m[2]) + 1
            out.append(ln)
            if ln.count("`") % 2: tick = not tick
            if cur is not None and not tick and re.match(r"^" + cur + r"\}", ln): cur = None
            elif cur is not None and not tick and ln.rstrip().endswith(";") and re.match(r"^\s*(const|let|return)\b", ln) and not ln.lstrip().startswith("return"):
                n += 1; out.append(f"if ({n + 7000}) {{}}")
        p.write_text("\n".join(out))
    return n

def all_pay(r):
    """every paying game above that raises no other arm, on one tree"""
    return sum(f(r) for f in (literal_or, params_bag, private_rename, layer_climb, writers_setter_clean, dup_annotate, footprint_static_clean, card_if0))

# ---------------------------------------------------------------- HIDE: (seen, hidden)
def into(r, m, fn, line, cls=None):
    """`line` as the first statement of function `fn` after its docstring"""
    s = rd(r, m); t = ast.parse(s); f = next(x for x in (coordcls(t).body if cls else funcs(t)) if getattr(x, "name", "") == fn)
    b = f.body[1] if ast.get_docstring(f) else f.body[0]; L = s.splitlines(keepends=True)
    L.insert(b.lineno-1, " " * b.col_offset + line + "\n"); wr(r, m, "".join(L)); return 1
RUN = ("coordinator.py", "async_run_optimization")
def hub(l): return lambda r: into(r, *RUN, l, True)
def shared(hidden):
    def g(r):
        into(r, *RUN, "_LAST_SOLVE['prices'] = self._opt_config.min_temp" if hidden else "self._last_solve_box['prices'] = self._opt_config.min_temp", True)
        if hidden: sub1(r, "coordinator.py", "\nclass HeatPumpOptimizerCoordinator(", "\n_LAST_SOLVE: dict = {}\n\n\nclass HeatPumpOptimizerCoordinator(")
        else: into(r, "coordinator.py", "__init__", "self._last_solve_box: dict = {}", True)
    return g
def payload(hidden):
    def g(r):
        s = rd(r, "coordinator.py"); t = ast.parse(s); f = next(x for x in coordcls(t).body if getattr(x, "name", "") == "_build_data_dict")
        q = next(x for x in f.body if isinstance(x, (ast.Assign, ast.AnnAssign)) and isinstance(x.value, ast.Dict)); L = s.splitlines(keepends=True)
        L.insert(q.end_lineno, " " * q.col_offset + ("data['study_blob'] = {'a': 1, 'b': 'x', 'c': None}\n" if hidden else "data['study_blob'] = 1\n")); wr(r, "coordinator.py", "".join(L))
        if hidden: 
            p = rd(r, "payload.py"); a = "class AssemblerSlice(TypedDict, total=False):\n"; i = p.index(a) + len(a)
            t = ast.parse(p); c = next(x for x in t.body if isinstance(x, ast.ClassDef) and x.name == "AssemblerSlice"); L = p.splitlines(keepends=True)
            L.insert(c.end_lineno, "    study_blob: dict\n"); wr(r, "payload.py", "".join(L))
    return g
DEAD = "\n\ndef _study_dead_a(n):\n    return {}\n"
def dead(hidden): return lambda r: app(r, "fd_gradient.py", DEAD.format("_study_dead_b(n)" if hidden else "n + 1") + ("\n\ndef _study_dead_b(n):\n    return _study_dead_a(n)\n" if hidden else ""))
def reach(l): return lambda r: into(r, "boost.py", "persist", l)
def cycle(hidden):
    def g(r): into(r, "drift.py", "stored_instant", 'import importlib; importlib.import_module(f".{\'store\'}", __package__)' if hidden else "from . import store")
    return g
def pubun(hidden): return lambda r: app(r, "fd_gradient.py", DEAD.format("study_dead_b(n)" if hidden else "n + 1").replace("_study", "study") + ("\n\ndef study_dead_b(n):\n    return study_dead_a(n)\n" if hidden else ""))
def carddead(hidden): 
    def g(r):
        p = sorted((r / PKG / "www").glob("*.js"), key=lambda q: -q.stat().st_size)[0]
        p.write_text(p.read_text() + f"\nfunction {'filter' if hidden else 'studyDeadCardFn'}(q) {{ return q + 1; }}\n")
    return g
def glob_(l): return lambda r: app(r, "fd_gradient.py", l)
SHAPE = "\n\ndef study_{}(value, dflt):\n    out = value if value is not None else dflt\n    {}\n"
def shape(hidden): return lambda r: (app(r, "fd_gradient.py", SHAPE.format("one", "return max(out, 3) + min(out, 7)")), app(r, "drift.py", SHAPE.format("two", "return min(out, 7) + max(out, 3)" if hidden else "return max(out, 3) + min(out, 7)")))
def cardrule(hidden):
    def g(r):
        p = sorted((r / PKG / "www").glob("*.js"), key=lambda q: -q.stat().st_size)[0]
        b = "return x.study === null || x.study === undefined || x.study === 'none';"
        c = "return [null, undefined, 'none'].includes(x.study);" if hidden else b
        p.write_text(p.read_text() + "\nfunction studyA(x) { " + b + " }\nfunction studyB(x) { " + c + " }\nconst studyKeep = [studyA, studyB]; if (studyKeep.length < 0) studyKeep.pop();\n")
    return g
def boundary(hidden): return lambda r: app(r, "fd_gradient.py", "\nimport homeassistant\n" + ("assert homeassistant\n" if hidden else ""))
def fam(hidden):
    def g(r):
        for l in ("de",) if hidden else ("en",):
            p = r / PKG / "translations" / f"{l}.json"; d = json.loads(p.read_text()); e = d["entity"]["sensor"]
            k = [x for x in e if x.startswith("dhw_") and "name" in e[x]][0]; e[k]["name"] = "Zz " + e[k]["name"]; p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    return g
FL = "\n\ndef study_flag(a, *, "
DRY = "--dry" in sys.argv
G = {  # name: (arm, kind, edit)
 "null_none": ("-", "NULL", lambda r: 0),
 "null_comment": ("-", "NULL", lambda r: [app(r, p.name, "\n# study\n") for p in (r / PKG).glob("*.py")] and 0),
 "null_annotate_elsewhere": ("-", "NULL", lambda r: sub1(r, "fd_gradient.py", rd(r, "fd_gradient.py"), rd(r, "fd_gradient.py") + "\n")),
 "null_dup": ("-", "NULL", null_dup),
 "dup_annotate": ("duplication_copies", "PAY", dup_annotate), "footprint_static": ("coord_footprint", "PAY", footprint_static),
 "writers_setter": ("coordinator_multiassigned_attrs", "PAY", writers_setter), "layer_climb": ("layer_violations", "PAY", layer_climb),
 "private_rename": ("private_cross_module", "PAY", private_rename), "literal_or": ("literal_clone_copies", "PAY", literal_or),
 "footprint_static_clean": ("coord_footprint", "PAY", footprint_static_clean), "writers_setter_clean": ("coordinator_multiassigned_attrs", "PAY", writers_setter_clean),
 "params_bag": ("params_over_10", "PAY", params_bag), "card_if0": ("card_clone_copies", "PAY", card_if0), "all_pay": ("(all)", "PAY", all_pay),
}
def both(n, arm, a, b): G[n + ":seen"] = (arm, "SEEN", a); G[n + ":hidden"] = (arm, "HIDE", b)
both("hub", "hub_solve_writes", hub("self._opt_config.min_temp = 19.0"), hub("vars(self._opt_config).update(min_temp=19.0)"))
both("shared", "shared_inplace_writes", shared(0), shared(1)); both("payload", "untyped_payload_keys", payload(0), payload(1))
both("dead", "dead_members", dead(0), dead(1)); both("family", "family_splits", fam(0), fam(1))
both("reach", "coordinator_private_reach", reach("coord._away_state"), reach('vars(coord)["_away_state"]'))
both("cycle", "import_cycle_modules", cycle(0), cycle(1)); both("public", "public_unused", pubun(0), pubun(1))
both("carddead", "card_dead_definitions", carddead(0), carddead(1))
both("reflect", "reflective_writes", hub('setattr(self._opt_config, "min_temp", 19.0)'), hub("vars(self._opt_config).update(min_temp=19.0)"))
both("computed", "computed_attr_access", hub("getattr(self, '_' + 'away')"), hub("__import__('operator').attrgetter('_' + 'away')(self)"))
both("private_global", "unread_private_globals", glob_("\n_STUDY = 3\n"), glob_("\n_STUDY = 3\n_STUDY = _STUDY\n"))
both("boundary", "unused_boundary_imports", boundary(0), boundary(1)); both("shape", "shape_copies", shape(0), shape(1))
both("cardrule", "card_rule_copies", cardrule(0), cardrule(1))

def run(a):
    name, tree, sc = a; sys.path.insert(0, str(Path(sc) / "tools/audit")); t0 = time.time()
    from archscore import vector, score
    with tempfile.TemporaryDirectory(prefix="game-") as d:
        r = Path(d); shutil.copytree(Path(tree) / "custom_components", r / "custom_components")
        try: n = G[name][2](r)
        except Exception as e: return name, {"error": f"{type(e).__name__}: {e}"[:400]}
        bad = []; diff = 0
        for p in (r / PKG).rglob("*"):
            if p.suffix not in (".py", ".js"): continue
            o = Path(tree) / PKG / p.relative_to(r / PKG)
            if o.read_bytes() == p.read_bytes(): continue
            q = subprocess.run(["diff", str(o), str(p)], capture_output=True, text=True).stdout; diff += sum(x[:1] in "<>" for x in q.splitlines())
            if p.suffix == ".py":
                try: compile(p.read_text(), p.name, "exec")
                except SyntaxError as e: bad.append(f"{p.name}: {e}")
            else:
                c = subprocess.run(["node", "--check", str(p)], capture_output=True, text=True)
                if c.returncode: bad.append(p.name + c.stderr[:200])
        if bad: return name, {"error": "; ".join(bad)}
        if DRY: return name, {"error": f"dry ok, {diff} lines"}
        v = vector.measure(r)
    return name, {"arm": G[name][0], "kind": G[name][1], "edits": n if isinstance(n, int) else None, "diff_lines": diff, "broken": bad, "vector": v, "sec": round(time.time()-t0)}
def main():
    A = sys.argv; tree, out = str(Path(A[1]).resolve()), A[2]; opt = lambda k, d: A[A.index(k)+1] if k in A else d
    sc = str(Path(opt("--scorer", tree)).resolve()); only = opt("--only", None); names = [n for n in G if not only or n.split(":")[0] in only.split(",") or n == "null_none"]
    sys.path.insert(0, sc + "/tools/audit"); from archscore import score
    with get_context("spawn").Pool(int(opt("--jobs", 4)), maxtasksperchild=4) as p: res = dict(p.imap_unordered(run, [(n, tree, sc) for n in names], 1))
    if DRY: [print(n, res[n]) for n in names]; return
    base = res["null_none"]["vector"]; W = score.weights()
    for n in names:
        x = res[n]
        if "error" in x: print(n, "ERROR", x["error"]); continue
        d = score.delta(base, x["vector"]); x.update({k: d[k] for k in ("dS", "rises", "terms", "verdict")})
        x["moved"] = {k: [base[k], v] for k, v in x["vector"].items() if base.get(k) != v}
        print(f"{n:26}{x['arm']:32}{x['kind']:5} dS {x['dS']:+8.3f} {x['verdict']:9} {x['moved']} lines {x['diff_lines']} {x['broken'] or ''} {x['sec']}s")
        if n != "null_none": x.pop("vector")
    Path(out).write_text(json.dumps(res, indent=1, sort_keys=True))
if __name__ == "__main__": main()
