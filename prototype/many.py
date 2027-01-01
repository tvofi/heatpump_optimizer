"""many.py <out dir> <tree,tree> <case,case> [jobs]: whole solves, each in a process of its own; prints time in Pi s, memory and whether the plan moved against the first tree."""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
out,trees,cases=os.path.abspath(sys.argv[1]),sys.argv[2].split(","),sys.argv[3].split("|" if "#" in sys.argv[3] else ","); jobs=int(sys.argv[4]) if len(sys.argv)>4 else 3
H=os.path.expanduser("~"); os.makedirs(out,exist_ok=True)
def go(a):
    t,c=a; case,edit=c,""; tree,_,rows=t.partition(":"); f=f"{out}/{t.replace(':','_')}-{c.replace('@','_').replace('+','_').replace('=','_').replace(' ','_').replace('#','').replace(',','')}.json"
    env={**os.environ,**({"ROWS":rows} if rows else {}),**({"EDIT":edit.replace(";",",")} if edit else {})}
    if os.path.exists(f) and os.path.getsize(f)>200: return a,json.load(open(f))
    r=subprocess.run([sys.executable,H+"/h/mysolve.py",H+"/w/"+tree,case,f],env=env,capture_output=True,text=True)
    return a,(json.load(open(f)) if r.returncode==0 else r.stderr[-200:])
if cases==["#all"]:
    sys.path.insert(0,H+"/h"); from houses import H as K; cases=["#"+k for k in K]
got=dict(ThreadPoolExecutor(jobs).map(go,[(t,c) for c in cases for t in trees]))
for c in cases:
    first=got[trees[0],c]
    for t in trees:
        r=got[t,c]
        if isinstance(r,str): print(c,t,"ERR",r); continue
        same="" if t==trees[0] or isinstance(first,str) else ("same" if r["digest"]==first["digest"] else "MOVED "+",".join(k for k in r["fields"] if r["fields"][k]!=first["fields"][k])[:80])
        print(f"{c:44s} {t:14s} Pi {r['cpu']/r['ref_ms']*1e3*.115:6.1f} s  mem {r['mem_mb']:5.1f}  grads {r['grads']:5d}  sub {r['n_sub']:2d}  sims {r['sim_calls']:5d}  {same}",flush=True)
