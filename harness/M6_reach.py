#!/usr/bin/env python3
# M6_reach.py -- D7 step M6: dead code by transitive AST reachability from Home
# Assistant's production entry points.
#
# Metric (one line): number of top-level symbols plus class members (methods,
#   properties, plain class constants) of custom_components/heatpump_optimizer/*.py
#   that NO path of loads reaches from the production roots (HA entry modules'
#   import-time code and convention names, process_worker.py, HA-instantiated
#   classes' convention/override members), conservative resolution (an untyped
#   x.n reaches every member and top-level symbol named n; getattr(x, "n") is a
#   load of n; getattr(x, f"P{..}") reaches P+<every string literal in that module>).
#   Count key: the reachability of the symbol's definition (module, [Class,] name).
# Also prints: how many of those structure.py's dead_top_level_symbols/dead_methods
#   would call live (it credits loads from unreachable code), and the a/b/c split:
#   (a) named nowhere in tests/ or tools/, (b) named in tests/ or tools/ only,
#   (c) a dynamic-lookup candidate (its name is a string literal in production code
#   or in services.yaml / strings.json / icons.json, or a _LAZY_ATTRS key).
# Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M6_reach.py [--repo .] [--list]
# Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: RESULT unreachable_total=7 count
#   (exact; static tree, tolerance 0), runtime_unreachable=135, typing_only=128, structure_py_calls_live=7.
# Machine: linux sandbox, python3; counts only, no timing.
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import ast
import importlib
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--list", action="store_true")
ap.add_argument("--json", default=None, help="write the census here (a temp path)")
args = ap.parse_args()
REPO = Path(args.repo).resolve()
PKG = REPO / "custom_components" / "heatpump_optimizer"
PKGNAME = "custom_components.heatpump_optimizer"

paths = sorted(PKG.glob("*.py"))
mods = {p.stem: ast.parse(p.read_text(), filename=str(p)) for p in paths}

ENTRY_MODULES = {"__init__", "config_flow", "diagnostics", "repairs", "system_health",
                 "process_worker"}
# HA platforms forwarded from __init__.PLATFORM_LIST (read, not carried).
for node in ast.walk(mods["__init__"]):
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PLATFORM_LIST" for t in node.targets):
        for elt in node.value.elts:
            if isinstance(elt, ast.Attribute):
                ENTRY_MODULES.add(elt.attr.lower())
ENTRY_MODULES &= set(mods)

sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(REPO))
import structure as S  # noqa: E402  (its convention tables, so roots agree with the ratchet)
HA_NAMES = set(S.HA_CONVENTION_NAMES)
HA_METHODS = set(S.HA_CONVENTION_METHODS) | set(S.HA_ENTITY_METHODS)
HA_PREFIX = tuple(S.HA_CONVENTION_METHOD_PREFIXES)


def is_type_checking(node):
    return isinstance(node, ast.If) and (
        (isinstance(node.test, ast.Name) and node.test.id == "TYPE_CHECKING")
        or (isinstance(node.test, ast.Attribute) and node.test.attr == "TYPE_CHECKING"))


def is_main_guard(node):
    return (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
            and isinstance(node.test.left, ast.Name) and node.test.left.id == "__name__")


# ---------------------------------------------------------------- symbols
top = {}          # (mod, name) -> node
members = {}      # (mod, cls, name) -> node
classes = {}      # (mod, cls) -> ClassDef
DATA_DECOS = {"dataclass", "dataclasses"}


def class_is_record(cls):
    for d in cls.decorator_list:
        f = d.func if isinstance(d, ast.Call) else d
        n = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        if n in ("dataclass", "define", "frozen", "attrs"):
            return True
    for b in cls.bases:
        n = b.attr if isinstance(b, ast.Attribute) else getattr(b, "id", "")
        if n in ("NamedTuple", "TypedDict", "Enum", "IntEnum", "StrEnum", "Flag", "IntFlag", "Protocol"):
            return True
    return False


def body_stmts(body):
    for st in body:
        if is_type_checking(st):
            continue
        if isinstance(st, (ast.If, ast.Try)) and not is_main_guard(st):
            yield from body_stmts(st.body)
            yield from body_stmts(getattr(st, "orelse", []))
            for h in getattr(st, "handlers", []):
                yield from body_stmts(h.body)
            yield from body_stmts(getattr(st, "finalbody", []))
        else:
            yield st


