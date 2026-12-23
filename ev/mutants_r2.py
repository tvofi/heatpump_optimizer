"""Round 2's committed mutant specs (the body's ten, re-spelled, plus that reviewer's own) re-run at this head."""
import json,sys,shutil,subprocess,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path(sys.argv[1]);T=(S/"head").resolve();L=[]
for i in range(3):
    d=json.loads((S/f"m{i}.json").read_text()); L+=d if isinstance(d,list) else d.get("mutants",[])
if not L or not all(isinstance(m,dict) for m in L): sys.exit("unread spec: "+json.dumps(L)[:600])
key=lambda m,*ks:next((m[k] for k in ks if k in m),None)
def one(m):
    f=key(m,"file","path");a=key(m,"old","find","from","before");b=key(m,"new","replace","to","after")
    n=key(m,"id","name","label")
    if None in (f,a,b): return f"{n} SPEC-KEYS {list(m)}"
    s=(T/f).read_text()
    if s.count(a)!=1: return f"{n} ANCHOR x{s.count(a)}"
    d=Path(tempfile.mkdtemp(dir=S)); subprocess.run(["git","clone","-q","--shared","--no-checkout",str(T),str(d/"r")],check=True)
    subprocess.run(["git","-C",str(d/"r"),"checkout","-q","be04001e97984e912d519e97ac780aefd1b265ef"],check=True)
    (d/"r"/f).write_text(s.replace(a,b))
    r=subprocess.run([sys.executable,"-I","tools/audit/product_reads.py","--self-test"],cwd=d/"r",capture_output=True,text=True,timeout=200)
    shutil.rmtree(d); return f"{n} {'KILLED' if r.returncode else 'SURVIVED'} {(r.stdout+r.stderr).strip()[:160]!r}"
with ThreadPoolExecutor(3) as ex:
    for o in ex.map(one,L): print(o,flush=True)
