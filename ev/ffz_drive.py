"""Reviewer's driver: execs tests/entities.py's freeze section (section start to the budget_raise_gate import) with a stub R."""
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
src = (root / "tests/entities.py").read_text()
a = src.index('R.section("The tests/features.py freeze')
b = src.index('sys.path.insert(0, str(_FFZ_ROOT / "tools" / "policy"))', a)
sec = src[a:b].replace("Path(__file__).resolve().parents[1]", "ROOT")
class _R:
    ok = fail = 0
    def section(self, n): pass
    def check(self, name, cond, detail=""):
        if cond: _R.ok += 1
        else:
            _R.fail += 1; print("  FAIL", name[:110], "|", str(detail)[:300])
R = _R()
g = {"R": R, "json": json, "Path": Path, "sys": sys, "ROOT": root, "__name__": "drv"}
exec(compile(sec, "freeze_section", "exec"), g)
print(f"RESULT ok={_R.ok} fail={_R.fail}")
