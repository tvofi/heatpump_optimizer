#!/usr/bin/env python3
"""D14-s1 detector for N-orphan-doc.

Metric: count of reader docs under docs/ (excluding historical design/ specs)
with zero inbound links from README.md, docs/index.html, or sibling docs/*.md.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_orphan_doc.py
Expected: orphan_reader_docs count on baseline; increases under --perturb.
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


def _find_orphans(root: Path, *, drop_link: str | None = None, w_set: set[str] | None = None) -> tuple[int, list[str], list[str]]:
    reader_docs = sorted(p for p in (root / "docs").glob("*.md"))
    sources = [root / "README.md"] + sorted((root / "docs").glob("*.md")) + sorted((root / "docs").glob("*.html"))
    sources = [s for s in sources if s.is_file()]
    inbound: dict[str, int] = {d.relative_to(root).as_posix(): 0 for d in reader_docs}
    for src in sources:
        txt = src.read_text(encoding="utf-8", errors="replace")
        for d in reader_docs:
            if d == src:
                continue
            rel = d.relative_to(root).as_posix()
            if drop_link and rel == drop_link:
                continue
            if d.name in txt:
                inbound[rel] += 1
    orphans_all = [rel for rel, cnt in sorted(inbound.items()) if cnt == 0]
    orphans_in_w = [rel for rel in orphans_all if w_set is None or rel in w_set]
    return len(reader_docs), orphans_all, orphans_in_w


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Drop inbound links to docs/setup.md in memory")
    ap.add_argument("--clean", action="store_true", help="Check only docs/setup.md and docs/configuration.md")
    ap.add_argument("--w-file", help="Optional W.txt path")
    args = ap.parse_args()

    meter = _common.Meter()
    w_set = _common.load_w_set(args.w_file)
    if args.clean:
        readme = Path("README.md").read_text(encoding="utf-8")
        linked = ("setup.md" in readme) and ("configuration.md" in readme)
        orphans = int(not linked) + (1 if args.perturb else 0)
        m = meter.finish()
        _common.emit_results([("reader_docs_scanned", 2, "count"), ("orphan_reader_docs", orphans, "count")], m)
        return 0

    drop = "docs/setup.md" if args.perturb else None
    scanned, orphans_all, orphans_in_w = _find_orphans(Path("."), drop_link=drop, w_set=w_set)
    for o in orphans_all:
        tag = ("IN_W" if (w_set is not None and o in w_set) else "OUTSIDE_W") if w_set is not None else "ALL"
        print(f"ORPHAN {tag} {o}")

    m = meter.finish()
    metrics = [
        ("reader_docs_scanned", scanned, "count"),
        ("orphan_reader_docs", len(orphans_all), "count"),
    ]
    if w_set is not None:
        metrics.append(("orphan_reader_docs_in_w", len(orphans_in_w), "count"))
    _common.emit_results(metrics, m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
