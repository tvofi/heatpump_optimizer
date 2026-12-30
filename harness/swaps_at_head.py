"""The original reviewer's swaps (ev/swaps.py of probe/pre-4849-7da06270) at this head: which checks go red, and which only because of the 4 new ones.
swaps_at_head.py <checkout>"""
import re,sys,subprocess,pathlib,os
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(sys.argv[1]); src=(R/"tests/structure.py").read_text()
txt=(pathlib.Path(__file__).parent/"swaps.py").read_text()
N={"control":src}
def m(a,b):
    return src.replace(a,b) if src.count(a)==1 else f"NOT-APPLICABLE count={src.count(a)}"
body=txt.split('N = {"control": src,',1)[1].split("\n}\n")[0]
N.update(eval("{"+body+"}"))
RUN="import sys;sys.path.insert(0,'tests');import structure as s;r=s.unsettled_row_self_check();bad=[n for n,ok in r if not ok];print('RESULT',len(r),bad)"
def go(kv):
    k,t=kv
    if t.startswith("NOT-APPLICABLE"): return k,t
    p=R/f"tests/structure_{abs(hash(k))}.py"; p.write_text(t)
    try:
        q=subprocess.run([sys.executable,"-c",RUN.replace("structure as s",p.stem+" as s")],cwd=R,capture_output=True,text=True,timeout=200)
        l=[x for x in q.stdout.splitlines() if x.startswith("RESULT")]
        return k,(l[-1][:330] if l else "crash "+q.stderr.strip()[-200:])
    except subprocess.TimeoutExpired: return k,"timeout"
    finally: p.unlink()
with ThreadPoolExecutor(3) as ex:
    for k,v in ex.map(go,N.items()): print(f"{k:34s} {v}",flush=True)
