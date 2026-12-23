import json,subprocess,statistics as S,datetime as D
from concurrent.futures import ThreadPoolExecutor as T
def api(p):
    r=subprocess.run(['gh','api',p],capture_output=True,text=True,timeout=40); return json.loads(r.stdout) if r.returncode==0 else {}
B='repos/tvofi/heatpump_optimizer/actions/'
# spot sample: runs of three days, first attempt+latest jobs named closures
days=['2026-12-20','2026-12-21','2026-12-22']
pages=[f'{B}runs?created={d}&per_page=100&page={p}' for d in days for p in range(1,4)]
with T(8) as x:
    runs=[r for j in x.map(api,pages) for r in j.get('workflow_runs',[]) if r['name'].startswith('CI')]
    runs=runs[:240]
    js=[j for k in x.map(lambda r:api(f"{B}runs/{r['id']}/jobs?per_page=100&filter=all"),runs) for j in k.get('jobs',[]) if j['name']=='tests / closures' and j['conclusion']]
f=lambda j:(D.datetime.fromisoformat(j['completed_at'].replace('Z','+00:00'))-D.datetime.fromisoformat(j['started_at'].replace('Z','+00:00'))).total_seconds()/60
u={j['id']:j for j in js}.values(); ok=sorted(f(j) for j in u if j['conclusion']=='success' and f(j)>=20)
print('runs',len(runs),'closures jobs',len(u),'success>=20min',len(ok),'max',ok[-1:] ,'median',S.median(ok) if ok else None,'>=90',sum(v>=90 for v in ok))
print('longest non-success',sorted(((round(f(j),1),j['conclusion'],j['id']) for j in u if j['conclusion']!='success'),reverse=True)[:12])
