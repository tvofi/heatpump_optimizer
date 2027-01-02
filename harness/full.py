import sys,os,pathlib,shutil,tempfile,subprocess
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(os.environ['HOME']); sys.path[:0]=[str(H),str(H/'wt/p2/tests'),str(H/'wt/p2/tests/hastub')]
import closure,lanes
P1,P2=H/'wt/p1',H/'wt/p2'; A=[s for s in closure.test_scripts() if pathlib.Path(s).name not in closure.SLOW_GATED]; R=closure.recorded_table()
plan=closure.shard_plan(A,R); n=len(plan); print('roster',len(A),'shards',n,'unrecorded',[s for s in A if s not in R])
tree=subprocess.run(['git','rev-parse','HEAD^{tree}'],cwd=P2,capture_output=True,text=True).stdout.strip(); D=pathlib.Path(tempfile.mkdtemp(dir=H))
z={s:.02 for s in A}; 
for k in range(1,n+1): r=lanes.run(P2,'',A,z,f'{k}/{n}',D/f's{k}'); print('shard',k,'rc',r[0],'scripts',len(r[2]),'twice',sum(v>1 for v in r[2].values()))
def join(name,mut):
    X=pathlib.Path(tempfile.mkdtemp(dir=H)); shutil.copytree(D,X/'i'); mut(X/'i'); f,_=closure.shard_faults(A,tree,X/'i'); print('join',name,'->',('REFUSED',f[0][:90]) if f else 'joined')
join('whole',lambda i:0)
if n>1:
    join('one missing',lambda i:shutil.rmtree(i/'s2'))
    join('one script in two shards',lambda i:shutil.copy(next(p for p in (i/'s1').glob('*.json') if p.name!=closure.SHARD_RECEIPT),i/'s2'))
    def rr(i): shutil.rmtree(i/'s2'); lanes.run(P2,'',A,z,f'2/{n}',i/'s2')
    join('re-run alone',rr)
r=lanes.run(P2,'kill:'+plan[0][1],A,z,f'1/{n}',D/'dead'); print('shard with a killed lane rc',r[0],'receipt',(D/'dead'/closure.SHARD_RECEIPT).exists())
# same plan from both parts' programs
q=lambda t,*a:subprocess.run([sys.executable,'tests/closure.py','shard-plan','--all-scripts',*a],cwd=t,capture_output=True,text=True,env={**os.environ,'PYTHONPATH':'tests/hastub'}).stdout
print('same shard plan p1/p2',all(q(P1,'--shard',f'{k}/{n}')==q(P2,'--shard',f'{k}/{n}') for k in range(1,n+1)))
# doubling the longest script, simulated on the recorded seconds: who waits
S=plan[0]; 
def sim(units,real,l=3):
    t=[0]*l
    for u in units: i=t.index(min(t)); t[i]+=sum(real[s] for s in u)
    return max(t)
pr=closure.shard_prices(A,R)
for g in (1,2):
    for k,S in enumerate(plan,1):
        b=max(S,key=lambda s:pr[s]['seconds']); real={s:pr[s]['seconds']*(g if s==b else 1) for s in S}
        print(f'x{g} shard {k} {b}: fixed lanes {max(sum(real[s] for s in l) for l in closure.lane_plan(S,pr,3))/60:.1f} min, queue {sim(closure.lane_units(S,pr),real)/60:.1f} min')
