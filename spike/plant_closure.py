"""Fixpoint extraction set and the span closures before and after it.

Rules (the design note's, section "The symbol list"):
  R1 candidate: a top-level def, class, UPPER_CASE constant, or a fixture
     statement (any assignment, try or if at top level) binding only family
     names, in a span or the header of tests/features.py;
  R2 imports never move: tests/features.py keeps every import line, the new
     module carries its own (so no rebinding order changes);
  R3 a candidate whose free reads resolve to a features.py binding that is
     not itself moving stays, and so does everything reading it (fixpoint);
  R4 a moved name bound by more than one non-import statement in
     tests/features.py is re-imported at its old site, not in the header.

  R5 one module holds one binding per name: of two candidates binding one name, the later moves;
  R6 an assignment whose value calls more than a plain-value constructor stays (it would run a
     solve, build a coordinator or consume a shared counter at `import plants`).
--only FILE restricts candidates to the names in FILE (whitespace-separated): the cross-span
seed set, `cross_span.py --seeds`.

--unpatch simulates the monkeypatch wrapper in the after-closure (each `_pa.<attr> = v` read, not stored).

--names A,B adds exact names (dup_scan.py's copies in a seam script) to the families.

usage: PYTHONPATH=tests/hastub python3 plant_closure.py REPO [--names A,B] [--unpatch] [--only FILE] [--prelude F...] [--list] [--json OUT]
"""
import ast
import json
import re
import sys
from pathlib import Path

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo / "tests"))
import case_select as cs  # noqa: E402

FAM = [("_PaCoord", r"^_PaCoord$"), ("_pa_", r"^_pa_"), ("_PA_", r"^_PA_"), ("_PaNS", r"^_PaNS$"),
       ("_r11ar_", r"^_(r11ar|R11AR|R11ar)"), ("_p8_", r"^_p8_"), ("_r9f12_tp", r"^_r9f12_tp$"),
       ("_StoreFakeEntry", r"^_StoreFakeEntry$"),
       ("Coord", r"^Coord$"), ("FakeHass", r"^FakeHass$"), ("FakeEntry", r"^FakeEntry$"),
       ("_r9f13_", r"^_(r9f13|R9F13)"), ("_hsr_/_HsrT", r"^_(hsr_|HsrT|HSR_)"),
       ("_T2_DATA/_t2_coord", r"^(_T2_DATA|_t2_coord)$"), ("_CT_/_ct_params", r"^(_CT_|_ct_params$)"),
       ("_StoreCfg/_StoreOpt", r"^_Store(Cfg|Opt)$"),
       ("_CP_/_cp_/_Cp", r"^(_CP_|_cp_|_Cp)"), ("_MR_/_mr_/_Mr", r"^(_MR_|_mr_|_Mr)"),
       ("_FbCoord/_fb_/_FB_", r"^(_FbCoord$|_fb_|_FB_|_Fb)"), ("_Sw/_sw_/_SW_", r"^(_Sw|_sw_|_SW_)")]
UP = re.compile(r"^_*[A-Z][A-Z0-9_]*$")


