#!/usr/bin/env python3
"""D14-s1 detector for N-unbudgeted-background.

Metric: count of background task / off-loop solve submission sites lacking an
in-flight / single-flight / rate-limit guard in the enclosing function.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_unbudgeted_background.py
Expected: unguarded_background_sites count on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import ast

_SPAWN_ATTRS = {"async_create_background_task", "async_create_task", "create_task"}
_GUARD_TOKENS = ("in_flight", "running", "cancel", "limit", "budget", "cooldown", "rate", "done()", "last_at", "debounce", "pending", "semaphore", "lock")


def _scan_pkg(pkg: Path, *, inject_perturb: bool = False) -> tuple[int, list[str]]:
    total = 0
    unguarded: list[str] = []
    for py in sorted(pkg.glob("*.py")):
        src = py.read_text(encoding="utf-8")
        if inject_perturb and py.name == "coordinator.py":
            src += "\nasync def _d14_unbounded(hass, coro):\n    return hass.async_create_background_task(coro)\n"
        tree = ast.parse(src, str(py))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            fn_src = ast.unparse(fn).lower()
            for n in ast.walk(fn):
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in _SPAWN_ATTRS:
                    total += 1
                    if not any(tok in fn_src for tok in _GUARD_TOKENS):
                        unguarded.append(f"{py.as_posix()}:{n.lineno} {fn.name} calls .{n.func.attr}()")
    return total, unguarded


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Inject an unguarded async_create_background_task in memory")
    ap.add_argument("--clean", action="store_true", help="Scan synthetic guarded task launcher")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        src = "def launch(hass, coro, prev):\n    if prev and not prev.done(): prev.cancel()\n    return hass.create_task(coro)\n"
        if args.perturb:
            src = "def launch(hass, coro):\n    return hass.create_task(coro)\n"
        tree = ast.parse(src)
        bad = sum(
            1 for fn in ast.walk(tree) if isinstance(fn, ast.FunctionDef)
            and any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in _SPAWN_ATTRS for n in ast.walk(fn))
            and not any(tok in ast.unparse(fn).lower() for tok in _GUARD_TOKENS)
        )
        m = meter.finish()
        _common.emit_results([("spawn_sites", 1, "count"), ("unguarded_background_sites", bad, "count")], m)
        return 0

    total, unguarded = _scan_pkg(Path("custom_components/heatpump_optimizer"), inject_perturb=args.perturb)
    for u in unguarded:
        print(f"UNGUARDED {u}")

    m = meter.finish()
    _common.emit_results([
        ("spawn_sites", total, "count"),
        ("unguarded_background_sites", len(unguarded), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
