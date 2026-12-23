"""Reviewer's: the two uncovered-line mutants through the whole tests/structure.py, against the null."""
import sys, pathlib, subprocess, re, mut, mut4
from concurrent.futures import ThreadPoolExecutor
R="<HEAD>"; N=lambda o: re.sub(r"\d+\.\d+ ?s","",o)
def one(m):
    s=mut4.S if m[1] is None else mut4.S[:mut4.a]+mut4.F.replace(m[1],m[2])+mut4.S[mut4.b:]
    t=f"<WT>-{m[0].split()[0]}"; subprocess.run(["git","-C",R,"worktree","add","-q","--detach",t,"HEAD"],check=True)
    pathlib.Path(t,"tests/structure.py").write_text(s)
    p=subprocess.run([sys.executable,"tests/structure.py"],cwd=t,capture_output=True,text=True); return m[0],p.returncode,N(p.stdout+p.stderr)
with ThreadPoolExecutor(3) as ex: r=list(ex.map(one,[("null",None,None)]+[m for m in mut4.M if m[0].startswith(("P2c","P5b"))]))
for n,rc,o in r: print(f"rc={rc} {'rows-same' if o==r[0][2] else 'OUTPUT-DIFFERS'} {n}")
