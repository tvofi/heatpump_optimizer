#!/usr/bin/env python3
"""Enumerator for class N-registry-leak (R10 D1-s1-01 / R12).

Mechanism: a module-level strong registry (``dict``, ``set``, ``list``,
``defaultdict``, ``OrderedDict``, ``deque``) or ``hass.data`` bucket keyed by
coordinator, ``hass``, config-entry, or per-entry store ID gains an entry at
setup/runtime that unload/shutdown/remove never removes, so torn-down entries
or coordinators stay reachable across reloads.

Static rule (custom_components/heatpump_optimizer):
  1. Strong module-level mutable containers that are mutated in the module with keys/items derived from a
     lifecycle identifier (``entry_id``, ``eid``, ``entry``, ``coord``,
     ``coordinator``, ``hass``, ``self``, ``_store_key``).
     Clean iff some function in the module removes entries (``.pop``,
     ``.clear``, ``.discard``, ``.remove``, ``.popitem``, ``del reg[...]``)
     AND that function (or a transitive caller within 3 hops) is registered via
     ``async_on_unload`` or ``EntryTasks.at_end``, or is one of ``async_unload_entry``,
     ``async_remove_entry``, ``async_shutdown``, ``_release_registrations``.
  2. ``hass.data.setdefault(KEY, {})`` buckets written with a lifecycle key
     (``entry_id``, ``eid``, ``entry``, ``coord``, ``coordinator``).
     Clean iff a ``.pop`` / ``del`` / ``.clear`` targeting the same ``KEY``
     or helper function is reachable from unload/remove/shutdown.

  3. Module-level ``WeakKeyDictionary``: weak on its key, strong on its value, so
     a value that reaches its own key holds both for good. Clean iff the
     registry is popped at unload (rule 1), or no field of the stored value
     still reaches the key there: a field a function run at unload writes
     ``None`` to, clears or pops empty no longer does. ``class Reach`` states
     what reaching is. A ``WeakSet`` stores no value.

Residue of rule 3, not enumerated: a value held through a call or a container
whose type the package does not say (``Any`` with no typed write), a key
reached through ``hass`` or a third-party object, a registry that is not a
module-level name, and a field only some unloads reset.

Usage:
  python3 tools/audit/classes/n_registry_leak.py [PKG]
  --null      clean fixture (weak registries of plain and of unload-reset values,
              unload-cleaned dict, hass.data): seams=0
  --perturb [SHAPE]
              plants one leak in the clean fixture: seams=1
  --controls  runs the class ratchet controls via ratchet.py
"""
from __future__ import annotations

import argparse
import ast
import sys
import tempfile
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pkg_types import FuncDef, Module, Package, Types, dotted  # noqa: E402

PKG_DEFAULT = "custom_components/heatpump_optimizer"
STRONG_CALLS = frozenset({"dict", "set", "list", "defaultdict", "OrderedDict", "deque"})
WEAK_CALLS = frozenset({"WeakKeyDictionary", "WeakValueDictionary", "WeakSet"})
MUT_METHODS = frozenset({"setdefault", "add", "append", "update", "__setitem__", "extend", "insert"})
CLEAN_METHODS = frozenset({"pop", "clear", "discard", "remove", "popitem"})
LIFECYCLE_IDS = frozenset({"entry_id", "eid", "entry", "coord", "coordinator", "hass", "self", "_store_key"})
# Calls outside the package whose result keeps its arguments: a listener or timer release, a task, a partial.
KEEPERS = ("partial", "async_track_", "async_call_", "async_listen", "async_create_", "create_task", "ensure_future")
ENTRY_NAMES = frozenset({"entry", "config_entry"})
UNLOAD_ROOTS = frozenset({"async_unload_entry", "async_remove_entry", "async_shutdown", "_release_registrations"})


def _call_name(node: ast.Call) -> str:
    f = node.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")


def _uses_lifecycle_id(expr: ast.AST, local_lifecycle: set[str]) -> bool:
    for n in ast.walk(expr):
        if isinstance(n, ast.Name) and (n.id in LIFECYCLE_IDS or n.id in local_lifecycle):
            return True
        if isinstance(n, ast.Attribute) and n.attr in ("entry_id", "_store_key"):
            return True
    return False


def _collect_functions(tree: ast.Module) -> list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]]:
    out: list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]] = []

    def walk(node: ast.AST, prefix: str) -> None:
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = f"{prefix}{ch.name}"
                out.append((q, ch))
                walk(ch, q + ".")
            elif isinstance(ch, ast.ClassDef):
                walk(ch, f"{prefix}{ch.name}.")
            else:
                walk(ch, prefix)

    walk(tree, "")
    return out


