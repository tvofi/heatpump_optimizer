"""Run lists of ci.yml, last 21 days, one file per day (created=day), pages in parallel."""
import subprocess,json,sys,datetime as D
from concurrent.futures import ThreadPoolExecutor as T
R='repos/tvofi/heatpump_optimizer/actions/workflows/%s/runs?per_page=100&created=%s&page=%d'
def get(p):
    for _ in range(4):
        r=subprocess.run(['gh','api',p],capture_output=True,text=True)
        if r.returncode==0: return json.loads(r.stdout)
    raise SystemExit(r.stderr)
def day(a):
    wf,d=a; out=[]; p=1
    while True:
        j=get(R%(wf,d,p)); out+=j['workflow_runs']
        if p*100>=j['total_count'] or not j['workflow_runs']: return wf,d,j['total_count'],out
        p+=1
wf=sys.argv[1]; end=D.date.fromisoformat(sys.argv[2]) if len(sys.argv)>2 else D.date.today()  # the last of 22 days
days=[(wf,str(end-D.timedelta(i))) for i in range(22)]
allr=[]
with T(6) as t:
    for w,d,n,o in t.map(day,days):
        print(d,n,len(o)); allr+=o
keep=('id','run_number','run_attempt','event','status','conclusion','head_sha','head_branch','created_at','run_started_at','updated_at','path','display_title')
json.dump([{k:r[k] for k in keep}|{'pr':[p['number'] for p in r['pull_requests']],'actor':r['actor']['login'],'msg':(r['head_commit'] or {}).get('message','')[:80],'ctime':(r['head_commit'] or {}).get('timestamp')} for r in allr],open(wf+'.json','w'))
