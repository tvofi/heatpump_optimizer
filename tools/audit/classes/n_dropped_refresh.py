#!/usr/bin/env python3
"""Enumerator for class N-dropped-refresh (#3768), rebuilt from its sweep document.

Mechanism: `DataUpdateCoordinator.async_request_refresh` goes through the
debouncer, which drops a call made while one is executing, so a re-plan request
landing on an in-flight solve is lost until the next interval (D1-s1-03).

Rule (dev/audit/rounds/round11/sweep-N-dropped-refresh.md, "Detector"): every
load of `.async_request_refresh` in the package -- a call, or the bound method
handed to a listener -- is a seam. A seam is GUARDED when the coordinator class
overrides `async_request_refresh` with a latch (the override stores
`_optimization_rerun_requested`, the document's latch, or asks
`absorb_request`, the solve gate's latch that replaced it). It is also GUARDED when the
calling function stores the latch itself; otherwise it is OPEN. The count is the OPEN
seams. Static: it measures whether the guard exists, not the race.

  python3 n_dropped_refresh.py [PKG]   (default custom_components/heatpump_optimizer)
  --null      a fixture: an overriding coordinator with the latch, and one caller: 0 open
  --perturb   the same fixture with the override's latch line removed: 1 open
  --controls the class ratchet's null control and perturbation (ratchet.py)
"""
from __future__ import annotations

import ast
import sys
import tempfile
from pathlib import Path

LATCH_ATTRS = {"_optimization_rerun_requested"}
LATCH_CALLS = {"absorb_request"}
COORDINATOR_CLASS = "HeatPumpOptimizerCoordinator"

FIXTURE = '''class HeatPumpOptimizerCoordinator(DataUpdateCoordinator):
    async def async_request_refresh(self):
        if solve_gate.absorb_request(solve_gate.gate_for(self), self._refresh_task is not None):
            return
        await super().async_request_refresh()


async def set_mode(coordinator, mode):
    coordinator.mode = mode
    await coordinator.async_request_refresh()
'''
PLANT = ("        if solve_gate.absorb_request(solve_gate.gate_for(self), self._refresh_task is not None):\n"
         "            return\n", "")


def _latches(fn: ast.AST) -> bool:
    for n in ast.walk(fn):
        if isinstance(n, ast.Attribute) and n.attr in LATCH_ATTRS and isinstance(n.ctx, ast.Store):
            return True
        if isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
            if name in LATCH_CALLS:
                return True
    return False


def scan(pkg: Path) -> list[tuple[str, int, str, bool]]:
    """(file, line, enclosing function, guarded) for every load of .async_request_refresh."""
    trees = {p: ast.parse(p.read_text(encoding="utf-8"), filename=str(p)) for p in sorted(pkg.rglob("*.py"))}
    override = False
    for t in trees.values():
        for c in ast.walk(t):
            if isinstance(c, ast.ClassDef) and c.name == COORDINATOR_CLASS:
                override |= any(isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
                                and f.name == "async_request_refresh" and _latches(f) for f in c.body)
    out = []
    for p, t in trees.items():
        rel = str(p.relative_to(pkg.parent.parent)) if len(p.parents) > 2 else str(p)

        def visit(node, fns):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fns = fns + [node]
            if isinstance(node, ast.Attribute) and node.attr == "async_request_refresh" \
                    and isinstance(node.ctx, ast.Load):
                own = fns[-1] if fns else None
                is_super = isinstance(node.value, ast.Call) and getattr(node.value.func, "id", "") == "super"
                if not is_super:
                    guarded = override or (own is not None and _latches(own))
                    out.append((rel, node.lineno, own.name if own else "<module>", guarded))
            for child in ast.iter_child_nodes(node):
                visit(child, fns)

        visit(t, [])
    return out


def fixture(perturb: bool) -> Path:
    d = Path(tempfile.mkdtemp(prefix="dropped-refresh-")) / "custom_components" / "fixture"
    d.mkdir(parents=True)
    (d / "coordinator.py").write_text(FIXTURE.replace(*PLANT) if perturb else FIXTURE)
    return d


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "N-dropped-refresh"])
    if "--null" in argv or "--perturb" in argv:
        pkg = fixture("--perturb" in argv)
    else:
        args = [a for a in argv if not a.startswith("--")]
        pkg = Path(args[0] if args else "custom_components/heatpump_optimizer")
    rows = scan(pkg)
    for f, ln, fn, guarded in rows:
        print(f"{'ok  ' if guarded else 'OPEN'} {f}:{ln} {fn}")
    print(f"RESULT loads={len(rows)} open={sum(not g for *_, g in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