def _collect_call_targets(node: ast.AST) -> set[str]:
    out: set[str] = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            nm = _call_name(n)
            if nm:
                out.add(nm)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            out.add(n.id)
        elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
            out.add(n.attr)
    return out


def _unwrap_boolop(node: ast.expr) -> ast.expr:
    if isinstance(node, ast.BoolOp) and node.values:
        return node.values[0]
    return node


def _is_hass_data_setdefault(node: ast.expr) -> str | None:
    node = _unwrap_boolop(node)
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "setdefault"
        and isinstance(node.func.value, ast.Attribute)
        and node.func.value.attr == "data"
        and node.args
    ):
        return ast.unparse(node.args[0])
    return None


def _is_hass_data_get(node: ast.expr) -> str | None:
    node = _unwrap_boolop(node)
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "get"
        and isinstance(node.func.value, ast.Attribute)
        and node.func.value.attr == "data"
        and node.args
    ):
        return ast.unparse(node.args[0])
    return None


def _own_nodes(fn: ast.AST) -> list[ast.AST]:
    stack, out = list(ast.iter_child_nodes(fn)), []
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        out.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return out


def _nested_functions(fn: ast.AST) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    out: list[ast.FunctionDef | ast.AsyncFunctionDef] = []

    def walk(node: ast.AST) -> None:
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out.append(ch)
            else:
                walk(ch)

    walk(fn)
    return out


def unload_reach(trees: dict[Path, ast.Module]) -> Callable[[str], bool]:
    """Whether a function runs at unload: a root, an unload hook, or called within 3 hops of one."""
    fn_calls: dict[str, set[str]] = defaultdict(set)
    unload_hooks: set[str] = set(UNLOAD_ROOTS)

    for _p, t in trees.items():
        for q, fn in _collect_functions(t):
            bare = q.rsplit(".", 1)[-1]
            for n in _own_nodes(fn):
                if isinstance(n, ast.Call):
                    nm = _call_name(n)
                    if nm:
                        fn_calls[bare].add(nm)
                elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                    fn_calls[bare].add(n.id)
                elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
                    fn_calls[bare].add(n.attr)
        for n in ast.walk(t):
            if isinstance(n, ast.Call) and _call_name(n) in ("async_on_unload", "on_unload", "at_end") and n.args:
                arg = n.args[-1]  # ``EntryTasks.at_end(name, save)`` names its module first
                if isinstance(arg, ast.Name):
                    unload_hooks.add(arg.id)
                elif isinstance(arg, ast.Attribute):
                    unload_hooks.add(arg.attr)
                elif isinstance(arg, ast.Lambda):
                    unload_hooks |= _collect_call_targets(arg.body)

    callers: dict[str, set[str]] = defaultdict(set)
    for caller, callees in fn_calls.items():
        for callee in callees:
            callers[callee].add(caller)

    def _reachable_from_unload(fn_name: str) -> bool:
        if fn_name in unload_hooks:
            return True
        frontier = {fn_name}
        seen = {fn_name}
        for _ in range(3):
            nxt: set[str] = set()
            for cur in frontier:
                for caller in callers.get(cur, ()):
                    if caller in unload_hooks:
                        return True
                    if caller not in seen:
                        seen.add(caller)
                        nxt.add(caller)
            frontier = nxt
        return False

    return _reachable_from_unload



# -- weak-keyed registries -----------------------------------------------------

