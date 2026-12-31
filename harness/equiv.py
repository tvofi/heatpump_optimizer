"""Whole run against stopped run, the same production mutants, one tree per worker."""
import sys,os,subprocess,random,queue,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
W=Path.cwd(); sys.path.insert(0,str(W/'tests')); import mutation_table as m
H=Path(os.environ['HOME'])/'rv'; Q=queue.Queue()
for k in range(3):
    t=H/f'eq{k}'
    if not t.exists(): subprocess.run(['git','worktree','add','-q','--detach',str(t),'HEAD'],check=True)
    Q.put(t)
rows=m.read_rows()['killed_by']; random.seed(12)
D=['tests/wood_advisor.py','tests/features_cycle.py','tests/features_dhw.py','tests/optimality.py','tests/debug_collect.py','tests/backtest.py']
sites={}
jobs=[]
for d in D:
    jobs.append((d,None))
    mine=[a for a,r in rows.items() if r.get('killed_by')==d]; random.shuffle(mine); n=0
    for a in mine:
        f=a.split(':')[0].split('::')[0].split('#')[0]
        p=W/f if (W/f).is_file() else m.PRODUCTION/f
        if not p.is_file(): continue
        if p not in sites:
            s=p.read_text(); sites[p]={x['anchor']:x for x in m.anchor_sites(s,list(m.candidates(p,m.LISTED,src=s)))}
        x=sites[p].get(a)
        if x: jobs.append((d,x)); n+=1
        if n==5: break
base={}
def one(j):
    d,x=j; t=Q.get()
    try:
        if x:
            q=t/x['file']; o=q.read_text(); L=o.splitlines(True); L[x['line']-1]=x['new']+'\n'; q.write_text(''.join(L))
        try: s=m.run_script(d,t,900,stop=True); w=m.run_script(d,t,900)
        finally:
            if x: q.write_text(o)
        g=m.ScriptRun(0,0,0.0); a,b=m.killed(d,w,g),m.killed(d,s,g)
        print(d.split('/')[1],f"{x['file'].split('/')[-1]}:{x['line']}" if x else 'CLEAN',f'whole killed={a} failed={w.failed} {w.seconds:.0f}s | stop killed={b} stopped={s.stopped} {s.seconds:.0f}s','' if a==b else '<-- DIFFERS',flush=True)
        return a==b,w.seconds,s.seconds,bool(x)
    finally: Q.put(t)
with ThreadPoolExecutor(3) as ex: r=list(ex.map(one,jobs))
k=[z for z in r if z[3]]
print('RESULT pairs',len(r),'equal',sum(z[0] for z in r),'mutants',len(k),'whole s %.0f stop s %.0f'%(sum(z[1] for z in k),sum(z[2] for z in k)))
