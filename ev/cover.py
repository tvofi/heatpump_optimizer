"""Independent: the most members any mergeable choice brings in (counted by ancestry), against plan's MEMBER count."""
import os,subprocess,sys,itertools,functools
R=os.environ['REPO']
g=lambda *a:subprocess.run(['git','-C',R,*a],capture_output=True,text=True)
name,base,*mem=sys.argv[1:]; f=lambda x:g('rev-parse',x).stdout.strip(); base=f(base); mem=[f(m) for m in mem]
A={(a,b):g('merge-base','--is-ancestor',a,b).returncode==0 for a in mem for b in mem}
@functools.lru_cache(None)
def join(s):
    if not s: return base
    p=join(s[:-1])
    if p is None: return None
    r=g('merge-tree','--write-tree','--no-messages',p,s[-1])
    return None if r.returncode else g('-c','user.name=x','-c','user.email=x@x','commit-tree',r.stdout.split()[0],'-p',p,'-p',s[-1],'-m','t').stdout.strip()
best=(0,);
for k in range(1,len(mem)+1):
    for s in itertools.combinations(mem,k):
        if any(a!=b and A[a,b] for a in s for b in s): continue   # antichains only: a host brings its own
        if join(s):
            n=sum(any(A[m,x] for x in s) for m in mem); best=max(best,(n,len(s),[x[:8] for x in s]),key=lambda t:t[0])
print(name,'members',len(mem),'most covered',best,flush=True)
