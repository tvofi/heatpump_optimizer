#!/usr/bin/env python3
"""Metric: a second census, from each row's stated rule and none of its code, of the 18 size/complexity/import/dead rows.

Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/recount.py
Instrumented: tests/structure.py:measure (compared set by set through tables.py's dump).
Perturbation: --perturb adds one 160-line, CC-40 function to defrost.py's tree in memory: methods_over_150,
functions_cc_over_15 and _over_25 rise by 1. Baseline 9b111749; Linux x86_64. Expected: exact.
"""
import ast
import collections
import json
import pathlib
import re
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402

FN = (ast.FunctionDef, ast.AsyncFunctionDef)
mods = {}
for p in lib.paths():
    mods[p.relative_to(lib.S.PACKAGE_DIR).as_posix()[:-3].replace("/", ".")] = ast.parse(p.read_text(encoding="utf-8"))
if "--perturb" in sys.argv:
    body = "def _x(a):\n" + "".join(f"    if a == {i}:\n        a += 1\n" for i in range(39)) + "    a += 1\n" * 90 + "    return a\n"
    mods["defrost"].body[-1:] = [mods["defrost"].body[-1], ast.parse(body).body[0]]
loc = lambda n: n.end_lineno - n.lineno + 1  # noqa: E731


def cc(fn):
    n, stack = 1, [fn]
    while stack:
        x = stack.pop()
        k = type(x).__name__
        if k in ("If", "For", "AsyncFor", "While", "IfExp", "ExceptHandler", "Assert", "match_case"):
            n += 1
        elif k == "BoolOp":
            n += len(x.values) - 1
        elif k == "comprehension":
            n += 1 + len(x.ifs)
        stack += ast.iter_child_nodes(x)
    return n


R = {}
fns = [(m, f) for m, t in mods.items() for f in ast.walk(t) if isinstance(f, FN)]
L, X = [loc(f) for _, f in fns], [cc(f) for _, f in fns]
R["methods_over_150"], R["methods_over_200"], R["max_method_loc"] = sum(x > 150 for x in L), sum(x > 200 for x in L), max(L)
R["functions_cc_over_15"], R["functions_cc_over_25"], R["max_cc"] = sum(x > 15 for x in X), sum(x > 25 for x in X), max(X)
R["module_excess_loc"] = sum(max(0, t.body[-1].end_lineno - 2000) for t in mods.values() if t.body)

classes = {(m, c.name): c for m, t in mods.items() for c in t.body if isinstance(c, ast.ClassDef)}


def package_source(node, m):
    """The package module an ImportFrom names, or None."""
    if node.level == 1:
        return node.module or ""
    if node.level == 0 and (node.module or "").startswith("custom_components.heatpump_optimizer"):
        return node.module.partition("heatpump_optimizer")[2].lstrip(".")
    return None


imported = collections.defaultdict(dict)
for m, t in mods.items():
    for n in ast.walk(t):
        if isinstance(n, ast.ImportFrom) and (src := package_source(n, m)) is not None:
            for a in n.names:
                imported[m][a.asname or a.name] = (src, a.name)


def bases(k, seen=()):
    out = set()
    for b in classes[k].bases:
        if isinstance(b, ast.Attribute) and (b.value.id if isinstance(b.value, ast.Name) else "") in mods:
            key = (b.value.id, b.attr)
            out |= {key} | bases(key, (*seen, key)) if key in classes else set()
        if isinstance(b, ast.Name):
            key = (k[0], b.id) if (k[0], b.id) in classes else imported[k[0]].get(b.id)
            for _ in range(5):
                if key and key not in classes:
                    key = imported[key[0]].get(key[1])
            if key in classes and key not in seen:
                out |= {key} | bases(key, (*seen, key))
    return out


blob_path = pathlib.Path(__import__("tempfile").gettempdir()) / "d7s1_tables.json"
blob = json.loads(blob_path.read_text()) if blob_path.exists() else None
helpers = sum(loc(f) for f in mods["coordinator"].body if isinstance(f, FN)
              and blob and f"coordinator.{f.name}" in {str(h[0]) if isinstance(h, list) else str(h) for h in blob["tables"]["helpers"]}
              or isinstance(f, FN) and blob and any(f.name in json.dumps(h) and f'.{f.name}"' in json.dumps(h) for h in blob["tables"]["helpers"]))
