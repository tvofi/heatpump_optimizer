#!/usr/bin/env python3
"""D14-s1 detector for N-duplicated-rule.

Metric: count of structurally identical non-trivial helper functions (>= 4 AST
statements, ignoring docstrings/names) duplicated across multiple modules in
custom_components/heatpump_optimizer/.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_duplicated_rule.py
Expected: duplicate_rule_clusters count on baseline; increases under --perturb.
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
import hashlib


def _norm_body(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> str | None:
    body = list(fn.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
        body = body[1:]
    if len(body) < 4:
        return None
    parts = [ast.dump(stmt, include_attributes=False) for stmt in body]
    blob = f"argc={len(fn.args.args)}|" + ";".join(parts)
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:16]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Inject a cloned 4-statement helper into two files in memory")
    ap.add_argument("--clean", action="store_true", help="Scan synthetic distinct functions")
    args = ap.parse_args()

    meter = _common.Meter()
    clone_src = (
        "\ndef _d14_clone(a, b):\n"
        "    x = a + b\n"
        "    if x < 0:\n"
        "        return 0\n"
        "    y = x * 2\n"
        "    return y\n"
    )
    if args.clean:
        srcs = [("a.py", clone_src), ("b.py", clone_src if args.perturb else "\ndef other(x):\n    return x\n")]
        seen: dict[str, list[str]] = {}
        for nm, sc in srcs:
            for n in ast.parse(sc).body:
                if isinstance(n, ast.FunctionDef):
                    h = _norm_body(n)
                    if h:
                        seen.setdefault(h, []).append(f"{nm}:{n.name}")
        dups = sum(1 for v in seen.values() if len({x.split(':')[0] for x in v}) > 1)
        m = meter.finish()
        _common.emit_results([("functions_hashed", sum(len(v) for v in seen.values()), "count"), ("duplicate_rule_clusters", dups, "count")], m)
        return 0

    pkg = Path("custom_components/heatpump_optimizer")
    seen = {}
    files = sorted(pkg.glob("*.py"))
    for idx, py in enumerate(files):
        src = py.read_text(encoding="utf-8")
        if args.perturb and idx in (0, 1):
            src += clone_src
        tree = ast.parse(src, str(py))
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                h = _norm_body(n)
                if h:
                    seen.setdefault(h, []).append(f"{py.as_posix()}:{n.lineno}:{n.name}")

    clusters = [(h, locs) for h, locs in seen.items() if len({l.split(":")[0] for l in locs}) > 1]
    for h, locs in sorted(clusters):
        print(f"DUP {h} {' | '.join(locs[:5])}")

    m = meter.finish()
    _common.emit_results([
        ("files_scanned", len(files), "count"),
        ("functions_hashed", sum(len(v) for v in seen.values()), "count"),
        ("duplicate_rule_clusters", len(clusters), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
