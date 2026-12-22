#!/usr/bin/env python3
"""D14-s1 detector for N-untranslated-splice.

Metric: count of user-facing translation_placeholders or returned error dicts
that splice raw exception text (str(err)/str(exc)) into localized UI surfaces.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_untranslated_splice.py
Expected: splice_seams count on baseline; increases under --perturb.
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


def _scan_py_splices(pkg: Path, *, inject_perturb: bool = False) -> list[str]:
    seams: list[str] = []
    for py in sorted(pkg.glob("*.py")):
        src = py.read_text(encoding="utf-8")
        if inject_perturb and py.name == "services.py":
            src += '\n_d14_p = dict(translation_placeholders={"error": str(err)})\n'
        tree = ast.parse(src, str(py))
        for n in ast.walk(tree):
            # Case 1: translation_placeholders={...: str(err)}
            if isinstance(n, ast.keyword) and n.arg == "translation_placeholders" and isinstance(n.value, ast.Dict):
                for val in n.value.values:
                    if val is None:
                        continue
                    vt = ast.unparse(val)
                    if re.search(r"\bstr\((?:err|exc|error|e|ex)\b", vt):
                        seams.append(f"{py.as_posix()}:{n.lineno} translation_placeholders={vt}")
            # Case 2: returned dict literal {"error": str(err), ...} (e.g. coordinator what-if path)
            if isinstance(n, ast.Return) and isinstance(n.value, ast.Dict):
                for k, v in zip(n.value.keys, n.value.values):
                    if isinstance(k, ast.Constant) and k.value == "error" and v is not None:
                        vt = ast.unparse(v)
                        if re.search(r"\bstr\((?:err|exc|error|e|ex)\b", vt):
                            seams.append(f"{py.as_posix()}:{n.lineno} return {{'error': {vt}}}")
    return seams


def _scan_card_splices(card_path: Path) -> list[str]:
    if not card_path.is_file():
        return []
    txt = card_path.read_text(encoding="utf-8")
    seams: list[str] = []
    for m in re.finditer(r'L\("(errors\.[^"]+)"\s*,\s*\{([^}]+)\}', txt):
        key, body = m.group(1), m.group(2)
        if "serviceFailureText" in body or ".error" in body or "err.message" in body:
            ln = txt.count("\n", 0, m.start()) + 1
            seams.append(f"{card_path.as_posix()}:{ln} L('{key}', {{{body.strip()[:60]}}})")
    return seams


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Inject a raw str(err) placeholder splice in memory")
    ap.add_argument("--clean", action="store_true", help="Scan a clean synthetic snippet")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        src = 'raise ServiceValidationError("x", translation_placeholders={"entry_id": eid})\n'
        if args.perturb:
            src += 'raise ServiceValidationError("x", translation_placeholders={"error": str(err)})\n'
        tree = ast.parse(src)
        hits = sum(
            1 for n in ast.walk(tree)
            if isinstance(n, ast.keyword) and n.arg == "translation_placeholders" and "str(err)" in ast.unparse(n.value)
        )
        m = meter.finish()
        _common.emit_results([("py_splice_seams", hits, "count"), ("card_splice_seams", 0, "count"), ("total_splice_seams", hits, "count")], m)
        return 0

    py_seams = _scan_py_splices(Path("custom_components/heatpump_optimizer"), inject_perturb=args.perturb)
    card_seams = _scan_card_splices(Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"))
    for s in py_seams:
        print(f"PY_SEAM {s}")
    for s in card_seams:
        print(f"CARD_SEAM {s}")

    # Note: verify whether card's WhatIfPanel ignores first.error (commented #3798) or splices serviceFailureText.
    m = meter.finish()
    _common.emit_results([
        ("py_splice_seams", len(py_seams), "count"),
        ("card_splice_seams", len(card_seams), "count"),
        ("total_splice_seams", len(py_seams) + len(card_seams), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