class Reach:
    """Whether a value a weak-keyed registry stores can reach the registry's own key.

    A coordinator is reached by a value of its class, one of its bound methods,
    or a function, lambda or ``partial`` that closes over either; a config entry
    is also reached by itself. Followed through dataclass and instance fields
    (every write to the field in the package), arguments (every call site) and
    containers. ``hass`` is not a pin of a registry, being alive with or without
    it, and a config entry is not a pin of a coordinator: Home Assistant deletes
    ``runtime_data`` at a successful unload.
    """

    def __init__(self, pkg: Package) -> None:
        self.pkg = pkg
        pkg.settle([n.func if isinstance(n, ast.Call) else n.value for n in pkg.home if isinstance(n, (ast.Call, ast.Attribute))])
        self.sites: dict[int, list[ast.Call]] = defaultdict(list)     # function or class -> its calls
        self.writes: dict[tuple[int, str], list[ast.expr]] = defaultdict(list)
        for node in pkg.home:
            if isinstance(node, ast.Call):
                for t in pkg.infer(node.func):
                    if t[0] in ("fn", "bound", "cls"):
                        self.sites[t[1]].append(node)
            elif isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
                for tg in node.targets if isinstance(node, ast.Assign) else [node.target]:
                    for target, value in _pairs(tg, node.value):
                        if isinstance(target, ast.Attribute):
                            for t in pkg.infer(target.value):
                                if t[0] == "cls":
                                    self.writes[t[1], target.attr].append(value)
        for node in pkg.home:   # x.field.append(v), and the like
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in MUT_METHODS
                    and isinstance(node.func.value, ast.Attribute)):
                for t in pkg.infer(node.func.value.value):
                    if t[0] == "cls":
                        self.writes[t[1], node.func.value.attr].extend(node.args)
        for c in pkg.classes.values():   # a constructor's call sites are its class's
            for init in (f for b in pkg.bases(id(c)) for f in b.body if isinstance(f, FuncDef) and f.name == "__init__"):
                self.sites[id(init)] += self.sites.get(id(c), [])
                break
        self.reset: set[tuple[int, str]] = set()
        self.entry_key = False

    def is_key(self, t: tuple) -> bool:
        return t[0] in ("cls", "bound") and any(c.name.endswith("Coordinator") for c in self.pkg.bases(t[-1]))

    def path(self, starts: list[tuple[str, tuple]]) -> str | None:
        """The shortest way from any start to the key, as the fields and values it passes, or None."""
        todo, seen = list(starts), set()
        for trail, state in todo:   # grows as it is read: breadth first
            mark = (state[0], id(state[1]) if isinstance(state[1], ast.AST) else state[1], *state[2:])
            if mark in seen:
                continue
            seen.add(mark)
            hit, nxt = self.type_step(state[1]) if state[0] == "type" else self.expr_step(state[1])
            if hit is not None:
                return f"{trail}{hit}"
            todo += [(f"{trail}{label}", to) for label, to in nxt]
        return None

    def type_step(self, t: tuple) -> tuple[str | None, list[tuple[str, tuple]]]:
        if self.is_key(t):
            return " (the coordinator)", []
        if t[0] == "cls":
            return None, [(f" -> {label}", to) for c in self.pkg.bases(t[1]) for attr in self.attrs(c) for label, to in self.field(c, attr)]
        if t[0] in ("tup", "seq", "map", "call"):
            inner = t[1] if t[0] == "tup" else (t[-1],)
            return None, [("", ("type", x)) for part in inner for x in part]
        return None, [("", ("type", ("cls", t[2])))] if t[0] == "bound" else []

    def attrs(self, c: ast.ClassDef) -> list[str]:
        return list(dict.fromkeys([*self.pkg.fields[id(c)], *self.pkg.self_writes[id(c)], *(a for k, a in self.writes if k == id(c))]))

    def field(self, c: ast.ClassDef, attr: str) -> list[tuple[str, tuple]]:
        """What a field may still hold after unload: its declared types, every write, a dataclass's constructor arguments."""
        if (id(c), attr) in self.reset:
            return []
        cid, order = id(c), list(self.pkg.fields[id(c)])
        values = list(self.writes[cid, attr])
        if attr in order:
            for call in self.sites[cid]:
                values += [k.value for k in call.keywords if k.arg == attr]
                if order.index(attr) < len(call.args):
                    values.append(call.args[order.index(attr)])
        declared = self.pkg.anno(self.pkg.fields[cid].get(attr), self.pkg.home[c])
        if plain(declared):
            return []
        label = f"{c.name}.{attr}"
        return [*((label, ("type", t)) for t in declared), *((label, ("expr", v)) for v in values)]

    def expr_step(self, node: ast.AST) -> tuple[str | None, list[tuple[str, tuple]]]:
        pkg, types = self.pkg, self.pkg.infer(node)
        by_type = [("", ("type", t)) for t in types if t[0] != "fn"]
        on = lambda kids: [("", ("expr", k)) for k in kids]   # noqa: E731
        if plain(types):
            return None, []
        if any(self.is_key(t) for t in types):
            return f" = {_short(node)}", []
        if isinstance(node, (ast.Name, ast.Attribute)):
            if self.entry_key and dotted(node).rsplit(".", 1)[-1] in ENTRY_NAMES:
                return f" = {_short(node)}", []
            nested = [pkg._fn(t[1]) for t in types if t[0] == "fn"]
            return None, [*by_type, *on(self.sources(node) if isinstance(node, ast.Name) else []),
                          *on(k for fn in nested if not isinstance(pkg.home[fn].scope(fn), ast.Module) for k in _free(fn))]
        if isinstance(node, ast.Lambda):
            return None, on(_free(node))
        if isinstance(node, ast.Call):
            if any(t[0] in ("fn", "bound", "cls") for t in pkg.infer(node.func)) or not _call_name(node).startswith(KEEPERS):
                return None, by_type
            return None, [*by_type, *on([*node.args, *(k.value for k in node.keywords)])]
        if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
            return None, on(node.elts)
        if isinstance(node, ast.Dict):
            return None, on(node.values)
        if isinstance(node, ast.IfExp):
            return None, on([node.body, node.orelse])
        if isinstance(node, ast.BoolOp):
            return None, on(node.values)
        if isinstance(node, (ast.Await, ast.Starred, ast.NamedExpr)):
            return None, on([node.value])
        return None, by_type

    def sources(self, node: ast.Name) -> list[ast.expr]:
        """What a local or a parameter is bound to: its assignments, or what every call site passes."""
        mod = self.pkg.home[node]
        scope = mod.scope(node)
        while scope is not mod.tree:
            args = [*scope.args.posonlyargs, *scope.args.args] if isinstance(scope, FuncDef) else []
            kwonly = scope.args.kwonlyargs if isinstance(scope, FuncDef) else []
            binds = mod.binds.get(scope, {}).get(node.id, [])
            held = [how[1] if how[0] == "value" else how[2] if how[0] == "anno" else None for _s, _p, how in binds]
            out = [v for v in held if v is not None]
            order = [a.arg for a in args]
            if node.id in order or any(a.arg == node.id for a in kwonly):
                method = bool(order) and order[0] in ("self", "cls")
                for call in self.sites[id(scope)]:
                    out += [k.value for k in call.keywords if k.arg == node.id]
                    if node.id in order and 0 <= (i := order.index(node.id) - method) < len(call.args):
                        out.append(call.args[i])
                return out
            if binds:
                return out
            scope = mod.scope(scope)
        return []


