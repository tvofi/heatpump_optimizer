"""Run the freeze section of tests/entities.py (45667-46013) over a mutated guard. argv: wt guard_text_file"""
import sys, json, re
from pathlib import Path
wt, guard = Path(sys.argv[1]), sys.argv[2]
lines = (wt / "tests/entities.py").read_text().splitlines(keepends=True)
sec = "".join(lines[45666:46165])
sec = sec.replace('_FFZ_ROOT / "dev" / "audit" / "harnesses" / "features_freeze.py"', repr(guard))
class _R:
    def __init__(s): s.res = []
    def check(s, name, cond, detail=""):
        s.res.append((name, bool(cond))); print(("ok   " if cond else "FAIL ") + name[:110])
R = _R()
g = {"__file__": str(wt / "tests/entities.py"), "R": R, "Path": Path, "json": json, "__name__": "sec"}
sys.path[:0] = [str(wt / "tests"), str(wt / "tests/hastub"), str(wt / "custom_components")]
exec(compile(sec, "entities_ffz_section", "exec"), g)
print(f"RESULT checks={len(R.res)} fail={sum(not c for _, c in R.res)}")
