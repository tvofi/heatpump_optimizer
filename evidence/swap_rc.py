import sys
from pathlib import Path
sys.path.insert(0, "tools/audit/seat")
import churn_guard_selftest as st
orig = Path("tools/audit/seat/churn_guard.py").read_text()
a = 'attr[path] = rc == 0 and o.rstrip("\\r\\n")'
b = 'attr[path] = rc == 1 and o.rstrip("\\r\\n")'
n = orig.count(a)
print("site", n)
p = Path("ev/copies/const_swap_rc.py")
p.write_text(orig.replace(a, b, 1))
cg = st.load(p, "cg_swap")
fails = [name for name, ok in st.self_test_reads(cg).items() if not ok]
print("CONST_SWAP rc 0 to 1:", "KILLED" if fails else "SURVIVED", fails)
