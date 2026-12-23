"""Reviewer's: each surviving round-2 mutant written into its own copy of the tree and the whole tests/structure.py run there."""
import sys, pathlib, shutil, subprocess, tempfile, re
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mut2
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(sys.argv[1]); SRC=(R/"tests/structure.py").read_text()
E=[(f"D-{d} not marking", f'"{d}",', '"zz_%s",'%d) for d in ("asynccontextmanager","cache","contextmanager","singledispatch")]
ids=("N10 ","N16 ","N18 ","N19 ","N20 ","N21 "); M=[m for m in mut2.mut.M if m[0].startswith(ids)]
ALL=("COMBINED",None,None)
def norm(o): return re.sub(r"\d+\.\d+ ?s","",o)
def one(m):
    s=SRC
    for n,a,b in (M+E if m[1] is None else [m]):
        assert a in s, n
        s=s.replace(a,b,1) if not n.startswith("D-") else s.replace('"asynccontextmanager", "cache", "callback", "contextmanager", "lru_cache",\n    "singledispatch"', '"asynccontextmanager", "cache", "callback", "contextmanager", "lru_cache",\n    "singledispatch"'.replace(a.rstrip(","),b.rstrip(","))) if a!='"wraps",' else s
    assert m[1] is None or s!=SRC, m[0]
    d=pathlib.Path(tempfile.mkdtemp(dir=str(pathlib.Path.home()))); t=d/"t"
    subprocess.run(["git","-C",str(R),"worktree","add","-q","--detach",str(t),"HEAD"],check=True)
    (t/"tests/structure.py").write_text(s)
    p=subprocess.run([sys.executable,"tests/structure.py"],cwd=t,capture_output=True,text=True); out=p.stdout+p.stderr
    if m[1] is None: print("COMBINED tree", t, flush=True)
    else: subprocess.run(["git","-C",str(R),"worktree","remove","--force",str(t)]); d.rmdir()
    return m[0],p.returncode,norm(out)
if __name__=="__main__":
    with ThreadPoolExecutor(4) as ex:
        res=list(ex.map(one,[("null",'"wraps",','"wraps", ')]+M+E+[ALL]))
    base=res[0][2]
    for n,rc,o in res: print(f"rc={rc} {'rows-same' if o==base else 'OUTPUT-DIFFERS'} {n}",flush=True)
