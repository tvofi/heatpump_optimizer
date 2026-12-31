exec(open('load.py').read())
import collections, hashlib, statistics, pickle
NOW=int(__import__('time').time())
for l in git('for-each-ref','--format=%(refname)%09%(committerdate:unix)','refs/remotes/x','refs/remotes/c').splitlines():
    r,t=l.split('\t')
    if r.startswith('refs/remotes/x/'): res[r[len('refs/remotes/'):]]=int(t)
# map namespaces -> origin branch names
full={}
NSMAP={'p':'probe','h':'handoff','rv':'review','v':'verdict'}
for k,t in res.items():
    a,rest=k.split('/',1)
    full[(NSMAP.get(a) and NSMAP[a]+'/'+rest) or rest]=t
hwip={}
for l in git('for-each-ref','--format=%(refname)%09%(committerdate:unix)','refs/remotes/w').splitlines():
    r,t=l.split('\t'); n=r[len('refs/remotes/w/'):]
    if not n.endswith('-comms'): hwip['handoff-wip/'+n]=int(t)
full.update(hwip)
def results(j,t0):
    n=j['name']; T=j['topic']; b=j['brief']
    c=set()
    for x in re.findall(r'REF=([A-Za-z0-9_./-]+)',b): c.add(x)
    for x in re.findall(r'refs/heads/([A-Za-z0-9_./-]+)',b):
        x=x.rstrip('.')
        leaf=x.split('/',1)[-1]
        if n in leaf or T in leaf or leaf in n: c.add(x)
    for nm in {n,T}:
        for pre in ('probe/pre-t-','probe/','handoff/','handoff-wip/','verdict/','review/','design/','pins/','ciproxy/','audit/'):
            c.add(pre+nm)
        if nm.startswith('ciproxy-'): c.add('ciproxy/'+nm[8:])
        if nm.startswith('review-'): c.update({'verdict/'+nm[7:],'review/'+nm[7:]})
        if nm.startswith('fix-'): c.add('handoff/'+nm[4:]); c.add('handoff-wip/'+nm[4:])
    return sorted((full[x],x) for x in c if x in full and full[x]>=t0-60)
def core(n): return n[8:] if n.startswith('ciproxy-') else n
cores={core(n) for q,n in jobs}
bypre=collections.defaultdict(list)
for x,t in full.items():
    ns,_,leaf=x.partition('/')
    if ns not in ('ciproxy','probe','pins','r12pre','batch'): continue
    if leaf.startswith('pre-t-'): leaf=leaf[6:]
    parts=leaf.split('-')
    for i in range(len(parts),0,-1):
        pre='-'.join(parts[:i])
        if pre in cores: bypre[pre].append((t,x)); break
byname={}
for (q,n),j in jobs.items():
    o=byname.get(n)
    if o is None: byname[n]=dict(j,queues=[q]); continue
    o['queues'].append(q)
    if o['removed'] is None or j['removed'] is None: o['removed']=None
    else: o['removed']=max(o['removed'],j['removed'])
    if j['queued']<o['queued']: o['queued']=j['queued']
tclaims=collections.defaultdict(list)
for n,j in byname.items():
    if claims.get(n) and claims[n]['kind']=='seat': tclaims[topicT(j['topic'])].append(claims[n]['t'])
rows=[]
for n,j in byname.items():
    q='+'.join(j['queues'])
    c=claims.get(n); T=topicT(j['topic']); L=comms.get(T,[])
    t0=j['queued']
    base=max(t0,(c["t"] if c and c["kind"]=="seat" else t0))
    nxt=min([x for x in tclaims.get(T,[]) if x>base+1],default=None) if claims.get(n) else None
    Ls=[(t,x) for t,x in L if t>=base-180 and (nxt is None or t<nxt-30)]
    inits=[t for t,x in Ls if x.startswith('INIT')]
    done=[t for t,x in Ls if x.startswith('DONE')]
    rs=sorted(set(results(j,t0))|{(t,x) for t,x in bypre.get(core(n),[]) if t>=base-60})
    first=Ls[0][0] if Ls else None
    last=max([t for t,x in Ls]+[r[0] for r in rs],default=None)
    result=done[0] if done else (rs[-1][0] if rs else None)
    stopped=any(x.startswith('HALT') or re.search(r'INBOX.*STOP',x) for t,x in Ls)
    rows.append(dict(q=q,name=n,T=T,queued=t0,removed=j['removed'],claim=c and c['t'],ck=c and c['kind'],seat=c and c['seat'],
      first=first,last=last,done=done[0] if done else None,result=result,refs=[x for _,x in rs],inits=inits,stopped=stopped,
      hascomms='Comms topic' in j['brief'] or 'seat_comms' in j['brief'],brief=j['brief'],nlines=len(Ls)))
pickle.dump((rows,comms,claims,NOW),open('rows.pkl','wb'))
