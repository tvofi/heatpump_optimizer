# reviewer's mutant driver, delta round: exact-text swap in a private copy of the head; a driver is stopped at its first FAIL line
import subprocess,sys,os,shutil,tempfile,json,glob,re,random,time
from concurrent.futures import ThreadPoolExecutor
SRC=sys.argv[1]; P="custom_components/heatpump_optimizer/"
FS="features_surface.py"
M=[("null",'scenario_savings.py',"","",[FS]),
("cov and->or","scenario_savings.py","eligible_h > 0 and key == open_m","eligible_h > 0 or key == open_m",[FS]),
("cov or->and","scenario_savings.py","(other_basis or denom <= 0)","(other_basis and denom <= 0)",[FS]),
("offer caller guard off","scenario_offer.py","if not await _external_installed(hass):","if False:",[FS]),
("resolve None guard off (triaged equivalent)","scenario_savings.py","if entity_state is None:\n        return None, \"entity_unavailable\"\n    raw_state","if False:\n        return None, \"entity_unavailable\"\n    raw_state",[FS]),
("wood fix reverted","wood_fuel.py","        pump = pump_costs[i]\n        if pump is None:\n            continue\n","        cop = finite_float(cops[i] if i < len(cops) else 0.0, 0.0)\n        if cop <= 0.0:\n            continue\n        pump = finite_float(prices[i], 0.0) / cop\n",["wood_advisor.py"]),
("wood None as free","wood_fuel.py","        if pump is None:\n            continue\n        margin","        if pump is None:\n            pump = 0.0\n        margin",["wood_advisor.py"]),
("wood cooling flag","wood_fuel.py","pump_costs = heat_price.raw_heat_prices(prices, cops, n, cooling=False)","pump_costs = heat_price.raw_heat_prices(prices, cops, n, cooling=True)",["wood_advisor.py"])]
# a seeded sample of the pins this round added, applied from each row's own recorded mutant text
new=[l for l in open(sys.argv[2]).read().split() if "/killed_by/" in l]; random.Random(4842).shuffle(new); k=0
for f in new:
    r=json.load(open(SRC+"/"+f)); a=r["anchor"].split(":")[0]; s=open(SRC+"/"+a).read(); m=re.search(r"\(`(.*?)`\) took",r["reason"],re.S)
    if not m or "..." in m[1] or s.count(r["old"]+"\n")!=1: continue
    ind=r["old"][:len(r["old"])-len(r["old"].lstrip())]
    M.append(("PIN "+r["anchor"].split("/")[-1],a.split("/")[-1],r["old"]+"\n",ind+m[1].strip()+"\n",[r["killed_by"].split("/")[-1]])); k+=1
    if k==8: break
def run(x):
    n,f,old,new,scr=x; d=tempfile.mkdtemp(prefix="mut",dir=sys.argv[3]); t=d+"/r"; t0=time.time()
    shutil.copytree(SRC,t,ignore=shutil.ignore_patterns(".git","node_modules"),symlinks=True)
    p=t+"/"+P+f; s=open(p).read()
    if old:
        if s.count(old)!=1: shutil.rmtree(d); return f"{n}: SETUP old occurs {s.count(old)}x"
        open(p,"w").write(s.replace(old,new))
    out=[]
    for sc in scr:
        q=subprocess.Popen([sys.executable,"-u","tests/"+sc],cwd=t,env=dict(os.environ,PYTHONPATH="tests/hastub",PYTHONDONTWRITEBYTECODE="1"),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); hit=last=""
        for l in q.stdout:
            if l.strip(): last=l.strip()
            if l.strip().startswith("FAIL"): hit=l.strip(); q.kill(); break
        rc=q.wait(); out.append(f"{sc} "+(f"KILLED {hit[:170]}" if hit else f"rc={rc} {'SURVIVED' if rc==0 else 'KILLED(crash)'} {last[:140]}"))
    shutil.rmtree(d); return f"{n} [{old.strip()[:60]!r} -> {new.strip()[:60]!r}] {time.time()-t0:.0f}s: "+" || ".join(out)
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(run,M): print(l,flush=True)
print("END")
