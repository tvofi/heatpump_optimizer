"""Reviewer's round-2 probe: neighbours of the four repaired shapes, one arm each. L = should read live, D = dead."""
import sys, ast, pathlib
R=pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/"tests")); import structure as st
def cen(s):
    t=[(st.PACKAGE_DIR/"sensor.py",ast.parse(s))]; p=st.Package(t)
    r=st.live_census(t,p,st.ReceiverTypes(p),ha_loaded=frozenset({"sensor"})); return [sorted(x[2] for x in r[i]) for i in (0,1,3,4)]
H="def async_setup_entry(x, reg):\n"; N="    def n(): return 1\n"
A={
"L nested: match arms":H+"    match x:\n        case 1:\n            def n(): return 1\n        case _:\n            def n(): return 2\n    return n()\n",
"L nested: with body":H+"    with x:\n        def n(): return 1\n    return n()\n",
"L nested: rebound through itself":H+N+"    n = reg(n)\n    return n\n",
"L nested: conditional method of nested class":H+N+"    class K:\n        if x:\n            def m(self): return n()\n    return K()\n",
"L nested: base-class call":H+N+"    class K(n()): pass\n    return K\n",
"L nested: default of sibling":H+N+"    def m(a=n): return a\n    return m()\n",
"L nested: f-string":H+N+"    return f'{n()}'\n",
"L nested: class two deep":H+N+"    class K:\n        class I:\n            def __call__(self): return n()\n    return K\n",
"L nested: comprehension":H+N+"    return [n() for _ in x]\n",
"L nested: name reused by intermediate class":H+N+"    class K:\n        n = 1\n        class I:\n            def __call__(self): return n()\n    return K\n",
"L cconst: comprehension iterable in body":"class K:\n    _A=(1,)\n    _B=[a for a in _A]\n    def __init__(self): self.x=self._B\ndef async_setup_entry(): return K()\n",
"L cconst: f-string in body":"class K:\n    _A=1\n    _B=f'{_A}'\n    def __init__(self): self.x=self._B\ndef async_setup_entry(): return K()\n",
"L cconst: method default":"class K:\n    _A=1\n    def __init__(self, v=_A): self.x=v\ndef async_setup_entry(): return K()\n",
"L cconst: bound under if":"class K:\n    if 1:\n        _A=1\n    _B=_A\n    def __init__(self): self.x=self._B\ndef async_setup_entry(): return K()\n",
"L cconst: read under if":"class K:\n    _A=1\n    if _A:\n        _B=2\n    def __init__(self): self.x=self._B\ndef async_setup_entry(): return K()\n",
"L cconst: tuple bound":"class K:\n    _A,_Z=1,2\n    _B=_A+_Z\n    def __init__(self): self.x=self._B\ndef async_setup_entry(): return K()\n",
"L cconst: decorator argument":"def d(v): return lambda f: f\nclass K:\n    _A=1\n    @d(_A)\n    def __init__(self): pass\ndef async_setup_entry(): return K()\n",
"D nested: two defs, no load":H+"    if x:\n        def n(): return 1\n    else:\n        def n(): return 2\n",
"D nested: mutual":H+"    def n(): return m()\n    def m(): return n()\n",
"D cconst: only rebound":"class K:\n    _A=1\n    _A=2\ndef async_setup_entry(): return K()\n",
"D cconst: read by dead constant":"class K:\n    _A=1\n    _B=_A\ndef async_setup_entry(): return K()\n",
}
for n,s in A.items():
    try: print(f"{n:48} sym/meth/cc/nested = {cen(s)}")
    except Exception as e: print(f"{n:48} ERR {type(e).__name__}: {e}")
