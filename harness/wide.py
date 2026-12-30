"""wide.py <scratch>: the surviving mutants (trees of mutants.py) and the clean head against the whole scripts that can reach them."""
import sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; T={0:"clean",7:"age always renewed",8:"wiring: loop_still False",9:"wiring: learner drops loop_still",12:"factor 4 to 2.5",13:"shortcut ignores the end",14:"shortcut ignores the floor",15:"clip never",16:"low part never"}
X=["features_model","features_actuation","features_inputs","guard_pins"]
def go(a):
    i,x=a; e=dict(os.environ,PYTHONPATH="tests/hastub",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    r=subprocess.run([sys.executable,f"tests/{x}.py"],cwd=f"{S}/m{i}",env=e,capture_output=True,text=True); o=(r.stdout+r.stderr).splitlines()
    return i,x,r.returncode,sorted({l.strip()[:170] for l in o if l.lstrip().startswith("FAIL")})
res={}
with ThreadPoolExecutor(4) as ex:
    for i,x,rc,f in ex.map(go,[(i,x) for x in X for i in T]):
        res[i,x]=f; new=[l for l in f if l not in res.get((0,x),[])]
        print(x,"|",T[i],"| rc",rc,"| fails",len(f),"| new",new[:4] if i else f[:8],flush=True)
