#!/usr/bin/env python3
"""Class-ratchet enumerator for N-untracked-task.

Lists every task spawn in the package that unloading the entry neither cancels nor awaits.

A spawn is any reference to a spawner (SPAWNERS on a receiver, or a name bound to one by an import,
an assignment, `partial`, a lambda or `getattr`), a construction of `asyncio.Task`, and any service call
not sent with a literal `blocking=True`, which Home Assistant runs as a task of its own. Calls through a
local alias are listed one by one; a spawner handed on as a value is one site, where it is handed on. A
service caller handed to a function or class of the package is no spawn when every call made of it there
blocks. A spawn is owned, and left out, when
  - the config entry spawns it, `entry.<spawner>(hass, ...)`: Home Assistant cancels the entry's
    background tasks and awaits both kinds when it processes the entry's unload;
  - its task goes into a registry (`self.<attr>`, `<record>.<attr>` or a module global) that the
    unload path cancels or awaits under the same receiver and key, or its own `cancel` is registered
    with `async_on_unload`; or
  - it is a request to Home Assistant's own config-entry manager (MANAGER_CALLS): a reauthentication flow
    or a reload. Home Assistant starts both for entries that are not loaded, a reload is what runs the
    unload, and removing the entry ends its flow; neither runs any of the entry's own work.
The unload path is `async_unload_entry`, every `async_shutdown`, every function registered with
`async_on_unload`, and what those call by a name the tree resolves. A call it does not resolve is not
followed, so the spawn is listed. Emptying a registry is no drain.

Not read, because no source line spawns: tasks Home Assistant makes itself, for a listener, timer or
dispatcher signal whose action is a coroutine function or inside a call the package awaits, and what
`asyncio.gather`, `shield`, `wait` and `wait_for` wrap. Not decidable from the source, and so passed:
a spawner whose name is computed; a slot overwritten while its task still runs; a drain under a
condition that does not hold; two variable keys, or two objects under one receiver name, that differ;
and a parameter or loop target named like the entry that is something else.

Usage:
  PYTHONPATH=tests/hastub python3 tools/audit/classes/n_untracked_task.py [--pkg DIR] [--null | --perturb SHAPE | --controls]
"""
from __future__ import annotations

import ast
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

ASYNCIO_SPAWNERS = {"create_task", "ensure_future", "run_coroutine_threadsafe"}
SPAWNERS = ASYNCIO_SPAWNERS | {
    "async_create_task", "async_create_task_internal", "async_create_background_task", "create_eager_task",
    "async_add_job", "async_add_hass_job", "async_run_job", "async_run_hass_job", "add_job",
}
CONSTRUCTORS = {"Task"}
SERVICE_CALLERS = {"async_call"}
MANAGER_CALLS = {"async_start_reauth", "async_start_reauth_if_available", "async_schedule_reload"}
NAMED = SPAWNERS | SERVICE_CALLERS | MANAGER_CALLS  # what `getattr` with a constant name can reach
ENTRY_SPAWNERS = {"async_create_task", "async_create_background_task"}
ENTRY_NAMES = {"entry", "_entry", "config_entry", "_config_entry"}
ENTRY_LOOKUPS = {"async_get_entry", "async_get_known_entry"}
HASS_NAMES = {"hass", "_hass"}
ON_UNLOAD = {"async_on_unload", "on_unload"}
UNLOAD_ROOTS = {"async_unload_entry", "async_shutdown"}
AWAITERS = {"wait", "wait_for", "gather", "shield"}
COPIES = {"list", "tuple", "set", "frozenset", "sorted", "reversed"}
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)


def _terminal(node: ast.AST | None) -> str:
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else ""


def _slot(node: ast.AST) -> str:
    """The place an expression names, receiver and key included: `self._q['timer']`, `_TASKS[]` for a key
    that is no constant, "" for anything else. `pop` and `get` name the place their key does."""
    if isinstance(node, ast.Name):
        return node.id
    base, key = "", None
    if isinstance(node, ast.Attribute):
        base = _slot(node.value)
        return base and f"{base}.{node.attr}"
    if isinstance(node, ast.Subscript):
        base, key = _slot(node.value), node.slice
    elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in {"pop", "get"} and node.args:
        base, key = _slot(node.func.value), node.args[0]
    return base and f"{base}[{repr(key.value) if isinstance(key, ast.Constant) else ''}]"