def plain(types: Types) -> bool:
    """Whether every type is known and is a number, a text, a stamp or a container of those."""
    return bool(types) and all(t[0] in ("scalar", "dt", "utc") or t[0] == "tup" and all(plain(x) for x in t[1])
                               or t[0] == "seq" and plain(t[1]) or t[0] == "map" and plain(t[2]) for t in types)


def _free(fn: ast.AST) -> list[ast.expr]:
    """The names a nested function or lambda reads and does not bind itself: what its closure keeps."""
    own = {a.arg for a in [*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs]}
    nodes = [n for b in (fn.body if isinstance(fn.body, list) else [fn.body]) for n in ast.walk(b) if isinstance(n, ast.Name)]
    own |= {n.id for n in nodes if isinstance(n.ctx, ast.Store)}
    return [n for n in nodes if isinstance(n.ctx, ast.Load) and n.id not in own]


def _short(node: ast.AST) -> str:
    return " ".join(ast.unparse(node).split())[:60]


def _pairs(target: ast.expr, value: ast.expr) -> list[tuple[ast.expr, ast.expr]]:
    if isinstance(target, ast.Tuple) and isinstance(value, ast.Tuple) and len(target.elts) == len(value.elts):
        return list(zip(target.elts, value.elts))
    return [(target, value)] if not isinstance(target, ast.Tuple) else [(t, value) for t in target.elts]


