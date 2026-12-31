import subprocess,re,os,collections
W=os.path.expanduser('~/w')
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,errors='replace').stdout
norm=lambda s:re.sub(r'\s+','',s).rstrip(',')
triv=lambda n:len(n)<14 or not re.search(r'[A-Za-z]{4}',n) or n.startswith(('#','"""','import','from'))
main=collections.defaultdict(collections.Counter)
def tree(ref):
    d=collections.defaultdict(collections.Counter)
    for l in g('grep','-I','',ref,'--','custom_components').splitlines():
        _,p,t=l.split(':',2); d[p][norm(t)]+=1
    return d
M=tree('origin/main'); os.makedirs(W+'/x',exist_ok=True)
for b in open(W+'/list').read().split():
    r='refs/u/'+b;s=b.split('/')[1]
    B=tree(r); mb=g('merge-base','origin/main',r).strip(); A=tree(mb)
    allB=collections.Counter(); allM=collections.Counter(); allA=collections.Counter()
    for D,T in((B,allB),(M,allM),(A,allA)):
        for c in D.values(): T.update(c)
    # deleted by the tip (gone everywhere from its tree), present at base, still on main
    out=[]
    for p,c in M.items():
        for n in c:
            if not triv(n) and allA[n] and not allB[n]: out.append((p.split('/')[-1],n))
    dele=sum(1 for n in allA if not triv(n) and not allB[n])
    with open(f'{W}/x/{s}.txt','w') as h:
        for p,n in sorted(out): h.write(p+' | '+n+'\n')
    print(f'{s:46} deleted {dele:5} still on main {len(out):4}', dict(collections.Counter(p for p,_ in out).most_common(5)))