def _pairs(node: ast.AST) -> list[tuple[ast.expr, ast.expr]]:
    """(target, value) for each binding `node` makes; a tuple bound to a tuple is taken apart."""
    if isinstance(node, (ast.AnnAssign, ast.NamedExpr)):
        return [(node.target, node.value)] if node.value is not None else []
    out: list[tuple[ast.expr, ast.expr]] = []
    for t in node.targets if isinstance(node, ast.Assign) else []:
        parts = [(t, node.value)]
        if isinstance(t, ast.Tuple) and isinstance(node.value, ast.Tuple) and len(t.elts) == len(node.value.elts):
            parts = list(zip(t.elts, node.value.elts))
        out += parts
    return out


class Module:
    def __init__(self, name: str, tree: ast.Module) -> None:
        self.name, self.tree = name, tree
        self.parent = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
        self.classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
        self.defs = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        # What each function, and the module, binds and defines itself: nested functions keep their own.
        self.bound: dict[ast.AST, dict[str, list[ast.expr]]] = {}
        self.local_defs: dict[ast.AST, dict[str, ast.AST]] = {}
        for scope in [tree, *(n for n in ast.walk(tree) if isinstance(n, FUNCS))]:
            names, defs = self.bound.setdefault(scope, {}), self.local_defs.setdefault(scope, {})
            for n in _own(scope):
                for t, value in _pairs(n):
                    if isinstance(t, ast.Name):
                        names.setdefault(t.id, []).append(value)
                if isinstance(n, FUNCS[:2]) and not isinstance(self.parent[n], ast.ClassDef):
                    defs[n.name] = n
        self.imported: dict[str, tuple[str, str]] = {}  # local name -> (module stem, name; "" for a module)
        self.asyncio: set[str] = set()  # names bound to an asyncio spawner by an import
        self.constructors: set[str] = set()  # those bound to the `Task` class
        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom):
                continue
            stem = (node.module or "").rpartition(".")[2]
            for a in node.names:
                local = a.asname or a.name
                if node.module and node.module.startswith("asyncio") and a.name in ASYNCIO_SPAWNERS | CONSTRUCTORS:
                    self.asyncio.add(local)
                    self.constructors |= {local} if a.name in CONSTRUCTORS else set()
                elif node.level:
                    self.imported[local] = (stem, a.name) if node.module else (a.name, "")

    def scopes(self, node: ast.AST) -> Iterator[ast.AST]:
        """The functions around `node`, innermost first, then the module."""
        while node in self.parent:
            node = self.parent[node]
            if isinstance(node, (*FUNCS, ast.Module)):
                yield node

    def targets(self, value: ast.AST) -> list[ast.expr]:
        """What the statement holding `value` binds to it."""
        up = self.parent[value]
        return [t for t, v in _pairs(self.parent[up] if isinstance(up, ast.Tuple) else up) if v is value]

    def cls(self, node: ast.AST) -> ast.ClassDef | None:
        while node in self.parent:
            node = self.parent[node]
            if isinstance(node, ast.ClassDef):
                return node
        return None

    def qualname(self, node: ast.AST) -> str:
        parts = []
        while node in self.parent:
            node = self.parent[node]
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                parts.append(node.name)
        return ".".join(reversed(parts)) or "<module>"


def _is_entry(mod: Module, recv: ast.AST) -> bool:
    """The receiver is the config entry: named so, and not a local name rebound to something else."""
    if _terminal(recv) not in ENTRY_NAMES:
        return False
    return not (isinstance(recv, ast.Name) and any(
        _terminal(v) not in ENTRY_NAMES and not (isinstance(v, ast.Call) and _terminal(v.func) in ENTRY_LOOKUPS)
        for scope in mod.scopes(recv) for v in mod.bound[scope].get(recv.id, [])))


def _entry_call(mod: Module, ref: ast.AST, site: ast.AST) -> bool:
    """`entry.async_create_*task(hass, ...)`, called directly, by an alias or through `partial`."""
    if not (isinstance(ref, ast.Attribute) and ref.attr in ENTRY_SPAWNERS and _is_entry(mod, ref.value)):
        return False
    for at in (ref, site):
        call = mod.parent[at]
        if not isinstance(call, ast.Call):
            continue
        args = call.args if call.func is at else call.args[1:] if _terminal(call.func) == "partial" else []
        hass = args[0] if args else next((k.value for k in call.keywords if k.arg == "hass"), None)
        if _terminal(hass) in HASS_NAMES:
            return True
    return False


def _names_type(mod: Module, ref: ast.expr) -> bool:
    """A reference to the `Task` class that only names the type: an annotation, an `isinstance` test."""
    if _terminal(ref) not in CONSTRUCTORS | mod.constructors:
        return False
    up = mod.parent[ref]
    return not (isinstance(up, ast.Call) and (up.func is ref or _terminal(up.func) == "partial") or mod.targets(ref))


