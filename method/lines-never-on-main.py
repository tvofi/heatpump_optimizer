import subprocess,re,os,sys
W=os.path.expanduser('~/w')
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,errors='replace').stdout
def norm(s): return re.sub(r'\s+','',s).rstrip(',')
def triv(n): return len(n)<9 or not re.search(r'[A-Za-z]{3}',n)
def added(t):
    o=[];f=None
    for l in t.splitlines():
        if l.startswith('+++ '): f=l[6:]
        elif l.startswith('+') and not l.startswith('+++'):o.append((f,l[1:]))
    return o
P=['custom_components','tests','docs/README.md','README.md']
now=set();ever=set()
for ln in g('grep','-hI','','origin/main','--',*P).splitlines(): now.add(norm(ln))
for f,l in added(g('log','-p','--no-renames','--since=2026-12-15','--format=','origin/main','--',*P)): ever.add(norm(l))
print('now',len(now),'ever',len(ever))
os.makedirs(W+'/r',exist_ok=True)
for b in open(W+'/list').read().split():
    r='refs/u/'+b; mb=g('merge-base','origin/main',r).strip()
    s=b.split('/')[1]; out=[];c=[0]*6
    for k,p in((0,['custom_components']),(3,['tests'])):
        for f,l in added(g('diff','--no-renames',mb,r,'--',*p)):
            n=norm(l)
            if triv(n): continue
            c[k]+=1
            if n in now: continue
            c[k+1]+=1
            if n in ever: continue
            c[k+2]+=1
            out.append((f,l))
    with open(f'{W}/r/{s}.txt','w') as h:
        pf=None
        for f,l in out:
            if f!=pf:h.write(f'@@ {f}\n');pf=f
            h.write(l+'\n')
    print(f'{s:48} prod add {c[0]:5} notnow {c[1]:5} NEVER {c[2]:5} | tests {c[3]:5} {c[4]:5} {c[5]:5}')
