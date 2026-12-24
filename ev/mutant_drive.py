# reviewer-built driver: every non-STMT_DEL mutant `mutant_run.py --list` draws, against the PR's own check block alone
import re,os,sys,shutil,subprocess,tempfile,time
from concurrent.futures import ThreadPoolExecutor
R=os.environ["HOME"]+"/rv"; H=os.environ["HOME"]
src=open(R+"/tests/features_inputs.py").read()
i=src.index("import json as _zg_json"); block=src[i:]
pro='''import sys
import numpy as np
from harness import Results
R = Results("zg")
from heatpump_optimizer import const as _in_const, entry_config as _br_ec
from heatpump_optimizer.thermal_model import ThermalParameters as _BrTP
'''
ms=[]
for l in open(H+"/out/mlist.txt"):
    m=re.match(r"MUTANT (\S+?):(\d+) (\S+)  (.*)$",l.rstrip("\n"))
    if m and m[3]!="STMT_DEL": ms.append((m[1],int(m[2]),m[3],m[4]))
base=tempfile.mkdtemp(dir=H)
def tree(n):
    d=f"{base}/{n}"; os.makedirs(d+"/custom_components"); 
    shutil.copytree(R+"/custom_components/heatpump_optimizer",d+"/custom_components/heatpump_optimizer",ignore=shutil.ignore_patterns("__pycache__","www"))
    shutil.copytree(R+"/tests/hastub",d+"/tests/hastub"); shutil.copy(R+"/tests/harness.py",d+"/tests/")
    open(d+"/tests/zg.py","w").write(pro+block); return d
def run(d):
    e={**os.environ,"PYTHONPATH":d+"/tests/hastub","PYTHONDONTWRITEBYTECODE":"1","OPENBLAS_NUM_THREADS":"1"}
    p=subprocess.run([sys.executable,"tests/zg.py"],cwd=d,env=e,capture_output=True,text=True,timeout=60)
    return p.returncode,p.stdout+p.stderr
W=3
def work(k):
    d=tree(k); out=[]
    if k==0:
        rc,o=run(d); print("HEAD rc",rc,o.strip().splitlines()[-1],flush=True)
        if rc: print(o[-900:]); os._exit(3)
    for f,n,op,new in ms[k::W]:
        p=f"{d}/{f}"; old=open(p).read(); L=old.split("\n"); s=L[n-1]
        L[n-1]=s[:len(s)-len(s.lstrip())]+new.strip(); open(p,"w").write("\n".join(L))
        try: rc,o=run(d)
        finally: open(p,"w").write(old)
        why="assert" if "FAIL" in o else (o.strip().splitlines() or [""])[-1][:90]
        out.append((f.split("/")[-1],n,op,rc,why))
    return out
t=time.time()
with ThreadPoolExecutor(W) as x: res=sorted(sum(x.map(work,range(W)),[]))
shutil.rmtree(base)
print(len(res),"mutants",round(time.time()-t),"s; survivors:"); [print("  SURVIVED",*r) for r in res if r[3]==0]
print("killed by a raise, not an assertion:"); [print("  ",*r) for r in res if r[3]!=0 and r[4]!="assert"]
