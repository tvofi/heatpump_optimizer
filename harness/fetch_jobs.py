"""Jobs of the runs that answer the baseline: PR 'code' runs first attempt (not cancelled), later attempts of heads, and main pushes. Cached per (run,attempt)."""
import subprocess,json,os
from concurrent.futures import ThreadPoolExecutor as T
os.makedirs('jobs',exist_ok=True)
rs=json.load(open('ci.yml.json'))
def kind(x):
    t=x['display_title'].split(); return t[1] if t[:1]==['CI'] and len(t)>1 else '?'
want=[]
for r in rs:
    if r['status']!='completed' : continue
    if r['event'] in('pull_request','workflow_dispatch') and kind(r)=='code' and not(r['conclusion']=='cancelled' and r['run_attempt']==1): want.append((r['id'],1))
    if r['event']=='push' and not(r['conclusion']=='cancelled' and r['run_attempt']==1): want.append((r['id'],1))
want=sorted(set(want),reverse=True)
K=('name','status','conclusion','created_at','started_at','completed_at','runner_name','labels')
def one(a):
    i,n=a; f=f'jobs/{i}-{n}.json'
    if os.path.exists(f): return 0
    out=[];p=1
    while 1:
        r=subprocess.run(['gh','api',f'repos/tvofi/heatpump_optimizer/actions/runs/{i}/attempts/{n}/jobs?per_page=100&page={p}'],capture_output=True,text=True)
        if r.returncode: return (a,r.stderr[:100])
        j=json.loads(r.stdout); out+=[{k:x.get(k) for k in K}|{'steps':[(s['name'],s['started_at'],s['completed_at'],s['conclusion']) for s in x.get('steps',[])]} for x in j['jobs']]
        if p*100>=j['total_count']: break
        p+=1
    json.dump(out,open(f,'w')); return 1
print('want',len(want))
with T(12) as t: res=list(t.map(one,want))
print('fetched',sum(r==1 for r in res),'errors',[r for r in res if isinstance(r,tuple)][:3],sum(isinstance(r,tuple) for r in res))
