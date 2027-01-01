import os,sys,re
src=open(os.path.expanduser("~/mut.py")).read()
src=src.split("def one(n):")[0]
exec(src)
from threading import Lock
done={l.split(" |")[0] for l in open(f"{H}/out/mut.txt")}
def suite(d,t):
    r=subprocess.run([sys.executable,f"tests/{t}.py"],cwd=d,env=env,capture_output=True,text=True)
    bad=[l.strip()[:150] for l in r.stdout.splitlines() if l.lstrip().startswith("FAIL")]
    return r.returncode,f"{t} rc={r.returncode} ok={sum(l.startswith('  ok') for l in r.stdout.splitlines())} fail={len(bad)} {bad[:2]} {r.stderr.strip().splitlines()[-1:] if r.returncode else ''}"
def one(n):
    d=f"{H}/rw/m_{n}"; shutil.rmtree(d,ignore_errors=True); shutil.copytree(f"{H}/rw/head",d,symlinks=True)
    f,a,b=M[n]; p=f"{d}/{C}{f}"; s=open(p).read(); assert s.count(a)==1; open(p,"w").write(s.replace(a,b))
    out=[]
    for t in ("guard_pins","features_model"):
        rc,line=suite(d,t); out.append(line); print(n,"|",line,flush=True)
        if rc: break
    shutil.rmtree(d)
with ThreadPoolExecutor(3) as p: list(p.map(one,[n for n in M if n not in done and n!="none"]))