def bound(st):
    out = set()
    if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        out.add(st.name)
    elif isinstance(st, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        for t in (st.targets if isinstance(st, ast.Assign) else [st.target]):
            if isinstance(t, (ast.Name, ast.Tuple, ast.List)):
                out |= {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
    elif isinstance(st, (ast.Import, ast.ImportFrom)):
        out |= {(a.asname or a.name).split(".")[0] for a in st.names}
    elif isinstance(st, (ast.For, ast.With, ast.If, ast.Try, ast.While)):
        out |= {n.id for n in ast.walk(st) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        out |= {n.name for n in ast.walk(st) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    return out


def reads(st):
    """Free names a def/class/const reads (globals at call or run time)."""
    loc = set()
    for n in ast.walk(st):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            a = n.args
            loc |= {x.arg for x in a.args + a.kwonlyargs + a.posonlyargs}
            loc |= {x.arg for x in (a.vararg, a.kwarg) if x}
            if n is not st and not isinstance(n, ast.Lambda):
                loc.add(n.name)
            if not isinstance(n, ast.Lambda):
                g = {x for b in ast.walk(n) if isinstance(b, ast.Global) for x in b.names}
                loc |= {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)} - g
        if isinstance(n, ast.comprehension):
            loc |= {x.id for x in ast.walk(n.target) if isinstance(x, ast.Name)}
        if isinstance(n, ast.ExceptHandler) and n.name:
            loc.add(n.name)
        if isinstance(n, (ast.Import, ast.ImportFrom)) and n is not st:
            loc |= {(a.asname or a.name).split(".")[0] for a in n.names}
    return {n.id for n in ast.walk(st) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} - loc



src = (repo / "tests/features.py").read_text()
tree = ast.parse(src)
header, _, spans, tail = cs.split(src, tree)
aliases = cs._aliases(tree)
# --prelude FILE...: the names features_block.py --emit-prelude found a target
# span reads join the families as exact names (the dynamic half of the list).
EXTRA = set()
if "--prelude" in sys.argv:
    for f in sys.argv[sys.argv.index("--prelude") + 1:]:
        if f.startswith("--"):
            break
        for n in ast.parse(Path(f).read_text()).body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                EXTRA.add(n.name)
            elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    EXTRA |= {x.id for x in ast.walk(t) if isinstance(x, ast.Name)}
if "--names" in sys.argv:  # exact names joining the families, e.g. a seam script's existing copies
    EXTRA |= set(sys.argv[sys.argv.index("--names") + 1].split(","))
if EXTRA:
    FAM.append(("(prelude)", "^(" + "|".join(sorted(map(re.escape, EXTRA))) + ")$"))
fam_re = re.compile("|".join(r for _, r in FAM))
fam_of = lambda n: next((f for f, r in FAM if re.search(r, n)), None)  # noqa: E731


def is_import(st):
    return isinstance(st, (ast.Import, ast.ImportFrom))


def import_like(st):
    """An import, `x = importlib.import_module(...)`, or a top-level try/if that only imports
    (or binds None on failure)."""
    if is_import(st):
        return True
    if (isinstance(st, ast.Assign) and isinstance(st.value, ast.Call)
            and ast.unparse(st.value.func) in ("importlib.import_module", "__import__")):
        return True
    if isinstance(st, (ast.Try, ast.If)):
        inner = [n for n in ast.walk(st) if isinstance(n, ast.stmt) and n is not st]
        return bool(inner) and all(is_import(n) or isinstance(n, (ast.Pass, ast.ExceptHandler))
                                   or (isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant))
                                   for n in inner)
    return False


ONLY = None
if "--only" in sys.argv:
    ONLY = set(Path(sys.argv[sys.argv.index("--only") + 1]).read_text().split())
PLAIN = {"datetime", "timedelta", "dict", "list", "tuple", "frozenset", "set", "int", "float", "round", "range",
         "getattr", "np.full", "np.arange", "np.sin", "np.zeros", "np.where", "np.linspace", "np.array",
         "__import__", "_CpNS", "_HsrNS", "_PaNS", "_cp_sid.HousePlant", "_ct_windows", "_ct_Path",
         "_fb_random.Random", "PumpSignals", "_mr_dr.DrawRange", "SimpleNamespace", "_DsPath"}
# Pure by reading: a namespace, a frozen parameter dataclass, a window parser, a counter or RNG
# created (not consumed). Everything else a value calls is flagged by R6 and printed.


def runs_code(st):
    """R6: an assignment whose value calls more than a plain-value constructor (a solve, a
    coordinator, a fixture class, a shared counter or RNG) would run that at `import plants`."""
    if not isinstance(st, (ast.Assign, ast.AnnAssign)) or st.value is None:
        return []
    out = []
    for c in ast.walk(st.value):
        if isinstance(c, ast.Call):
            f = ast.unparse(c.func)
            if f in PLAIN or f.endswith((".timestamp", ".total_seconds", ".count", ".InstallCapability")):
                continue
            out.append(f)
    return out


R6 = []


def candidate(st):
    """A def, class or UPPER_CASE constant binding only family names; with --only, only seed
    names, and then a lowercase fixture value too (a seed is read by another span)."""
    if import_like(st):
        return False
    b = bound(st)
    if not b or not all(fam_re.search(n) for n in b):
        return False
    if ONLY is not None and not b <= ONLY:
        return False
    if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return True
    if isinstance(st, (ast.Assign, ast.AnnAssign)) and (all(UP.match(n) for n in b)
                                                       or (ONLY is not None and b <= ONLY)):
        if runs_code(st):
            R6.append((first_line(st), sorted(b)[0], runs_code(st)))
            return False
        return True
    return False


def first_line(st):
    return min([st.lineno] + [d.lineno for d in getattr(st, "decorator_list", [])])


body = [(None, st) for st in header] + [(s, st) for s in spans for st in s.stmts]
binds = {}
for s, st in body:
    for n in bound(st):
        binds.setdefault(n, []).append(st)
cand = {id(st): st for _, st in body if candidate(st)}
# R5: one module holds one binding per name. Where two candidate statements bind
# the same name (two defs of _t2_coord), only the last moves; the earlier stays.
_last = {}
for k, st in cand.items():
    for n in bound(st):
        _last.setdefault(n, []).append(k)
r5_kept = []
for n, ks in _last.items():
    if len(ks) > 1:
        ks = sorted(ks, key=lambda k: first_line(cand[k]))
        for k in ks[:-1]:
            r5_kept.append((n, first_line(cand[k])))
            cand.pop(k, None)
# an assignment candidate must not read R (a check result) and must not be an R.check
for k, st in list(cand.items()):
    if any(isinstance(n, ast.Name) and n.id == "R" for n in ast.walk(st)):
        del cand[k]
moving = dict(cand)
pulled, dropped = set(), set()


def pullable(st):
    """A single top-level def, class or assignment that reads no check (R)."""
    if import_like(st) or not isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Assign, ast.AnnAssign)):
        return False
    if isinstance(st, ast.Assign) and not all(isinstance(t, (ast.Name, ast.Tuple)) for t in st.targets):
        return False
    if runs_code(st):
        R6.append((first_line(st), sorted(bound(st))[0], runs_code(st)))
        return False
    return not any(isinstance(n, ast.Name) and n.id == "R" for n in ast.walk(st))