own = {k: loc(c) + (helpers if k == ("coordinator", "HeatPumpOptimizerCoordinator") else 0) for k, c in classes.items()}
mro = {k: loc(c) + sum(loc(classes[b]) for b in bases(k)) for k, c in classes.items()}
R["max_class_loc"] = max(mro.values())
R["class_excess_loc"] = sum(max(0, v - 300) for v in own.values())
R["inherited_excess_loc"] = sum(max(0, own[k] + mro[k] - loc(classes[k]) - 300) - max(0, own[k] - 300) for k in classes)

consts = {t.id for n in mods["const"].body for t in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []) if isinstance(t, ast.Name)}
fan = {}
for m, t in mods.items():
    if m == "const":
        continue
    got = {o for s, o in imported[m].values() if s == "const"}
    alias = {a for a, (s, o) in imported[m].items() if s == "" and o == "const"}
    got |= {n.attr for n in ast.walk(t) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias}
    fan[m] = len(got & (consts | got))
R["const_modules_over_50"] = sum(v > 50 for v in fan.values())


def is_tc(n):
    return isinstance(n, ast.If) and "TYPE_CHECKING" in ast.dump(n.test)


def runtime(t):
    stack = [t]
    while stack:
        n = stack.pop()
        yield n
        stack += n.orelse if is_tc(n) else ast.iter_child_nodes(n)


graph = {m: set() for m in mods}
for m, t in mods.items():
    for n in runtime(t):
        if isinstance(n, ast.ImportFrom) and (src := package_source(n, m)) is not None:
            graph[m] |= {src} & set(mods) if src else {a.name for a in n.names} & set(mods)


def reach(a):
    seen, todo = set(), list(graph[a])
    while todo:
        x = todo.pop()
        if x not in seen:
            seen.add(x)
            todo += graph[x]
    return seen


R["import_cycle_modules"] = sum(1 for m in mods if m in reach(m) and any(m in reach(o) for o in reach(m) - {m}))

texts = {m: re.sub(r"\s+", " ", ast.unparse(t)) for m, t in mods.items()}
unused = []
for m, t in mods.items():
    for n in ast.walk(t):
        if isinstance(n, ast.ImportFrom) and package_source(n, m) is not None:
            for a in n.names:
                b = a.asname or a.name
                loads = any(isinstance(x, ast.Name) and x.id == b and isinstance(x.ctx, ast.Load) for x in ast.walk(t))
                named = any(isinstance(x, ast.Constant) and isinstance(x.value, str) and re.search(rf"\b{re.escape(b)}\b", x.value) for x in ast.walk(t))
                again = any((m, b) == v for o in mods if o != m for v in imported[o].values())
                if not (loads or named or again or b == "*"):
                    unused.append((m, n.lineno, b))
R["unloaded_package_imports"] = len(unused)

# dead names: a crude identifier census -- a definition whose name occurs once in the whole package's code
words = collections.Counter(w for s in texts.values() for w in re.findall(r"[A-Za-z_]\w*", s))
HA = {"async_setup_entry", "async_unload_entry", "async_setup", "async_migrate_entry", "async_remove_entry", "async_reload_entry", "PARALLEL_UPDATES", "PLATFORM_SCHEMA", "CONFIG_SCHEMA"}
top = {(m, n) for m, t in mods.items() for s in t.body for n in (
    [s.name] if isinstance(s, (*FN, ast.ClassDef)) else [x.id for x in (s.targets if isinstance(s, ast.Assign) else [s.target] if isinstance(s, ast.AnnAssign) else []) if isinstance(x, ast.Name)])
    if not n.startswith("__")}
once = sorted((m, n) for m, n in top if words[n] == 1 and n not in HA)
nested = [(m, g.name) for m, f in fns for g in ast.walk(f) if isinstance(g, FN) and g is not f and words[g.name] == 1 and not g.decorator_list]
cconst = [(k, x.id) for k, c in classes.items() for s in c.body if isinstance(s, (ast.Assign, ast.AnnAssign))
          for x in (s.targets if isinstance(s, ast.Assign) else [s.target]) if isinstance(x, ast.Name) and words[x.id] == 1]
