"""Drive each unpinned site with fast drivers in its own copy of the tree; results as they land."""
import json,os,pickle,subprocess,sys,shutil,concurrent.futures as cf,threading,queue
from pathlib import Path
W=int(sys.argv[1]); OUT=Path(sys.argv[2]); only=sys.argv[3].split(',') if len(sys.argv)>3 else None
SRC='<box>/wt'
stale,unp,sites=pickle.load(open('<home>/led.pkl','rb')); by=dict(sites); done={}
if OUT.exists():
    for l in OUT.read_text().splitlines(): r=json.loads(l); done[r['a']]=r
    if os.environ.get('PH')=='2': done={k:r for k,r in done.items() if r.get('by')}
trees=queue.Queue()
for i in range(W):
    d=Path(f'<box>/mz{i}'); shutil.rmtree(d,ignore_errors=True); d.mkdir()
    subprocess.run(f'git -C {SRC} archive HEAD custom_components tests tools docs README.md blueprints VERSION hacs.json 2>/dev/null | tar -x -C {d}',shell=True)
    s=(d/'tests/features_cycle.py').read_text(); a=s.index('R = Results('); b=s.index('\nR.section(',a); c=s.index('\nR.section("One owner per feed')
    need=s[s.index('from homeassistant.exceptions import HomeAssistantError as _FF_HAError'):s.index('_FF_WX = "weather.home"')]
    # the section also uses the names the coordinator block imports
    pre=s[b:s.index('\n_br_table = ',b)].split('\n',2)[2]
    (d/'tests/slim.py').write_text(s[:b]+'\n'+pre+'\n'+need+s[c:])
    trees.put(d)
env={**os.environ,'PYTHONPATH':'tests/hastub','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
PH=int(os.environ.get('PH','1'))
DR=[('slim','features_cycle',60)] if PH==1 else [('guard_pins','guard_pins',200)]
EXTRA={'config_flow.py':[('config_flow_steps','config_flow_steps',300)],'tibber.py':[('config_flow_steps','config_flow_steps',300)],'open_meteo.py':[('open_meteo','open_meteo',60)],'__init__.py':[('config_flow_steps','config_flow_steps',300)]}
def run(d,script,to):
    try: p=subprocess.run(['nice','-n','5','python3',f'tests/{script}.py'],cwd=d,env=env,capture_output=True,text=True,timeout=to); return p.returncode
    except subprocess.TimeoutExpired: return 'timeout'
lock=threading.Lock()
def one(k):
    s=by[k]; d=trees.get()
    try:
        p=d/s['file']; o=p.read_text(); L=o.split('\n'); i=s['line']-1
        if L[i]!=s['old'].split('\n')[0]: r={'a':k,'err':'line'}
        else:
            n=s['old'].count('\n')+1; L[i:i+n]=s['new'].split('\n'); p.write_text('\n'.join(L)); r={'a':k,'by':None,'new':s['new']}
            for scr,name,to in DR+(EXTRA.get(Path(s['file']).name,[]) if PH==2 else []):
                rc=run(d,scr,to*3)
                if rc!=0: r.update(by=name,rc=rc); break
            p.write_text(o)
    finally: trees.put(d)
    with lock, OUT.open('a') as f: f.write(json.dumps(r)+'\n')
if __name__=='__main__':
    t=trees.get(); import time; t0=time.time(); print('base',run(t,'slim',300),time.time()-t0,flush=True); trees.put(t)
    todo=[k for k in unp if k not in done and (not only or Path(k.split(':')[0]).name in only)]; print(len(todo),flush=True)
    with cf.ThreadPoolExecutor(W) as ex: list(ex.map(one,todo))
    for _ in range(W):
        t=trees.get(); print('clean',t,run(t,'slim',300),flush=True)
    print('end')
