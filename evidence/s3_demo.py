import sys; sys.path.insert(0, "tests"); import case_select as C
src = '''import sys
from tests import harness as R
R.section("a binds K")
K = 3
R.section("lam reads K through a default")
f = lambda v=K: v
R.check("lam", f() == 3)
sys.exit(R.close("X"))
'''
_, _, spans, _ = C.split(src)
header, _, spans, _ = C.split(src)
print({k: sorted(v) for k, v in C.static_needs(spans, header, {}).items()})
