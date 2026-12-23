# reviewer's own mutant driver: exact-text swap in a private copy, run named scripts, report rc + FAIL lines
import subprocess,sys,os,shutil,tempfile,json
from concurrent.futures import ThreadPoolExecutor
P="custom_components/heatpump_optimizer/"
M=json.load(open(sys.argv[1]))
def run(i):
    n,f,old,new,scripts=M[i]
    d=tempfile.mkdtemp(prefix="mut"); t=d+"/r"
    shutil.copytree(os.path.expanduser("~/wt"),t,ignore=shutil.ignore_patterns(".git","node_modules"),symlinks=True)
    p=t+"/"+P+f; s=open(p).read(); c=s.count(old)
    if f and c!=1 and old!=new: shutil.rmtree(d); return f"{n}: SETUP old occurs {c}x"
    open(p,"w").write(s.replace(old,new))
    out=[]
    for sc in scripts:
        e=dict(os.environ,PYTHONPATH="tests/hastub")
        try: r=subprocess.run([sys.executable,"tests/"+sc],cwd=t,env=e,capture_output=True,text=True,timeout=600)
        except subprocess.TimeoutExpired: out.append(sc+" TIMEOUT"); continue
        L=[x.strip()[:110] for x in (r.stdout+r.stderr).splitlines() if x.strip().startswith("FAIL")]
        tail=(r.stdout+r.stderr).strip().splitlines()[-1][:120]
        out.append(f"{sc} rc={r.returncode} fails={len(L)} {L[:3]} | {tail}")
    shutil.rmtree(d); return f"{n}: "+" || ".join(out)
with ThreadPoolExecutor(4) as ex:
    for l in ex.map(run,range(len(M))): print(l,flush=True)