meth = [(k, f.name) for k, c in classes.items() for f in c.body if isinstance(f, FN) and words[f.name] == 1 and not f.name.startswith("__")]
print("ONCE top", once, "\nONCE nested", nested, "\nONCE class constants", cconst, "\nONCE methods", meth)


def norm(stmts, fn):
    names = {}
    local = {a.arg for a in ast.walk(fn.args) if isinstance(a, ast.arg)} | {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}

    def go(x):
        if isinstance(x, ast.Name):
            return names.setdefault(x.id, f"v{len(names)}") if x.id in local else x.id
        if isinstance(x, ast.Constant):
            return "S" if isinstance(x.value, str) else repr(x.value)
        if isinstance(x, ast.AnnAssign) and x.value is not None:
            return ("Assign", go(x.target), go(x.value))
        if isinstance(x, ast.AST):
            return (type(x).__name__, *(go(v) for _f, v in ast.iter_fields(x) if not isinstance(v, (ast.Load, ast.Store, ast.Del))))
        if isinstance(x, list):
            return tuple(map(go, x))
        return repr(x)
    return repr([go(s) for s in stmts])


def size(s):
    """Nodes of a statement; what a type annotation holds is not code that runs."""
    return sum(1 for _ in ast.walk(s)) - (sum(1 for _ in ast.walk(s.annotation)) if isinstance(s, ast.AnnAssign) else 0)


def clones(minimum):
    where = collections.defaultdict(list)
    for i, (m, f) in enumerate(fns):
        todo = [f]
        while todo:
            n = todo.pop()
            for field in ("body", "orelse", "finalbody"):
                b = [s for s in (getattr(n, field, None) or []) if isinstance(s, ast.stmt)] if isinstance(getattr(n, field, None), list) else []
                b = [s for s in b if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)) and not (isinstance(s, ast.AnnAssign) and s.value is None)]
                for a, z in zip(b, b[1:]):
                    if isinstance(a, (*FN, ast.ClassDef)) or isinstance(z, (*FN, ast.ClassDef)):
                        continue
                    if size(a) + size(z) >= minimum:
                        where[norm((a, z), f)].append((i, a.lineno, z.end_lineno))
            todo += [c for c in ast.iter_child_nodes(n) if not isinstance(c, (*FN, ast.ClassDef, ast.Lambda))]
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            a = parent[a]
        return a
    inside = 0
    for spots in where.values():
        ids = {s[0] for s in spots}
        first = min(ids)
        for i in ids:
            parent[find(i)] = find(first)
        if len(ids) == 1:
            end, places = -1, 0
            for _i, a, z in sorted(spots):
                places, end = (places + 1, z) if a > end else (places, max(end, z))
            inside += places - 1
    if minimum == 30:
        for key, spots in where.items():
            if len({s[0] for s in spots}) > 1:
                print("CLONE", [(fns[i][0], fns[i][1].name, a, z) for i, a, z in spots], key[:160])
    return sum(1 for k in parent if find(k) != k), inside


for floor in (30, 25, 20):
    a, b = clones(floor)
    if floor == 30:
        R["duplication_copies"], R["in_function_copies"] = a, b
    print(f"CLONES window>={floor} nodes: across functions {a}, inside one function {b}")

agree = 0
for k, v in sorted(R.items()):
    want = blob["metrics"][k] if blob else None
    agree += v == want
    print(f"RESULT recount_{k}={v} count | ratchet {want} {'ok' if v == want else 'DIFF'}")
if R["unloaded_package_imports"]:
    print("UNUSED", unused)
for k in sorted(classes):
    if own[k] != mro[k]:
        print("MRO", k, "own", own[k], "with bases", mro[k], sorted(bases(k)), [ast.unparse(b) for b in classes[k].bases])
lib.result("recount_rows", len(R))
lib.result("recount_rows_agreeing", agree)
lib.tail()