def scan_weak(pkg: Package, reachable: Callable[[str], bool]) -> tuple[int, list[str]]:
    """(weak-keyed registries read, the seams among them)."""
    reach, count, seams = Reach(pkg), 0, []
    reach.reset = _resets(pkg, reachable)
    touched = [(m, n) for m in pkg.modules.values() for n in ast.walk(m.tree)
               if isinstance(n, (ast.Assign, ast.Delete)) or isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
               and n.func.attr in CLEAN_METHODS | {"setdefault"}]
    for mod in pkg.modules.values():
        for stmt in mod.tree.body:
            value = getattr(stmt, "value", None)
            if not (isinstance(stmt, (ast.Assign, ast.AnnAssign)) and isinstance(value, ast.Call) and _call_name(value) in WEAK_CALLS):
                continue
            count += 1
            name = dotted(stmt.targets[0] if isinstance(stmt, ast.Assign) else stmt.target)
            if _call_name(value) == "WeakSet":   # holds no value
                continue
            keys, stored, popped = _uses(pkg, touched, mod, name)
            reach.entry_key = any(dotted(k).rsplit(".", 1)[-1] in ENTRY_NAMES for k in keys) or (
                isinstance(stmt, ast.AnnAssign) and "ConfigEntry" in ast.unparse(stmt.annotation))
            if any(reachable(f) for f in popped):
                continue
            held = pkg.item(pkg.anno(stmt.annotation, mod), None) if isinstance(stmt, ast.AnnAssign) else frozenset()
            for v in stored:
                held |= pkg.infer(v)
            pins, classes = [], [t[1] for t in held if t[0] == "cls"]
            for cid in classes:
                for c in pkg.bases(cid):
                    pins += [got for a in reach.attrs(c) if (got := reach.path(reach.field(c, a)))]
            if not classes or any(reach.is_key(t) for t in held):
                pins = [got] if (got := reach.path([(name, ("expr", v)) for v in stored])) else []
            if pins:
                seams.append(f"weak {mod.rel}:{stmt.lineno} {name} (the value reaches its key: {'; '.join(pins)})")
    return count, seams


def _uses(pkg: Package, touched: list[tuple[Module, ast.AST]], home: Module, name: str) -> tuple[list[ast.expr], list[ast.expr], set[str]]:
    """The keys a registry is written with, the values stored, and the functions that remove from it."""
    keys, stored, popped = [], [], set()
    for mod, n in touched:
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and _is_registry(home, mod, n.func.value, name):
            if n.func.attr in CLEAN_METHODS:
                popped.add(pkg.qualname(n).rsplit(".", 1)[-1])
            elif n.func.attr == "setdefault" and len(n.args) == 2:
                keys.append(n.args[0])
                stored.append(n.args[1])
        elif isinstance(n, ast.Delete) and any(isinstance(t, ast.Subscript) and _is_registry(home, mod, t.value, name) for t in n.targets):
            popped.add(pkg.qualname(n).rsplit(".", 1)[-1])
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Subscript) and _is_registry(home, mod, t.value, name):
                    keys.append(t.slice)
                    stored.append(n.value)
    return keys, stored, popped


def _is_registry(home: Module, mod: Module, node: ast.expr, name: str) -> bool:
    """Whether `node`, read in `mod`, is the registry `name` of module `home`: bare, imported or through the module."""
    if isinstance(node, ast.Name):
        return node.id == name if mod is home else mod.imports.get(node.id) == (home.name, name)
    return (isinstance(node, ast.Attribute) and node.attr == name and isinstance(node.value, ast.Name)
            and mod.imports.get(node.value.id) == ("", home.name))


def _resets(pkg: Package, reachable: Callable[[str], bool]) -> set[tuple[int, str]]:
    """(class, field) of every field that a function running at unload writes ``None`` to, clears, or pops empty."""
    out = set()
    for node in pkg.home:
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign):
            targets = [t for tg in node.targets for t, v in _pairs(tg, node.value) if isinstance(v, ast.Constant) and v.value is None]
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "clear":
            targets = [node.func.value]
        elif isinstance(node, ast.While) and any(isinstance(n, ast.Attribute) and n.attr in ("pop", "popleft")
                                                 and ast.dump(n.value) == ast.dump(node.test) for b in node.body for n in ast.walk(b)):
            targets = [node.test]
        for t in targets:
            if isinstance(t, ast.Attribute) and reachable(pkg.qualname(node).rsplit(".", 1)[-1]):
                out |= {(c[1], t.attr) for c in pkg.infer(t.value) if c[0] == "cls"}
    return out


