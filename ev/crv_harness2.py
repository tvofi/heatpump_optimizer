# Reviewer-built harness (not the finder's): execs tests/entities.py's coverage
# re-validation block (def _coverage_revalidation .. the recorded-budget comment, so the walls.tsv and four-lane checks run)
# against the tree in cwd, with a minimal R shim. Prints PASS/FAIL per check.
import os as _os, subprocess as _subprocess, tempfile as _tempfile, sys
from pathlib import Path
src = Path("tests/entities.py").read_text()
a = src.index("def _coverage_revalidation(")
b = src.index("# The recorded budget is the every-script", a)
class _R:
    fails = 0
    def check(self, name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  [" + detail + "]"))
        if not ok: self.fails += 1
R = _R()
exec(compile(src[a:b], "entities-slice", "exec"), {"R": R, "_os": _os, "_subprocess": _subprocess,
     "_tempfile": _tempfile, "Path": Path, "__name__": "x"})
print(f"SLICE CHECKS FAILED: {R.fails}")
sys.exit(1 if R.fails else 0)
