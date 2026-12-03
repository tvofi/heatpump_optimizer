"""From timeline.out: dwell in carries-open per group (closed and still open at
the roster tip), split by whether it entered with pending carries or only an
issue hold; and the marks the closed ones received, by kind."""
import re,sys,json,datetime as dt,collections
sys.path.insert(0,'tools/audit/seat'); import roster_lib as rl
T=open(sys.argv[1]).read().splitlines(); tip=dt.datetime.fromisoformat(sys.argv[3])
d=json.load(open(sys.argv[2])); G={g['group']:g for g in d['groups']}
ent={}; rows=[]
for l in T:
    m=re.match(r'(\S+) (\S+) (ENTER|ENTER-AT-START|LEAVE) (\S+)(.*)',l)
    if not m: continue
    ts,sha,ev,g,rest=m.groups(); t=dt.datetime.fromisoformat(ts)
    if ev.startswith('ENTER'):
        p=int(re.search(r'pending=(\d+)',rest).group(1)); ent[g]=(t,p,ev)
    elif g in ent:
        t0,p,e=ent.pop(g); rows.append((g,'closed',p,(t-t0).total_seconds()/3600,e))
for g,(t0,p,e) in ent.items(): rows.append((g,'OPEN',p,(tip-t0).total_seconds()/3600,e))
for r in sorted(rows,key=lambda r:-r[3]): print(f"{r[0]:40s} {r[1]:6s} pending_at_entry={r[2]:3d} dwell_h={r[3]:6.1f} {r[4]}")
merge=[r for r in rows if r[4]=='ENTER']
for lab,sel in (('entered with carries',lambda r:r[2]>0),('issue-hold only',lambda r:r[2]==0)):
    s=[r for r in merge if sel(r)]; c=[r[3] for r in s if r[1]=='closed']; o=[r[3] for r in s if r[1]=='OPEN']
    print(f"{lab}: n={len(s)} closed={len(c)} median_closed_h={sorted(c)[len(c)//2] if c else '-'} open={len(o)} open_h={[round(x,1) for x in o]}")
kinds=collections.Counter()
for r in rows:
    if r[1]=='closed' and r[2]>0:
        for c in G[r[0]].get('carry') or []:
            k=rl.carry_mark(c); kinds[k[0] if k else 'unmarked']+=1
print("marks on groups that left carries-open with carries:",dict(kinds))
print("total carries pending at tip on carries-open groups:",sum(len(rl.pending_carries(g,{})) for g in G.values() if (g.get('resume')or{}).get('stage')=='carries-open'))