def scan(pkg: Path) -> tuple[int, int, list[str]]:
    """Return (strong_lifecycle_registries, weak_registries, seams)."""
    trees = {p: ast.parse(p.read_text(encoding="utf-8"), filename=str(p)) for p in sorted(pkg.rglob("*.py"))}
    root = pkg.parent.parent if len(pkg.parents) >= 2 and pkg.parent.name == "custom_components" else pkg.parent

    _reachable_from_unload = unload_reach(trees)
    strong_count = 0
    weak_count, seams = scan_weak(Package.read(pkg), _reachable_from_unload)

    # 1. Strong module-level registries keyed by coordinator/hass/entry/store IDs.
    for p, t in trees.items():
        rel = str(p.relative_to(root)) if p.is_relative_to(root) else str(p)
        regs: dict[str, int] = {}
        for stmt in t.body:
            tgt = None
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                tgt = stmt.targets[0].id
            elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                tgt = stmt.target.id
            val = getattr(stmt, "value", None)
            if not tgt or val is None:
                continue
            if isinstance(val, ast.Call) and _call_name(val) in WEAK_CALLS:
                continue   # scan_weak's
            if isinstance(val, (ast.Dict, ast.Set, ast.List, ast.DictComp, ast.SetComp, ast.ListComp)) or (
                isinstance(val, ast.Call) and _call_name(val) in STRONG_CALLS
            ):
                regs[tgt] = stmt.lineno

        if not regs:
            continue

        lifecycle_mutated: set[str] = set()
        clean_fns: dict[str, set[str]] = defaultdict(set)

        def _visit_reg_fn(fn: ast.FunctionDef | ast.AsyncFunctionDef, outer_lc: set[str]) -> None:
            bare = fn.name
            own = _own_nodes(fn)
            local_lc = set(outer_lc)
            for n in own:
                if isinstance(n, ast.Assign) and _uses_lifecycle_id(n.value, local_lc):
                    for tg in n.targets:
                        if isinstance(tg, ast.Name):
                            local_lc.add(tg.id)
                elif isinstance(n, ast.NamedExpr) and _uses_lifecycle_id(n.value, local_lc):
                    local_lc.add(n.target.id)
            for n in own:
                if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name) and n.value.id in regs:
                    if _uses_lifecycle_id(n.slice, local_lc):
                        lifecycle_mutated.add(n.value.id)
                elif isinstance(n, ast.Delete):
                    for tg in n.targets:
                        if isinstance(tg, ast.Subscript) and isinstance(tg.value, ast.Name) and tg.value.id in regs:
                            clean_fns[tg.value.id].add(bare)
                elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id in regs:
                    rname = n.func.value.id
                    if n.func.attr in MUT_METHODS and n.args and _uses_lifecycle_id(n.args[0], local_lc):
                        lifecycle_mutated.add(rname)
                    if n.func.attr in CLEAN_METHODS:
                        clean_fns[rname].add(bare)
            for nested in _nested_functions(fn):
                _visit_reg_fn(nested, local_lc)

        for stmt in t.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                _visit_reg_fn(stmt, set())
            elif isinstance(stmt, ast.ClassDef):
                for ch in stmt.body:
                    if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        _visit_reg_fn(ch, set())

        for rname in sorted(lifecycle_mutated):
            strong_count += 1
            ln = regs[rname]
            cfs = clean_fns.get(rname, set())
            if not cfs:
                seams.append(f"strong {rel}:{ln} {rname} (no pop/clear/discard/del cleanup)")
            elif not any(_reachable_from_unload(cf) for cf in cfs):
                seams.append(f"strong {rel}:{ln} {rname} (cleanup in {','.join(sorted(cfs))} not reachable from unload)")

    # 2. hass.data.setdefault(KEY, {}) buckets written with lifecycle keys.
    hd_writes: dict[str, list[tuple[str, int, str]]] = defaultdict(list)
    hd_cleans: dict[str, set[str]] = defaultdict(set)
    # Track helper functions returning hass.data.setdefault(KEY, {}) or nested hass.data.get(KEY).
    hd_helpers: dict[str, str] = {}

    for _p, t in trees.items():
        for q, fn in _collect_functions(t):
            bare = q.rsplit(".", 1)[-1]
            own = _own_nodes(fn)
            if not any(isinstance(r, ast.Return) for r in own):
                continue
            key_exprs = [
                k for n in own if isinstance(n, ast.expr)
                and (k := (_is_hass_data_setdefault(n) or _is_hass_data_get(n))) is not None
            ]
            if not key_exprs:
                # Nested lookup: all_data = getattr(hass, "data", None); domain_data = all_data.get(DOMAIN)
                data_vars: set[str] = set()
                for n in own:
                    if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call):
                        if _call_name(n.value) == "getattr" and len(n.value.args) >= 2:
                            if isinstance(n.value.args[1], ast.Constant) and n.value.args[1].value == "data":
                                for tg in n.targets:
                                    if isinstance(tg, ast.Name):
                                        data_vars.add(tg.id)
                for n in own:
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args:
                        if isinstance(n.func.value, ast.Name) and n.func.value.id in data_vars:
                            key_exprs.append(ast.unparse(n.args[0]))
            if key_exprs:
                hd_helpers[bare] = key_exprs[0]

    for p, t in trees.items():
        rel = str(p.relative_to(root)) if p.is_relative_to(root) else str(p)

        def _visit_hd_fn(fn: ast.FunctionDef | ast.AsyncFunctionDef, outer_buckets: dict[str, str], outer_lc: set[str]) -> None:
            bare = fn.name
            own = _own_nodes(fn)
            bucket_vars = dict(outer_buckets)
            local_lc = set(outer_lc)

            def _bind_expr(val: ast.expr, target_id: str) -> None:
                if _uses_lifecycle_id(val, local_lc):
                    local_lc.add(target_id)
                k = _is_hass_data_setdefault(val) or _is_hass_data_get(val)
                if k is None and isinstance(val, ast.Call) and _call_name(val) in hd_helpers:
                    k = hd_helpers[_call_name(val)]
                if k is None and isinstance(val, ast.Call) and isinstance(val.func, ast.Attribute) and val.func.attr in ("setdefault", "get"):
                    if isinstance(val.func.value, ast.Name) and val.func.value.id in bucket_vars:
                        k = bucket_vars[val.func.value.id]
                if k is not None:
                    bucket_vars[target_id] = k

            for n in own:
                if isinstance(n, ast.Assign):
                    for tg in n.targets:
                        if isinstance(tg, ast.Name):
                            _bind_expr(n.value, tg.id)
                elif isinstance(n, ast.NamedExpr):
                    _bind_expr(n.value, n.target.id)
            for n in own:
                if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store) and _uses_lifecycle_id(n.slice, local_lc):
                    if isinstance(n.value, ast.Name) and n.value.id in bucket_vars:
                        hd_writes[bucket_vars[n.value.id]].append((rel, n.lineno, bare))
                    elif isinstance(n.value, ast.Call) and _call_name(n.value) in hd_helpers:
                        hd_writes[hd_helpers[_call_name(n.value)]].append((rel, n.lineno, bare))
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in CLEAN_METHODS:
                    target = n.func.value
                    if isinstance(target, ast.Name) and target.id in bucket_vars:
                        hd_cleans[bucket_vars[target.id]].add(bare)
                    elif isinstance(target, ast.Call) and _call_name(target) in hd_helpers:
                        hd_cleans[hd_helpers[_call_name(target)]].add(bare)
                    elif isinstance(target, ast.Call) and (k := (_is_hass_data_get(target) or _is_hass_data_setdefault(target))):
                        hd_cleans[k].add(bare)
                if isinstance(n, ast.Delete):
                    for tg in n.targets:
                        if isinstance(tg, ast.Subscript) and isinstance(tg.value, ast.Name) and tg.value.id in bucket_vars:
                            hd_cleans[bucket_vars[tg.value.id]].add(bare)
            for nested in _nested_functions(fn):
                _visit_hd_fn(nested, bucket_vars, local_lc)

        for stmt in t.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                _visit_hd_fn(stmt, {}, set())
            elif isinstance(stmt, ast.ClassDef):
                for ch in stmt.body:
                    if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        _visit_hd_fn(ch, {}, set())

    for key in sorted(hd_writes):
        strong_count += 1
        rel, ln, _writer = hd_writes[key][0]
        cfs = hd_cleans.get(key, set())
        if not cfs:
            seams.append(f"hass_data {rel}:{ln} {key} (no pop/clear/del cleanup)")
        elif not any(_reachable_from_unload(cf) for cf in cfs):
            seams.append(f"hass_data {rel}:{ln} {key} (cleanup in {','.join(sorted(cfs))} not reachable from unload)")

    seams.sort()
    return strong_count, weak_count, seams


