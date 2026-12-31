"""reach: which script reaches which of the 24 sites. kill: drive the reaching pairs, cheapest first, stop at a site's first kill."""
import sys, json, os, threading, queue, time, pathlib
R=pathlib.Path('<repo>'); W=pathlib.Path(os.environ['HOME'])/'w'
sys.path.insert(0,str(R/'tests'))
import mutation_table as m
os.environ['OPENBLAS_NUM_THREADS']='1'
rel=m.PKG+'zone_physics.py'
FAST='assistant block_duty boost_duration config_flow_steps debug_collect deployment_shape edge features_cycle manual_plan plan_view setup_check solar_alignment wood_advisor finite_boundary backtest features_actuation cycle_lane'.split()
S=[f'tests/{s}.py' for s in FAST]
b=m.load_budgets(); P=W/'sites.json'
if not P.exists():
    P.write_text(json.dumps(m.unpinned_sites(b,m.inventory([m.ROOT/rel]))[:24]))
sites=json.loads(P.read_text())
def trees(n):
    out=[]
    for i in range(n):
        d=W/f't{i}'
        if not d.exists(): m.clone_tree(d)
        out.append(d)
    return out
def pool(jobs,fn,n=4):
    q=queue.Queue(); [q.put(j) for j in jobs]
    def w(t):
        while True:
            try: j=q.get_nowait()
            except queue.Empty: return
            fn(t,j)
    th=[threading.Thread(target=w,args=(t,)) for t in trees(n)]
    [t.start() for t in th]; [t.join() for t in th]
def src(): return (R/rel).read_text()
def put(t,text): m._write_dropping_bytecode(t/rel,text)
sec=m.recorded_seconds(); lock=threading.Lock()
EQ={6,8,9,10,11,12,14,15,16,19,22,23}  # proved equivalent: the short scripts only, as a second look
if sys.argv[1]=='reach':
    lines=src().splitlines(); hit=W/'hits'; hit.mkdir(exist_ok=True)
    for ln in sorted({s['line'] for s in sites},reverse=True):
        L=lines[ln-1]; ind=L[:len(L)-len(L.lstrip())]
        lines.insert(ln-1,f"{ind}_hit({ln})")
    k=next(i for i,l in enumerate(lines) if l.startswith('import numpy'))
    lines.insert(k+1,"import os as _os\n_seen = set()\ndef _hit(n):\n    if n not in _seen and _os.environ.get('HITF'):\n        _seen.add(n)\n        with open(_os.environ['HITF'],'a') as f: f.write(f'{n}\\n')\n")
    text='\n'.join(lines)+'\n'; res={}
    def f(t,s):
        put(t,src()); base=m.run_script(s,t,1200)
        put(t,text); h=hit/(s.replace('/','_')); h.unlink(missing_ok=True)
        m.run_script(s,t,1200,None,{'HITF':str(h)})
        put(t,src())
        got=sorted({int(x) for x in h.read_text().split()}) if h.exists() else []
        with lock:
            res[s]=dict(rc=base.rc,failed=base.failed,sec=round(base.seconds,1),lines=got)
            print(s,res[s],flush=True); (W/'reach.json').write_text(json.dumps(res))
    pool(sorted(S,key=lambda s:-sec.get(s,0)),f)
else:
    reach=json.loads((W/'reach.json').read_text()); out={}
    jobs=list(enumerate(sites))
    def f(t,j):
        i,s=j; L=src().split('\n'); assert L[s['line']-1]==s['old']; L[s['line']-1]=s['new']
        tried=[]
        for sc in sorted(reach,key=lambda x:reach[x]['sec']):
            r=reach[sc]
            if r['rc'] or s['line'] not in r['lines'] or (r['sec']>100 and i in EQ): continue
            put(t,'\n'.join(L)); run=m.run_script(sc,t,1200); tried.append(sc)
            if m.killed(sc,run,m.ScriptRun(0,0,0.0)):
                e=m.pin_entry(s,sc,run,m.ScriptRun(0,0,0.0),'--anchor')
                with lock: out[i]=e; print('KILL',i,s['line'],s['kind'],sc,m.failed_checks(run)[:3],flush=True)
                break
        else:
            with lock: print('LIVE',i,s['line'],s['kind'],tried,flush=True)
        with lock: (W/'kills.json').write_text(json.dumps(out))
        put(t,src())
    pool(jobs,f)
print('END',flush=True)
