#!/usr/bin/env python3
"""Class-ratchet enumerator for N-order-coupling.

Detects four static order-coupling shapes in custom_components/heatpump_optimizer:
  - unrestored-save: saves self.<attr> to a local, overwrites self.<attr>, then
    has a post-overwrite return or enclosing except exit that does not restore it.
  - unload-order: async_unload* flushes/closes state before async_shutdown().
  - cancel-no-await: async_shutdown* calls <task>.cancel() without awaiting it.
  - eager-task-register: assigns async_create_background_task(...) result into a
    module dict after creation when the spawned coroutine pops that dict in finally.

Usage:
  PYTHONPATH=tests/hastub python3 tools/audit/classes/n_order_coupling.py [--pkg DIR] [--null | --perturb SHAPE | --controls]
"""
from __future__ import annotations

import ast
import sys
import tempfile
from pathlib import Path

FLUSH_CALLS = {"async_flush", "async_close", "persist_room_source"}


def _call_name(node: ast.Call) -> str:
    f = node.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""


def _self_attr(node: ast.AST) -> str | None:
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self":
        return node.attr
    return None


def _saved_self_attrs(stmt: ast.stmt) -> list[str]:
    if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1:
        return []
    t = stmt.targets[0]
    if isinstance(t, ast.Tuple) and isinstance(stmt.value, ast.Tuple):
        out: list[str] = []
        for lhs, rhs in zip(t.elts, stmt.value.elts):
            a = _self_attr(rhs)
            if a and isinstance(lhs, ast.Name) and lhs.id.startswith(("kept", "saved", "old_")):
                out.append(a)
        return out
    if isinstance(t, ast.Name) and t.id.startswith(("kept", "saved", "old_")):
        a = _self_attr(stmt.value)
        if a:
            return [a]
    return []


def _written_self_attrs(node: ast.AST) -> set[str]:
    out: set[str] = set()
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Tuple):
                for e in t.elts:
                    a = _self_attr(e)
                    if a:
                        out.add(a)
            else:
                a = _self_attr(t)
                if a:
                    out.add(a)
    elif isinstance(node, ast.AnnAssign) and node.value is not None:
        a = _self_attr(node.target)
        if a:
            out.add(a)
    return out


def _restores_attr(stmts: list[ast.stmt], attr: str) -> bool:
    for st in stmts:
        for sub in ast.walk(st):
            if attr in _written_self_attrs(sub):
                return True
    return False


def _scan_unrestored_save(rel: str, q: str, fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    seams: list[str] = []
    seen: set[tuple[str, int]] = set()  # one seam per exit: an early return is not hidden behind the except of its own block

    def walk_block(stmts: list[ast.stmt], enclosing_excepts: list[ast.ExceptHandler], outer_saved: dict[str, int] | None = None) -> None:
        saved: dict[str, int] = dict(outer_saved or {})
        overwritten: dict[str, int] = {}
        for idx, st in enumerate(stmts):
            for attr in _saved_self_attrs(st):
                saved[attr] = st.lineno
            if saved:
                if isinstance(st, (ast.Assign, ast.AnnAssign)):
                    for attr in _written_self_attrs(st):
                        if attr in saved:
                            overwritten[attr] = st.lineno
                if isinstance(st, ast.If) and overwritten:
                    for br in (st.body, st.orelse):
                        if any(isinstance(x, ast.Return) for x in br):
                            for attr, oline in sorted(overwritten.items()):
                                if (attr, st.lineno) not in seen and not _restores_attr(br, attr):
                                    seen.add((attr, st.lineno))
                                    seams.append(
                                        f"{rel}:{oline} {q} unrestored-save self.{attr} (early return :{st.lineno})"
                                    )
            if isinstance(st, ast.Try):
                try_saved: dict[str, int] = dict(saved)
                try_over: dict[str, int] = {}
                for tst in st.body:
                    for attr in _saved_self_attrs(tst):
                        try_saved[attr] = tst.lineno
                    if isinstance(tst, (ast.Assign, ast.AnnAssign)):
                        for attr in _written_self_attrs(tst):
                            if attr in try_saved:
                                try_over[attr] = tst.lineno
                for h in st.handlers:
                    for attr, oline in sorted(try_over.items()):
                        if (attr, h.lineno) not in seen and not _restores_attr(h.body, attr):
                            seen.add((attr, h.lineno))
                            seams.append(
                                f"{rel}:{oline} {q} unrestored-save self.{attr} (except :{h.lineno})"
                            )
                walk_block(st.body, enclosing_excepts + st.handlers, try_saved)
                for h in st.handlers:
                    walk_block(h.body, enclosing_excepts, saved)
                walk_block(st.orelse, enclosing_excepts, saved)
                walk_block(st.finalbody, enclosing_excepts, saved)
            elif isinstance(st, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith)):
                for attr_name in ("body", "orelse"):
                    sub = getattr(st, attr_name, None)
                    if sub:
                        walk_block(sub, enclosing_excepts, saved)

    walk_block(fn.body, [])
    return seams


