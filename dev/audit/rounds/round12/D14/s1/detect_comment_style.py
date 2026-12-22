#!/usr/bin/env python3
"""D14-s1 detector for N-comment-style (D5 readability C5: sentences > 40 words).

Metric: count of comment/docstring sentences exceeding 40 words in
custom_components/heatpump_optimizer/*.py (optionally filtered by --w-file).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_comment_style.py
Expected: long_sentences count on baseline; increases under --perturb.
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


def _long_sentences(text: str, limit: int = 40) -> int:
    cnt = 0
    for sent in re.split(r"(?<=[.!?])\s+|\n\s*\n", text):
        words = re.findall(r"\b\w+\b", sent)
        if len(words) > limit:
            cnt += 1
    return cnt


def _scan_file(py: Path, *, inject_long: bool = False) -> tuple[int, int]:
    src = py.read_text(encoding="utf-8")
    if inject_long:
        src += "\n# " + " ".join(["word"] * 45) + ".\n"
    comments: list[str] = []
    cur: list[str] = []
    for line in src.splitlines():
        st = line.lstrip()
        if st.startswith("#"):
            cur.append(st.lstrip("#").strip())
        else:
            if cur:
                comments.append(" ".join(cur))
                cur = []
    if cur:
        comments.append(" ".join(cur))
    total = sum(_long_sentences(c) for c in comments)
    try:
        tree = ast.parse(src, str(py))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                doc = ast.get_docstring(node, clean=True)
                if doc:
                    total += _long_sentences(doc)
    except SyntaxError:
        pass
    return len(comments), total


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Inject a 45-word comment sentence in memory")
    ap.add_argument("--clean", action="store_true", help="Check a short synthetic comment")
    ap.add_argument("--w-file", help="Optional W.txt path")
    args = ap.parse_args()

    meter = _common.Meter()
    w_set = _common.load_w_set(args.w_file)
    if args.clean:
        txt = "Short clear comment explaining why."
        if args.perturb:
            txt = " ".join(["word"] * 45) + "."
        m = meter.finish()
        _common.emit_results([("files_scanned", 1, "count"), ("long_sentences", _long_sentences(txt), "count")], m)
        return 0

    files = sorted(Path("custom_components/heatpump_optimizer").glob("*.py"))
    total_long = 0
    in_w_long = 0
    in_w_files = 0
    top: list[tuple[int, str]] = []
    for idx, py in enumerate(files):
        _, n_long = _scan_file(py, inject_long=(args.perturb and idx == 0))
        total_long += n_long
        rel = py.as_posix()
        if w_set is None or rel in w_set:
            in_w_long += n_long
            in_w_files += 1
        if n_long > 0:
            top.append((n_long, rel))
    for cnt, rel in sorted(top, reverse=True)[:10]:
        tag = ("IN_W" if (w_set is not None and rel in w_set) else "OUTSIDE_W") if w_set is not None else "ALL"
        print(f"LONG {tag} {rel} sentences_over_40w={cnt}")

    m = meter.finish()
    metrics = [
        ("files_scanned", len(files), "count"),
        ("files_with_long_sentences", len(top), "count"),
        ("long_sentences", total_long, "count"),
    ]
    if w_set is not None:
        metrics.append(("in_w_files_scanned", in_w_files, "count"))
        metrics.append(("in_w_long_sentences", in_w_long, "count"))
    _common.emit_results(metrics, m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
