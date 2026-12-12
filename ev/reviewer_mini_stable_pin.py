# Reviewer-built mini driver: runs tests/entities.py's new stable-pin check block verbatim
# (lines from "_tr_spec =" to the closing ")" of its R.check) against the tree in cwd.
import sys, subprocess, pathlib, importlib.util as _cig_util
src = pathlib.Path("tests/entities.py").read_text().splitlines()
s = next(i for i,l in enumerate(src) if l.startswith("_tr_spec = "))
e = next(i for i in range(s, len(src)) if src[i] == ")" )
block = "\n".join(src[s:e+1])
_NHA_ACTION = pathlib.Path(".github/actions/nightly-ha/action.yml").read_text()
_NHA_STEPS = _NHA_ACTION.split("\n  steps:\n", 1)[-1].split("\n    - ")
class _R:
    ok = True
    def check(self, name, cond, detail=""):
        print(("ok   " if cond else "FAIL ") + name + " :: " + str(detail)); self.ok &= bool(cond)
R = _R()
exec(compile(block, "entities-block", "exec"))
sys.exit(0 if R.ok else 1)
