"""Reviewer's: write fourteen survivors combined (N16 edits the line N26 does and is left out) into the tree given."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mut2; A=mut2.mut.M; import mut3; B=mut3.mut.M
p=pathlib.Path(sys.argv[1])/"tests/structure.py"; s=p.read_text(); ids=("N10","N18","N19","N20","N21","N23","N24","N25","N26","N31")
for n,a,b in A+B:
    if n.split()[0] in ids:
        assert a in s, n; s=s.replace(a,b,1); print("applied",n)
for d in ("asynccontextmanager","cache","contextmanager","singledispatch"):
    a=f'"{d}",'; i=s.index("MARKING_DECORATORS = "); assert a in s[i:i+300]; s=s[:i]+s[i:].replace(a,f'"zz_{d}",',1); print("applied D-"+d)
p.write_text(s)