CLEAN_SRC = """\
from __future__ import annotations
import functools
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any
from weakref import WeakKeyDictionary

@dataclass(frozen=True)
class Wiring:
    inputs: Callable[[], dict]
    write: Callable[[bool], None]

@dataclass
class State:
    count: int = 0
    wiring: Wiring | None = None
    unsub: Callable[[], None] | None = None
    ticks: list[Any] = field(default_factory=list)
    store: Any = None
    unsubs: list[Any] = field(default_factory=list)
    label: str = ""

_STATES: WeakKeyDictionary[Any, State] = WeakKeyDictionary()
_LAST: WeakKeyDictionary[Any, tuple[int, str]] = WeakKeyDictionary()
_BY_ENTRY: WeakKeyDictionary[Any, Any] = WeakKeyDictionary()
_POPPED: WeakKeyDictionary[Any, Any] = WeakKeyDictionary()

def state_for(coord) -> State:
    return _STATES.get(coord) or _STATES.setdefault(coord, State())

def arm(held: State, inputs, write) -> None:
    held.wiring = Wiring(inputs, write)

def detach(held: State) -> None:
    held.wiring = None
    held.ticks.clear()
    while held.unsubs:
        held.unsubs.pop()()

def describe(coord) -> str:
    return str(coord)

def keep(held: State, *, value) -> None:
    held.store = value

class FixtureCoordinator:
    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry

    def arbiter_inputs(self) -> dict:
        return {}

    def write(self, on: bool) -> None:
        return None

    def cycle(self) -> None:
        held = state_for(self)
        held.count = held.count + 1
        held.store = self.hass
        held.label = describe(self)
        held.unsubs.append(async_track_state_change_event(self.hass, [], self.write))
        keep(held, value=len(held.label))
        _BY_ENTRY[self.entry] = (self.hass, 1)
        held.ticks.append(self.write)
        arm(held, self.arbiter_inputs, functools.partial(self.write, True))
        _LAST[self] = (held.count, "steady")
        _POPPED[self] = self

    async def async_shutdown(self) -> None:
        detach(state_for(self))
        _POPPED.pop(self, None)

_TASKS = {}
_KEY = "fixture_bucket"

def register(hass, entry):
    eid = entry.entry_id
    _TASKS[eid] = True
    bucket = hass.data.setdefault(_KEY, {})
    bucket[eid] = 1
    def _drop():
        _TASKS.pop(eid, None)
    entry.async_on_unload(_drop)

async def async_remove_entry(hass, entry):
    bucket = hass.data.get(_KEY) or {}
    bucket.pop(entry.entry_id, None)
"""

