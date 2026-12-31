import sys,json,os,time,fcntl
S,w,scripts=sys.argv[1],sys.argv[2],sys.argv[3].split(","); os.chdir(f"{S}/w{w}"); sys.path.insert(0,"tests")
import mutation_table as mt
from pathlib import Path
F=Path("custom_components/heatpump_optimizer/zone_physics.py"); src=F.read_text(); sites=json.load(open(S+"/sites.json")); os.environ.update(OPENBLAS_NUM_THREADS="1",OPENBLAS_CORETYPE="Haswell")
BASE={"optimality":1}; log=S+"/log/sweep.txt"
reach={n:{int(x) for x in open(f"{S}/log/reach-{n}.txt").read().split()} for n in scripts}
for n in scripts:
  for s in sites:
    if s["line"] not in reach[n]: continue
    tag=f"{n}.{s['i']:02d}"
    if any(l.split()[1]==f"{s['i']:02d}" and l.split()[2]=="KILL" for l in (open(log) if os.path.exists(log) else [])): continue
    try: os.close(os.open(f"{S}/log/claim-{tag}",os.O_CREAT|os.O_EXCL))
    except FileExistsError: continue
    L=src.split("\n"); assert L[s["line"]-1]==s["old"]; L[s["line"]-1]=s["new"]; F.write_text("\n".join(L))
    r=mt.run_script(f"tests/{n}.py",Path("."),3600); F.write_text(src)
    print(n,f"{s['i']:02d}","TIMEOUT" if r.rc==mt.TIMEOUT_RC else "KILL" if r.rc and r.failed>BASE.get(n,0) else "SURVIVE",f"rc={r.rc} failed={r.failed} {r.seconds:.0f}s",file=open(log,"a"),flush=True)
