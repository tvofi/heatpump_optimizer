#!/usr/bin/env python3
"""Class-ratchet enumerator for N-unbudgeted-background.

Detects entry/background functions that dispatch worker/solver jobs via
_await_process or _await_optimize without calling admit_background(...) or
holding an in-flight lock/flag guard.

Usage:
  PYTHONPATH=tests/hastub python3 tools/audit/classes/n_unbudgeted_background.py [--pkg DIR] [--null | --perturb SHAPE | --controls]
"""
from __future__ import annotations

import ast
import sys
import tempfile
from pathlib import Path

DISPATCHERS = {"_await_process", "_await_optimize"}
# The dispatcher definitions themselves and the single scheduled main solve.
EXCLUDED = {"_await_process", "_await_off_loop", "_await_optimize", "async_run_optimization", "_pipeline"}


def _call_name(node: ast.Call) -> str:
    f = node.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""


def _is_guarded(fn: ast.FunctionDef | ast.AsyncFunctionDef, dispatch: ast.Call) -> bool:
    """True when a lock encloses `dispatch`, or an admission call or in-flight test comes before it."""
    for n in ast.walk(fn):
        if isinstance(n, ast.AsyncWith) and any(c is dispatch for c in ast.walk(n)):
            return True
        if isinstance(n, ast.Call) and _call_name(n) == "admit_background" and n.lineno < dispatch.lineno:
            return True
        if isinstance(n, ast.If) and n.lineno < dispatch.lineno and any(
                isinstance(t, ast.Attribute) and t.attr.endswith(("_running", "_in_flight", "_busy", "_lock"))
                for t in ast.walk(n.test)):
            return True
    return False


def scan(pkg: Path) -> list[str]:
    if not pkg.is_dir():
        raise SystemExit(f"missing package directory: {pkg}")
    files = sorted(pkg.glob("*.py"))
    if not files:
        raise SystemExit(f"empty package directory: {pkg}")
    seams: list[str] = []
    for p in files:
        tree = ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
        funcs: list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]] = []
        for item in tree.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs.append((item.name, item))
            elif isinstance(item, ast.ClassDef):
                for m in item.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        funcs.append((f"{item.name}.{m.name}", m))
        for q, fn in funcs:
            if fn.name in EXCLUDED:
                continue
            dispatches = [
                n for n in ast.walk(fn)
                if isinstance(n, ast.Call) and _call_name(n) in DISPATCHERS and not _is_guarded(fn, n)
            ]
            if not dispatches:
                continue
            first = min(n.lineno for n in dispatches)
            disp_name = _call_name(min(dispatches, key=lambda n: n.lineno))
            seams.append(f"{p.name}:{first} {q} unbudgeted {disp_name}")
    return sorted(seams)


CLEAN = '''
class Coord:
    async def refresh_tile(self):
        if not solve_gate.admit_background(solve_gate.gate_for(self)):
            return None
        return await _await_process(self.hass, work)

    async def refresh_locked(self):
        async with self.gate:
            return await _await_optimize(self.hass, work)

    async def refresh_flagged(self):
        if self._solve_in_flight:
            return None
        return await _await_optimize(self.hass, work)
'''
PLANTS: dict[str, str] = {
    "await-process": '''

async def diagnose_bad(self):
    return await _await_process(self.hass, diagnose)
''',
    "await-optimize": '''

async def optimize_bad(self):
    return await _await_optimize(self.hass, solve)
''',
    "guard-elsewhere": '''

async def guarded_late_bad(self):
    result = await _await_process(self.hass, work)
    async with self.gate:
        self._solve_in_flight = admit_background(self)
    return result
''',
}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "N-unbudgeted-background"])
    if "--null" in argv or "--perturb" in argv:
        d = Path(tempfile.mkdtemp(prefix="unbudgeted-bg-"))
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
