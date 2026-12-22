#!/usr/bin/env python3
"""Enumerator for class N-registry-leak (R10 D1-s1-01 / R12).

Mechanism: a module-level strong registry (``dict``, ``set``, ``list``,
``defaultdict``, ``OrderedDict``, ``deque``) or ``hass.data`` bucket keyed by
coordinator, ``hass``, config-entry, or per-entry store ID gains an entry at
setup/runtime that unload/shutdown/remove never removes, so torn-down entries
or coordinators stay reachable across reloads.

Static rule (custom_components/heatpump_optimizer):
  1. Strong module-level mutable containers (``WeakKeyDictionary``,
     ``WeakValueDictionary``, and ``WeakSet`` are excluded because GC reclaims
     them) that are mutated in the module with keys/items derived from a
     lifecycle identifier (``entry_id``, ``eid``, ``entry``, ``coord``,
     ``coordinator``, ``hass``, ``self``, ``_store_key``).
     Clean iff some function in the module removes entries (``.pop``,
     ``.clear``, ``.discard``, ``.remove``, ``.popitem``, ``del reg[...]``)
     AND that function (or a transitive caller within 3 hops) is registered via
     ``async_on_unload`` or is one of ``async_unload_entry``,
     ``async_remove_entry``, ``async_shutdown``, ``_release_registrations``.
  2. ``hass.data.setdefault(KEY, {})`` buckets written with a lifecycle key
     (``entry_id``, ``eid``, ``entry``, ``coord``, ``coordinator``).
     Clean iff a ``.pop`` / ``del`` / ``.clear`` targeting the same ``KEY``
     or helper function is reachable from unload/remove/shutdown.

Usage:
  python3 tools/audit/classes/n_registry_leak.py [PKG]
  --null      clean fixture (WeakKeyDictionary + unload-cleaned dict + hass.data): seams=0
  --perturb [strong-dict|no-unload-hook|hass-data]
              plants one leak in the clean fixture: seams=1
  --controls  runs the class ratchet controls via ratchet.py
"""
from __future__ import annotations

import argparse
import ast
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

PKG_DEFAULT = "custom_components/heatpump_optimizer"
STRONG_CALLS = frozenset({"dict", "set", "list", "defaultdict", "OrderedDict", "deque"})
WEAK_CALLS = frozenset({"WeakKeyDictionary", "WeakValueDictionary", "WeakSet"})
MUT_METHODS = frozenset({"setdefault", "add", "append", "update", "__setitem__", "extend", "insert"})
CLEAN_METHODS = frozenset({"pop", "clear", "discard", "remove", "popitem"})
LIFECYCLE_IDS = frozenset({"entry_id", "eid", "entry", "coord", "coordinator", "hass", "self", "_store_key"})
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


def scan(pkg: Path) -> tuple[int, int, list[str]]:
    """Return (strong_lifecycle_registries, weak_registries, seams)."""
    trees = {p: ast.parse(p.read_text(encoding="utf-8"), filename=str(p)) for p in sorted(pkg.rglob("*.py"))}
    root = pkg.parent.parent if len(pkg.parents) >= 2 and pkg.parent.name == "custom_components" else pkg.parent

    # Build package-wide reverse call graph and unload-registered callbacks.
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
            if isinstance(n, ast.Call) and _call_name(n) in ("async_on_unload", "on_unload") and n.args:
                arg = n.args[0]
                if isinstance(arg, ast.Name):
                    unload_hooks.add(arg.id)
                elif isinstance(arg, ast.Attribute):
                    unload_hooks.add(arg.attr)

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

    weak_count = 0
    strong_count = 0
    seams: list[str] = []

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
                weak_count += 1
                continue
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
from weakref import WeakKeyDictionary

_STATES = WeakKeyDictionary()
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
    "hass-data": ("    bucket.pop(entry.entry_id, None)\n", "    pass\n"),
}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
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
