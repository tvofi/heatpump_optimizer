import os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
src=os.getcwd();H=os.environ["HOME"];rel="custom_components/heatpump_optimizer/zone_physics.py";b=open(f"{src}/{rel}").read()
M={"null":("","") ,"share all":("copy.deepcopy(v) for n, v in held","v for n, v in held"),"watch caches":(' if not n.startswith("_")))',"))"),"watch nothing":('*(n for n in inside if not n.startswith("_"))',"*()"),"copy all":("not in _SCALARS and _editable(v)","not in _SCALARS"),
"stamp after copy":("        (self.params, self.watch), self.emitter_factor = _own_copy(p), emitter_factor\n","        (self.params, self.watch), self.emitter_factor = _own_copy(p), emitter_factor\n        self.stamp = _stamp(p)\n"),"no scalar skip (equivalent, speed only)":("type(v) not in _SCALARS and ","")}
def one(k):
    d=f"{H}/hm/{abs(hash(k))}";a,c=M[k];assert not a or b.count(a)==1,k
    for x in("tests","custom_components"): shutil.copytree(f"{src}/{x}",f"{d}/{x}",ignore=shutil.ignore_patterns("golden","mutation_ledger","closures_recorded","__pycache__"))
    open(f"{d}/{rel}","w").write(b.replace(a,c) if a else b);r=subprocess.run([sys.executable,f"{H}/rv/pins.py",d],capture_output=True,text=True,cwd=d);shutil.rmtree(d);return k,(r.stdout or r.stderr).strip().split("\n")[-1][:300]
with ThreadPoolExecutor(2) as e: [print(*x,sep=": ") for x in e.map(one,M)]