PERTURBS = {
    "strong-dict": ("    def _drop():\n        _TASKS.pop(eid, None)\n    entry.async_on_unload(_drop)\n", ""),
    "no-unload-hook": ("    entry.async_on_unload(_drop)\n", ""),
    "weak-bound-method": ("    held.wiring = None\n", ""),
    "weak-list": ("    held.ticks.clear()\n", ""),
    "weak-closure": ("held.store = self.hass", "held.unsub = lambda: self.write(False)"),
    "weak-partial": ('(held.count, "steady")', '(held.count, functools.partial(self.write, True))'),
    "weak-dict": ('(held.count, "steady")', '{"w": [self.write]}'),
    "weak-either": ('(held.count, "steady")', "(self.write if held.count else None) or 0"),
    "weak-listener": ('(held.count, "steady")', "async_track_time_interval(self.hass, self.write, 1)"),
    "weak-keyword": ("value=len(held.label)", "value=self.write"),
    "weak-field-keyword": ("Wiring(inputs, write)\n", "Wiring(inputs, write)\n    held.unsub = State(store=inputs)\n"),
    "weak-popped-list": ("        held.unsubs.pop()()\n", "        break\n"),
    "weak-nested": ('        _LAST[self] = (held.count, "steady")\n',
                    "        def due():\n            self.write(False)\n        _LAST[self] = due\n"),
    "weak-local": ('        _LAST[self] = (held.count, "steady")\n', "        kept = self.write\n        _LAST[self] = (1, kept)\n"),
    "weak-setdefault": ('_LAST[self] = (held.count, "steady")', "_LAST.setdefault(self, self.write)"),
    "weak-entry": ("(self.hass, 1)", "(self.entry, 1)"),
    "weak-key-itself": ("        _POPPED.pop(self, None)\n", ""),
    "hass-data": ("    bucket.pop(entry.entry_id, None)\n", "    pass\n"),
}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        import ratchet
        return ratchet.main(["--controls", "N-registry-leak"])
    ap = argparse.ArgumentParser()
    ap.add_argument("pkg", nargs="?", default=PKG_DEFAULT)
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--perturb", nargs="?", const="strong-dict", choices=sorted(PERTURBS))
    args = ap.parse_args(argv)
    if args.null or args.perturb:
        src = CLEAN_SRC
        if args.perturb:
            old, new = PERTURBS[args.perturb]
            assert old in src, args.perturb
            src = src.replace(old, new, 1)
        with tempfile.TemporaryDirectory(prefix="registry-leak-") as td:
            pkg = Path(td) / "custom_components" / "fixture"
            pkg.mkdir(parents=True)
            (pkg / "__init__.py").write_text(src, encoding="utf-8")
            strong_n, weak_n, seams = scan(pkg)
    else:
        strong_n, weak_n, seams = scan(Path(args.pkg))
    for s in seams:
        print(f"SEAM {s}")
    print(f"RESULT registries={strong_n} weak_registries={weak_n} seams={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
