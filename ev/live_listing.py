import sys,time
from pathlib import Path
sys.path.insert(0,str(Path.home()/"wt/tools/audit/seat")); import round_metrics as rm
g=rm._ghapi(); n=[0]
def pag(path,params):
    n[0]+=1; out=g.paginate(path,params); print("query",params["created"],len(out),flush=True); return out
now=time.time()
P="repos/tvofi/heatpump_optimizer/actions/workflows/ci.yml/runs"
for days in (1,3,6):
    since=now-days*86400
    s,_,doc=g.get(P,{"created":f">={rm._iso_s(since)}","status":"completed","per_page":1})
    print("days",days,"status",s,"total_count",(doc or {}).get("total_count"),flush=True)
    if days==1 or (doc or {}).get("total_count",0)>1000:
        runs,notes=rm._list_runs("tvofi/heatpump_optimizer",since,pag)
        print("  listed",len(runs),"unique",len({r['id'] for r in runs}),"oldest",runs[-1]["created_at"],"since",rm._iso_s(since),"notes",notes,"queries",n[0],flush=True)
        if (doc or {}).get("total_count",0)>1000: break
