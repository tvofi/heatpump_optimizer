import pickle,subprocess,os,json,concurrent.futures as cf,queue
_,unp,sites=pickle.load(open('./led.pkl','rb')); by=dict(sites)
E={**os.environ,'PYTHONPATH':'tests/hastub','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
q=queue.Queue()
for i in range(3):
    d=f'./mw{i}'
    if not os.path.exists(d): subprocess.run(['git','-C','./wt','worktree','add','-q','--detach',d,'HEAD'],check=True)
    subprocess.run(['git','-C',d,'checkout','-q','--detach',subprocess.check_output(['git','-C','./wt','rev-parse','HEAD'],text=True).strip()],check=True); q.put(d)
def run(d,s):
    p=subprocess.run(['python3',f'tests/{s}.py'],cwd=d,env=E,capture_output=True,text=True,timeout=600); return p.returncode,[l.strip()[:130] for l in p.stdout.split('\n') if l.strip().startswith('FAIL')][:2]
def one(k):
    s=by[k]; d=q.get(); scr='config_flow_steps' if 'config_flow.py' in k else 'features_cycle'
    try:
        p=f'{d}/{s["file"]}'; o=open(p).read(); L=o.split('\n'); i=s['line']-1; assert L[i]==s['old'].split('\n')[0]
        n=s['old'].count('\n')+1; L[i:i+n]=s['new'].split('\n'); open(p,'w').write('\n'.join(L))
        try: rc,f=run(d,scr)
        finally: open(p,'w').write(o)
        r={'a':k,'by':scr if rc else None,'rc':rc,'new':s['new'],'f':f}
    finally: q.put(d)
    open('./mut7.out','a').write(json.dumps(r)+'\n')
d=q.get(); print('base',run(d,'features_cycle'),run(d,'config_flow_steps'),flush=True); q.put(d)
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(one,unp))
for _ in range(3): print('clean',run(q.get(),'features_cycle'),flush=True)
