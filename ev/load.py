import subprocess, re, json, datetime as dt, collections
R='.'
def git(*a): return subprocess.run(['git','-C',R,*a],capture_output=True,text=True,errors='replace').stdout
def ep(s): return int(dt.datetime.fromisoformat(s).timestamp())
def cat(specs):
    p=subprocess.run(['git','-C',R,'cat-file','--batch'],input=('\n'.join(specs)+'\n').encode(),capture_output=True).stdout
    out=[];i=0
    for _ in specs:
        j=p.index(b'\n',i); h=p[i:j].decode().split(); i=j+1
        if h[-1]=='missing': out.append(None); continue
        n=int(h[2]); out.append(p[i:i+n].decode('utf-8','replace')); i+=n+1
    return out
def norm(f): return re.sub(r'^\d{3,4}-','',f[:-3] if f.endswith('.md') else f)
jobs={}
for q in ('haiku','opus','sonnet'):
    log=git('log','--reverse','--no-renames','--name-status','--format=@%H %cI',f'refs/remotes/q/{q}')
    for l in log.splitlines():
        if l.startswith('@'): sha,t=l[1:].split(); t=ep(t); continue
        if not l.strip(): continue
        st,f=l.split('\t'); 
        if not f.endswith('.md'): continue
        n=norm(f); j=jobs.setdefault((q,n),{'q':q,'name':n,'queued':t,'file':f,'sha':sha,'events':[]})
        j['events'].append((t,st,f,sha))
        if st!='D': j['sha']=sha; j['file']=f
for j,b in zip(jobs.values(),cat([f"{j['sha']}:{j['file']}" for j in jobs.values()])):
    j['brief']=b or ''
    m=re.findall(r'Comms topic `([^`]+)`',j['brief'])
    if not m: m=re.findall(r'seat_comms\.sh init ([A-Za-z0-9][A-Za-z0-9._-]+)',j['brief'])
    j['topic']=m[-1] if m else j['name']
    pass
tips={q:{norm(f) for f in git('ls-tree','--name-only',f'refs/remotes/q/{q}').split()} for q in ('haiku','opus','sonnet')}
for j in jobs.values():
    j['removed']=None
    if j['name'] not in tips[j['q']]: j['removed']=max(e[0] for e in j['events'] if e[1]=='D')
# claims
claims={}
for l in git('for-each-ref','--format=%(refname)%09%(committerdate:iso-strict)%09%(subject)','refs/remotes/c').splitlines():
    ref,t,s=l.split('\t'); n=norm(ref[len('refs/remotes/c/'):]+'.md')
    m=re.match(r'claim (\S+) (\S+Z) (\d+) (\d+)(?: seat=(\S+))?$',s)
    if m and m.group(1)==n: kind='seat'; seat=m.group(5)
    elif re.search(r'withdrawn|WITHDRAWN',s): kind='withdrawn'; seat=None
    elif 'local reviewer' in s: kind='local'; seat=None
    else: kind='seeded'; seat=None
    claims[n]={'t':ep(t),'kind':kind,'seat':seat,'msg':s}
# comms
refs=git('for-each-ref','--format=%(refname)','refs/remotes/w').split()
refs=[r for r in refs if r.endswith('-comms')]
comms={}
for r,p in zip(refs,cat([r+':PROGRESS.log' for r in refs])):
    T=r[len('refs/remotes/w/'):-len('-comms')]
    lines=[]
    for l in (p or '').splitlines():
        m=re.match(r'(\d{9,}) (.*)',l)
        if m: lines.append((int(m.group(1)),m.group(2)))
    comms[T]=lines
def topicT(t): return t if re.match(r'^[rR]\d+-',t) else 'r12-'+t
# result-like refs
res=collections.defaultdict(list)
NS=('p','h','rv','v')
for l in git('for-each-ref','--format=%(refname)%09%(committerdate:unix)','refs/remotes/p','refs/remotes/h','refs/remotes/rv','refs/remotes/v').splitlines():
    r,t=l.split('\t'); res[r[len('refs/remotes/'):]]=int(t)
