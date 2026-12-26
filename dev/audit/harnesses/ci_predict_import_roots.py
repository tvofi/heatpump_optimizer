#!/usr/bin/env python3
"""Every import edge `tools/pr/ci_predict.py`'s `imported_paths` resolves, at a ref and at this tree.

    python3 -I dev/audit/harnesses/ci_predict_import_roots.py [--base REF] [--quiet]

The corpus is every tracked `.py` file of this checkout, its whole source
(imports at every level), resolved against the tracked set by the base ref's
copy of ci_predict.py (`git show REF:tools/pr/ci_predict.py`, default
origin/main) and by this tree's. One line per edge only one copy draws:
`GAINED <file> -> <target>` or `LOST <file> -> <target>`, then

  RESULT files=<parsed> gained=<edges> lost=<edges> pkg_gained=<gained edges from a
         package directory> stdlib_gained=<gained targets named like a stdlib module>

R11-PREDICT-RESIDUE searches the importer's own directory after SEARCH and
never for a directory holding a tracked `__init__.py`: a script's own
directory is on sys.path, a package's is not. With --base 0f18cf2491, at
eab0b617ea: files=2274 gained=643 lost=0 pkg_gained=0 stdlib_gained=0. `lost=0` is
the claim that no edge SEARCH resolved moved; the two package numbers are
the claim that no edge was drawn where Python would import the standard
library instead. `--quiet` prints the RESULT line alone.

Perturbation: with the own directory searched first and for a package too
(the first cut of the change, 381bea65f9), the same run read gained=705
lost=2 pkg_gained=60 stdlib_gained=60. That is 60 package modules' `from datetime import` drawn to the
integration's datetime.py, and two harnesses' `tests/` edges moved to a
sibling.
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                               text=True, check=True).stdout.strip())
    src = subprocess.run(["git", "show", f"{a.base}:tools/pr/ci_predict.py"], cwd=root,
                         capture_output=True, text=True, check=True).stdout
    with tempfile.TemporaryDirectory() as td:
        bpath = Path(td) / "ci_predict_base.py"
        bpath.write_text(src)
        base = load(bpath, "ci_predict_base")
    head = load(root / "tools" / "pr" / "ci_predict.py", "ci_predict_head")
    tracked = set(subprocess.run(["git", "ls-files"], cwd=root, capture_output=True,
                                 text=True, check=True).stdout.split())
    stdlib = set(sys.stdlib_module_names)
    files = gained = lost = pkg = std = 0
    for f in sorted(t for t in tracked if t.endswith(".py")):
        try:
            text = (root / f).read_text()
        except (OSError, UnicodeDecodeError):
            continue
        files += 1
        eb, eh = base.imported_paths(text, f, tracked), head.imported_paths(text, f, tracked)
        d = str(Path(f).parent)
        for x in sorted(eh - eb):
            gained += 1
            pkg += f"{d}/__init__.py" in tracked
            p = Path(x)
            std += (p.parent.name if p.name == "__init__.py" else p.stem) in stdlib
            if not a.quiet:
                print(f"GAINED {f} -> {x}")
        for x in sorted(eb - eh):
            lost += 1
            if not a.quiet:
                print(f"LOST {f} -> {x}")
    print(f"RESULT files={files} gained={gained} lost={lost} pkg_gained={pkg} stdlib_gained={std}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
