import subprocess,json,re
from concurrent.futures import ThreadPoolExecutor
R="repos/tvofi/heatpump_optimizer/actions/"
def api(p): return subprocess.run(["gh","api",R+p],capture_output=True,text=True,errors="replace").stdout
w={x["name"]:x["id"] for x in json.loads(api("workflows?per_page=100"))["workflows"]}
runs=[]
for n,i in w.items():
    if n.startswith(("CI code","Nightly","CI")) :
        for r in json.loads(api(f"workflows/{i}/runs?branch=main&status=completed&per_page=25")).get("workflow_runs",[]): runs.append((r["created_at"],r["id"],n[:12],r["event"]))
runs=sorted(set(runs),reverse=True)[:40]
def jobs(r):
    try: return [(r[0],r[2],r[3],j["id"],j["name"]) for j in json.loads(api(f"runs/{r[1]}/jobs?per_page=100"))["jobs"] if j["conclusion"] in("success","failure") and re.search(r"fast \(|slow",j["name"])]
    except Exception: return []
with ThreadPoolExecutor(6) as ex: J=[x for l in ex.map(jobs,runs) for x in l]
print("runs",len(runs),"jobs",len(J))
def log(j): return j,[l[29:200] for l in api(f"jobs/{j[3]}/logs").splitlines() if "whole-solve CPU: median" in l or ("whole sweep:" in l and "solver CPU" in l)]
with ThreadPoolExecutor(6) as ex:
    for j,h in ex.map(log,J[:70]):
        if h: print(j[0],j[1],j[2],j[4]," | ".join(x.strip() for x in h))