def _spawner_refs(mod: Module, extra: set[str]) -> list[ast.expr]:
    refs: list[ast.expr] = []
    for n in ast.walk(mod.tree):
        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
            if n.attr in NAMED | CONSTRUCTORS or (n.attr == "call" and _terminal(n.value) == "services"):
                refs.append(n)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in mod.asyncio | extra:
            refs.append(n)
        elif (isinstance(n, ast.Call) and _terminal(n.func) == "getattr" and len(n.args) > 1
                and isinstance(n.args[1], ast.Constant) and n.args[1].value in NAMED):
            refs.append(n)
    return [r for r in refs if not _names_type(mod, r)]


def _spawner(ref: ast.expr) -> str:
    """The spawner's own name; an alias another module exports keeps the alias's."""
    return ref.args[1].value if isinstance(ref, ast.Call) else _terminal(ref)


def _expand(mod: Module, ref: ast.expr) -> list[ast.expr]:
    """The sites of one reference: itself, or each call of the alias it is assigned to."""
    done: set[ast.AST] = set()
    todo, sites = [ref], []
    while todo:
        cur = todo.pop()
        if cur in done:
            continue
        done.add(cur)
        value: ast.AST = cur
        up = mod.parent[cur]
        if isinstance(up, ast.Call) and up.func is not cur and _terminal(up.func) == "partial":
            value = up
        uses: list[ast.expr] = []
        for t in mod.targets(value):
            region: ast.AST | None = None
            if isinstance(t, ast.Name):
                region = next(iter(mod.scopes(t)))
            elif isinstance(t, ast.Attribute):
                region = mod.cls(t) or mod.tree
            if region is not None:
                uses += [n for n in ast.walk(region) if isinstance(n, type(t))
                         and isinstance(n.ctx, ast.Load) and _terminal(n) == _terminal(t)]
        if uses:
            todo += uses
        else:
            sites.append(cur)
    return sites


def _resolve(mods: dict[str, Module], mod: Module, call: ast.Call) -> tuple[Module, ast.AST] | None:
    """The definition `call` reaches: a module function, an import, a method on self, or a lazily loaded module's."""
    f = call.func
    if isinstance(f, ast.Name):
        for scope in mod.scopes(call):
            if f.id in mod.local_defs[scope]:
                return mod, mod.local_defs[scope][f.id]
        stem, name = mod.imported.get(f.id, ("", ""))
        target = mods.get(stem)
        return (target, target.defs[name]) if target and name in target.defs else None
    if not isinstance(f, ast.Attribute):
        return None
    if isinstance(f.value, ast.Name) and f.value.id == "self":
        for n in getattr(mod.cls(call), "body", []):
            if isinstance(n, FUNCS[:2]) and n.name == f.attr:
                return mod, n
        return None
    source: ast.AST | None = f.value
    if isinstance(source, ast.Name):
        stem, name = mod.imported.get(source.id, ("", ""))
        if stem in mods and not name:
            defs = mods[stem].defs
            return (mods[stem], defs[f.attr]) if f.attr in defs else None
        source = next((v for s in mod.scopes(call) for v in mod.bound[s].get(source.id, [])), None)
    if isinstance(source, ast.Await):
        source = source.value
    if isinstance(source, ast.Call) and _terminal(source.func) == "_async_lazy":
        for a in source.args:
            if isinstance(a, ast.Constant) and a.value in mods and f.attr in mods[a.value].defs:
                return mods[a.value], mods[a.value].defs[f.attr]
    return None


def _parameter(mods: dict[str, Module], mod: Module, value: ast.expr) -> tuple[Module, ast.AST, str] | None:
    """The parameter of a package function or class that receives `value` as an argument."""
    call = mod.parent[value]
    keyword = call.arg if isinstance(call, ast.keyword) else None
    call = mod.parent[call] if isinstance(call, ast.keyword) else call
    if not isinstance(call, ast.Call) or call.func is value or any(isinstance(a, ast.Starred) for a in call.args):
        return None
    hit = _resolve(mods, mod, call)
    if hit is None and isinstance(call.func, ast.Name):
        stem, name = mod.imported.get(call.func.id, (mod.name, call.func.id))
        cls = mods[stem].classes.get(name) if stem in mods else None
        hit = next(((mods[stem], n) for n in cls.body if isinstance(n, FUNCS[:2]) and n.name == "__init__"), None) if cls else None
    if hit is None:
        return None
    home, fn = hit
    names = [a.arg for a in (*fn.args.posonlyargs, *fn.args.args)]
    names = names[1:] if isinstance(home.parent[fn], ast.ClassDef) else names
    if keyword is not None:
        return (home, fn, keyword) if keyword in {*names, *(a.arg for a in fn.args.kwonlyargs)} else None
    at = call.args.index(value)
    return (home, fn, names[at]) if at < len(names) else None


