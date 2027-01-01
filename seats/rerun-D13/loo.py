import json,collections,os,sys
from pathlib import Path
H=os.environ['HOME']
os.chdir(H+'/audit-r13-D13-s1')
W=json.load(open('dev/audit/rounds/round13/D13/s1/window.json'))
day={p['pr']:p['merged_at'][:10] for p in W['prs']+W['carried']}
out=open(H+'/work/s1_base.out').read()
c=collections.Counter(p['merged_at'][:10] for p in W['carried'])
mine={x['pulls'][0] for x in W['commits'] if x['pulls']}
c=collections.Counter(p['merged_at'][:10] for p in W['carried'] if p['pr'] not in mine)
print('s1-02',sum(c.values()),len(c),sum(c.values())-max(c.values()),max(c,key=c.get))
d=collections.Counter()
for p in W['prs']:
    if p['pr'] not in mine: continue
    v=sorted(p['verdicts'],key=lambda v:v['at'])
    n=sum(1 for a,b in zip(v,v[1:]) if a['first']==b['first'] and a['text']==b['text'])
    if n: d[p['merged_at'][:10]]+=n
print('s1-03',sum(d.values()),len(d),sum(d.values())-max(d.values()),max(d,key=d.get))
os.chdir(H+'/audit-r13-D13-s2')
sys.path[:0]=[str(Path.cwd()/'tools/audit/seat'),str(Path.cwd()/'tools/ci')]
import review_strength as rs
F,U=rs.when("2026-12-21T15:14:23Z"),rs.when("2026-12-31T19:15:35Z")
r=collections.Counter(v['t'].strftime('%m-%d') for v in rs.load(Path(H+'/work/bus'),'origin',rs.REAL_CATCH)[0] if v['real'] and F<=v['t']<=U)
print('s2-02',sum(r.values()),len(r),sum(r.values())-max(r.values()),max(r,key=r.get))
