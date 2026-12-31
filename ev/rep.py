exec(open('q.py').read())
C=collections.Counter(cat(r) for r in rows); print(len(rows),C)
G=collections.defaultdict(list)
for r in rows: G[nb(r)].append(r)
D=[sorted(g,key=lambda r:r['queued']) for g in G.values() if len(g)>1]
print('identical brief, different names:',len(D),sum(len(g)-1 for g in D))
for g in D: print('  ',[(r['name'],t(r['queued']),t(r['claim']),cat(r)) for r in g])
# succ (re-queue of a claimed job that did not finish)
suf=re.compile(r'^(-r\d+|-again|-second|-b|-c|2|22|-\d)$')
names={r['name']:r for r in rows}
lost=[r for r in rows if cat(r) in('claimed-nosign','claimed-unfinished')]
def succ(r):
    n=r['name']
    return sorted([o for o in rows if o['name']!=n and o['name'].startswith(n) and suf.match(o['name'][len(n):]) and o['queued']>r['claim']],key=lambda o:o['queued'])
inbox={}
import subprocess
for x in subprocess.run('git -C . for-each-ref --format=%(refname) refs/remotes/i'.split(),capture_output=True,text=True).stdout.split():
    b=subprocess.run(['git','-C','.','show',x+':INBOX'],capture_output=True,text=True).stdout
    inbox[x.split('/i/')[1]]=[(int(l.split()[1]),l.split()[2]) for l in b.splitlines() if len(l.split())>2 and l.split()[1].isdigit()]
def noticed(r):
    c=[]
    s=succ(r)
    if s: c.append((s[0]['queued'],'successor queued'))
    st=[e for e,cmd in inbox.get(r['T'],[]) if e>r['claim'] and cmd=='STOP']
    if st: c.append((st[0],'STOP sent'))
    return min(c) if c else None

def running(r): return (NOW-r['claim'])<7200 or (r['last'] and NOW-r['last']<1800)
def halted(r): return any(x.startswith('HALT') for _,x in comms.get(r['T'],[]))
allLost=[r for r in lost]
lost=[r for r in lost if not running(r) and not (cat(r)=='claimed-unfinished' and halted(r))]
def sign(r):
    c=[x for x in (r['first'], r['result']) if x]; return min(c) if c else None

import subprocess
def stoptext(r):
    if not r['claim']: return ''
    x=subprocess.run(['git','-C','.','show','refs/remotes/i/'+r['T']+':INBOX'],capture_output=True,text=True).stdout
    for l in x.splitlines():
        p=l.split(None,3)
        if len(p)>3 and p[2]=='STOP' and r['claim']<int(p[1])<r['claim']+36000: return p[3]
    return ''
def kind(r):
    s=stoptext(r).lower()
    if re.search(r'result is (published|on origin)',s): return 'published'
    if re.search(r'takes (this|these|over)|takes this .* over|newer box|another box|new box|faster runner|machine is slow',s): return 'replaced-seat'
    if re.search(r'replaced|supersed|old (head|tree|plant)|newer|moved|moves|changes|fault|not needed|nothing more|not be counted|wrong|old base',s): return 'superseded'
    return 'none'
for a,b in [(g[0],g[1]) for g in D]:
    if not a['first'] and b['first'] and a['name'].startswith('ciproxy-d2-abl'): a['refs']=[];a['result']=None;a['done']=None
lost=[r for r in rows if cat(r) in('claimed-nosign','claimed-unfinished') and not running(r)]
