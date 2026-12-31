"""Slice the HA section of tests/entities.py with the helpers it uses -> a standalone script."""
import ast,sys,builtins
src=open("tests/entities.py").read(); tree=ast.parse(src); L=src.splitlines()
a=next(i for i,l in enumerate(L) if l.startswith("# --- HA typing-lock bumper")); b=next(i for i in range(a,len(L)) if l_.startswith("# 5. Generated PR body") for l_ in [L[i]]) if False else next(i for i in range(a,len(L)) if L[i].startswith("# 5. Generated PR body"))
sec="\n".join(L[a:b]); defs={}
for n in tree.body:
    if n.lineno>a: break
    names=[]
    if isinstance(n,(ast.FunctionDef,ast.ClassDef)): names=[n.name]
    elif isinstance(n,ast.Assign): names=[x.id for t in n.targets for x in ast.walk(t) if isinstance(x,ast.Name)]
    elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): names=[n.target.id]
    elif isinstance(n,(ast.Import,ast.ImportFrom)): names=[(x.asname or x.name.split(".")[0]) for x in n.names]
    for x in names: defs[x]=n
def used(t): return {x.id for x in ast.walk(t) if isinstance(x,ast.Name)}
need=set(); st=list(used(ast.parse(sec)))
while st:
    x=st.pop()
    if x in defs and x!="R" and defs[x] not in need: need.add(defs[x]); st+=used(defs[x])
out=["import sys\nfrom pathlib import Path","class R:\n    n=0;bad=[]\n    @staticmethod\n    def section(*a): pass\n    @staticmethod\n    def check(name,ok,detail=''):\n        R.n+=1\n        if not ok: R.bad.append(name)"]
fut=[ast.get_source_segment(src,n) for n in sorted(need,key=lambda n:n.lineno)]
f=[x for x in fut if "__future__" in x]; out=f+out+[x for x in fut if x not in f]
open("tests/_ha.py","w").write("\n".join(out)+"\n"+sec+"\nprint('checks',R.n,'failed',len(R.bad)); [print('  RED',x[:110]) for x in R.bad]; sys.exit(bool(R.bad))\n")
print(len(need),"helpers")