def _blocks(mods: dict[str, Module], mod: Module, site: ast.expr, seen: frozenset[ast.AST] = frozenset()) -> bool:
    """Every service call made through `site` waits for the service: a literal `blocking=True`."""
    call = mod.parent[site]
    if isinstance(call, ast.Call) and call.func is site:
        blocking = [k.value for k in call.keywords if k.arg == "blocking"] + call.args[3:4]
        return any(isinstance(b, ast.Constant) and b.value is True for b in blocking)
    hit = _parameter(mods, mod, site)
    if hit is None or site in seen:
        return False
    home, fn, name = hit
    uses = [s for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == name
            for s in _expand(home, n)]
    return bool(uses) and all(_blocks(mods, home, s, seen | {site}) for s in uses)


def _registered(mods: dict[str, Module], mod: Module, call: ast.Call) -> list[tuple[Module, ast.AST]]:
    """The functions an `async_on_unload(...)` call registers."""
    out: list[tuple[Module, ast.AST]] = []
    for a in call.args:
        if isinstance(a, ast.Lambda):
            out.append((mod, a))
        elif isinstance(a, (ast.Name, ast.Attribute)):
            probe = ast.Call(func=a, args=[], keywords=[])
            mod.parent[probe] = call
            hit = _resolve(mods, mod, probe)
            out += [hit] if hit else []
    return out


def _unload_path(mods: dict[str, Module]) -> list[tuple[Module, ast.AST]]:
    todo: list[tuple[Module, ast.AST]] = []
    for mod in mods.values():
        for n in ast.walk(mod.tree):
            if isinstance(n, FUNCS[:2]) and n.name in UNLOAD_ROOTS:
                todo.append((mod, n))
            elif isinstance(n, ast.Call) and _terminal(n.func) in ON_UNLOAD:
                todo += _registered(mods, mod, n)
    path: list[tuple[Module, ast.AST]] = []
    seen: set[ast.AST] = set()
    while todo:
        mod, fn = todo.pop()
        if fn in seen:
            continue
        seen.add(fn)
        path.append((mod, fn))
        todo += [hit for n in _own(fn) if isinstance(n, ast.Call) for hit in [_resolve(mods, mod, n)] if hit]
    return path


def _own(fn: ast.AST) -> Iterator[ast.AST]:
    """The nodes `fn` itself runs, without the functions defined inside it."""
    todo = [fn.body] if isinstance(fn, ast.Lambda) else list(getattr(fn, "body", []))
    while todo:
        n = todo.pop()
        yield n
        if not isinstance(n, FUNCS):
            todo += ast.iter_child_nodes(n)


def _drains(fn: ast.AST, slot: str, many: bool = False) -> bool:
    """`fn` cancels or awaits the task in `slot` (or, with `many`, the tasks `slot` collects), directly or
    through a local name taken from it. A read of another receiver or key is another task."""
    nodes = list(_own(fn))
    one, all_ = (set(), {slot}) if many else ({slot}, {slot.rpartition("[")[0]} if slot.endswith("]") else set())

    def every(node: ast.AST) -> bool:
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
            return holds(node.elt)
        if isinstance(node, (ast.List, ast.Set, ast.Tuple)):
            return any(holds(e) for e in node.elts)
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Attribute) and f.attr in {"values", "items", "copy"}:
                return every(f.value)
            return _terminal(f) in COPIES and any(every(a) for a in node.args)
        return _slot(node) in all_

    def holds(node: ast.AST) -> bool:
        return _slot(node) in one

    size = -1
    while len(one) + len(all_) > size:
        size = len(one) + len(all_)
        for n in nodes:
            for t, value in _pairs(n):
                if isinstance(t, ast.Name):
                    one |= {t.id} if holds(value) else set()
                    all_ |= {t.id} if every(value) else set()
            if isinstance(n, (ast.For, ast.AsyncFor, ast.comprehension)) and every(n.iter):
                one |= {t.id for t in ast.walk(n.target) if isinstance(t, ast.Name)}
    for n in nodes:
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "cancel" and holds(n.func.value):
            return True
        if isinstance(n, ast.Await):
            v = n.value
            if holds(v):
                return True
            if isinstance(v, ast.Call) and _terminal(v.func) in AWAITERS:
                waited = v.args if _terminal(v.func) == "gather" else v.args[:1]
                if any(holds(a) or every(a.value if isinstance(a, ast.Starred) else a) for a in waited):
                    return True
    return False


