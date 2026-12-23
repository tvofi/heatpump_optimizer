"""Reviewer's: does each surviving round-2 mutant change an answer, and is the changed answer reachable by a legal shape?"""
import sys, ast, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mut, mut2
def cen(st, s):
    t=[(st.PACKAGE_DIR/"sensor.py",ast.parse(s))]; p=st.Package(t)
    r=st.live_census(t,p,st.ReceiverTypes(p),ha_loaded=frozenset({"sensor"})); return [sorted(x[2] for x in r[i]) for i in (0,1,3,4)]
H="def async_setup_entry(x, reg):\n"
S={"N10":H+"    @functools.wraps(x)\n    def n(): return 1\n",
"N16":"class K:\n    _A: int\n    v = _A\ndef async_setup_entry(): return K().v\n",
"N18":"class K:\n    _T = int\n    def __init__(self, v: _T): self.x = v\ndef async_setup_entry(): return K(1)\n",
"N19":"class K:\n    _T = int\n    def __call__(self) -> _T: return 1\ndef async_setup_entry(): return K()\n",
"N20":"class K:\n    _T = int\n    def __init__(self, v: '_T'): self.x = v\ndef async_setup_entry(): return K(1)\n",
"N21":"def n(): pass\n"+H+"    def n(): return 1\n    def m():\n        global n\n        return n()\n    return m()\n"}
if __name__ != "__main__": S={}
h=mut.load(mut.SRC)
for k,s in S.items():
    a=next(m for m in mut2.mut.M if m[0].startswith(k+" ")); assert mut.SRC.count(a[1])>=1
    m=mut.load(mut.SRC.replace(a[1],a[2],1)); x,y=cen(h,s),cen(m,s)
    print(f"{a[0]:46} head={x} mutant={y} {'DIFFERS' if x!=y else 'same'}", flush=True)
