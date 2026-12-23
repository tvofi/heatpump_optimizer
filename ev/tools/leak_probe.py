"""Reviewer's perturbation: an RSS-only (mmap, invisible to tracemalloc) ballast held during the probed solve, old cap vs new cap.
argv[1]: 'small' launches probes from a small parent; 'fat' first raises this parent's RSS to ~130 MiB, CI's shape."""
import json,os,subprocess,sys,resource
from concurrent.futures import ThreadPoolExecutor
T=os.path.expanduser("~/leak"); os.chdir(T); S=T+"/tests/stress.py"; P=S.replace("stress.py","stress_planted.py")
src=open(S).read(); a="    build_case(**spec)\n    _cur, traced_peak"
assert src.count(a)==1
open(P,"w").write(src.replace(a,"""    import mmap as _mm
    _n = int(float(os.environ.get("PLANT_MB", "0")) * 1048576)
    _hold = _mm.mmap(-1, _n) if _n else None
    if _n:
        for _i in range(0, _n, 4096): _hold[_i] = 1
"""+a))
env=dict(os.environ,PYTHONPATH="tests/hastub:custom_components")
labels={"summer/1z/space":.5,"summer/1z/space/valve":.4,"summer_negative/1z/space":.5,"winter_mild/2z/space":.8}
spec=json.loads(subprocess.run([sys.executable,"-c","import sys;sys.path.insert(0,'tests');sys.argv=['x'];import stress,json;print('@@'+json.dumps({c['label']:{k:v for k,v in c.items() if k!='label'} for c in stress.sweep_combinations()}))"],env=env,capture_output=True,text=True).stdout.split("@@")[1].splitlines()[0])
fat=None
if sys.argv[1]=="fat": fat=bytearray(os.urandom(1))*(110*1048576)
def probe(args,mb=0):
    o=subprocess.run([sys.executable,P]+args,env=dict(env,PLANT_MB=str(mb)),capture_output=True,text=True)
    return json.loads(o.stdout.strip().splitlines()[-1])
bases=[probe(["--memory-baseline"])["rss_mb"] for _ in range(3)]; b=bases[0]
print("head 4be447b997eb4ed15da2a274957a7c49b31ef61d parent",sys.argv[1],"baselines",bases)
plants=[0,0,0,1,2,4,8] if sys.argv[1]=="small" else [0,2,8,64]
jobs=[(l,m) for l in labels for m in plants]
with ThreadPoolExecutor(4) as ex: rs=list(ex.map(lambda j:probe(["--memory-probe",json.dumps(spec[j[0]])],j[1]),jobs))
for (l,m),r in zip(jobs,rs):
    at=max(0,r["rss_mb"]-b); old=labels[l]
    print(f"{l:26} plant={m:>2} MiB rss={r['rss_mb']:.1f} attrib={at:.1f} traced={r['traced_mb']} old_cap({old}x1.5)={'RED' if at>old*1.5 else 'green'} new_cap(1.0x1.5)={'RED' if at>1.5 else 'green'}")
