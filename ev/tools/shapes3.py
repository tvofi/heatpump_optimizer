"""Reviewer's: head's answer on the shapes no arm drives, and on their dead controls."""
import sys, ast, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mut; from mut import load
st=load(mut.SRC)
def cen(s):
    t=[(st.PACKAGE_DIR/"sensor.py",ast.parse(s))]; p=st.Package(t)
    r=st.live_census(t,p,st.ReceiverTypes(p),ha_loaded=frozenset({"sensor"})); return {k:[x[2] for x in r[i]] for i,k in ((1,"meth"),(3,"cc"),(4,"nested"))}
H="def async_setup_entry(x):\n    def n(): return 1\n"
for k,want,s in [("lambda keyword default","live",H+"    return lambda *, v=n: v\n"),("dict comprehension key","live",H+"    return {n(): 1 for v in x}\n"),("dict comprehension value","live",H+"    return {v: n() for v in x}\n"),
 ("dead async nested def","dead n","def async_setup_entry(x):\n    async def n(): return 1\n"),
 ("async method bound in the body","live","class K:\n    async def _g(self): return 1\n    q = property(_g)\ndef async_setup_entry(): return K().q\n"),
 ("no load","dead n",H)]: print(f"{k:34} want {want:8} head {cen(s)}")
