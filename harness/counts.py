"""counts.py <repo>: healthy hand-over cases of 29 and 30 December 2026 (UTC, commit/log time), from fetched refs only."""
import subprocess, sys, collections, datetime as dt
R=sys.argv[1]
def g(*a,inp=None): return subprocess.run(['git','-C',R,*a],capture_output=True,text=True,input=inp,errors='replace').stdout
A=int(dt.datetime(2026,12,29,tzinfo=dt.timezone.utc).timestamp()); B=A+2*86400
refs=[l.split() for l in g('for-each-ref','--format=%(refname) %(objectname) %(committerdate:unix)','refs/remotes/origin').splitlines()]
co=[r for r in refs if r[0].endswith('-comms') and int(r[2])>=A]
multi=[];active=0
for n,o,_ in co:
    ini=[int(l.split()[0]) for l in g('show',o+':PROGRESS.log').splitlines() if ' INIT ' in l and l.split()[0].isdigit()]
    if any(A<=t<B for t in ini):
        active+=1
        if len(ini)>1: multi.append((n.split('/')[-1],len(ini)))
fix=[m for m in multi if not any(x in m[0] for x in ('ciproxy','main-','review','rev-'))]
print('comms refs with an INIT in the two days',active,'| started more than once',len(multi),'| of these not a test box or review',len(fix),fix[:6])
P=[4967,4962,4958,5017,5016,5019,5021,5023,5026,5027,5013,5022,5024,4994]
M={}
for l in g('log','--first-parent','--merges','--format=%H %s','-400','origin/main').splitlines():
    h,s=l.split(' ',1)
    for n in P:
        if f'#{n} ' in s+' ' or f'(#{n})' in s: M.setdefault(n,h)
own={}; who=collections.Counter(); trail=0
for n,m in M.items():
    for l in g('log','--no-merges','--format=%H|%an|%cn|%(trailers:key=Seat,key=Session)',f'{m}^1..{m}^2').split('\n'):
        if l.count('|')>=3: h,a,c,t=l.split('|',3); own[h]=n; who[a]+=1; trail+=bool(t.strip())
print('plain own commits of the 14',len(own),'authors',dict(who),'with a Seat/Session trailer',trail)
oth=g('log','--no-merges','--since=2026-12-22T00:00:00Z','--format=%H','--glob=refs/remotes/origin/handoff*','--not','origin/main').split()
print('plain commits on handoff refs since 22 December, not on main',len(oth))
def pid(hs):
    p1=subprocess.Popen(['git','-C',R,'diff-tree','--stdin','-p','--no-ext-diff'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p2=subprocess.Popen(['git','-C',R,'patch-id','--stable'],stdin=p1.stdout,stdout=subprocess.PIPE); p1.stdout.close()
    import threading; threading.Thread(target=lambda:(p1.stdin.write(('\n'.join(hs)+'\n').encode()),p1.stdin.close())).start()
    return [l.split() for l in p2.communicate()[0].decode().splitlines()]
O=collections.defaultdict(list)
for p,h in pid(oth): O[p].append(h)
hit=collections.Counter(); ex=[]
for p,h in pid(list(own)):
    if O.get(p): hit[own[h]]+=1; ex.append((own[h],h[:10],O[p][0][:10]))
print('own commits whose patch also lies under another id on a handoff ref',sum(hit.values()),'in',len(hit),'pull requests',dict(hit),ex[:3])
ven=collections.Counter()
for n,o,t in refs:
    if A<=int(t)<B:
        s=n.lower()
        for v in ('agy','codex','gemini','zcode','cursor','antigravity'):
            if v in s: ven[v]+=1
print('refs last moved in the two days whose name names another vendor',dict(ven))
