"""The _bootstrap check of tests/features.py alone. Run from a tree root; the arms differ in PYTHONPATH only."""
import re,sys; sys.path.insert(0,"tests")
import harness
from pathlib import Path as _Path
from heatpump_optimizer import process_worker as _pw505
s=open("tests/features.py").read()
i=s.index("_pw505_here = _Path("); j=s.index("sys.path[:] = _pw505_saved_path",i)
exec(s[i:j]); print("check", "PASS" if _pw505_boot_ok else "FAIL", "copies of parent before:", _pw505_saved_path.count(_pw505_parent))