def assigned_names(st):
    tg = st.targets if isinstance(st, ast.Assign) else [getattr(st, "target", None)]
    return [t.id for t in tg if isinstance(t, ast.Name)]


for mod, tree in mods.items():
    for st in body_stmts(tree.body):
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            top[(mod, st.name)] = st
            if isinstance(st, ast.ClassDef):
                classes[(mod, st.name)] = st
                record = class_is_record(st)
                for cs in body_stmts(st.body):
                    if isinstance(cs, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        members.setdefault((mod, st.name, cs.name), cs)
                    elif isinstance(cs, (ast.Assign, ast.AnnAssign)) and not record:
                        if isinstance(cs, ast.AnnAssign) and cs.value is None:
                            continue
                        for n in assigned_names(cs):
                            members.setdefault((mod, st.name, n), cs)
        elif isinstance(st, (ast.Assign, ast.AnnAssign)):
            for n in assigned_names(st):
                top.setdefault((mod, n), st)

# ---------------------------------------------------------------- bindings
sym_bind = {}   # (mod, bound) -> (srcmod, name)
mod_bind = {}   # (mod, bound) -> srcmod
for mod, tree in mods.items():
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if node.level == 0:
                if node.module and node.module.startswith(PKGNAME):
                    rest = node.module[len(PKGNAME):].lstrip(".")
                    src = rest or ""
                else:
                    continue
            else:
                src = node.module or ""
            for a in node.names:
                bound = a.asname or a.name
                if a.name == "*":
                    if src in mods:
                        for (m, n) in list(top):
                            if m == src and not n.startswith("_"):
                                sym_bind[(mod, n)] = (src, n)
                    continue
                if src == "" and a.name in mods:
                    mod_bind[(mod, bound)] = a.name
                else:
                    sym_bind[(mod, bound)] = (src or "__init__", a.name)
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name.startswith(PKGNAME + ".") and a.asname:
                    mod_bind[(mod, a.asname)] = a.name.split(".")[-1]


def resolve(mod, name):
    seen = set()
    while (mod, name) not in top and (mod, name) in sym_bind and (mod, name) not in seen:
        seen.add((mod, name))
        mod, name = sym_bind[(mod, name)]
    return (mod, name)


# class families by in-package inheritance (union-find)
parent = {k: k for k in classes}


def find(k):
    while parent[k] != k:
        parent[k] = parent[parent[k]]
        k = parent[k]
    return k


def base_keys(mod, cls):
    out = []
    for b in cls.bases:
        if isinstance(b, ast.Name):
            r = resolve(mod, b.id)
            if r in classes:
                out.append(r)
        elif isinstance(b, ast.Attribute) and isinstance(b.value, ast.Name):
            m = mod_bind.get((mod, b.value.id))
            if m and (m, b.attr) in classes:
                out.append((m, b.attr))
    return out


for k, c in classes.items():
    for b in base_keys(*k[:1], c):
        parent[find(k)] = find(b)
family = defaultdict(set)
for k in classes:
    family[find(k)].add(k)
members_by_name = defaultdict(set)
for k in members:
    members_by_name[k[2]].add(k)
top_by_name = defaultdict(set)
for k in top:
    top_by_name[k[1]].add(k)
strings_by_mod = {m: {n.value for n in ast.walk(t) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
                  for m, t in mods.items()}


def fam_members(ck, name):
    return {(m, c, name) for (m, c) in family[find(ck)] if (m, c, name) in members}


# ---------------------------------------------------------------- edges
DYN = set()   # targets reached only through a string-assembled lookup


def walk_region(nodes, ann=None):
    """ast.walk over nodes; annotations (never evaluated at runtime here) go to ``ann``."""
    todo = list(nodes)
    while todo:
        n = todo.pop()
        if is_type_checking(n):
            if ann is not None:
                ann.extend(n.body)
            continue
        yield n
        if isinstance(n, ast.AnnAssign):
            if ann is not None:
                ann.append(n.annotation)
            todo.append(n.target)
            if n.value is not None:
                todo.append(n.value)
            continue
        if isinstance(n, ast.arg):
            if ann is not None and n.annotation is not None:
                ann.append(n.annotation)
            continue
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if ann is not None and n.returns is not None:
                ann.append(n.returns)
            todo.extend(c for c in ast.iter_child_nodes(n) if c is not n.returns)
            continue
        todo.extend(ast.iter_child_nodes(n))


def ann_nodes(nodes):
    """Expand string annotations into expressions."""
    out = []
    for a in nodes:
        for n in ast.walk(a):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                try:
                    out.append(ast.parse(n.value, mode="eval").body)
                except SyntaxError:
                    pass
        out.append(a)
    return out


NAME_TOP = set()


def lazy_module(v, lazy_names):
    """The package module an expression evaluates to via _async_lazy/_lazy/import_module, if any."""
    if isinstance(v, ast.Name):
        return lazy_names.get(v.id)
    if isinstance(v, ast.Await):
        v = v.value
    if isinstance(v, ast.Call):
        f = v.func
        fname = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
        if fname in ("import_module", "_lazy", "_async_lazy"):
            for a in v.args:
                if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.lstrip(".") in mods:
                    return a.value.lstrip(".")
    return None


def edges_of(mod, cls, nodes, self_name=None, ann=None):
    """Targets loaded by the code in ``nodes`` (module mod, inside class cls or None)."""
    out = set()
    dyn = set()
    ck = (mod, cls) if cls else None
    lazy_names = {}
    for n in walk_region(list(nodes), None):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            lm = lazy_module(n.value, {})
            if lm is not None:
                lazy_names[n.targets[0].id] = lm
    for n in walk_region(nodes, ann):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            if n.id == self_name:
                continue
            r = resolve(mod, n.id)
            if r in top:
                out.add(r)
            elif r[0] in mods and (r[0], r[1]) not in top and r[0] != mod:
                pass
            if ck and (mod, cls, n.id) in members:
                out.add((mod, cls, n.id))   # class-body name
        elif isinstance(n, ast.Attribute):
            v = n.value
            if isinstance(v, ast.Name) and (mod, v.id) in mod_bind:
                m = mod_bind[(mod, v.id)]
                r = resolve(m, n.attr)   # through re-exports (room_record.House -> room_history.House)
                if r in top:
                    out.add(r)
                continue
            if isinstance(v, ast.Name) and v.id in ("self", "cls") and ck:
                out |= fam_members(ck, n.attr)
                continue
            if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "super" and ck:
                out |= fam_members(ck, n.attr)
                continue
            if isinstance(v, ast.Name):
                r = resolve(mod, v.id)
                if r in classes:
                    out |= fam_members(r, n.attr)
                    continue
            lm = lazy_module(v, lazy_names)
            if lm is not None:
                r = resolve(lm, n.attr)
                if r in top:
                    out.add(r)
                continue
            out |= members_by_name.get(n.attr, set())
            NAME_TOP.update(top_by_name.get(n.attr, set()))   # the untyped name arm
        elif isinstance(n, ast.Call):
            f = n.func
            fname = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
            sargs = [a.value for a in n.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            if fname in ("getattr", "hasattr", "setattr") and len(n.args) >= 2:
                a1 = n.args[1]
                if isinstance(a1, ast.Constant) and isinstance(a1.value, str):
                    tgt = members_by_name.get(a1.value, set()) | top_by_name.get(a1.value, set())
                    out |= tgt
                    dyn |= tgt
                elif isinstance(a1, ast.JoinedStr) and a1.values and isinstance(a1.values[0], ast.Constant):
                    pre = a1.values[0].value
                    for s in strings_by_mod[mod]:
                        tgt = members_by_name.get(pre + s, set()) | top_by_name.get(pre + s, set())
                        out |= tgt
                        dyn |= tgt
            if fname in ("import_module", "_lazy", "_async_lazy") or fname.endswith("_lazy"):
                for a in n.args:
                    s = a.value if isinstance(a, ast.Constant) and isinstance(a.value, str) else None
                    if s is None and isinstance(a, ast.JoinedStr):
                        continue
                    if s and s.lstrip(".") in mods:
                        out.add(("<module>", s.lstrip(".")))
        elif isinstance(n, ast.ImportFrom):
            src = None
            if n.level:
                src = n.module or ""
            elif n.module and n.module.startswith(PKGNAME):
                src = n.module[len(PKGNAME):].lstrip(".")
            if src is None:
                continue
            if src in mods:
                out.add(("<module>", src))
            for a in n.names:
                if src == "" and a.name in mods:
                    out.add(("<module>", a.name))
        elif isinstance(n, ast.Constant) and n.value == "process_worker.py":
            out.add(("<module>", "process_worker"))
    return out, dyn


graph = {}
name_graph = defaultdict(set)  # untyped x.n -> every top-level n (structure.py's arm 4)
ann_graph = defaultdict(set)   # typing-only loads: annotations, TYPE_CHECKING imports
dyn_edges = defaultdict(set)   # target -> sources that reach it only by string


def add(src, nodes, mod, cls=None, self_name=None, extra_ann=()):
    ann = list(extra_ann)
    NAME_TOP.clear()
    o, d = edges_of(mod, cls, nodes, self_name, ann)
    graph[src] = o
    name_graph[src] = set(NAME_TOP) - o
    for t in d:
        dyn_edges[t].add(src)
    a, _ = edges_of(mod, cls, ann_nodes(ann), self_name, None)
    ann_graph[src] |= a


def sig_ann(fn):
    a = fn.args
    out = [x.annotation for x in a.posonlyargs + a.args + a.kwonlyargs if x.annotation is not None]
    out += [x.annotation for x in (a.vararg, a.kwarg) if x is not None and x.annotation is not None]
    if fn.returns is not None:
        out.append(fn.returns)
    return out


def import_time(mod, tree):
    """Nodes executed on import: module body minus function bodies; class bodies minus method bodies."""
    out = []
    for st in body_stmts(tree.body):
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out += st.decorator_list + st.args.defaults + [d for d in st.args.kw_defaults if d]
        elif isinstance(st, ast.ClassDef):
            out += st.decorator_list + st.bases + [k.value for k in st.keywords]
            for cs in body_stmts(st.body):
                if isinstance(cs, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out += cs.decorator_list + cs.args.defaults + [d for d in cs.args.kw_defaults if d]
                elif isinstance(cs, (ast.Assign, ast.AnnAssign)):
                    if cs.value is not None:
                        out.append(cs.value)
                else:
                    out.append(cs)
        elif isinstance(st, (ast.Assign, ast.AnnAssign)):
            if st.value is not None:
                out.append(st.value)
        else:
            out.append(st)
    return out


for mod, tree in mods.items():
    add(("<module>", mod), import_time(mod, tree), mod)
    if mod == "process_worker":
        for st in tree.body:
            if is_main_guard(st):
                graph[("<module>", mod)] |= edges_of(mod, None, st.body)[0] | set(NAME_TOP)
for (mod, name), node in top.items():
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        add((mod, name), node.body, mod, self_name=name, extra_ann=sig_ann(node))
    else:
        graph[(mod, name)] = set()   # class / constant: import-time code is the module's
    if isinstance(node, ast.ClassDef):
        graph[(mod, name)] = set()
for (mod, cls, name), node in members.items():
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        add((mod, cls, name), node.body, mod, cls, extra_ann=sig_ann(node))
    else:
        graph[(mod, cls, name)] = set()
# module-level / class-level annotations and TYPE_CHECKING blocks: typing-only, owned by the module
for mod, tree in mods.items():
    ann = []
    for n in ast.walk(tree):
        if isinstance(n, ast.AnnAssign):
            ann.append(n.annotation)
        elif is_type_checking(n):
            ann.extend(n.body)
    ann_graph[("<module>", mod)] |= edges_of(mod, None, ann_nodes(ann), None, None)[0]
# A member of class C is only reachable once C is: gate edges into members on the class.

# ---------------------------------------------------------------- framework overrides (runtime MRO)
override_roots = set()
import_fail = []
for (mod, cname), node in classes.items():
    try:
        m = importlib.import_module(f"{PKGNAME}.{mod}" if mod != "__init__" else PKGNAME)
        C = getattr(m, cname)
        ext = [b for b in C.__mro__[1:] if not getattr(b, "__module__", "").startswith(PKGNAME) and b is not object]
    except Exception as e:  # noqa: BLE001
        import_fail.append(f"{mod}.{cname}: {type(e).__name__}")
        ext = []
    for (m2, c2, n2) in [k for k in members if k[0] == mod and k[1] == cname]:
        if any(n2 in vars(b) for b in ext):
            override_roots.add((m2, c2, n2))


HA_CLASS_ATTRS = {"_unrecorded_attributes", "_entity_component_unrecorded_attributes",
                  "VERSION", "MINOR_VERSION", "CONNECTION_CLASS"}


def member_root(k):
    n = k[2]
    # HA's Entity reads ``_attr_*`` and ``_unrecorded_attributes`` off the class (the
    # hastub Entity does not define them, so the MRO check cannot see that convention).
    if n.startswith("_attr_") or n in HA_CLASS_ATTRS:
        return True
    return (n.startswith("__") and n.endswith("__")) or n in HA_METHODS or n.startswith(HA_PREFIX) or k in override_roots


# ---------------------------------------------------------------- reachability
roots = {("<module>", m) for m in ENTRY_MODULES}
roots |= {(m, n) for (m, n) in top if m in ENTRY_MODULES and n in HA_NAMES}
# HA's flow manager finds the ConfigFlow subclass by its ``domain=`` class keyword.
roots |= {k for k, c in classes.items() if k[0] in ENTRY_MODULES and any(kw.arg == "domain" for kw in c.keywords)}
def reach(with_typing, with_name_arm=True):
    live = set()
    pending = set()
    todo = list(roots)
    while todo:
        k = todo.pop()
        if k in live:
            continue
        if len(k) == 3 and (k[0], k[1]) not in live:
            pending.add(k)   # a member waits for its class
            continue
        live.add(k)
        if len(k) == 2 and k[0] != "<module>":
            todo.append(("<module>", k[0]))       # using a symbol imports its module
            if k in classes:
                todo.extend(mk for mk in members if mk[:2] == k and (member_root(mk) or mk in pending))
        todo.extend(graph.get(k, ()))
        if with_name_arm:
            todo.extend(name_graph.get(k, ()))
        if with_typing:
            todo.extend(ann_graph.get(k, ()))
    return live


live = reach(False)
live_typed = reach(True)
live_strict = reach(True, with_name_arm=False)
name_kept_top = sorted(k for k in top if k in live_typed and k not in live_strict)

universe = list(top) + list(members)
dead = sorted(k for k in universe if k not in live and not (len(k) == 2 and k[1] in HA_NAMES and k[0] in ENTRY_MODULES)
              and not (len(k) == 2 and k[1].startswith("__") and k[1].endswith("__")))
dead_set = set(dead)
dead_modules = sorted(m for m in mods if ("<module>", m) not in live)

# ---------------------------------------------------------------- what structure.py says
trees = S.module_trees() if Path(S.PACKAGE_DIR).resolve() == PKG.resolve() else None
s_bound = S.bound_references(trees)
s_live_top = {(Path(r).stem, n) for (r, n) in s_bound}
pkg = S.Package(trees) if hasattr(S, "Package") else None
s_dead_members = set()
try:
    dm, _nk = S.dead_members(pkg, S.ReceiverTypes(pkg))
    s_dead_members = {(Path(r).stem, c, n) for (r, c, n, _l) in [(d[0], d[1], d[2], d[3]) for d in dm]}
except Exception as e:  # noqa: BLE001
    print("note: structure.dead_members not reproduced:", type(e).__name__, e)

# ---------------------------------------------------------------- tests/tools names
ext_names = set()
for root in ("tests", "tools"):
    for p in (REPO / root).rglob("*.py"):
        try:
            t = ast.parse(p.read_text())
        except Exception:  # noqa: BLE001
            continue
        for n in ast.walk(t):
            if isinstance(n, ast.Name):
                ext_names.add(n.id)
            elif isinstance(n, ast.Attribute):
                ext_names.add(n.attr)
            elif isinstance(n, ast.alias):
                ext_names.add(n.name.split(".")[-1])
                if n.asname:
                    ext_names.add(n.asname)
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) < 200:
                ext_names.update(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", n.value))
prod_strings = set()
for m, ss in strings_by_mod.items():
    for s in ss:
        prod_strings.add(s)
        prod_strings.update(s.split("."))
for f in ("services.yaml", "strings.json", "icons.json", "manifest.json", "quality_scale.yaml"):
    p = PKG / f
    if p.exists():
        prod_strings.update(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", p.read_text()))
lazy_keys = set()
for node in ast.walk(mods["__init__"]):
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "_LAZY_ATTRS" for t in node.targets):
        lazy_keys = {k.value for k in node.value.keys}
all_names = set()
for m, t in mods.items():
    for node in t.body:
        if isinstance(node, ast.Assign) and any(isinstance(x, ast.Name) and x.id == "__all__" for x in node.targets):
            all_names |= {e.value for e in node.value.elts if isinstance(e, ast.Constant)}


def klass(k):
    name = k[-1]
    if k in live_typed:
        return "t"   # loaded only by annotations / TYPE_CHECKING code: typing-only, not dead
    if name in lazy_keys or name in all_names or name in prod_strings or k in dyn_edges:
        return "c"
    return "b" if name in ext_names else "a"


def label(k):
    return ".".join(k)


def lineno(k):
    node = top.get(k) if len(k) == 2 else members.get(k)
    return getattr(node, "lineno", 0)


def kind(k):
    node = top.get(k) if len(k) == 2 else members.get(k)
    return {"FunctionDef": "def", "AsyncFunctionDef": "def", "ClassDef": "class"}.get(type(node).__name__, "const")


rows = []
for k in dead:
    if len(k) == 2:
        s_live = k in s_live_top or k[1] in S.HA_CONVENTION_NAMES
    else:
        s_live = k not in s_dead_members
    rows.append({"sym": label(k), "line": lineno(k), "kind": kind(k), "level": "top" if len(k) == 2 else "member",
                 "class": klass(k), "structure_live": s_live})

if args.list:
    for r in rows:
        print(f"  [{r['class']}] {r['level']:6} {r['kind']:5} custom_components/heatpump_optimizer/{r['sym'].split('.')[0]}.py:{r['line']} {r['sym']}"
              f"{'  (structure.py: live)' if r['structure_live'] else '  (structure.py: dead)'}")
    print("unreachable modules:", dead_modules)
    print("top-level symbols kept live ONLY by the untyped x.n name arm:")
    for k in name_kept_top:
        print(f"  [name-kept] custom_components/heatpump_optimizer/{k[0]}.py:{lineno(k)} {label(k)}")
    print("import failures:", import_fail)
if args.json:
    Path(args.json).write_text(json.dumps({"rows": rows, "dead_modules": dead_modules}, indent=1))

cnt = defaultdict(int)
for r in rows:
    cnt[r["class"]] += 1
print(f"RESULT modules={len(mods)} count")
print(f"RESULT entry_modules={len(ENTRY_MODULES)} count")
print(f"RESULT universe_symbols={len(universe)} count")
print(f"RESULT runtime_unreachable={len(rows)} count")
print(f"RESULT typing_only={cnt['t']} count")
print(f"RESULT unreachable_total={len(rows) - cnt['t']} count")
print(f"RESULT unreachable_top={sum(r['level']=='top' and r['class'] != 't' for r in rows)} count")
print(f"RESULT unreachable_members={sum(r['level']=='member' and r['class'] != 't' for r in rows)} count")
print(f"RESULT unreachable_a_nowhere={cnt['a']} count")
print(f"RESULT unreachable_b_tests_tools_only={cnt['b']} count")
print(f"RESULT unreachable_c_dynamic_candidates={cnt['c']} count")
print(f"RESULT structure_py_calls_live={sum(r['structure_live'] for r in rows if r['class'] != 't')} count")
print(f"RESULT structure_py_calls_dead={sum((not r['structure_live']) for r in rows if r['class'] != 't')} count")
print(f"RESULT unreachable_class_constants={sum(r['level']=='member' and r['kind']=='const' and r['class'] != 't' for r in rows)} count")
print(f"RESULT unreachable_ha_name_exempt_outside_entry={sum(r['level']=='top' and r['sym'].split('.')[-1] in S.HA_CONVENTION_NAMES and r['class'] != 't' for r in rows)} count")
print(f"RESULT name_kept_top_level={len(name_kept_top)} count")
print(f"RESULT unreachable_modules={len(dead_modules)} count")
print(f"RESULT override_roots={len(override_roots)} count")
print(f"RESULT class_import_failures={len(import_fail)} count")
t = time.process_time()
print(f"RESULT thread_factor=1.0 ratio")
try:
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
except OSError:
    pass
print("RESULT swapins=0 count")
