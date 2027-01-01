#!/usr/bin/env python3
"""verify-D6-3, V2 for D6-s7-15: does a store-bearing bundle replay, by direct call on both users of enable_store_loads?

Metric: arms (stores given / stores removed) of debug_replay.py --bundle on the synthetic bundle that end in a traceback.
Command: cd <tree> && PYTHONPATH=tests/hastub python3 v2_replay.py
Null control: the same bundle with its stores emptied must replay. Perturbation: one-line repair of the PRODUCTION-side
instrument line `return None` -> `return harness.EndedTask()` in a throwaway copy of debug_replay.py: crash 1 -> 0.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
env=dict(os.environ,OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
tmp=Path(tempfile.mkdtemp()); subprocess.run([sys.executable,"tools/replay/dbg_bundle_gen.py","--out",str(tmp)],check=True,capture_output=True,env=env)
b=json.loads((tmp/"bundle.json").read_text())
def strip(o):
    if isinstance(o,dict): return {k:({} if k=="stores" and isinstance(v,dict) else strip(v)) for k,v in o.items()}
    return [strip(x) for x in o] if isinstance(o,list) else o
def find(o,p=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=="stores": print("  stores at",p+"/"+k,type(v).__name__,len(v) if hasattr(v,'__len__') else v)
            else: find(v,p+"/"+k)
find(b); (tmp/"nostores.json").write_text(json.dumps(strip(b)))
fx=tmp/"fixed.py"; s=Path("tools/replay/debug_replay.py").read_text(); n=s.count("                return None\n")
fx.write_text(s.replace("                return None\n","                return harness.EndedTask()\n",1).replace("Path(__file__).resolve()",f"Path({str(Path('tools/replay/debug_replay.py').resolve())!r})"))
end=datetime.fromisoformat(b["replay"]["window"]["end"]); w=["--start",(end-timedelta(hours=6)).isoformat(),"--end",end.isoformat()]
def run(a):
    script,doc=a; e=dict(env,PYTHONPATH="tools/replay:tests/hastub:tests:custom_components")
    r=subprocess.run([sys.executable,script,"--bundle",str(tmp/doc),*w],capture_output=True,text=True,env=e,timeout=200); return r
arms={"as shipped, stores":("tools/replay/debug_replay.py","bundle.json"),"null: stores emptied":("tools/replay/debug_replay.py","nostores.json"),"one line repaired, stores":(str(fx),"bundle.json")}
with ThreadPoolExecutor(3) as ex: res=list(ex.map(run,arms.values()))
for k,r in zip(arms,res):
    t="Traceback" in r.stderr; print(f"RESULT crash[{k}]={int(t)} arms rc={r.returncode} {(r.stdout+r.stderr).strip().splitlines()[-1][:160]}")
print("RESULT load1=%.2f"%os.getloadavg()[0]); shutil.rmtree(tmp)
