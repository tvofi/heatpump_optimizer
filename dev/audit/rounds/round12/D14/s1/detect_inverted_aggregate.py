#!/usr/bin/env python3
"""D14-s1 detector for N-inverted-aggregate.

Metric: count of peak/highest/worst functions taking min/nsmallest or
min/lowest/cheapest functions taking max/nlargest without documented clamping.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_inverted_aggregate.py
Expected: inverted_agg_seams count on baseline; increases under --perturb.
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
import re


def _scan_source(src: str, label: str) -> list[str]:
    tree = ast.parse(src, label)
    hits: list[str] = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        lname = fn.name.lower()
        # Check heapq.nsmallest vs nlargest in peak/top/highest vs low/bottom/cheapest functions.
        is_max_fn = bool(re.search(r"(^|_)(peak|peaks|highest|top_k|largest|biggest)($|_)", lname))
        is_min_fn = bool(re.search(r"(^|_)(trough|lowest|smallest|cheapest|bottom_k)($|_)", lname))
        if not (is_max_fn or is_min_fn):
            continue
        def _iter_own(node: ast.AST):
            for ch in ast.iter_child_nodes(node):
                if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    continue
                yield ch
                yield from _iter_own(ch)

        for n in _iter_own(fn):
            if isinstance(n, ast.Call):
                call_txt = ast.unparse(n.func)
                if is_max_fn and call_txt.endswith("nsmallest"):
                    hits.append(f"{label}:{n.lineno} {fn.name} calls {call_txt}")
                elif is_min_fn and call_txt.endswith("nlargest"):
                    hits.append(f"{label}:{n.lineno} {fn.name} calls {call_txt}")
            if isinstance(n, ast.Return) and isinstance(n.value, ast.Call):
                rt = ast.unparse(n.value.func)
                if is_max_fn and rt in ("min", "np.min", "np.nanmin"):
                    hits.append(f"{label}:{n.lineno} {fn.name} returns {rt}(...)")
                elif is_min_fn and rt in ("max", "np.max", "np.nanmax"):
                    hits.append(f"{label}:{n.lineno} {fn.name} returns {rt}(...)")
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Inject an inverted peak aggregate in memory")
    ap.add_argument("--clean", action="store_true", help="Scan synthetic clean snippet")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        src = "def highest_peak(xs):\n    return max(xs)\n"
        if args.perturb:
            src = "def highest_peak(xs):\n    return min(xs)\n"
        hits = _scan_source(src, "clean.py")
        m = meter.finish()
        _common.emit_results([("files_scanned", 1, "count"), ("inverted_agg_seams", len(hits), "count")], m)
        return 0

    pkg = Path("custom_components/heatpump_optimizer")
    all_hits: list[str] = []
    files = 0
    for py in sorted(pkg.glob("*.py")):
        files += 1
        src = py.read_text(encoding="utf-8")
        if args.perturb and py.name == "tariff.py":
            src += "\ndef _d14_peak_probe(xs):\n    return min(xs)\n"
        all_hits.extend(_scan_source(src, py.as_posix()))

    # Also test tariff.PeakTracker.threshold_kw directly with 5 distinct peaks to verify descending order.
    from datetime import datetime, timedelta, timezone
    from custom_components.heatpump_optimizer import tariff
    cap = tariff.CapacityTariff(enabled=True, price_per_kw=50.0, peaks_averaged=3)
    pt = tariff.PeakTracker()
    base = datetime(2026, 1, 10, 0, 30, tzinfo=timezone.utc)
    for d, kw in enumerate([2.0, 8.0, 4.0, 10.0, 6.0]):
        pt.observe(base + timedelta(days=d), kw, cap)
        pt.observe(base + timedelta(days=d, hours=1), 1.0, cap)
    top3_bad = int(sorted(pt.peaks, reverse=True)[:3] != [10.0, 8.0, 6.0])
    print(f"PROBE tariff.PeakTracker peaks={pt.peaks[:5]} top3_bad={top3_bad}")

    for h in all_hits:
        print(f"SEAM {h}")

    m = meter.finish()
    _common.emit_results([
        ("files_scanned", files, "count"),
        ("inverted_agg_seams", len(all_hits) + top3_bad, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
