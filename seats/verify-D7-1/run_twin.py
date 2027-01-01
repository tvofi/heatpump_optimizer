#!/usr/bin/env python3
"""V1 runner: a twin harness unmodified, with package files that are not UTF-8 Python left out of Path.rglob.
Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/run_twin.py <harness.py>
The harness crashes as shipped on such a file; nothing on disk is changed."""
import pathlib, runpy, sys
_r = pathlib.Path.rglob
def rglob(self, pat, **k):
    for p in _r(self, pat, **k):
        try:
            if p.suffix == ".py": p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            print("  LEFT OUT (not UTF-8):", p); continue
        yield p
pathlib.Path.rglob = rglob
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
