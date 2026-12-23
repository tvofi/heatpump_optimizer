import json,os,subprocess,sys,re,time
from concurrent.futures import ThreadPoolExecutor as T
S=os.getcwd(); WT=S+"/wt"; AR=S+"/arch"
sys.path[:0]=[WT+"/tools/pr",WT+"/tools/audit/classes"]
import ci_predict as c, ratchet
cl=ratchet.load()
def run(j):
    cid,root=j; e=cl[cid]; tag="wt" if root==WT else "ar"; log=f"{S}/reads/{cid}.{tag}"
    open(log,"w").close()
    env={**os.environ,"PYTHONPATH":":".join([S+"/hook",root+"/tests/hastub",root+"/custom_components"]),"RLOG":log,"RROOT":root,"PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}
    p=subprocess.run([sys.executable,root+"/"+e["enumerator"],*e["args"]],cwd=root,env=env,capture_output=True,text=True)
    out=p.stdout+p.stderr
    return cid,tag,ratchet.read_key(out,e["key"]),len(re.findall(e["seam"],out,re.M)),p.returncode,out[-200:]
res={}
with T(4) as pool:
    for r in pool.map(run,[(k,x) for k in cl for x in(WT,AR)]): res[r[:2]]=r[2:]
for k in cl:
    w,a=res[k,"wt"],res[k,"ar"]
    print("COUNT",k,"rec",cl[k]["count"],"worktree",w[:3],"archive",a[:3],"" if w[:3]==a[:3] else "DIFFER "+repr(a[3]))
    L=set(open(f"{S}/reads/{k}.wt").read().splitlines())
    rd={l[2:] for l in L if l[:2]=="R " and "__pycache__" not in l and not l[2:].startswith(".git/")}
    miss=sorted(p for p in rd if k not in c.class_ratchet_select(cl,{p}) and os.path.isfile(WT+"/"+p))
    print("  reads",len(rd),"UNSELECTED",len(miss),miss[:14]); print("  exec",sorted(l for l in L if l[0]=="X")[:4])