def _registry_owner(mods: dict[str, Module], path: list[tuple[Module, ast.AST]], mod: Module, ref: ast.expr) -> str:
    """The unload function that drains the task `ref` spawns, or "" when none does."""
    call = mod.parent[ref]
    if not (isinstance(call, ast.Call) and call.func is ref):
        return ""

    def collected(value: ast.AST) -> set[tuple[str, bool]]:
        up = mod.parent[value]  # `<registry>.add(<value>)`
        return {(_slot(up.func.value), True)} if (isinstance(up, ast.Call) and isinstance(up.func, ast.Attribute)
                                                  and up.func.attr in {"add", "append"}) else set()

    fn = next(iter(mod.scopes(call)))
    declared = {name for n in _own(fn) if isinstance(n, ast.Global) for name in n.names}
    targets = mod.targets(call)
    kept = collected(call) | {(_slot(t), False) for t in targets}
    for local in {t.id for t in targets if isinstance(t, ast.Name)} - declared:
        for n in _own(fn):
            if isinstance(n, ast.Name) and n.id == local and isinstance(n.ctx, ast.Load):
                kept |= collected(n) | {(_slot(t), False) for t in mod.targets(n)}
            if not (isinstance(n, ast.Call) and n.args and _terminal(n.func) in ON_UNLOAD):
                continue
            a = n.args[0]
            if isinstance(a, ast.Attribute) and a.attr == "cancel" and _slot(a.value) == local:
                return "its cancel, registered with async_on_unload"
            if any(m is mod and fn in mod.scopes(f) and _drains(f, local) for m, f in _registered(mods, mod, n)):
                return "its cancel, registered with async_on_unload"
    # A registry that is only a local name dies with the call, so a bare name counts only at module level.
    shared = ({t.id for n in mod.tree.body for t, _ in _pairs(n) if isinstance(t, ast.Name)} - set(mod.bound[fn])) | declared
    cls = mod.cls(call)
    for slot, many in sorted(kept):
        attribute = "." in slot.partition("[")[0]
        if not attribute and slot.partition("[")[0] not in shared:
            continue
        for m, f in path:
            # An attribute belongs to its class; outside a class, to the module.
            if m is mod and (not attribute or m.cls(f) is cls) and _drains(f, slot, many):
                return f"{slot}, drained by {m.name}.{getattr(f, 'name', '<lambda>')}"
    return ""


def scan(pkg: Path) -> tuple[list[str], list[str]]:
    """(the spawns unload does not end, the spawns it does, each with its owner)."""
    if not pkg.is_dir():
        raise SystemExit(f"missing package directory: {pkg}")
    files = sorted(p for p in pkg.rglob("*.py") if "__pycache__" not in p.parts)
    if not files:
        raise SystemExit(f"empty package directory: {pkg}")
    mods: dict[str, Module] = {}
    rels: dict[str, str] = {}
    for p in files:
        rel = p.relative_to(pkg).as_posix()
        stem = p.stem if p.parent == pkg else rel[:-3]
        rels[stem] = rel
        mods[stem] = Module(stem, ast.parse(p.read_text(encoding="utf-8"), filename=str(p)))
    # A module-level alias another module imports is a spawner name there too.
    exported = {(m.name, t.id) for m in mods.values() for ref in _spawner_refs(m, set())
                for t in m.targets(ref) if isinstance(t, ast.Name) and next(iter(m.scopes(t))) is m.tree}
    path = _unload_path(mods)
    seams: list[str] = []
    owned: list[str] = []
    for m in mods.values():
        extra = {local for local, src in m.imported.items() if src in exported}
        sites = {(s.lineno, s.col_offset): (s, ref) for ref in _spawner_refs(m, extra) for s in _expand(m, ref)}
        for (line, _), (site, ref) in sorted(sites.items()):
            spawner = _spawner(ref)
            if spawner in SERVICE_CALLERS | {"call"} and _blocks(mods, m, site):
                continue
            what = f"{rels[m.name]}:{line} {m.qualname(site)} {spawner}"
            if spawner in MANAGER_CALLS:
                owned.append(f"{what} -- Home Assistant's config-entry manager, which it only asks")
            elif _entry_call(m, ref, site):
                owned.append(f"{what} -- the config entry, whose unload cancels or awaits it")
            elif owner := _registry_owner(mods, path, m, site):
                owned.append(f"{what} -- {owner}")
            else:
                seams.append(f"{what} untracked")
    return sorted(seams), sorted(owned)