RD = {k: reads(st) for k, st in cand.items()}
why = {}
changed = True
while changed:
    changed = False
    for k, st in list(moving.items()):
        L = first_line(st)
        for r in RD[k]:
            bs = binds.get(r)
            if not bs:
                continue
            before = [b for b in bs if first_line(b) <= L]
            live = before[-1:] + [b for b in bs if first_line(b) > L]
            if all(import_like(b) for b in live):
                continue  # R2: the new module imports it itself
            if all(import_like(b) or id(b) in moving for b in live):
                continue
            if len(bs) == 1 and pullable(bs[0]) and id(bs[0]) not in dropped:
                moving[id(bs[0])] = bs[0]
                RD[id(bs[0])] = reads(bs[0])
                pulled.add(id(bs[0]))
                changed = True
                continue
            dropped.add(k)
            del moving[k]
            for n in bound(st):
                why[n] = r
            changed = True
            break
moved_names = sorted({n for st in moving.values() for n in bound(st)})
rebound = sorted(n for n in moved_names if len(binds[n]) > 1)
lines = sum(st.end_lineno - first_line(st) + 1 for st in moving.values())
seeds = {n for n in binds if fam_re.search(n)}
fam_count = {}
for n in moved_names:
    fam_count[fam_of(n) or "(pulled in)"] = fam_count.get(fam_of(n) or "(pulled in)", 0) + 1
