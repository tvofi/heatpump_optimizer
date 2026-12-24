#!/usr/bin/env python3
"""Class-ratchet enumerator for N-restore-race.

Detects four static restore-race shapes in custom_components/heatpump_optimizer:
  - per-call-store: helper function constructs and returns a fresh
    QuarantiningStore(...) per call instead of reusing an instance/cached store,
    bypassing its per-instance _reading/_readers barrier.
  - load-no-release-guard: _async_load_* awaits async_load/load_mapping and
    then mutates state or calls back without checking _entry_released.
  - load-then-cleanup-save: awaits <store>.async_load() and later awaits
    <store>.async_save(...) in the same function without an enclosing async with lock.
  - unlocked-load-assign: async_note_* awaits _load/load_mapping and assigns
    state without an enclosing async with lock.

Usage:
  PYTHONPATH=tests/hastub python3 tools/audit/classes/n_restore_race.py [--pkg DIR] [--null | --perturb SHAPE | --controls]
"""
from __future__ import annotations

import ast
import sys
import tempfile
from pathlib import Path


def _call_name(node: ast.Call) -> str:
    f = node.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""


def _locked_together(fn: ast.AST, *lines: int) -> bool:
    """True when one `async with` block holds every line of `lines`."""
    return any(isinstance(n, ast.AsyncWith) and all(n.lineno <= ln <= (n.end_lineno or 0) for ln in lines)
               for n in ast.walk(fn))


def _is_cached(fn: ast.AST, target: ast.expr) -> bool:
    """True when the store bound to `target` is kept: on an object, in a mapping, or by the name a lookup filled."""
    if not isinstance(target, ast.Name):
        return True
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign):
            looked_up = isinstance(n.value, ast.Subscript) or (
                isinstance(n.value, ast.Call) and _call_name(n.value) in ("get", "setdefault"))
            if looked_up and any(isinstance(t, ast.Name) and t.id == target.id for t in n.targets):
                return True
            if isinstance(n.value, ast.Name) and n.value.id == target.id and any(
                    isinstance(t, (ast.Subscript, ast.Attribute)) for t in n.targets):
                return True
    return False


def _store_target(call: ast.Call) -> str | None:
    if isinstance(call.func, ast.Attribute):
        return ast.unparse(call.func.value)
    return None


def scan_file(rel: str, tree: ast.AST) -> list[str]:
    seams: list[str] = []
    funcs: list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]] = []
    for item in getattr(tree, "body", []):
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funcs.append((item.name, item))
        elif isinstance(item, ast.ClassDef):
            for m in item.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    funcs.append((f"{item.name}.{m.name}", m))

    for q, fn in funcs:
        # 1) per-call-store: returns a fresh QuarantiningStore(...) without caching
        for n in ast.walk(fn):
            if (isinstance(n, ast.Return) and isinstance(n.value, ast.Call)
                    and _call_name(n.value) == "QuarantiningStore"):
                seams.append(f"{rel}:{n.lineno} {q} per-call-store QuarantiningStore")
                break
        else:
            for n in ast.walk(fn):
                if (isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and _call_name(n.value) == "QuarantiningStore"
                        and not any(_is_cached(fn, t) for t in n.targets)):
                    seams.append(f"{rel}:{n.lineno} {q} per-call-store QuarantiningStore")
                    break

        if not isinstance(fn, ast.AsyncFunctionDef):
            continue

        # Collect awaits of async_load / load_mapping / _load
        load_awaits: list[tuple[int, str | None]] = []
        save_awaits: list[tuple[int, str | None]] = []
        for n in ast.walk(fn):
            if isinstance(n, ast.Await) and isinstance(n.value, ast.Call):
                nm = _call_name(n.value)
                if nm in ("async_load", "load_mapping", "_load"):
                    load_awaits.append((n.lineno, _store_target(n.value)))
                elif nm == "async_save":
                    save_awaits.append((n.lineno, _store_target(n.value)))

        if not load_awaits:
            continue
        first_load = min(ln for ln, _ in load_awaits)

        # 2) load-then-cleanup-save on same store without lock
        for l_ln, l_tgt in load_awaits:
            for s_ln, s_tgt in save_awaits:
                if s_ln > l_ln and l_tgt is not None and l_tgt == s_tgt and not _locked_together(fn, l_ln, s_ln):
                    seams.append(f"{rel}:{s_ln} {q} load-then-cleanup-save {s_tgt}.async_save")
                    break
            else:
                continue
            break

        # 3) _async_load_* without _entry_released guard after await
        if fn.name.startswith("_async_load_"):
            effects = [n.lineno for n in ast.walk(fn) if (
                isinstance(n, ast.Assign) and n.lineno > first_load and any(
                    isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self"
                    for t in n.targets
                )) or (isinstance(n, ast.Call) and n.lineno > first_load and _call_name(n) == "on_ledger_loaded")]
            checked = any(isinstance(n, ast.Attribute) and n.attr == "_entry_released"
                          and first_load < n.lineno <= min(effects, default=0) for n in ast.walk(fn))
            if effects and not checked:
                seams.append(f"{rel}:{first_load} {q} load-no-release-guard")

        # 4) unlocked-load-assign in async_note_*
        if fn.name.startswith("async_note_"):
            def _assigns_attr(n: ast.AST) -> bool:
                if not (isinstance(n, ast.Assign) and n.lineno > first_load
                        and not _locked_together(fn, first_load, n.lineno)):
                    return False
                for t in n.targets:
                    if any(isinstance(sub, ast.Attribute) for sub in ast.walk(t)):
                        return True
                return False
            if any(_assigns_attr(n) for n in ast.walk(fn)):
                seams.append(f"{rel}:{first_load} {q} unlocked-load-assign")

    return seams