CLEAN = '''
import asyncio
from asyncio import Task as Handle
from functools import partial

from . import store
from .store import close_imported

_TASKS = {}
_REGISTERED = {}
_CURRENT = None


async def async_unload_entry(hass, entry):
    partial(print, entry)()
    _close(entry)
    close_imported()
    store.close_module()
    await (await _async_lazy(hass, "store")).close_lazy()
    lazy = await _async_lazy(hass, "store")
    lazy.close_lazy_name()
    if _CURRENT is not None:
        await _CURRENT
    await entry.runtime_data.async_shutdown()


def _close(entry):
    task = _TASKS.pop(entry.entry_id, None)
    if task is not None:
        task.cancel()


def by_entry(hass, entry, work, watch):
    entry.async_create_background_task(hass, work(), name="w")
    entry.async_create_task(hass, work())
    watch(partial(entry.async_create_background_task, hass, name="w"))
    watch(lambda coro: entry.async_create_background_task(hass, coro, name="w"))


def by_global(hass, entry, work):
    _TASKS[entry.entry_id] = hass.async_create_task(work())


def by_module_name(hass, work):
    global _CURRENT
    task: object = hass.async_create_task(work())
    _CURRENT = task


def by_global_statement(hass, work):
    global _CURRENT
    _CURRENT = hass.async_create_task(work())


def by_registered_drain(hass, entry, work):
    _REGISTERED[entry.entry_id] = hass.async_create_task(work())
    entry.async_on_unload(lambda: _REGISTERED.pop(entry.entry_id).cancel())


def by_registered_cancel(hass, entry, work):
    task = hass.async_create_task(work())
    entry.async_on_unload(task.cancel)


def by_registered_callback(hass, entry, work):
    task = hass.async_create_task(work())

    def _stop() -> None:
        task.cancel()

    entry.async_on_unload(_stop)


class Coord:
    def _spawn(self, coro):
        task = self.hass.async_create_task(coro)
        self._background.add(task)
        return task

    def by_registry(self, work):
        self._spawn(work())

    def by_attribute(self, work):
        task = self.hass.async_create_task(work())
        self._one = task
        self._many.append(self.hass.async_create_task(work()))

    def by_key(self, key, work):
        self._keyed["task"] = self.hass.async_create_task(work())
        self._valued[key] = self.hass.async_create_task(work())
        self._waited, self._other = self.hass.async_create_task(work()), None
        self._listed = self.hass.async_create_task(work())
        self._gathered.append(self.hass.async_create_task(work()))

    def by_blocking_service(self, services):
        switch = Switch(self.hass.services.async_call, call=services.async_call)
        call = self.hass.services.async_call
        return switch, call("switch", "turn_on", {}, True), relay(services.async_call)

    def by_flow_manager(self, entry):
        entry.async_start_reauth(self.hass)
        self.hass.config_entries.async_schedule_reload(entry.entry_id)

    def _stop(self, again=True):
        for task in self._many:
            task.cancel()
        self._keyed.pop("task").cancel()
        for _key, task in list(self._valued.items()):
            task.cancel()
        if again:
            self._stop(False)

    async def async_shutdown(self):
        self._stop()
        await self._one
        await asyncio.wait_for(self._waited, 5)
        await asyncio.wait([self._listed])
        await asyncio.gather(*self._gathered)
        pending = [t for t in self._background if not t.done()]
        if pending:
            await asyncio.wait(pending, timeout=5.0)
        self._background.clear()


class Switch:
    def __init__(self, service, *, call):
        self._service: object = service
        self._call = call

    async def write(self, task: asyncio.Task, other: Handle):
        if isinstance(task, asyncio.Task):
            await self._service("switch", "turn_on", {}, blocking=True)
            await self._call("switch", "turn_on", blocking=True)


def relay(send):
    return lambda: send("switch", "turn_on", blocking=True)


def by_entry_alias(hass, entries, key, work):
    entry = hass.config_entries.async_get_entry(key)
    start, _ = entry.async_create_task, None
    start(hass, work())
'''
# One registry per way the unload path reaches another module.
STORE = "".join(f"""
_{way.upper()} = {{}}


def by_{way}(hass, key, work):
    _{way.upper()}[key] = hass.async_create_task(work())


{"async " if way == "lazy" else ""}def close_{way}():
    for task in _{way.upper()}.values():
        task.cancel()

""" for way in ("imported", "module", "lazy", "lazy_name"))
# Each is appended to m.py; ELSEWHERE names the shapes that bring, or are, a module of their own.
PLANTS: dict[str, str] = {
    "hass-task": "def bad(hass, work):\n    hass.async_create_task(work())\n",
    "hass-background-task": "def bad(hass, work):\n    hass.async_create_background_task(work(), name='w')\n",
    "asyncio-create-task": "def bad(work):\n    asyncio.create_task(work())\n",
    "ensure-future": "def bad(work):\n    asyncio.ensure_future(work())\n",
    "loop-create-task": "def bad(hass, work):\n    hass.loop.create_task(work())\n",
    "threadsafe": "def bad(hass, work):\n    asyncio.run_coroutine_threadsafe(work(), hass.loop)\n",
    "local-alias": "def bad(hass, work):\n    spawn = hass.async_create_task\n    spawn(work())\n",
    "import-alias": "from asyncio import create_task as go\n\n\ndef bad(work):\n    go(work())\n",
    "partial": "def bad(hass, watch):\n    watch(partial(hass.async_create_background_task, name='w'))\n",
    "lambda": "def bad(hass, watch):\n    watch(lambda coro: hass.async_create_task(coro))\n",
    "handed-on": "def bad(hass, watch):\n    watch(spawn=hass.async_create_task)\n",
    "getattr": "def bad(hass, work):\n    getattr(hass, 'async_create_task')(work())\n",
    # Two calls of one alias are two sites: a third would hide behind a count of the reference.
    "alias-twice": "def bad(hass, work):\n    spawn = hass.async_create_task\n    spawn = spawn\n    spawn(work())\n    spawn(work())\n",
    "partial-alias-twice": "def bad(hass, work):\n    spawn = partial(hass.async_create_task)\n    spawn(work())\n    spawn(work())\n",
    "attribute-alias-twice": '''class Alias:
    def __init__(self, hass):
        self._go = hass.async_create_task

    def bad(self, work):
        self._go(work())
        self._go(work())
''',
    # The alias, which nothing in its own module calls, and the call in the module importing it.
    "exported-alias": "from .bad import GO\n\n\ndef bad(work):\n    GO(work())\n",
    "subpackage": "def bad(hass, work):\n    hass.async_create_task(work())\n",
    # Called like the entry, but the receiver is something else.
    "not-the-entry": "def bad(hass, coord, work):\n    coord.async_create_task(hass, work())\n",
    "local-registry": "def bad(hass, work):\n    pending = set()\n    pending.add(hass.async_create_task(work()))\n",
    # What the receiver does with either is not read, so neither is owned.
    "entry-handed-on": "def bad(entry, watch):\n    watch(spawn=entry.async_create_task)\n",
    "spawner-kept": "def bad(hass, key):\n    _TASKS[key] = partial(hass.async_create_task)\n",
    # Named like the entry, but it is hass.
    "entry-namesake": "def bad(hass, work):\n    entry = hass\n    entry.async_create_task(hass, work())\n",
    # The registry the unload empties without cancelling.
    "pop-without-cancel": '''_DROPPED = {}


def bad(hass, entry, work):
    _DROPPED[entry.entry_id] = hass.async_create_task(work())
    entry.async_on_unload(lambda: _forget(entry))


def _forget(entry):
    _DROPPED.pop(entry.entry_id, None)
''',
    # Cancelled, but by a function no unload reaches.
    "drain-elsewhere": '''class Other:
    def bad(self, work):
        self._background = self.hass.async_create_task(work())

    def replace(self):
        self._background.cancel()
''',
    # Awaited by the next setup, not by the unload.
    "kept-unread": '''def bad(hass, entry, rec, work):
    def _ended() -> None:
        rec.ending = hass.async_create_task(work())
    entry.async_on_unload(_ended)


async def async_setup(rec):
    await rec.ending
''',
    # One per way a service call, a constructor or a mismatched drain can pass for an owned spawn.
    "service-call": "async def bad(hass):\n    await hass.services.async_call('switch', 'turn_on', {})\n",
    "service-call-not-literal": "async def bad(hass, wait):\n    await hass.services.async_call('switch', 'turn_on', {}, blocking=wait)\n",
    "service-call-positional": "async def bad(hass):\n    await hass.services.async_call('switch', 'turn_on', {}, False)\n",
    "service-call-sync": "def bad(hass):\n    hass.services.call('switch', 'turn_on')\n",
    "service-call-getattr": "async def bad(hass):\n    await getattr(hass.services, 'async_call')('switch', 'turn_on')\n",
    "service-handed-on": 'def bad(hass, watch):\n    watch(hass.services.async_call)\n',
    "service-handed-to-spawner": "def send(name, call):\n    call('switch', 'turn_on')\n    call('switch', 'turn_on', blocking=True)\n\n\ndef bad(hass):\n    send('x', hass.services.async_call)\n",
    "service-handed-unused": "def drop(name, call=None):\n    return name\n\n\ndef bad(hass):\n    drop('x', call=hass.services.async_call)\n",
    "service-handed-starred": 'def two(first, send):\n    return first, send("switch", "turn_on", blocking=True)\n\n\ndef bad(hass, names):\n    two(*names, hass.services.async_call)\n',
    "service-returned": 'def bad(hass):\n    return hass.services.async_call\n',
    "service-handed-surplus": 'def bad(hass):\n    relay(None, hass.services.async_call)\n',
    "task-class": 'def bad(work):\n    asyncio.Task(work())\n',
    "task-class-import": 'from asyncio import Task\n\n\ndef bad(work):\n    Task(work())\n',
    "task-class-alias": 'def bad(work):\n    make = asyncio.Task\n    make(work())\n',
    "tuple-alias-twice": 'def bad(hass, work):\n    spawn, _ = hass.async_create_task, 1\n    spawn(work())\n    spawn(work())\n',
    "other-receiver": 'class Other:\n    def bad(self, rec, work):\n        rec._task = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        self._task.cancel()\n',
    "other-key": 'class Other:\n    def bad(self, work):\n        self._q["task"] = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        self._q["timer"].cancel()\n',
    "other-key-popped": 'class Other:\n    def bad(self, work):\n        self._q["task"] = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        self._q.pop("timer").cancel()\n',
    "key-unknown": 'class Other:\n    def bad(self, work):\n        self._q["task"] = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        self._q[self.key].cancel()\n',
    "attribute-of-an-item": 'class Other:\n    def bad(self, work):\n        self._q["a"].task = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        for timer in self._q.values():\n            timer.cancel()\n',
    "container-cancelled": 'class Other:\n    def bad(self, work):\n        self._q["task"] = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        self._q.cancel()\n',
    "one-of-many": 'class Other:\n    def bad(self, work):\n        self._q.add(self.hass.async_create_task(work()))\n\n    async def async_shutdown(self):\n        self._q.pop().cancel()\n',
    "await-mentions-task": 'class Other:\n    def bad(self, work):\n        self._task = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        await asyncio.wait_for(self.flush(bool(self._task)), 5)\n',
    "await-timeout": 'class Other:\n    def bad(self, work):\n        self._task = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        await asyncio.wait_for(self.flush(), self._task)\n',
    "cancel-through-call": 'class Other:\n    def bad(self, work):\n        self._task = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        self.find(self._task).cancel()\n',
    "taken-in-tuple": 'class Other:\n    def bad(self, work):\n        self._task = self.hass.async_create_task(work())\n\n    async def async_shutdown(self):\n        timer, task = self._timer, self._task\n        timer.cancel()\n',
    "shadowed-registry": 'def bad(hass, entry, work):\n    _TASKS = {}\n    _TASKS[entry.entry_id] = hass.async_create_task(work())\n',
    "entry-from-call": 'def bad(hass, work):\n    entry = Registry()\n    entry.async_create_task(hass, work())\n',
    "entry-alias-no-hass": 'def bad(entry, work):\n    go = entry.async_create_task\n    go(work())\n',
}
ELSEWHERE = {"exported-alias": ("bad.py", "import asyncio\n\nGO = asyncio.create_task\n"),
             "subpackage": ("sub/bad.py", PLANTS["subpackage"])}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "N-untracked-task"])
    if "--null" in argv or "--perturb" in argv:
        d = Path(tempfile.mkdtemp(prefix="untracked-task-"))
        files = {"m.py": CLEAN, "store.py": STORE}
        if "--perturb" in argv:
            shape = "".join(argv[argv.index("--perturb") + 1:][:1])
            if shape not in PLANTS:
                raise SystemExit(f"--perturb needs a known shape, one of: {', '.join(PLANTS)}")
            if shape != "subpackage":
                files["m.py"] += f"\n\n{PLANTS[shape]}"
            files.update([ELSEWHERE[shape]] if shape in ELSEWHERE else [])
        for name, text in files.items():
            (d / name).parent.mkdir(exist_ok=True)
            (d / name).write_text(text, encoding="utf-8")
        pkg = d
    else:
        pkg = Path(argv[argv.index("--pkg") + 1]) if "--pkg" in argv else Path("custom_components/heatpump_optimizer")
    seams, owned = scan(pkg)
    for s in seams:
        print(f"SEAM {s}")
    for s in owned:
        print(f"OWNED {s}")
    print(f"RESULT seams={len(seams)} owned={len(owned)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
