import sys, os, json, re
root = sys.argv[1]
sys.path[:0] = [os.path.join(root, "tests"), os.path.join(root, "tests", "hastub"), os.path.join(root, "tools", "ci")]
os.chdir(root)
import tempfile as _tempfile, subprocess as _subprocess, contextlib as _d7_contextlib, io as _d7_io
from pathlib import Path
from throwaway_git import throwaway_git_init
import env_drift as _env_drift, closure as _closure
class _R:
    n = 0; fails = []
    def check(self, name, ok, detail=""):
        self.n += 1
        if not ok: self.fails.append(name); print("FAIL", name, "|", str(detail)[:300])
        else: print("ok  ", name)
R = _R()
src = Path(root, "tests", "entities.py").read_text()
a = src.index("# #3885 carry 2:"); b = src.index('R.section("The tests/features.py freeze')
exec(compile(src[a:b], "block", "exec"))
print(f"RESULT {R.n - len(R.fails)}/{R.n} PASS")
sys.exit(1 if R.fails else 0)
