import sys, json, os, io, contextlib, tempfile, subprocess, pathlib
from pathlib import Path
wt = sys.argv[1]
sys.path[:0] = [os.path.join(wt, "tests")]
os.chdir(wt)
src = Path(wt, "tests/entities.py").read_text()
a = src.index("# #3885 carry 2:")
b = src.index('R.section("The tests/features.py freeze')
block = src[a:b]
class _R:
    def __init__(s): s.n = 0; s.fail = []
    def check(s, name, ok, detail=""):
        s.n += 1
        if not ok: s.fail.append(name); print("FAIL", name, "|", detail)
        else: print("ok  ", name)
R = _R()
from throwaway_git import throwaway_git_init
import env_drift as _env_drift, closure as _closure
g = dict(R=R, json=json, sys=sys, Path=Path, _tempfile=tempfile, _subprocess=subprocess,
         _d7_contextlib=contextlib, _d7_io=io, throwaway_git_init=throwaway_git_init,
         _env_drift=_env_drift, _closure=_closure)
exec(compile(block, "block", "exec"), g)
print(f"{R.n - len(R.fail)}/{R.n} PASS")
sys.exit(1 if R.fail else 0)