def scan(pkg: Path) -> list[str]:
    if not pkg.is_dir():
        raise SystemExit(f"missing package directory: {pkg}")
    files = sorted(pkg.glob("*.py"))
    if not files:
        raise SystemExit(f"empty package directory: {pkg}")
    seams: list[str] = []
    for p in files:
        tree = ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
        seams += scan_file(p.name, tree)
    return sorted(seams)


CLEAN = '''
_CACHE = {}
def _store(coord):
    s = _CACHE.get(coord)
    if s is None:
        s = QuarantiningStore(coord.hass, 1, "k")
        _CACHE[coord] = s
    return s

class Coord:
    def __init__(self, hass):
        self._store = QuarantiningStore(hass, 1, "k")

    async def _async_load_thing(self):
        raw = await self._store.async_load()
        if self._entry_released:
            return
        self._thing = raw

    async def _async_load_ledger(self):
        raw = await self._store.async_load()
        if self._entry_released:
            return
        self.on_ledger_loaded(raw)

    async def async_tidy(self):
        async with self._lock:
            raw = await self._store.async_load()
            await self._store.async_save(raw)

    async def async_note_thing(self, value):
        async with self._lock:
            await self._load()
            self._seen = value
'''
PLANTS: dict[str, str] = {
    "per-call-store-return": '''

def _bad_store(coord):
    return QuarantiningStore(coord.hass, 1, "k2")
''',
    "per-call-store-local": '''

def _bad_local(coord):
    s = QuarantiningStore(coord.hass, 1, "k3")
    return s
''',
    "load-no-release-guard-assign": '''

async def _async_load_bad(self):
    raw = await self._store.async_load()
    self._thing = raw
''',
    "load-no-release-guard-callback": '''

async def _async_load_bad_ledger(self):
    raw = await self._store.async_load()
    self.on_ledger_loaded(raw)
''',
    "load-then-cleanup-save": '''

async def async_tidy_bad(self):
    raw = await self._store.async_load()
    await self._store.async_save(raw)
''',
    "unlocked-load-assign": '''

async def async_note_bad(self, value):
    await self._load()
    self._seen = value
''',
    "lookup-elsewhere": '''

def _bad_looked(coord, options):
    key = options.get("key")
    s = QuarantiningStore(coord.hass, 1, key)
    return s
''',
    "guard-after-effect": '''

async def _async_load_late(self):
    self._raw = await self._store.async_load()
    self._thing = self._raw
    if self._entry_released:
        return
''',
    "tidy-lock-elsewhere": '''

async def async_tidy_half(self):
    async with self._lock:
        raw = await self._store.async_load()
    await self._store.async_save(raw)
''',
    "note-lock-elsewhere": '''

async def async_note_half(self, value):
    async with self._lock:
        await self._load()
    self._seen = value
''',
}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "N-restore-race"])
    if "--null" in argv or "--perturb" in argv:
        d = Path(tempfile.mkdtemp(prefix="restore-race-"))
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
