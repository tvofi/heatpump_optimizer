#!/usr/bin/env python3
"""Class-ratchet enumerator for N-record-before-send.

Detects two static record-before-send shapes in custom_components/heatpump_optimizer:
  - discarded-save-held: bare `await save_held(...)` discarding its bool return
    value followed by a state/timestamp/dirty assignment in the same function.
  - mutate-before-send: an unconditional `self.<attr> = ...` before a fallible
    send/publish/delete call (`publish`, `async_publish`, `async_delete_issue`,
    `services.async_call`, `write_setpoint_c`) when either that attribute gates an
    earlier return in the same function or another `self.<attr>` is assigned only
    inside `if await <send>(...):`.

Usage:
  PYTHONPATH=tests/hastub python3 tools/audit/classes/n_record_before_send.py [--pkg DIR] [--null | --perturb SHAPE | --controls]
"""
from __future__ import annotations

import ast
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from service_calls import DOOR_SENDS, sender  # noqa: E402

SEND_CALLS = {"publish", "async_publish", "async_delete_issue", "write_setpoint_c", "write_setpoint"}


def _call_name(node: ast.Call) -> str:
    f = node.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""


def _is_send_call(call: ast.Call) -> bool:
    nm = _call_name(call)
    if nm in SEND_CALLS:
        return True
    return sender(call.func, set(DOOR_SENDS)) is not None  # the door's names, whatever the module calls them by import


def _self_attr(node: ast.AST) -> str | None:
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self":
        return node.attr
    return None


def _is_save_held_expr(stmt: ast.stmt) -> bool:
    if not isinstance(stmt, ast.Expr):
        return False
    val = stmt.value
    if isinstance(val, ast.Await):
        val = val.value
    return isinstance(val, ast.Call) and _call_name(val) == "save_held"


def _is_state_write(stmt: ast.stmt) -> bool:
    if isinstance(stmt, (ast.Assign, ast.AugAssign)):
        tgts = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
        return any(isinstance(t, (ast.Attribute, ast.Subscript)) for t in tgts)
    return False


def _scan_func(rel: str, q: str, fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    seams: list[str] = []
    # Shape A: discarded save_held(...) followed by a state write in the same block
    def walk_save_held(stmts: list[ast.stmt]) -> None:
        for i, st in enumerate(stmts):
            if _is_save_held_expr(st):
                for nxt in stmts[i + 1:]:
                    if _is_state_write(nxt):
                        seams.append(f"{rel}:{st.lineno} {q} discarded-save-held before :{nxt.lineno}")
                        break
            for attr in ("body", "orelse", "finalbody"):
                sub = getattr(st, attr, None)
                if sub:
                    walk_save_held(sub)
            if isinstance(st, ast.Try):
                for h in st.handlers:
                    walk_save_held(h.body)

    walk_save_held(fn.body)

    # Shape B: unconditional self.<attr> = ... before a fallible send/delete
    guard_attrs: set[str] = set()
    for st in fn.body:
        if isinstance(st, ast.If) and any(isinstance(x, ast.Return) for x in st.body):
            for n in ast.walk(st.test):
                a = _self_attr(n)
                if a:
                    guard_attrs.add(a)

    # Find send calls gated by `if await <send>(...): self.<other> = ...`
    gated_send_lines: list[int] = []
    all_send_lines: list[int] = []
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and _is_send_call(n):
            all_send_lines.append(n.lineno)
        if isinstance(n, ast.If):
            test = n.test.value if isinstance(n.test, ast.Await) else n.test
            if isinstance(test, ast.Call) and _is_send_call(test):
                if any(isinstance(b, ast.Assign) and any(_self_attr(t) for t in b.targets) for b in n.body):
                    gated_send_lines.append(test.lineno)

    if not all_send_lines:
        return seams
    first_send = min(all_send_lines)
    for st in fn.body:
        if isinstance(st, ast.Assign) and st.lineno < first_send:
            for t in st.targets:
                a = _self_attr(t)
                if not a:
                    continue
                if a in guard_attrs or any(s > st.lineno for s in gated_send_lines):
                    seams.append(f"{rel}:{st.lineno} {q} mutate-before-send self.{a} (send :{first_send})")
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
        for item in tree.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                seams += _scan_func(p.name, item.name, item)
            elif isinstance(item, ast.ClassDef):
                for m in item.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        seams += _scan_func(p.name, f"{item.name}.{m.name}", m)
    return sorted(seams)


CLEAN = '''
async def persist(coord, data, now):
    if await save_held(coord, "k", lambda: coord.store.async_save(data)):
        _SAVED[coord] = now


class Coord:
    async def async_send(self, value):
        if self._sent == value:
            return
        await self.client.publish(value)
        self._sent = value

    async def async_confirm(self, value):
        await self.client.publish(value)
        self._pending = value
        if await self.client.publish(value):
            self._confirmed = value
'''
PLANTS: dict[str, str] = {
    "discarded-save-held": '''

async def persist_bad(coord, data, now):
    await save_held(coord, "k", lambda: coord.store.async_save(data))
    _SAVED[coord] = now
''',
    "mutate-before-send-guard": '''

async def async_guard_bad(self, value):
    if self._sent == value:
        return
    self._sent = value
    await self.client.publish(value)
''',
    "mutate-before-send-gated": '''

async def async_gated_bad(self, value):
    self._pending = value
    if await self.client.publish(value):
        self._confirmed = value
''',
}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "N-record-before-send"])
    if "--null" in argv or "--perturb" in argv:
        d = Path(tempfile.mkdtemp(prefix="record-before-send-"))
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
