#!/usr/bin/env python3
"""Enumerator for class N-orphan-doc (#3792).

Checks that every reader document (``docs/*.md`` and ``docs/*.html``) is linked
from at least one other document in the reader set (``README.md`` and
``docs/*.md|html``). ``README.md`` and ``docs/index.html`` (the Pages root) are
entry points; a ``# Moved:`` redirect stub (``docs/ecl110.md``) is accepted only
when it carries a valid relative link to another existing reader document.

Usage:
  python3 tools/audit/classes/n_orphan_doc.py [--root DIR] [--null | --perturb | --controls]
"""
from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY_POINTS = {"README.md", "docs/index.html"}
LINK_RE = re.compile(r'\]\(([^)#?\s]+)|href="([^"#?\s]+)|src="([^"#?\s]+)')


def _resolved_targets(root: Path, doc: Path, reader: set[str]) -> set[str]:
    out: set[str] = set()
    root_res = root.resolve()
    text = doc.read_text(encoding="utf-8", errors="replace")
    for m in LINK_RE.finditer(text):
        t = next(g for g in m.groups() if g)
        if t.startswith(("http://", "https://", "mailto:")):
            if "/blob/" in t:
                parts = t.split("/blob/", 1)[1].split("/", 1)
                if len(parts) == 2:
                    t = parts[1]
                    cand = (root_res / t).resolve()
                else:
                    continue
            else:
                continue
        else:
            cand = (doc.parent / t).resolve()
        try:
            rel = cand.relative_to(root_res).as_posix()
        except ValueError:
            continue
        if rel in reader and rel != doc.relative_to(root).as_posix():
            out.add(rel)
    return out


def _is_valid_redirect_stub(root: Path, doc: Path, reader: set[str]) -> bool:
    lines = doc.read_text(encoding="utf-8", errors="replace").splitlines()
    return bool(lines) and lines[0].startswith("# Moved:") and bool(_resolved_targets(root, doc, reader))


def scan(root: Path) -> list[str]:
    docs_dir = root / "docs"
    files = []
    if (root / "README.md").is_file():
        files.append(root / "README.md")
    if docs_dir.is_dir():
        files.extend(sorted(p for p in docs_dir.iterdir() if p.is_file() and p.suffix in (".md", ".html")))
    reader = {p.relative_to(root).as_posix() for p in files}
    inbound: dict[str, set[str]] = {r: set() for r in reader}
    for p in files:
        src = p.relative_to(root).as_posix()
        for tgt in _resolved_targets(root, p, reader):
            inbound[tgt].add(src)
    seams: list[str] = []
    for rel in sorted(reader):
        if rel in ENTRY_POINTS or inbound[rel]:
            continue
        if _is_valid_redirect_stub(root, root / rel, reader):
            continue
        seams.append(rel)
    return seams


def _fixture(perturb: bool) -> Path:
    d = Path(tempfile.mkdtemp(prefix="orphan-doc-"))
    (d / "docs").mkdir(parents=True)
    (d / "README.md").write_text("# Home\n\nSee [A](docs/a.md).\n", encoding="utf-8")
    (d / "docs/a.md").write_text("# A\n", encoding="utf-8")
    if perturb:
        (d / "docs/b.md").write_text("# B\n", encoding="utf-8")
    return d


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(HERE))
        import ratchet
        return ratchet.main(["--controls", "N-orphan-doc"])
    if "--null" in argv or "--perturb" in argv:
        root = _fixture("--perturb" in argv)
    else:
        root = Path(argv[argv.index("--root") + 1] if "--root" in argv else ".").resolve()
    seams = scan(root)
    for s in seams:
        print(f"SEAM {s}")
    print(f"RESULT orphan_doc={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
