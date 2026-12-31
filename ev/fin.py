exec(open('rep.py').read())
print('running excluded',[r['name'] for r in allLost if running(r)])
print('halted-on-order excluded',sum(1 for r in allLost if not running(r) and cat(r)=='claimed-unfinished' and halted(r)))
ns=[r for r in lost if cat(r)=='claimed-nosign']; uf=[r for r in lost if cat(r)=='claimed-unfinished']
print('nosign',len(ns),'unfinished',len(uf))
adopt=min(r['first'] for r in rows if r['first'])
print('comms adoption',t(adopt))
for lab,S in (('all',ns),('day>=24',[r for r in ns if t(r['claim'])[:2]>='24'])):
  N=[noticed(r) for r in S]
  print(lab,len(S),collections.Counter(n[1] if n else 'no trace' for n in N))
  for L in (5,15,30):
    lead=sorted((n[0]-r['claim'])/60-L for r,n in zip(S,N) if n)
    print(' L',L,'noticed later than limit',sum(x>0 for x in lead),'median lead min',round(statistics.median(lead)) if lead else None, 'IQR',[round(lead[len(lead)//4]),round(lead[3*len(lead)//4])])
# false alarms among jobs that finished
F=[r for r in rows if cat(r)=='finished' and r['ck']=='seat']
FC=[r for r in F if r['hascomms']]
for L in (5,15,30):
  fa=[r for r in FC if sign(r) is None or sign(r)-r['claim']>L*60]
  faq=[r for r in FC if sign(r) is None or sign(r)-r['queued']>L*60]
  u=[r for r in uf if sign(r)-r['claim']>L*60]
  print('L',L,'false alarms from claim',len(fa),'/',len(FC),'from queued',len(faq),'; unfinished flagged',len(u),'/',len(uf))
print('finished jobs with no sign',sum(1 for r in FC if not r['first']))
# doubles
pairs=[]
for g in D:
  for a,b in zip(g,g[1:]):
    if a['claim'] and b['claim']: pairs.append((a,b))
for a,b in pairs:
  print('pair',a['name'],b['name'],'2nd queued',t(b['queued']),'1st first',t(a['first']),'done',t(a['done']),'result',t(a['result']),'2nd done',t(b['done']),cat(a),cat(b))
for r in rows:
  if len(r['inits'])>1 and r['inits'][-1]-r['inits'][0]>600:
    L=comms[r['T']]; dn=[x for x,s in L if s.startswith('DONE')]
    print('reinit',r['name'],[t(x) for x in r['inits']],'done',[t(x) for x in dn],'sign in 1st', sum(1 for x,s in L if r['inits'][0]<=x<r['inits'][1]))
NC=[r for r in rows if cat(r)=='never-claimed-removed']
v=sorted((r['removed']-r['queued'])/60 for r in NC)
print('never claimed removed',len(NC),'min in queue pcts',[round(v[int(p*(len(v)-1))]) for p in (.1,.5,.75,.9,1)],'open',sum(cat(r)=='never-claimed-open' for r in rows))
print(collections.Counter(r['name'].split('-')[0] for r in NC).most_common(6))
