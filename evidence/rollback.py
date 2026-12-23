"""Could a PR loosen a settled row by editing only recorded_at? Cap the unsettled rule would give each row, against its number today."""
import sys,json,subprocess
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
sys.path.insert(0,"/root/wt/tests"); import structure as s
P="tests/structure_budgets.json"
g=lambda *a: subprocess.run(["git",*a],cwd="/root/wt",capture_output=True,text=True).stdout
def tab(r):
    try: return json.loads(g("show",f"{r}:{P}"))
    except ValueError: return None
def m(r): return r,s.measure_at_rev(r)
if __name__=="__main__":
    now=json.load(open("/root/wt/"+P)); revs=g("rev-list","--first-parent","origin/main","--",P).split()
    with ThreadPoolExecutor(4) as t: tabs=dict(zip(revs,t.map(tab,revs)))
    print("table commits on main:",len(revs),flush=True); land={}
    for k in sorted(now):
        if k=="recorded_at": continue
        for r in revs:
            if not tabs[r] or k not in tabs[r]: break
            land[k]=r
    need=sorted({x for r in land.values() for x in (r,r+"^1")}); print("trees to measure:",len(need),flush=True)
    for k,r in land.items(): print("landing",k,r[:10],flush=True)
    M={}
    with ProcessPoolExecutor(2) as ex:
        for r,v in ex.map(m,need): M[r]=v
    for k,r in land.items():
        v=[M[x][0].get(k) if M[x][0] else M[x][1] for x in (r,r+"^1")]
        ok=all(isinstance(x,int) for x in v)
        print(f"{k:32} number={now[k]:6} landed={r[:10]} trees={str(v)[:120]}","LOOSER by %d"%(min(v)-now[k]) if ok and min(v)>now[k] else "",flush=True)
