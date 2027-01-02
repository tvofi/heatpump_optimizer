"""Published data of each cycle and what every store holds at the end of a replay, times apart. rep.py TREE FIXTURE CYCLES OUT [set key=json]"""
import json,os,sys,re,tempfile
from pathlib import Path
from datetime import datetime,timedelta
T,fx,n,out=sys.argv[1:5]; os.chdir(T); sys.path[:0]=[T+"/tests/hastub",T+"/custom_components",T+"/tests"]
import tracemalloc; tracemalloc.start=lambda *a:None; tracemalloc.stop=lambda:None; tracemalloc.get_traced_memory=lambda:(0,0)
import replay, harness
from heatpump_optimizer import coordinator as cm
from homeassistant.helpers import storage
d=json.loads(Path(f"tests/replay/{fx}.json").read_text())
for kv in sys.argv[5:]:
    k,v=kv.split("=",1); d["entry"]["options"][k]=json.loads(v)
step=int(d["entry"]["options"].get("optimization_interval") or d["entry"]["data"].get("optimization_interval") or 30)
d["window"]["end"]=(datetime.fromisoformat(d["window"]["start"])+timedelta(minutes=step*int(n))).isoformat()
p=Path(tempfile.mkdtemp())/"f.json"; p.write_text(json.dumps(d))
C=cm.HeatPumpOptimizerCoordinator; real=C._async_update_data; pub=[]
DROP=re.compile(r"solve_time|_ms$|cpu|pace|elapsed|plan_s$|seconds_per|took")
def clean(x):
    if isinstance(x,dict): return {str(k):clean(v) for k,v in x.items() if not DROP.search(str(k))}
    if isinstance(x,(list,tuple)): return [clean(v) for v in x]
    if hasattr(x,"tolist"): return x.tolist()
    return x if isinstance(x,(int,float,str,bool,type(None))) else re.sub(r" at 0x[0-9a-f]+","",repr(x))
async def cyc(self,*a,**k):
    r=await real(self,*a,**k); pub.append(clean(dict(r) if hasattr(r,"keys") else r)); return r
C._async_update_data=cyc
replay.run_fixture(p,None)
disk={k:clean(json.loads(v)) for k,v in storage._DISK.items()}
json.dump({"pub":pub,"disk":disk},open(out,"w"),sort_keys=True,default=str)
print(T[-7:],fx,len(pub),"cycles",len(disk),"stores",sum(map(len,map(json.dumps,pub))))
