"""Runner slots in use over time, from every cached job (a lower bound: runs whose jobs were not fetched are missing)."""
import json,os,math
from datetime import datetime
ts=lambda s: datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
ev=[];mins={}
import re,collections
c=collections.Counter()
for f in os.listdir('jobs'):
    for j in json.load(open('jobs/'+f)):
        if j['conclusion']=='skipped' or not j['started_at'] or not j['completed_at']: continue
        a,b=ts(j['started_at']),ts(j['completed_at'])
        if b<=a: continue
        ev+=[(a,1),(b,-1)]; c[re.sub(r' \(.*','',j['name'])]+=(b-a)/60
ev.sort(); n=0; t=None; d=collections.Counter()
for x,k in ev:
    if t is not None and n>0: d[n]+=x-t
    n+=k; t=x
T=sum(d.values()); s=0
print('hours with a job running %.0f'%(T/3600),'max slots',max(d))
for p in (.5,.8,.95,.99):
    s=0
    for k in sorted(d):
        s+=d[k]
        if s>=p*T: print('p%d slots'%(p*100),k); break
tot=sum(c.values()); print('runner minutes',round(tot))
for k,v in c.most_common(14): print('  %-44s %5.1f %%'%(k,100*v/tot))
