import subprocess,re,os,collections
from concurrent.futures import ThreadPoolExecutor
W=os.path.expanduser('~/w')
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,errors='replace').stdout
norm=lambda s:re.sub(r'\s+','',s).rstrip(',')
triv=lambda n:len(n)<9 or not re.search(r'[A-Za-z]{3}',n)
def added(t):
    f=None
    for l in t.splitlines():
        if l.startswith('+++ '): f=l[6:]
        elif l.startswith('+'): yield f,l[1:]
P=['custom_components','tests']
now={norm(l) for l in g('grep','-hI','','origin/main','--',*P).splitlines()}
fp={norm(l) for f,l in added(g('log','--first-parent','-m','-p','--no-renames','--since=2026-12-15','--format=','origin/main','--',*P))}
os.makedirs(W+'/fp',exist_ok=True)
def one(b):
    r='refs/u/'+b;s=b.split('/')[1];mb=g('merge-base','origin/main',r).strip();old=open(f'{W}/r/{s}.txt').read();oldset={norm(l) for l in old.splitlines()}
    out=[];pf=None;n=[0,0]
    for k,p in((0,'custom_components'),(1,'tests')):
        for f,l in added(g('diff','--no-renames',mb,r,'--',p)):
            x=norm(l)
            if triv(x) or x in now or x in fp or x in oldset: continue
            n[k]+=1
            if f!=pf: out.append('@@ '+f);pf=f
            out.append(l)
    open(f'{W}/fp/{s}.txt','w').write('\n'.join(out)+'\n')
    c=collections.Counter()
    cur=None
    for l in out:
        if l.startswith('@@ '):cur=l.split('/')[-1]
        else:c[cur]+=1
    return f'{s:44} in side history only: prod {n[0]:4} tests {n[1]:4} {dict(c.most_common(5))}'
with ThreadPoolExecutor(4) as e:
    for x in e.map(one,[b for b in open(W+'/list').read().split() if '/r13-' not in b]): print(x)
