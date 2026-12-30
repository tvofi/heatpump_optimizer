"""merges.py <repo with merge drivers> <bare-config clone of it>: own merges of the 14 replayed pull requests,
and how many `git merge-tree` reproduces to the same tree with and without the repository's merge drivers."""
import subprocess, sys, concurrent.futures as cf
drv, bare = sys.argv[1:3]
P=[4967,4962,4958,5017,5016,5019,5021,5023,5026,5027,5013,5022,5024,4994]
def g(r,*a):
    p=subprocess.run(['git','-C',r,*a],capture_output=True,text=True); return p.returncode,p.stdout.strip()
log=g(drv,'log','--first-parent','--merges','--format=%H %s','-400','origin/main')[1].splitlines()
M={}
for l in log:
    h,s=l.split(' ',1)
    for n in P:
        if f'#{n} ' in s+' ' or f'(#{n})' in s: M.setdefault(n,h)
def one(m):
    ps=g(drv,'rev-parse',m+'^1',m+'^2')[1].split(); t=g(drv,'rev-parse',m+'^{tree}')[1]; r=[]
    for repo in (drv,bare):
        rc,o=g(repo,'merge-tree','--write-tree',*ps); r.append(rc==0 and o.split('\n')[-1]==t)
    return r
tot=[0,0,0]
with cf.ThreadPoolExecutor(3) as ex:
    for n in P:
        if n not in M: print(n,'no merge commit found on main'); continue
        rng=f'{M[n]}^1..{M[n]}^2'
        own=len(g(drv,'rev-list','--no-merges',rng)[1].split()); ms=g(drv,'rev-list','--merges',rng)[1].split()
        r=list(ex.map(one,ms)); a=sum(x[0] for x in r); b=sum(x[1] for x in r); tot=[tot[0]+len(ms),tot[1]+a,tot[2]+b]
        print(f'#{n} plain commits {own:3d}  merges {len(ms):2d}  exact with drivers {a:2d}  exact without {b:2d}')
print('total merges',tot[0],'exact with drivers',tot[1],'exact without',tot[2])