pulled_live = [st for k, st in moving.items() if k in pulled]
lower_pulled = sorted(n for st in pulled_live for n in bound(st) if not UP.match(n)
                      and not isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
holders = sorted({s.id for s, st in body if s and id(st) in moving}, key=lambda t: [x.id for x in spans].index(t))


class _S:
    def __init__(self, s, stmts):
        self.id, self.title, self.stmts, self.first, self.last = s.id, s.title, stmts, s.first, s.last


def closure(needs, sid):
    seen, todo = set(), [sid]
    while todo:
        x = todo.pop()
        for y in needs.get(x, ()):
            if y not in seen:
                seen.add(y)
                todo.append(y)
    return seen


before = cs.static_needs(spans, header, aliases)
after_spans = []
for s in spans:
    keep = []
    for st in s.stmts:
        if id(st) in moving:
            rb = [n for n in bound(st) if n in rebound]
            if rb:  # R4: re-import at the old site
                keep.append(ast.ImportFrom(module="plants", names=[ast.alias(n) for n in rb], level=0,
                                           lineno=st.lineno, col_offset=0))
            continue
        keep.append(st)
    after_spans.append(_S(s, keep))
if "--unpatch" in sys.argv:
    # The wrapper, simulated: a store to an attribute rooted at `_pa` (the module) becomes an
    # expression reading the same value -- `with plants.patched(_pa, attr=value):` reads the
    # value and restores the attribute on exit, so the span leaves `_pa` as it found it.
    import copy as _copy

    def _rooted_pa(t):
        while isinstance(t, ast.Attribute):
            t = t.value
        return isinstance(t, ast.Name) and t.id == "_pa"

    def _strip(stmts):
        out = []
        for st in stmts:
            if isinstance(st, ast.Assign) and all(isinstance(t, ast.Attribute) and _rooted_pa(t) for t in st.targets):
                UNPATCHED.append(st.lineno)
                out.append(ast.Expr(value=st.value, lineno=st.lineno, col_offset=0))
                continue
            if isinstance(st, ast.Try):
                st = _copy.copy(st)
                st.body, st.finalbody, st.orelse = _strip(st.body), _strip(st.finalbody), _strip(st.orelse)
            out.append(st)
        return out
    UNPATCHED = []
    for s_ in after_spans:
        s_.stmts = _strip(s_.stmts)
    print(f"unpatch: {len(UNPATCHED)} attribute store(s) on _pa simulated as the wrapper: {UNPATCHED}")
after = cs.static_needs(after_spans, header, aliases)
TARGETS = [t for t in (s.id for s in spans) if re.search(
    r"^(pump-duty arbiter|R11-SEAM-actuation-release|R11-OWNER-FROST-HOLD|R11-OUTSIDE-HONEST-STARTS-RUNS|"
    r"R10-DRAW-MAP-EVIDENCE part A|R10-CEILING-PROBE|R10-PROD-RESIDUE-PINS|R8-P3)", t)]
print(f"base lines={src.count(chr(10))} spans={len(spans)}")
print(f"family-named top-level bindings={len(seeds)}; candidates={len(cand)} statements; "
      f"moving={len(moving)} statements, {len(moved_names)} names, {lines} lines, from {len(holders)} spans; "
      f"stay by R3={len(why)}; re-imported in place by R4={len(rebound)} {rebound}")
for f, _ in FAM + [("(pulled in)", None)]:
    print(f"  {f:28s} {fam_count.get(f, 0)}")
print(f"pulled-in statements={len(pulled_live)}; of them lowercase fixture values={len(lower_pulled)} {lower_pulled}")
print(f"R6 stay (the value runs code at import): {len(set((a, b) for a, b, _ in R6))} "
      + " ".join(sorted(set(f"{b}@{a}" for a, b, _ in R6))))
print(f"R5 earlier same-name candidates kept in features.py: {sorted(r5_kept)}")
HAZ = {"__file__", "__name__", "__main__", "globals", "inspect", "getsource", "R"}
haz = []
for st in moving.values():
    names = {n.id for n in ast.walk(st) if isinstance(n, ast.Name)}
    names |= {n.attr for n in ast.walk(st) if isinstance(n, ast.Attribute)}
    names |= {str(n.value) for n in ast.walk(st) if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in HAZ}
    if any(isinstance(n, ast.Global) for n in ast.walk(st)):
        names.add("global")
    hit = sorted(names & (HAZ | {"global"}))
    if hit:
        haz.append((first_line(st), sorted(bound(st))[:3], hit))
print(f"moving statements reading a module-identity name (__file__, __name__, globals, inspect, global): {len(haz)}")
for h in sorted(haz):
    print(f"    line {h[0]} {h[1]} {h[2]}")
print("closures (transitive static_needs, spans): before -> after")
for t in TARGETS:
    print(f"  {len(closure(before, t)):3d} -> {len(closure(after, t)):3d}  {t[:90]}")
if "--list" in sys.argv:
    for f, _ in FAM + [("(pulled in)", None)]:
        print(f"\n[{f}] " + " ".join(n for n in moved_names if (fam_of(n) or "(pulled in)") == f))
    print("\n[stay by R3: name <- the test-bound global it reads]")
    for n in sorted(why):
        print(f"  {n} <- {why[n]}")
    print("\n[spans losing statements]")
    for h in holders:
        print("  ", h)
if "--json" in sys.argv:
    Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(
        {"names": moved_names, "rebound": rebound, "lines": lines, "stay": why,
         "stmts": sorted([first_line(st), st.end_lineno] for st in moving.values())}, indent=1))
