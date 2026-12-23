"""Reviewer's: the second set's survivors, each on one legal shape, head against mutant."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from equiv import cen, H
import mut, mut3
h=mut.load(mut.SRC); K="def async_setup_entry(): return K(1)\n"; N="    def n(): return 1\n"
S={"N23":"def d(v): return lambda f: f\nclass K:\n    _A = 1\n    @d(_A)\n    def __init__(self, v): pass\n"+K,
"N24":"class K:\n    _T = int\n    def __init__(self, v: '_T'): self.x = v\n"+K,
"N25":"class K:\n    _T = int\n    def __call__(self) -> '_T': return 1\n"+K,
"N26":"class K:\n    _A: int = 1\n    _B = _A + 1\n    def __init__(self, v): self.x = self._B\n"+K,
"N30":H+N+"    return lambda: n()\n",
"N31":H+N+"    return lambda n: n()\n"}
for k,s in S.items():
    a=next(m for m in mut3.mut.M if m[0].startswith(k+" ")); m=mut.load(mut.SRC.replace(a[1],a[2],1)); x,y=cen(h,s),cen(m,s)
    print(f"{a[0]:46} head={x} mutant={y} {'DIFFERS' if x!=y else 'same'}", flush=True)