def _scan_unload_order(rel: str, q: str, fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    if not fn.name.startswith("async_unload"):
        return []
    flushes: list[tuple[int, str]] = []
    shutdown_line: int | None = None
    for n in ast.walk(fn):
        if isinstance(n, ast.Call):
            nm = _call_name(n)
            if nm in FLUSH_CALLS:
                flushes.append((n.lineno, nm))
            elif nm == "async_shutdown":
                shutdown_line = n.lineno if shutdown_line is None else min(shutdown_line, n.lineno)
    if shutdown_line is None:
        return []
    early = [(ln, nm) for ln, nm in flushes if ln < shutdown_line]
    if not early:
        return []
    first_ln, first_nm = min(early)
    return [f"{rel}:{first_ln} {q} unload-order {first_nm} before async_shutdown:{shutdown_line}"]


def _scan_cancel_no_await(rel: str, q: str, fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    if not fn.name.startswith("async_shutdown"):
        return []
    seams: list[str] = []
    awaited: dict[str, int] = {}  # name -> the last line that awaits it
    for n in ast.walk(fn):
        if isinstance(n, ast.Await):
            for sub in ast.walk(n.value):
                if isinstance(sub, ast.Name):
                    awaited[sub.id] = max(n.lineno, awaited.get(sub.id, 0))
    for n in ast.walk(fn):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and n.func.attr == "cancel" and isinstance(n.func.value, ast.Name)):
            var = n.func.value.id
            if awaited.get(var, 0) < n.lineno:
                seams.append(f"{rel}:{n.lineno} {q} cancel-no-await {var}.cancel()")
    return seams


def _scan_eager_task_register(rel: str, tree: ast.AST) -> list[str]:
    """Detect async_create_background_task(hass, fn(...)) assigned to a module dict popped in fn's finally."""
    mod_dicts: set[str] = set()
    for n in getattr(tree, "body", []):
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            tg = n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1 else getattr(n, "target", None)
            if isinstance(tg, ast.Name) and tg.id.isupper():
                mod_dicts.add(tg.id)
    if not mod_dicts:
        return []
    finally_pops: dict[str, set[str]] = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            popped: set[str] = set()
            for sub in ast.walk(n):
                if isinstance(sub, ast.Try):
                    for fin in sub.finalbody:
                        for c in ast.walk(fin):
                            if (isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                                    and c.func.attr in ("pop", "discard", "remove")
                                    and isinstance(c.func.value, ast.Name) and c.func.value.id in mod_dicts):
                                popped.add(c.func.value.id)
            if popped:
                finally_pops.setdefault(n.name, set()).update(popped)  # namesakes share the entry
    seams: list[str] = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        created: list[tuple[int, str, str]] = []
        for n in ast.walk(fn):
            if (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                    and isinstance(n.value, ast.Call) and _call_name(n.value) == "async_create_background_task"):
                tvar = n.targets[0].id
                for arg in n.value.args[1:2]:
                    if isinstance(arg, ast.Call):
                        callee = _call_name(arg)
                        if callee in finally_pops:
                            created.append((n.lineno, tvar, callee))
        for ln, tvar, callee in created:
            for n in ast.walk(fn):
                if (isinstance(n, ast.Assign) and n.lineno > ln
                        and isinstance(n.value, ast.Name) and n.value.id == tvar):
                    for tg in n.targets:
                        if (isinstance(tg, ast.Subscript) and isinstance(tg.value, ast.Name)
                                and tg.value.id in finally_pops[callee]):
                            seams.append(
                                f"{rel}:{n.lineno} {fn.name} eager-task-register {tg.value.id} after {callee}"
                            )
    return seams


def scan(pkg: Path) -> list[str]:
    if not pkg.is_dir():
        raise SystemExit(f"missing package directory: {pkg}")
    files = sorted(pkg.glob("*.py"))
    if not files:
        raise SystemExit(f"empty package directory: {pkg}")
    seams: list[str] = []
    for p in files:
        rel = p.name
        tree = ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
        for item in tree.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                seams += _scan_unrestored_save(rel, item.name, item)
                seams += _scan_unload_order(rel, item.name, item)
                seams += _scan_cancel_no_await(rel, item.name, item)
            elif isinstance(item, ast.ClassDef):
                for m in item.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        q = f"{item.name}.{m.name}"
                        seams += _scan_unrestored_save(rel, q, m)
                        seams += _scan_unload_order(rel, q, m)
                        seams += _scan_cancel_no_await(rel, q, m)
        seams += _scan_eager_task_register(rel, tree)
    return sorted(seams)


CLEAN = '''
class Solver:
    def _co_optimize(self, x):
        kept = self._state
        try:
            self._state = x
            if x == 0:
                self._state = kept
                return 0
            return 1
        except Exception:
            self._state = kept
            return -1

    def _peek(self, x):
        kept = self._state
        self._state = x
        if x == 0:
            self._state = kept
            return 0
        self._state = kept
        return 1

    async def async_shutdown(self):
        task = self._task
        task.cancel()
        await task


async def async_unload_entry(coord):
    await coord.async_shutdown()
    await coord.store.async_flush()


_TASKS = {}


async def _job(key):
    try:
        await work()
    finally:
        note(key)


def start(hass, key):
    task = hass.async_create_background_task(hass, _job(key), "job")
    _TASKS[key] = task
    task.add_done_callback(lambda _: _TASKS.pop(key, None))
'''
PLANTS: dict[str, str] = {
    "unrestored-save-return-in-try": '''

def in_try_bad(self, x):
    kept = self._state
    try:
        self._state = x
        if x == 0:
            return 0
        return 1
    except Exception:
        self._state = kept
        return -1
''',
    "unrestored-save-return": '''

def return_bad(self, x):
    kept = self._state
    self._state = x
    if x == 0:
        return 0
    self._state = kept
    return 1
''',
    "unrestored-save-except": '''

def except_bad(self, x):
    kept = self._state
    try:
        self._state = x
        run(x)
        self._state = kept
    except Exception:
        return -1
''',
    "unload-order": '''

async def async_unload_bad(coord):
    await coord.store.async_flush()
    await coord.async_shutdown()
''',
    "cancel-no-await": '''

async def async_shutdown_bad(self):
    pending = self._pending
    pending.cancel()
''',
    "await-before-cancel": '''

async def async_shutdown_late(self):
    pending = self._pending
    await poke(pending)
    pending.cancel()
''',
    "eager-task-register": '''

_BAD_TASKS = {}


async def _bad_job(key):
    try:
        await work()
    finally:
        _BAD_TASKS.pop(key, None)


def start_bad(hass, key):
    task = hass.async_create_background_task(hass, _bad_job(key), "bad")
    _BAD_TASKS[key] = task
''',
    "eager-task-namesake": '''

_BAD_TASKS = {}
_BAD_OTHER = {}


class BadA:
    async def _bad_job(self, key):
        try:
            await work()
        finally:
            _BAD_TASKS.pop(key, None)

    def start(self, hass, key):
        task = hass.async_create_background_task(hass, self._bad_job(key), "bad")
        _BAD_TASKS[key] = task


class BadB:
    async def _bad_job(self, key):
        try:
            await work()
        finally:
            _BAD_OTHER.pop(key, None)
''',}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "N-order-coupling"])
    if "--null" in argv or "--perturb" in argv:
        d = Path(tempfile.mkdtemp(prefix="order-coupling-"))
        plant = ""
        if "--perturb" in argv:
            shape = "".join(argv[argv.index("--perturb") + 1:][:1])
            if shape not in PLANTS:
                raise SystemExit(f"--perturb needs a known shape, one of: {', '.join(PLANTS)}")
            plant = PLANTS[shape]
        (d / "m.py").write_text(CLEAN + plant, encoding="utf-8")
        pkg = d
    else:
        pkg = Path(argv[argv.index("--pkg") + 1]) if "--pkg" in argv else Path("custom_components/heatpump_optimizer")
    seams = scan(pkg)
    for s in seams:
        print(f"SEAM {s}")
    print(f"RESULT seams={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
