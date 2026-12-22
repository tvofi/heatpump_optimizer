#!/usr/bin/env python3
"""D14-s1 detector for N-unordered-tiebreak.

Metric: count of AST sites taking an order-sensitive operation (next(iter(set)),
list(set)[0], min/max/sorted over set literal/call) across custom_components
and tools/, plus PYTHONHASHSEED stability check.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_unordered_tiebreak.py
Expected: unordered_tiebreak_seams count on baseline; increases under --perturb.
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
import os
import subprocess


def _scan_dir(root: Path, *, inject_perturb: bool = False) -> tuple[int, list[str]]:
    hits: list[str] = []
    files = 0
    for py in sorted(root.rglob("*.py")):
        if "__pycache__" in py.parts or "selftest" in py.name:
            continue
        files += 1
        src = py.read_text(encoding="utf-8", errors="replace")
        if inject_perturb and files == 1:
            src += '\n_d14_p = next(iter({"alpha", "beta"}))\n'
        try:
            tree = ast.parse(src, str(py))
        except SyntaxError:
            continue
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call):
                continue
            fn = ast.unparse(n.func)
            if fn == "next" and n.args and isinstance(n.args[0], ast.Call) and ast.unparse(n.args[0].func) == "iter":
                arg = n.args[0].args[0] if n.args[0].args else None
                if isinstance(arg, ast.Set):
                    hits.append(f"{py.as_posix()}:{n.lineno} next(iter({{set}}))")
                elif isinstance(arg, ast.Call) and ast.unparse(arg.func) == "set":
                    hits.append(f"{py.as_posix()}:{n.lineno} next(iter(set(...)))")
            elif fn in ("min", "max") and n.args:
                if isinstance(n.args[0], ast.Set):
                    hits.append(f"{py.as_posix()}:{n.lineno} {fn}({{set}})")
            elif fn == "list" and n.args and isinstance(n.args[0], ast.Set):
                hits.append(f"{py.as_posix()}:{n.lineno} list({{set}})")
    return files, hits


def _hashseed_probe(*, perturb: bool) -> bool:
    code = (
        "s = {'alpha_1', 'beta_2', 'gamma_3', 'delta_4'}\n"
        "print(next(iter(s)) if %r else sorted(s)[0])\n" % perturb
    )
    vals = set()
    for seed in ("1", "42", "999", "1337", "2026"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        out = subprocess.check_output([sys.executable, "-c", code], env=env, text=True).strip()
        vals.add(out)
    return len(vals) > 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Inject unordered set tie-break in memory and PYTHONHASHSEED probe")
    ap.add_argument("--clean", action="store_true", help="Run clean sorted control")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        nondet = _hashseed_probe(perturb=args.perturb)
        m = meter.finish()
        _common.emit_results([
            ("files_scanned", 1, "count"),
            ("unordered_tiebreak_seams", int(nondet), "count"),
            ("hashseed_nondeterministic", int(nondet), "count"),
        ], m)
        return 0

    f1, h1 = _scan_dir(Path("custom_components/heatpump_optimizer"), inject_perturb=args.perturb)
    f2, h2 = _scan_dir(Path("tools/audit"))
    for h in h1 + h2:
        print(f"SEAM {h}")
    nondet = _hashseed_probe(perturb=args.perturb)

    m = meter.finish()
    _common.emit_results([
        ("files_scanned", f1 + f2, "count"),
        ("unordered_tiebreak_seams", len(h1) + len(h2), "count"),
        ("hashseed_nondeterministic", int(nondet), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
