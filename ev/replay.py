"""Reviewer's replay: independent brute force of the largest joinable set, against batch_build plan/check."""
import subprocess,sys,itertools,re,os,functools
from concurrent.futures import ThreadPoolExecutor
R=os.environ['REPO']; W=os.environ['WT']; L=os.environ['HOME']+'/listing.txt'
g=lambda *a:subprocess.run(['git','-C',R,*a],capture_output=True,text=True)
name,base,head,*mem=sys.argv[1:]
base=g('rev-parse',base).stdout.strip(); head=g('rev-parse',head).stdout.strip()
if not mem:
    for l in g('rev-list','--first-parent','--reverse','--parents',f'{base}..{head}').stdout.splitlines():
        p=l.split()
        if len(p)==3: mem.append(p[2])
mem=[g('rev-parse',m).stdout.strip() for m in mem]
anc=lambda a,b:g('merge-base','--is-ancestor',a,b).returncode==0
@functools.lru_cache(None)
def mt(a,b):
    r=g('merge-tree','--write-tree','--name-only','--no-messages',a,b); ls=r.stdout.split('\n')
    return (ls[0],()) if r.returncode==0 else (None,tuple(x for x in ls[1:] if x))
@functools.lru_cache(None)
def join(s):               # s: tuple in table order; returns commit or None
    if not s: return base
    p=join(s[:-1])
    if p is None: return None
    if anc(s[-1],p): return p
    t,c=mt(p,s[-1])
    if t is None: return None
    return g('-c','user.name=x','-c','user.email=x@x','commit-tree',t,'-p',p,'-p',s[-1],'-m','t').stdout.strip()
n=len(mem); best=[]
# a member contained in another is implied by it: order hosts last
order=sorted(mem,key=lambda m:sum(anc(o,m) for o in mem if o!=m))
for k in range(n,0,-1):
    with ThreadPoolExecutor(2) as ex: ok=[s for s,c in zip(itertools.combinations(order,k),ex.map(join,itertools.combinations(order,k))) if c]
    if ok: best=ok; break
print(f'{name}: members={n} in-head={sum(anc(m,head) for m in mem)} brute-force largest={k} choices={len(ok)}')
args=[x for m in mem for x in('--member',m)]
t=lambda *a:subprocess.run(['python3','-I','tools/audit/seat/batch_build.py',*a,'--listing',L,'--roster-ref','origin/handoff/audit-r12-roster','--base',base,*args],cwd=W,capture_output=True,text=True)
p=t('plan'); got=tuple(re.findall(r'^MEMBER \S+ (\w{40})',p.stdout,re.M))
print(' plan rc',p.returncode,'members',len(got),'same size as brute force:',len(got)==k,'| one of its choices:',set(got) in [set(o) for o in ok])
print('\n'.join('  '+l[:230] for l in p.stdout.splitlines() if l.startswith(('LEFT','PLAN','REFUSE'))))
c=t('check','--head',head); print(' check rc',c.returncode,c.stderr[-300:]); print('\n'.join('  '+l[:230] for l in c.stdout.splitlines() if not l.startswith(('|','LEDGER','JOIN','SCRIPTS'))))
