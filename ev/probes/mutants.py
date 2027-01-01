import os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser("~"); V="custom_components/heatpump_optimizer/valve_store.py"
src=open(f"{H}/M/{V}").read()
MU={
"unshared_slab":("out=np.zeros_like(ua), where=on_slab & (k_slab > 0.0)), ua)","",lambda s:s.replace("into_slab + k_slab, out=","ua + k_slab, out=",1)),
"places_by_zone":("","",lambda s:s.replace("np.array([c.slab is not None for c in circuits])","zones.is_slab[np.array([c.zone for c in circuits])]",1)),
"slab_takes_all":("","",lambda s:s.replace("(np.bincount(zone, np.where(on_slab, each, 0.0), len(zones.c_air)) for each in (ua, ua * water))","(np.bincount(zone, each, len(zones.c_air)) for each in (ua, ua * water))",1)),
"node_air_only":("","",lambda s:s.replace("node = np.where(on_slab, slab[zone], air[zone])","node = air[zone]",1)),
"booked_air_only":("","",lambda s:s.replace("(water - np.where(on_slab, slab[zone], air[zone]))","(water - air[zone])",1)),
"flow_unsummed":("","",lambda s:s.replace("np.bincount(zone, series * water, len(zones.c_air))","(series * water)[:len(zones.c_air)]",1)),
"null":("","",lambda s:s)}
def go(n):
    d=f"{H}/mu/{n}"; shutil.rmtree(d,ignore_errors=True); shutil.copytree(f"{H}/M",d,ignore=shutil.ignore_patterns(".git","node_modules"),symlinks=True)
    t=MU[n][2](src); assert n=="null" or t!=src,n
    open(f"{d}/{V}","w").write(t)
    out=[]
    for f in ("features_model","guard_pins"):
        r=subprocess.run([sys.executable,f"tests/{f}.py"],cwd=d,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub","OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"})
        open(f"{H}/out/mu_{n}_{f}.txt","w").write(r.stdout+r.stderr)
        out.append((f,r.returncode,[l[:200] for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l][:5]))
    print(n,out,flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(go,["null"]+[k for k in MU if k!="null"]))
